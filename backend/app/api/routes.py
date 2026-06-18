from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models.autism_model import AutismModel
from app.utils.preprocessing import preprocess_image
from app.config import settings

router = APIRouter()
model_instance = None

def get_model():
    global model_instance
    if model_instance is None:
        model_instance = AutismModel(...)
        model_instance.load()
    return model_instance

@router.post("/predict")
async def predict(file: UploadFile = File(...)):
    # قراءة وتحضير الصورة
    contents = await file.read()
    image = await preprocess_image(contents, settings.IMG_SIZE)
    model = get_model()
    result = model.predict(image)
    return {"success": True, "data": result}