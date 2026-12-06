
const API_URL = "http://127.0.0.1:8000";

export async function getCompanies() {
  const response = await fetch(`${API_URL}/api/logos/companies`);

  if (!response.ok) {
    throw new Error("No se pudieron cargar las empresas.");
  }

  return await response.json();
}

export async function createCompany(name, files) {
  const formData = new FormData();

  formData.append("name", name);

  files.forEach((file) => {
    formData.append("files", file);
  });

  const response = await fetch(`${API_URL}/api/logos/companies`, {
    method: "POST",
    body: formData
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(
      data?.detail || "No se pudo registrar la empresa."
    );
  }

  return data;
}

export async function addCompanyLogos(companyId, files) {
  const formData = new FormData();

  files.forEach((file) => {
    formData.append("files", file);
  });

  const response = await fetch(
    `${API_URL}/api/logos/companies/${companyId}/logos`,
    {
      method: "POST",
      body: formData
    }
  );

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(
      data?.detail || "No se pudieron agregar los logos."
    );
  }

  return data;
}
