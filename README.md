# 📊 Table Extractor — مستخرج الجداول

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue?logo=python" />
  <img src="https://img.shields.io/badge/Flask-2.3+-green?logo=flask" />
  <img src="https://img.shields.io/badge/License-MIT-yellow" />
</p>

---

## العربية 🇸🇦

### فكرة المشروع
تطبيق ويب يتيح لك:
- **تحليل ملفات Excel** واستعراض البيانات مع إحصائيات تلقائية (مجموع، متوسط، أعلى، أدنى قيمة).
- **استخراج الجداول من الصور** باستخدام تقنية OCR (Tesseract) مع دعم العربية والإنجليزية.
- **الكشف عن الخلايا الفارغة** وتمييزها بصرياً.
- **التصدير** إلى Excel أو PDF مباشرة من المتصفح.

### متطلبات التشغيل
- Python 3.9 أو أحدث
- Tesseract OCR مثبَّت على النظام:
  - **Ubuntu/Debian:** `sudo apt install tesseract-ocr tesseract-ocr-ara`
  - **macOS:** `brew install tesseract tesseract-lang`
  - **Windows:** [حمّله من هنا](https://github.com/UB-Mannheim/tesseract/wiki)

### طريقة التشغيل

```bash
# 1. استنساخ المستودع
git clone https://github.com/<username>/table-extractor.git
cd table-extractor

# 2. إنشاء بيئة افتراضية
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# 3. تثبيت المكتبات
pip install -r requirements.txt

# 4. تشغيل التطبيق
python app.py
```

افتح المتصفح على: **http://localhost:5000**

### التشغيل للإنتاج (Production)

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### هيكل المشروع

```
table-extractor/
├── app.py               # الخادم الخلفي (Flask)
├── requirements.txt     # المكتبات المطلوبة
├── .gitignore
├── README.md
└── templates/
    └── index.html       # واجهة المستخدم
```

---

## English 🇬🇧

### About
A web application that lets you:
- **Analyze Excel files** with automatic statistics (sum, average, max, min).
- **Extract tables from images** using OCR (Tesseract) with Arabic & English support.
- **Detect and highlight empty cells** visually.
- **Export** results to Excel or PDF directly from the browser.

### Prerequisites
- Python 3.9+
- Tesseract OCR installed on your system:
  - **Ubuntu/Debian:** `sudo apt install tesseract-ocr tesseract-ocr-ara`
  - **macOS:** `brew install tesseract tesseract-lang`
  - **Windows:** [Download here](https://github.com/UB-Mannheim/tesseract/wiki)

### Getting Started

```bash
# 1. Clone the repository
git clone https://github.com/<username>/table-extractor.git
cd table-extractor

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open your browser at: **http://localhost:5000**

### Production Deployment

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Project Structure

```
table-extractor/
├── app.py               # Flask backend
├── requirements.txt     # Python dependencies
├── .gitignore
├── README.md
└── templates/
    └── index.html       # Frontend UI
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/analyze-excel` | Upload & analyze an Excel file |
| `POST` | `/api/extract-table` | Extract table from an image via OCR |
| `POST` | `/api/export-excel` | Export data as an Excel file |

### Tech Stack
- **Backend:** Python, Flask, Pandas, Pytesseract, Pillow
- **Frontend:** Vanilla JS, SheetJS (XLSX), jsPDF

### License
MIT © 2024
