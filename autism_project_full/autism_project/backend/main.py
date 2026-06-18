"""
Autism Classification — FastAPI Backend
InceptionV3 model served via REST API
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import numpy as np
import os, io, time
from pathlib import Path

# ── Config ─────────────────────────────────────────────────────────────────
MODEL_PATH = os.getenv("MODEL_PATH", "../model/inceptionv3_autism.h5")
IMG_SIZE   = 224
CLASS_LIST = ["Non_Autistic", "Autistic"]   # Non_Autistic=0, Autistic=1

# ── Lazy model load ─────────────────────────────────────────────────────────
_model = None

def get_model():
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise HTTPException(
                status_code=503,
                detail=f"Model not found at '{MODEL_PATH}'. Train via Desktop GUI first.")
        import tensorflow as tf
        _model = tf.keras.models.load_model(MODEL_PATH)
    return _model

# ── App ─────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Autism Classification API",
    description="InceptionV3 ASD screening — facial image input",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend
FRONTEND = Path(__file__).parent.parent / "frontend"
if FRONTEND.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND)), name="static")


# ══════════════════════════════════════════════════════════════════════════
#  ENDPOINTS
# ══════════════════════════════════════════════════════════════════════════

@app.get("/")
def root():
    index = FRONTEND / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"message": "API running. Visit /docs for API reference."}


@app.get("/api/health")
def health():
    return {
        "status"      : "ok",
        "model_loaded": _model is not None,
        "model_exists": os.path.exists(MODEL_PATH),
        "model_path"  : MODEL_PATH,
        "img_size"    : IMG_SIZE,
        "class_map"   : {"0": "Non_Autistic", "1": "Autistic"},
    }


@app.post("/api/predict")
async def predict(file: UploadFile = File(...)):
    allowed = {"image/jpeg", "image/png", "image/bmp", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(400, f"Unsupported type: {file.content_type}")

    from PIL import Image
    data  = await file.read()
    img   = Image.open(io.BytesIO(data)).convert("RGB").resize((IMG_SIZE, IMG_SIZE))
    arr   = np.expand_dims(np.array(img, dtype=np.float32) / 255.0, 0)

    t0    = time.time()
    score = float(get_model().predict(arr, verbose=0)[0][0])
    ms    = round((time.time() - t0) * 1000, 1)

    label = "Autistic" if score >= 0.5 else "Non_Autistic"
    conf  = score      if score >= 0.5 else 1.0 - score

    return {
        "label"       : label,
        "score"       : round(score, 4),
        "confidence"  : round(conf * 100, 2),
        "inference_ms": ms,
        "disclaimer"  : "Screening tool only — consult a qualified clinician.",
    }


@app.post("/api/predict/batch")
async def predict_batch(files: list[UploadFile] = File(...)):
    from PIL import Image
    m = get_model(); results = []
    for f in files:
        try:
            data  = await f.read()
            img   = Image.open(io.BytesIO(data)).convert("RGB").resize((IMG_SIZE, IMG_SIZE))
            arr   = np.expand_dims(np.array(img, dtype=np.float32)/255.0, 0)
            score = float(m.predict(arr, verbose=0)[0][0])
            label = "Autistic" if score >= 0.5 else "Non_Autistic"
            conf  = score if score >= 0.5 else 1.0 - score
            results.append({"filename": f.filename, "label": label,
                            "score": round(score,4),
                            "confidence": round(conf*100,2), "error": None})
        except Exception as e:
            results.append({"filename": f.filename, "label": None,
                            "score": None, "confidence": None, "error": str(e)})
    return {"total": len(results), "results": results}


@app.get("/api/model/info")
def model_info():
    m = get_model()
    return {
        "name"        : "InceptionV3",
        "total_params": int(m.count_params()),
        "input_shape" : list(m.input_shape),
        "output_shape": list(m.output_shape),
        "class_list"  : CLASS_LIST,
    }
