
from pathlib import Path
from io import BytesIO

import numpy as np
import tf_keras as keras

from PIL import Image, ImageOps
from tf_keras.layers import DepthwiseConv2D


# --------------------------------------------------
# RUTAS DEL MODELO
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "ml" / "keras_model.h5"
LABELS_PATH = BASE_DIR / "ml" / "labels.txt"

IMAGE_SIZE = (224, 224)


# --------------------------------------------------
# CAPA PERSONALIZADA PARA COMPATIBILIDAD
# --------------------------------------------------

class CustomDepthwiseConv2D(DepthwiseConv2D):

    @classmethod
    def from_config(cls, config):
        config.pop("groups", None)
        return super().from_config(config)


# --------------------------------------------------
# CARGAR ETIQUETAS
# --------------------------------------------------

def load_labels():
    with open(LABELS_PATH, "r", encoding="utf-8") as file:
        lines = file.readlines()

    return [
        line.strip().split(" ", 1)[1]
        for line in lines
        if line.strip()
    ]


# --------------------------------------------------
# CARGAR MODELO
# --------------------------------------------------

print("Cargando modelo de Machine Learning...")

class_names = load_labels()

model = keras.models.load_model(
    MODEL_PATH,
    custom_objects={
        "DepthwiseConv2D": CustomDepthwiseConv2D
    },
    compile=False
)

print("Modelo cargado correctamente.")
print("Categorías:", class_names)


# --------------------------------------------------
# PREPROCESAMIENTO DE IMÁGENES
# --------------------------------------------------

def preprocess_image(image_bytes):

    image = Image.open(BytesIO(image_bytes)).convert("RGB")

    image = ImageOps.fit(
        image,
        IMAGE_SIZE,
        Image.Resampling.LANCZOS
    )

    image_array = np.asarray(image).astype(np.float32)

    image_array = (image_array / 127.5) - 1

    return np.expand_dims(image_array, axis=0)


# --------------------------------------------------
# CLASIFICAR IMAGEN
# --------------------------------------------------

def classify_image(image_bytes):

    processed_image = preprocess_image(image_bytes)

    predictions = model.predict(
        processed_image,
        verbose=0
    )

    probabilities = predictions[0]

    predicted_index = int(np.argmax(probabilities))

    confidence = float(probabilities[predicted_index])

    return {
        "category": class_names[predicted_index],
        "confidence": round(confidence * 100, 2)
    }
