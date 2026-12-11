
import { useEffect, useMemo, useState } from "react";
import {
  Search, Image as ImageIcon, RefreshCw, LoaderCircle, AlertCircle, CheckCircle2, Images, Download, FileImage, ChevronDown, X
} from "lucide-react";

import { getClassifiedImages, downloadClassifiedImage } from "../services/classificationService";

import "../styles/imagenes.css";

const CATEGORIES = [
  { label: "Todos", value: "" },
  { label: "Flyers", value: "Flyer_publicitario" },
  { label: "Banners", value: "Banner_publicitario" },
  { label: "Redes", value: "redes" }
];

function formatFileSize(bytes) {
  if (bytes === null || bytes === undefined) return "No disponible";

  if (bytes < 1024) return `${bytes} B`;

  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export default function Imagenes() {
  const [imagenes, setImagenes] = useState([]);
  const [categoria, setCategoria] = useState("");
  const [busqueda, setBusqueda] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [downloadingId, setDownloadingId] = useState(null);

  const [paginaActual, setPaginaActual] = useState(1);
  const [imagenesPorPagina] = useState(12);

  const [downloadMenuId, setDownloadMenuId] = useState(null);
  const [downloadingFormat, setDownloadingFormat] = useState(null);

  const cargarImagenes = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getClassifiedImages();
      setImagenes(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargarImagenes();
  }, []);


  const imagenesFiltradas = useMemo(() => {
    const termino = busqueda.trim().toLowerCase();

    return imagenes.filter((imagen) => {
      const coincideCategoria =
        !categoria || imagen.category === categoria;

      const coincideBusqueda =
        !termino ||
        imagen.filename?.toLowerCase().includes(termino) ||
        imagen.category?.toLowerCase().includes(termino) ||
        imagen.original_format?.toLowerCase().includes(termino) ||
        imagen.predicted_category?.toLowerCase().includes(termino);

      return coincideCategoria && coincideBusqueda;
    });
  }, [imagenes, categoria, busqueda]);


  // Cantidad total de páginas.
  const totalPaginas = Math.ceil(
    imagenesFiltradas.length / imagenesPorPagina
  );

  // Ajustar página si los filtros reducen los resultados.
  const paginaSegura = Math.min(
    paginaActual,
    Math.max(totalPaginas, 1)
  );

  // Obtener imágenes correspondientes a la página actual.
  const indiceInicial = (paginaSegura - 1) * imagenesPorPagina;
  const indiceFinal = indiceInicial + imagenesPorPagina;

  const imagenesPaginadas = imagenesFiltradas.slice(
    indiceInicial,
    indiceFinal
  );

  // Números de páginas visibles.
  const paginasVisibles = Array.from(
    { length: totalPaginas },
    (_, index) => index + 1
  ).filter((pagina) =>
    pagina === 1 ||
    pagina === totalPaginas ||
    Math.abs(pagina - paginaSegura) <= 1
  );

  const totalFlyers = imagenes.filter(
    (imagen) => imagen.category === "Flyer_publicitario"
  ).length;

  const totalBanners = imagenes.filter(
    (imagen) => imagen.category === "Banner_publicitario"
  ).length;

  const totalRedes = imagenes.filter(
    (imagen) => imagen.category === "redes"
  ).length;

  const totalRevision = imagenes.filter(
    (imagen) => imagen.requires_review
  ).length;


  const ejecutarDescarga = (blob, filename) => {
    const downloadUrl = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = downloadUrl;
    link.download = filename;

    document.body.appendChild(link);
    link.click();
    link.remove();

    setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);
  };

  const descargarOriginal = async (imagen) => {
    try {
      setDownloadingFormat(`${imagen.id}-original`);

      const response = await fetch(imagen.original_url);

      if (!response.ok) {
        throw new Error("No se pudo descargar el archivo original.");
      }

      const blob = await response.blob();

      ejecutarDescarga(blob, imagen.filename);
    } catch (err) {
      setError(err.message);
    } finally {
      setDownloadingFormat(null);
    }
  };

  const descargarConvertido = async (imagen, format) => {
    try {
      setDownloadingFormat(`${imagen.id}-${format}`);

      const blob = await downloadClassifiedImage(imagen.id, format);

      const nombreBase = imagen.filename.replace(/\.[^/.]+$/, "");
      const extension = format === "jpeg" ? "jpg" : format;

      ejecutarDescarga(blob, `${nombreBase}.${extension}`);

      setDownloadMenuId(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setDownloadingFormat(null);
    }
  };

  return (
    <main className="imagenes-page">
      <section className="imagenes-header">
        <div>
          <span className="imagenes-eyebrow">
            BIBLIOTECA VISUAL
          </span>

          <h1>Imágenes clasificadas</h1>

          <p>
            Consulta y organiza los diseños procesados por el
            clasificador de publicidad.
          </p>
        </div>

        <button
          className="imagenes-refresh"
          onClick={cargarImagenes}
          disabled={loading}
        >
          <RefreshCw size={17} />
          Actualizar
        </button>
      </section>

      <section className="imagenes-stats">
        <div className="imagenes-stat-card">
          <div className="imagenes-stat-icon blue">
            <Images size={21} />
          </div>
          <div>
            <strong>{imagenes.length}</strong>
            <span>Total de imágenes</span>
          </div>
        </div>

        <div className="imagenes-stat-card">
          <div className="imagenes-stat-icon purple">
            <ImageIcon size={21} />
          </div>
          <div>
            <strong>{totalFlyers}</strong>
            <span>Flyers</span>
          </div>
        </div>

        <div className="imagenes-stat-card">
          <div className="imagenes-stat-icon orange">
            <ImageIcon size={21} />
          </div>
          <div>
            <strong>{totalBanners}</strong>
            <span>Banners</span>
          </div>
        </div>

        <div className="imagenes-stat-card">
          <div className="imagenes-stat-icon green">
            <ImageIcon size={21} />
          </div>
          <div>
            <strong>{totalRedes}</strong>
            <span>Redes</span>
          </div>
        </div>
      </section>

      {totalRevision > 0 && (
        <div className="imagenes-review-notice">
          <AlertCircle size={19} />
          <span>
            Hay {totalRevision} imágenes pendientes de revisión.
          </span>
        </div>
      )}

      <section className="imagenes-library">
        <div className="imagenes-toolbar">
          <div className="imagenes-tabs">
            {CATEGORIES.map((item) => (
              <button
                key={item.value}
                className={categoria === item.value ? "active" : ""}
                onClick={() => {
                  setCategoria(item.value);
                  setPaginaActual(1);
                }}
              >
                {item.label}
              </button>
            ))}
          </div>

          <div className="imagenes-search">
            <Search size={18} />
            <input
              type="text"
              placeholder="Buscar por nombre, categoría o formato..."
              value={busqueda}
              onChange={(e) => {
                setBusqueda(e.target.value);
                setPaginaActual(1);
              }}
            />
          </div>
        </div>

        {loading ? (
          <div className="imagenes-state">
            <LoaderCircle className="imagenes-spinner" size={32} />
            <p>Cargando biblioteca...</p>
          </div>
        ) : error ? (
          <div className="imagenes-state error">
            <AlertCircle size={32} />
            <p>{error}</p>
            <button onClick={cargarImagenes}>Reintentar</button>
          </div>
        ) : imagenesFiltradas.length === 0 ? (
          <div className="imagenes-state">
            <ImageIcon size={40} />
            <h3>No se encontraron imágenes</h3>
            <p>
              Clasifica algunas imágenes para que aparezcan en esta
              biblioteca.
            </p>
          </div>
        ) : (
          <div className="imagenes-grid">
            {imagenesPaginadas.map((imagen) => (
              <article className="imagen-card" key={imagen.id}>
                <div className="imagen-preview">
                  <img
                    src={imagen.image_url}
                    alt={imagen.filename}
                    loading="lazy"
                  />

                  <span className={`imagen-category ${imagen.requires_review ? "pending" : ""
                    }`}>
                    {imagen.category.replaceAll("_", " ")}
                  </span>

                  <span className="imagen-format-badge">
                    {imagen.has_preview ? "WEBP" : "ORIGINAL"}
                  </span>
                </div>

                <div className="imagen-info">
                  <h3 title={imagen.filename}>
                    {imagen.filename}
                  </h3>

                  <div className="imagen-confidence">
                    <div>
                      <span>Confianza</span>
                      <strong>{imagen.confidence}%</strong>
                    </div>

                    <div className="confidence-track">
                      <div
                        className="confidence-progress"
                        style={{
                          width: `${Math.min(imagen.confidence, 100)}%`
                        }}
                      />
                    </div>
                  </div>

                  <div className="imagen-status">
                    {imagen.requires_review ? (
                      <>
                        <AlertCircle size={15} />
                        Pendiente de revisión
                      </>
                    ) : (
                      <>
                        <CheckCircle2 size={15} />
                        Clasificación aceptada
                      </>
                    )}
                  </div>

                  <div className="imagen-file-details">
                    <div>
                      <FileImage size={15} />
                      <span>Original ({imagen.original_format?.toUpperCase() || "LEGACY"})</span>
                      <strong>
                        {formatFileSize(imagen.original_size)}
                      </strong>
                    </div>

                    <div>
                      <ImageIcon size={15} />
                      <span>Vista previa</span>
                      <strong>
                        {formatFileSize(imagen.preview_size)}
                      </strong>
                    </div>
                  </div>


                  <div className="imagen-download-actions">
                    <button
                      className="imagen-download"
                      onClick={() => descargarOriginal(imagen)}
                      disabled={downloadingFormat !== null}
                    >
                      {downloadingFormat === `${imagen.id}-original` ? (
                        <LoaderCircle size={17} className="imagenes-spinner" />
                      ) : (
                        <Download size={17} />
                      )}

                      {downloadingFormat === `${imagen.id}-original`
                        ? "Descargando..."
                        : "Descargar original"}
                    </button>

                    <button
                      className="imagen-download-options"
                      onClick={() =>
                        setDownloadMenuId(
                          downloadMenuId === imagen.id ? null : imagen.id
                        )
                      }
                      disabled={downloadingFormat !== null}
                      aria-label="Mostrar formatos de descarga"
                      aria-expanded={downloadMenuId === imagen.id}
                    >
                      {downloadMenuId === imagen.id ? (
                        <X size={18} />
                      ) : (
                        <ChevronDown size={18} />
                      )}
                    </button>
                  </div>

                  {downloadMenuId === imagen.id && (
                    <div className="imagen-format-menu">
                      <strong>Descargar en otro formato</strong>

                      {["png", "jpg", "webp", "pdf"].map((format) => (
                        <button
                          key={format}
                          onClick={() => descargarConvertido(imagen, format)}
                          disabled={downloadingFormat !== null}
                        >
                          <FileImage size={16} />

                          <span>{format.toUpperCase()}</span>

                          {downloadingFormat === `${imagen.id}-${format}` && (
                            <LoaderCircle
                              size={16}
                              className="imagenes-spinner"
                            />
                          )}
                        </button>
                      ))}
                    </div>
                  )}

                </div>
              </article>
            ))}
          </div>
        )}

        {totalPaginas > 1 && (
          <div className="imagenes-pagination">

            <span className="pagination-info">
              Mostrando {indiceInicial + 1} - {
                Math.min(indiceFinal, imagenesFiltradas.length)
              } de {imagenesFiltradas.length} imágenes
            </span>

            <div className="pagination-controls">

              <button
                className="pagination-arrow"
                disabled={paginaSegura === 1}
                onClick={() => setPaginaActual(paginaSegura - 1)}
              >
                Anterior
              </button>

              {paginasVisibles.map((pagina, index) => {
                const anterior = paginasVisibles[index - 1];

                return (
                  <span key={pagina} className="pagination-item">
                    {anterior && pagina - anterior > 1 && (
                      <span className="pagination-dots">...</span>
                    )}

                    <button
                      className={`pagination-number ${paginaSegura === pagina ? "active" : ""
                        }`}
                      onClick={() => setPaginaActual(pagina)}
                    >
                      {pagina}
                    </button>
                  </span>
                );
              })}

              <button
                className="pagination-arrow"
                disabled={paginaSegura === totalPaginas}
                onClick={() => setPaginaActual(paginaSegura + 1)}
              >
                Siguiente
              </button>

            </div>
          </div>
        )}
      </section>
    </main>
  );
}
