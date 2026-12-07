
const API_URL = "http://127.0.0.1:8000";

function getStorageUrl(path) {
  if (!path) return null;

  return `${API_URL}/storage/${path.replaceAll("\\", "/")}`;
}

export async function classifyImages(imagenes) {
  const formData = new FormData();

  imagenes.forEach((imagen) => {
    formData.append("files", imagen.archivo);
  });

  const response = await fetch(`${API_URL}/api/classify`, {
    method: "POST",
    body: formData
  });

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      error?.detail || "No se pudieron clasificar las imágenes."
    );
  }

  return await response.json();
}

export async function getClassifiedImages(category = "") {
  const params = new URLSearchParams();

  if (category) {
    params.append("category", category);
  }

  const response = await fetch(
    `${API_URL}/api/classified?${params.toString()}`
  );

  if (!response.ok) {
    throw new Error("No se pudieron obtener las imágenes clasificadas.");
  }

  const data = await response.json();

  return data.images.map((imagen) => {
    const previewPath = imagen.preview_path || imagen.storage_path;
    const originalPath = imagen.original_path || imagen.storage_path;

    return {
      ...imagen,

      // Imagen optimizada para mostrar en la interfaz.
      image_url: getStorageUrl(previewPath),

      // Archivo original para descargar.
      original_url: getStorageUrl(originalPath),

      // Compatibilidad con registros anteriores.
      has_preview: imagen.preview_status === "ready"
    };
  });
}

export async function getPendingReviewImages() {
  const images = await getClassifiedImages();

  return images.filter((imagen) => imagen.requires_review);
}

export async function reviewClassifiedImage(imageId, category) {
  const response = await fetch(
    `${API_URL}/api/classified/${imageId}/review`,
    {
      method: "PUT",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ category })
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      error?.detail || "No se pudo revisar la imagen."
    );
  }

  return await response.json();
}
