
const API_URL = "http://127.0.0.1:8000";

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

  return data.images.map((imagen) => ({
    ...imagen,
    image_url: `${API_URL}/storage/${imagen.storage_path.replaceAll("\\", "/")}`
  }));
}
