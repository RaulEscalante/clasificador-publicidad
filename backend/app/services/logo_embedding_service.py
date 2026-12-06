
import json

from app.ml.dinov2 import generate_embedding

MODEL_NAME = "facebook/dinov2-base"


def generate_and_save_embedding(connection, logo_id: int, logo_path):
    """
    Genera el embedding de un logo y lo guarda en SQLite.
    """

    embedding = generate_embedding(logo_path)

    embedding_data = embedding.cpu().tolist()
    embedding_json = json.dumps(embedding_data)

    connection.execute(
        """
        INSERT INTO logo_embeddings
        (logo_id, embedding, model_name)
        VALUES (?, ?, ?)
        ON CONFLICT(logo_id)
        DO UPDATE SET
            embedding = excluded.embedding,
            model_name = excluded.model_name,
            created_at = CURRENT_TIMESTAMP
        """,
        (logo_id, embedding_json, MODEL_NAME)
    )

    return {
        "logo_id": logo_id,
        "dimensions": len(embedding_data),
        "model": MODEL_NAME
    }
