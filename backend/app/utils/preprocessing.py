import io
import numpy as np
from PIL import Image

async def preprocess_image(image_bytes: bytes, target_size: int = 224) -> np.ndarray:
    image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    image = image.resize((target_size, target_size))
    img_array = np.array(image) / 255.0
    return np.expand_dims(img_array, axis=0).astype('float32')