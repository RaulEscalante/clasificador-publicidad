
import { useEffect, useMemo, useState } from "react";
import { Tags, Plus, Search, LoaderCircle, X, Upload, Trash2, ImagePlus } from "lucide-react";
import { getCompanies, createCompany, addCompanyLogos } from "../services/logosService";
import "../styles/logos.css";

const API_URL = "http://127.0.0.1:8000";

export default function Logos() {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [modalMode, setModalMode] = useState("create");
  const [selectedCompany, setSelectedCompany] = useState(null);

  const [showModal, setShowModal] = useState(false);
  const [companyName, setCompanyName] = useState("");
  const [files, setFiles] = useState([]);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState("");
  const [notice, setNotice] = useState("");

  const previews = useMemo(() => {
    return files.map((file) => ({
      file,
      url: URL.createObjectURL(file)
    }));
  }, [files]);

  useEffect(() => {
    return () => {
      previews.forEach((preview) => {
        URL.revokeObjectURL(preview.url);
      });
    };
  }, [previews]);

  useEffect(() => {
    loadCompanies();
  }, []);

  async function loadCompanies() {
    try {
      setLoading(true);
      setError("");

      const data = await getCompanies();
      setCompanies(data.companies);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function openModal() {
    setModalMode("create");
    setSelectedCompany(null);
    setCompanyName("");
    setFiles([]);
    setFormError("");
    setShowModal(true);
  }

  function openAddLogosModal(company) {
    setModalMode("add");
    setSelectedCompany(company);
    setCompanyName("");
    setFiles([]);
    setFormError("");
    setShowModal(true);
  }

  function closeModal() {
    if (saving) return;

    setShowModal(false);
    setCompanyName("");
    setFiles([]);
    setFormError("");
    setSelectedCompany(null);
  }

  function handleFiles(event) {
    const selectedFiles = Array.from(event.target.files || []);

    const validFiles = selectedFiles.filter((file) => {
      const validType = [
        "image/png",
        "image/jpeg",
        "image/webp"
      ].includes(file.type);

      return validType && file.size <= 5 * 1024 * 1024;
    });

    if (validFiles.length !== selectedFiles.length) {
      setFormError(
        "Algunos archivos no son válidos. Usa PNG, JPG o WEBP de máximo 5 MB."
      );
    } else {
      setFormError("");
    }

    setFiles((current) => [...current, ...validFiles]);

    event.target.value = "";
  }

  function removeFile(index) {
    setFiles((current) =>
      current.filter((_, fileIndex) => fileIndex !== index)
    );
  }

  async function handleSubmit(event) {
    event.preventDefault();

    if (modalMode === "create" && !companyName.trim()) {
      setFormError("Ingresa el nombre de la empresa.");
      return;
    }

    if (files.length === 0) {
      setFormError("Debes seleccionar al menos un logo.");
      return;
    }

    try {
      setSaving(true);
      setFormError("");

      if (modalMode === "create") {
        await createCompany(companyName.trim(), files);
        setNotice("Empresa registrada correctamente.");
      } else {
        await addCompanyLogos(selectedCompany.id, files);
        setNotice(
          `Logos agregados correctamente a ${selectedCompany.name}.`
        );
      }

      // Cerrar y limpiar el formulario
      setShowModal(false);
      setCompanyName("");
      setFiles([]);
      setSelectedCompany(null);

      await loadCompanies();

    } catch (err) {
      setFormError(err.message);
    } finally {
      setSaving(false);
    }
  }

  const totalLogos = companies.reduce(
    (total, company) => total + company.logos.length,
    0
  );

  return (
    <div className="page-container">

      <div className="page-header">
        <div>
          <h1>Logos de empresas</h1>
          <p>
            Administra los logos de referencia para identificar
            las marcas presentes en los diseños publicitarios.
          </p>
        </div>

        <button className="primary-button" onClick={openModal}>
          <Plus size={18} />
          Registrar empresa
        </button>
      </div>

      {notice && (
        <div className="logo-notice">
          {notice}
          <button onClick={() => setNotice("")}>
            <X size={16} />
          </button>
        </div>
      )}

      <div className="logo-stats">

        <div className="logo-stat-card">
          <div className="logo-stat-icon">
            <Tags size={21} />
          </div>
          <div>
            <span>Empresas registradas</span>
            <strong>{companies.length}</strong>
          </div>
        </div>

        <div className="logo-stat-card">
          <div className="logo-stat-icon">
            <Tags size={21} />
          </div>
          <div>
            <span>Logos registrados</span>
            <strong>{totalLogos}</strong>
          </div>
        </div>

        <div className="logo-stat-card">
          <div className="logo-stat-icon">
            <Search size={21} />
          </div>
          <div>
            <span>Pendientes de identificación</span>
            <strong>0</strong>
          </div>
        </div>

      </div>

      <div className="logo-library">

        <div className="logo-library-header">
          <div>
            <h2>Biblioteca de logos</h2>
            <p>
              Empresas y marcas registradas en el sistema.
            </p>
          </div>
        </div>

        {loading && (
          <div className="logo-loading">
            <LoaderCircle className="spin-icon" size={24} />
            <span>Cargando empresas...</span>
          </div>
        )}

        {error && (
          <div className="classification-error">
            {error}
            <button onClick={loadCompanies}>Reintentar</button>
          </div>
        )}

        {!loading && !error && companies.length === 0 && (
          <div className="logo-empty-state">
            <div className="logo-empty-icon">
              <Tags size={32} />
            </div>

            <h3>Aún no hay empresas registradas</h3>

            <p>
              Registra tu primera empresa y agrega sus logos
              para comenzar a construir la biblioteca visual.
            </p>

            <button className="primary-button" onClick={openModal}>
              <Plus size={18} />
              Agregar primera empresa
            </button>
          </div>
        )}

        {!loading && !error && companies.length > 0 && (
          <div className="companies-grid">
            {companies.map((company) => (
              <div className="company-card" key={company.id}>

                <div className="company-card-header">
                  <div className="company-avatar">
                    <Tags size={20} />
                  </div>

                  <div>
                    <h3>{company.name}</h3>
                    <span>
                      {company.logos.length}{" "}
                      {company.logos.length === 1 ? "logo" : "logos"}
                    </span>
                  </div>
                </div>

                <div className="company-logos">
                  {company.logos.map((logo) => (
                    <div className="company-logo-item" key={logo.id}>
                      <img
                        src={`${API_URL}${logo.url}`}
                        alt={`Logo de ${company.name}`}
                      />
                      <span title={logo.filename}>
                        {logo.filename}
                      </span>
                    </div>
                  ))}
                </div>

                <button
                  type="button"
                  className="primary-button"
                  onClick={() => openAddLogosModal(company)}
                >
                  <Plus size={16} />
                  Agregar logos
                </button>

              </div>
            ))}
          </div>
        )}

      </div>

      {showModal && (
        <div className="logo-modal-overlay">
          <div className="logo-modal">

            <div className="logo-modal-header">
              <div>
                <h2>
                  {modalMode === "create"
                    ? "Registrar empresa"
                    : `Agregar logos a ${selectedCompany?.name}`}
                </h2>

                <p>
                  {modalMode === "create"
                    ? "Agrega una empresa y sus logos de referencia."
                    : "Selecciona las nuevas versiones de los logos de esta empresa."}
                </p>
              </div>

              <button
                className="logo-close-button"
                onClick={closeModal}
                disabled={saving}
              >
                <X size={21} />
              </button>
            </div>

            <form onSubmit={handleSubmit}>

              <div className="logo-form-content">
                {modalMode === "create" && (
                  <div className="logo-form-group">
                    <label htmlFor="company-name">
                      Nombre de la empresa
                    </label>

                    <input
                      id="company-name"
                      type="text"
                      placeholder="Ej. Urbaniza2"
                      value={companyName}
                      onChange={(event) =>
                        setCompanyName(event.target.value)
                      }
                      disabled={saving}
                    />
                  </div>
                )}
                <div className="logo-form-group">
                  <label>Logos de referencia</label>

                  <label className="logo-upload-area">
                    <input
                      type="file"
                      accept=".png,.jpg,.jpeg,.webp"
                      multiple
                      onChange={handleFiles}
                      disabled={saving}
                    />

                    <div className="logo-upload-icon">
                      <Upload size={25} />
                    </div>

                    <strong>Seleccionar logos</strong>
                    <span>
                      PNG, JPG o WEBP · Máximo 5 MB por archivo
                    </span>
                  </label>
                </div>

                {previews.length > 0 && (
                  <div className="logo-preview-section">
                    <div className="logo-preview-heading">
                      <strong>Logos seleccionados</strong>
                      <span>{files.length} archivos</span>
                    </div>

                    <div className="logo-preview-grid">
                      {previews.map((preview, index) => (
                        <div
                          className="logo-preview-item"
                          key={`${preview.file.name}-${index}`}
                        >
                          <img
                            src={preview.url}
                            alt={preview.file.name}
                          />

                          <span title={preview.file.name}>
                            {preview.file.name}
                          </span>

                          <button
                            type="button"
                            onClick={() => removeFile(index)}
                            disabled={saving}
                            aria-label="Eliminar logo"
                          >
                            <Trash2 size={15} />
                          </button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {formError && (
                  <div className="logo-form-error">
                    {formError}
                  </div>
                )}

              </div>

              <div className="logo-modal-footer">
                <button
                  type="button"
                  className="logo-cancel-button"
                  onClick={closeModal}
                  disabled={saving}
                >
                  Cancelar
                </button>

                <button
                  type="submit"
                  className="primary-button"
                  disabled={saving}
                >
                  {saving ? (
                    <>
                      <LoaderCircle className="spin-icon" size={18} />
                      Guardando...
                    </>
                  ) : (
                    <>
                      <ImagePlus size={18} />
                      {modalMode === "create"
                        ? "Guardar empresa"
                        : "Agregar logos"}
                    </>
                  )}
                </button>
              </div>

            </form>
          </div>
        </div>
      )}

    </div>
  );
}
