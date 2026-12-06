
import torch
import torch.nn.functional as F

from PIL import Image
from transformers import AutoImageProcessor, AutoModel


MODEL_NAME = "facebook/dinov2-base"

device = torch.device("cpu")

print("Cargando modelo DINOv2...")

processor = AutoImageProcessor.from_pretrained(MODEL_NAME)

model = AutoModel.from_pretrained(MODEL_NAME)
model.to(device)
model.eval()

print("DINOv2 cargado correctamente.")


def generate_embedding(image_input):
    """
    Genera un embedding visual de una imagen.
    """

    if isinstance(image_input, Image.Image):
        image = image_input.convert("RGB")
    else:
        image = Image.open(image_input).convert("RGB")

    inputs = processor(images=image, return_tensors="pt")
    inputs = {
        key: value.to(device)
        for key, value in inputs.items()
    }

    with torch.no_grad():
        outputs = model(**inputs)

        # Representación visual del token CLS
        embedding = outputs.last_hidden_state[:, 0, :]

        # Normalización para comparar mediante similitud coseno
        embedding = F.normalize(embedding, p=2, dim=1)

    return embedding.squeeze(0)
