
import json
import numpy as np


def compare_logo_embedding(connection, query_embedding, top_k=5):
    """
    Compara un embedding con todos los logos registrados
    y devuelve las empresas con mayor similitud.
    """

    query_vector = np.asarray(
        query_embedding,
        dtype=np.float32
    ).reshape(-1)

    query_norm = np.linalg.norm(query_vector)

    if query_norm == 0:
        raise ValueError("El embedding de consulta no es válido.")

    cursor = connection.execute("""
        SELECT
            c.id AS company_id,
            c.name AS company_name,
            cl.id AS logo_id,
            cl.filename AS logo_filename,
            le.embedding
        FROM logo_embeddings le
        INNER JOIN company_logos cl
            ON cl.id = le.logo_id
        INNER JOIN companies c
            ON c.id = cl.company_id
    """)

    rows = cursor.fetchall()

    company_matches = {}

    for row in rows:
        stored_vector = np.asarray(
            json.loads(row["embedding"]),
            dtype=np.float32
        ).reshape(-1)

        if stored_vector.shape != query_vector.shape:
            continue

        stored_norm = np.linalg.norm(stored_vector)

        if stored_norm == 0:
            continue

        similarity = float(
            np.dot(query_vector, stored_vector)
            / (query_norm * stored_norm)
        )

        company_id = row["company_id"]

        match = {
            "company_id": company_id,
            "company_name": row["company_name"],
            "logo_id": row["logo_id"],
            "logo_filename": row["logo_filename"],
            "similarity": round(similarity, 4)
        }

        # Conservamos el logo más parecido de cada empresa.
        previous = company_matches.get(company_id)

        if previous is None or similarity > previous["similarity"]:
            company_matches[company_id] = {
                **match,
                "similarity": similarity
            }

    results = sorted(
        company_matches.values(),
        key=lambda item: item["similarity"],
        reverse=True
    )

    for result in results:
        result["similarity"] = round(result["similarity"], 4)

    return results[:top_k]
