import io
import re
import pandas as pd
import pytesseract
from PIL import Image, ImageFilter, ImageEnhance
from flask import Flask, request, jsonify, send_file, render_template

app = Flask(__name__)

# ------------------------------
# الصفحة الرئيسية
# ------------------------------
@app.route('/')
def home():
    return render_template('index.html')

# ------------------------------
# تحليل ملف Excel
# ------------------------------
@app.route('/api/analyze-excel', methods=['POST'])
def analyze_excel():
    if 'file' not in request.files:
        return jsonify({'error': 'الرجاء رفع ملف Excel'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'اسم الملف فارغ'}), 400
    try:
        df = pd.read_excel(file, engine='openpyxl')
    except Exception as e:
        return jsonify({'error': f'فشل قراءة الملف: {str(e)}'}), 500
    if df.empty:
        return jsonify({'error': 'الملف لا يحتوي على بيانات'}), 400

    result = process_dataframe(df)
    return jsonify(result)

# ------------------------------
# استخراج جدول من صورة (OCR)
# ------------------------------
@app.route('/api/extract-table', methods=['POST'])
def extract_table_from_image():
    if 'image' not in request.files:
        return jsonify({'error': 'الرجاء رفع صورة'}), 400
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'اسم الملف فارغ'}), 400

    try:
        img = Image.open(file.stream).convert('L')  # تدرج الرمادي
        img = img.filter(ImageFilter.SHARPEN)
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(2.0)

        # OCR بالعربية والإنجليزية
        custom_config = r'--oem 3 --psm 6 -l ara+eng'
        text = pytesseract.image_to_string(img, config=custom_config)
    except pytesseract.TesseractNotFoundError:
        return jsonify({'error': 'Tesseract غير مثبت. يرجى تثبيته أولاً.'}), 500
    except Exception as e:
        return jsonify({'error': f'فشل معالجة الصورة: {str(e)}'}), 500

    if not text.strip():
        return jsonify({'error': 'لم يتم العثور على نص في الصورة'}), 400

    try:
        table_data, columns, empty_cells = parse_text_to_table(text)
    except Exception as e:
        return jsonify({'error': f'تعذر تحويل النص إلى جدول: {str(e)}'}), 500

    if not table_data:
        return jsonify({'error': 'تعذر تكوين جدول من النص المستخرج'}), 400

    df = pd.DataFrame(table_data)
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='ignore')

    stats = calculate_stats(df)

    return jsonify({
        'columns': columns,
        'data': df.fillna('').to_dict(orient='records'),
        'statistics': stats,
        'empty_cells': empty_cells
    })

# ------------------------------
# دوال مساعدة
# ------------------------------
def process_dataframe(df):
    # تحويل أسماء الأعمدة إلى string لضمان التوافق مع JSON
    df.columns = [str(col) for col in df.columns]

    empty_cells = []
    for row_idx, row in df.iterrows():
        for col in df.columns:
            if pd.isna(row[col]):
                col_index = df.columns.get_loc(col)
                # دعم أكثر من 26 عمود
                if col_index < 26:
                    col_letter = chr(65 + col_index)
                else:
                    col_letter = chr(64 + col_index // 26) + chr(65 + col_index % 26)
                empty_cells.append({
                    'row': int(row_idx) + 2,
                    'column': col,
                    'excel_cell': f'{col_letter}{int(row_idx) + 2}'
                })

    table_data = df.fillna('').to_dict(orient='records')
    columns = df.columns.tolist()
    stats = calculate_stats(df)

    return {
        'columns': columns,
        'data': table_data,
        'statistics': stats,
        'empty_cells': empty_cells
    }

def calculate_stats(df):
    stats = {}
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) > 0:
            stats[col] = {
                'sum': float(series.sum()),
                'average': round(float(series.mean()), 2),
                'max': float(series.max()),
                'min': float(series.min()),
                'count': int(series.count())
            }
        else:
            stats[col] = {
                'sum': 0, 'average': 0, 'max': 0, 'min': 0,
                'count': 0,
                'note': 'العمود فارغ أو لا يحتوي على أرقام'
            }
    return stats

def parse_text_to_table(text):
    """
    يحول النص المستخرج من OCR إلى جدول.
    يفترض أن الأسطر هي صفوف، والأعمدة تفصلها مسافات متعددة أو علامات جدولة.
    """
    lines = text.strip().split('\n')
    lines = [line.strip() for line in lines if line.strip()]

    if not lines:
        return [], [], []

    rows = []
    for line in lines:
        if '\t' in line:
            cells = [cell.strip() for cell in line.split('\t')]
        else:
            cells = re.split(r'\s{2,}', line)
        rows.append([c for c in cells if c != ''])  # إزالة الخلايا الفارغة الناتجة عن split

    if not rows:
        return [], [], []

    max_cols = max(len(row) for row in rows)
    # تجاهل الصفوف التي تحتوي على خلية واحدة فقط إذا كان الجدول متعدد الأعمدة
    if max_cols > 1:
        rows = [row for row in rows if len(row) > 1]
        if not rows:
            return [], [], []
        max_cols = max(len(row) for row in rows)

    for row in rows:
        while len(row) < max_cols:
            row.append('')

    columns = [str(c) if c else f'عمود_{i+1}' for i, c in enumerate(rows[0])]
    data_rows = rows[1:]

    table_data = []
    empty_cells = []
    for i, row in enumerate(data_rows):
        row_dict = {}
        for j, col_name in enumerate(columns):
            val = row[j] if j < len(row) else ''
            row_dict[col_name] = val
            if val.strip() == '':
                if j < 26:
                    col_letter = chr(65 + j)
                else:
                    col_letter = chr(64 + j // 26) + chr(65 + j % 26)
                empty_cells.append({
                    'row': i + 2,
                    'column': col_name,
                    'excel_cell': f'{col_letter}{i + 2}'
                })
        table_data.append(row_dict)

    return table_data, columns, empty_cells

# ------------------------------
# تصدير Excel
# ------------------------------
@app.route('/api/export-excel', methods=['POST'])
def export_excel():
    content = request.get_json()
    if not content or 'data' not in content:
        return jsonify({'error': 'لا توجد بيانات للتصدير'}), 400

    df = pd.DataFrame(content['data'])
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='البيانات', index=False)
        if content.get('statistics'):
            stats_list = []
            for col, stat in content['statistics'].items():
                row = {
                    'العمود': col,
                    'المجموع': stat.get('sum', 0),
                    'المتوسط': stat.get('average', 0),
                    'الأعلى': stat.get('max', 0),
                    'الأدنى': stat.get('min', 0),
                    'عدد القيم': stat.get('count', 0)
                }
                stats_list.append(row)
            stats_df = pd.DataFrame(stats_list)
            stats_df.to_excel(writer, sheet_name='الإحصاءات', index=False)

    output.seek(0)
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='تحليل_Excel.xlsx'
    )

# ------------------------------
# تشغيل التطبيق
# ------------------------------
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
