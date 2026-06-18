# Autism Classification System
## InceptionV3 · FastAPI Backend · Web Frontend

```
autism_project/
├── backend/
│   ├── main.py              ← FastAPI app (AI + API)
│   └── requirements.txt
├── frontend/
│   └── index.html           ← Web UI (served by FastAPI)
├── model/
│   └── inceptionv3_autism.h5  ← ضع الموديل هنا بعد التدريب
└── README.md
```

---

## خطوات التشغيل

### 1 — تثبيت المتطلبات
```bash
cd backend
pip install -r requirements.txt
```

### 2 — ضع الموديل في مكانه
بعد التدريب من الـ Desktop GUI:
```
autism_project/model/inceptionv3_autism.h5
```

### 3 — تشغيل السيرفر
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4 — افتح المتصفح
```
http://localhost:8000          ← Web UI
http://localhost:8000/docs     ← Swagger API Docs
```

---

## API Endpoints

| Method | Endpoint             | Description              |
|--------|----------------------|--------------------------|
| GET    | /api/health          | Server + model status    |
| POST   | /api/predict         | Single image prediction  |
| POST   | /api/predict/batch   | Batch images prediction  |
| GET    | /api/model/info      | Model architecture info  |

---

## مثال استخدام الـ API مباشرة (curl)

```bash
curl -X POST http://localhost:8000/api/predict \
  -F "file=@/path/to/image.jpg"
```

Response:
```json
{
  "label": "Autistic",
  "score": 0.8732,
  "confidence": 87.32,
  "inference_ms": 43.1,
  "disclaimer": "Screening tool only — consult a qualified clinician."
}
```

---

## ربط الـ Desktop GUI بالـ Backend

في الـ Desktop App (autism_classification_app.py)
بعد التدريب اضغط "Save Models" واختار مجلد:
```
autism_project/model/
```
الموديل هيتحفظ تلقائياً باسم: `inceptionv3_autism.h5`

---

## Class Mapping (مهم)
```
Non_Autistic  →  0  (negative)
Autistic      →  1  (positive)
score ≥ 0.5   →  Autistic
score < 0.5   →  Non_Autistic
```
