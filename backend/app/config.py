import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME = "Autism Detection API"
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8000))
    
    # CORS: يسمح للـ Frontend بالاتصال
    ALLOWED_ORIGINS = [
        "http://localhost:5173",
        "http://localhost:3000"
    ]
    
    # مسارات النماذج
    MODEL_PATH_VGG16 = "models/vgg16_autism.h5"
    MODEL_PATH_INCEPTION = "models/inceptionv3_autism.h5"
    
    # إعدادات الصور
    IMG_SIZE = 224
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    # أوزان الـ Ensemble
    VGG16_WEIGHT = 0.45
    INCEPTION_WEIGHT = 0.55

settings = Settings()