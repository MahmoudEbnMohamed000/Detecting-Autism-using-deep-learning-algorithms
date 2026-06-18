# backend/AI/predict.py
import sys
import json
import numpy as np
from pathlib import Path
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import tensorflow as tf

# Suppress warnings
tf.get_logger().setLevel('ERROR')

def predict_image(image_path):
    try:
        # Load model
        model_path = Path(__file__).parent / "inceptionv3_autism.h5"
        if not model_path.exists():
            return {"error": "Model file not found"}

        model = load_model(str(model_path))

        # Preprocess image
        img = image.load_img(image_path, target_size=(224, 224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array = img_array / 255.0

        # Predict
        prediction = model.predict(img_array, verbose=0)[0][0]
        confidence = float(prediction)

        result = {
            "success": True,
            "prediction": "AUTISTIC" if confidence >= 0.5 else "NON_AUTISTIC",
            "confidence": confidence,
            "probabilities": {
                "AUTISTIC": confidence,
                "NON_AUTISTIC": 1 - confidence
            },
            "raw_score": confidence
        }

        print(json.dumps(result))
        return result

    except Exception as e:
        error_result = {
            "success": False,
            "message": str(e)
        }
        print(json.dumps(error_result))
        return error_result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"success": False, "message": "No image path provided"}))
        sys.exit(1)
    
    image_path = sys.argv[1]
    predict_image(image_path)