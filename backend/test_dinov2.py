
from pathlib import Path
import torch

from app.ml.dinov2 import generate_embedding


# Logo de referencia de Urbaniza2 (empresa 1)
urbaniza_path = Path(
    "app/storage/logos/1/4041cd6aa7d749f2abb3f32a57c8ca51.png"
)

# Logos registrados de la empresa 3
other_company_dir = Path("app/storage/logos/3")
other_logos = sorted(other_company_dir.glob("*"))

# Comprobar archivos
if not urbaniza_path.exists():
    raise FileNotFoundError(f"No existe: {urbaniza_path}")

if not other_logos:
    raise FileNotFoundError("No se encontraron logos de la empresa 3.")

print("Generando embedding de Urbaniza2...")
urbaniza_embedding = generate_embedding(str(urbaniza_path))

print("\nComparando con los logos de la empresa 3...")

company_embeddings = []

for logo_path in other_logos:
    embedding = generate_embedding(str(logo_path))

    similarity = torch.nn.functional.cosine_similarity(
        urbaniza_embedding.unsqueeze(0),
        embedding.unsqueeze(0)
    ).item()

    company_embeddings.append((logo_path.name, embedding))

    print(f"{logo_path.name}: {similarity:.4f} ({similarity * 100:.2f}%)")


# Comparar los tres logos de la empresa 3 entre sí
print("\n--- SIMILITUD ENTRE LOGOS DE LA EMPRESA 3 ---")

for i in range(len(company_embeddings)):
    for j in range(i + 1, len(company_embeddings)):

        name_a, embedding_a = company_embeddings[i]
        name_b, embedding_b = company_embeddings[j]

        similarity = torch.nn.functional.cosine_similarity(
            embedding_a.unsqueeze(0),
            embedding_b.unsqueeze(0)
        ).item()

        print(
            f"{name_a} vs {name_b}: "
            f"{similarity:.4f} ({similarity * 100:.2f}%)"
        )
