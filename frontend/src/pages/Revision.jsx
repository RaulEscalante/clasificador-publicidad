
import { useEffect, useState } from "react";
import {
  Check,
  RefreshCw,
  Image as ImageIcon,
  AlertCircle,
  Clock,
  CheckCircle2,
  Tags
} from "lucide-react";

import {
  getPendingReviewImages,
  reviewClassifiedImage
} from "../services/classificationService";

import "../styles/revision.css";

const CATEGORIES = [
  {
    value: "Flyer_publicitario",
    label: "Flyer publicitario"
  },
  {
    value: "Banner_publicitario",
    label: "Banner publicitario"
  },
  {
    value: "redes",
    label: "Diseños para redes sociales"
  }
];

function getCategoryLabel(category) {
  return (
    CATEGORIES.find((item) => item.value === category)?.label ||
    category ||
    "Sin categoría"
  );
}

function tieneVistaPrevia(imagen) {
  return (
    imagen.preview_status === "ready" &&
    Boolean(imagen.image_url)
  );
}

function Revision() {
  const [imagenes, setImagenes] = useState([]);
  const [categorias, setCategorias] = useState({});
  const [loading, setLoading] = useState(true);
  const [procesando, setProcesando] = useState(null);
  const [error, setError] = useState("");
  const [mensaje, setMensaje] = useState("");

  const cargarImagenes = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getPendingReviewImages();

      setImagenes(data);

      setCategorias((actuales) => {
        const nuevas = { ...actuales };

        data.forEach((imagen) => {
          if (!nuevas[imagen.id]) {
            nuevas[imagen.id] =
              imagen.predicted_category || imagen.category;
          }
        });

        return nuevas;
      });
    } catch (error) {
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargarImagenes();
  }, []);

  const cambiarCategoria = (imageId, category) => {
    setCategorias((actuales) => ({
      ...actuales,
      [imageId]: category
    }));
  };

  const procesarRevision = async (imagen) => {
    const categoriaSeleccionada = categorias[imagen.id];

    if (!categoriaSeleccionada) {
      setError("Selecciona una categoría antes de continuar.");
      return;
    }

    try {
      setProcesando(imagen.id);
      setError("");
      setMensaje("");

      await reviewClassifiedImage(
        imagen.id,
        categoriaSeleccionada
      );

      setImagenes((actuales) =>
        actuales.filter((item) => item.id !== imagen.id)
      );

      setMensaje(
        categoriaSeleccionada === imagen.predicted_category
          ? "Predicción aceptada correctamente."
          : "Categoría corregida correctamente."
      );
    } catch (error) {
      setError(error.message);
    } finally {
      setProcesando(null);
    }
  };

  const totalPendientes = imagenes.length;

  return (
    <div className="revision-page">
      <div className="revision-header">
        <div>
          <h1>Revisión de imágenes</h1>
          <p>
            Revisa las imágenes que necesitan confirmación o
            corrección de su categoría.
          </p>
        </div>

        <button
          className="revision-refresh"
          onClick={cargarImagenes}
          disabled={loading || procesando !== null}
        >
          <RefreshCw size={17} />
          Actualizar
        </button>
      </div>

      <div className="revision-summary">
        <div className="revision-summary-icon">
          <Clock size={23} />
        </div>

        <div>
          <span>Imágenes pendientes</span>
          <strong>{totalPendientes}</strong>
        </div>
      </div>

      {error && (
        <div className="revision-alert revision-alert-error">
          <AlertCircle size={19} />
          <span>{error}</span>
        </div>
      )}

      {mensaje && (
        <div className="revision-alert revision-alert-success">
          <CheckCircle2 size={19} />
          <span>{mensaje}</span>
        </div>
      )}

      {loading ? (
        <div className="revision-state">
          <RefreshCw className="revision-spinner" size={30} />
          <p>Cargando imágenes pendientes...</p>
        </div>
      ) : imagenes.length === 0 ? (
        <div className="revision-empty">
          <div className="revision-empty-icon">
            <CheckCircle2 size={34} />
          </div>

          <h3>No hay imágenes pendientes</h3>

          <p>
            Todas las imágenes clasificadas han sido revisadas.
            Cuando una imagen necesite revisión, aparecerá aquí.
          </p>
        </div>
      ) : (
        <div className="revision-grid">
          {imagenes.map((imagen) => {
            const tienePrediccion = Boolean(imagen.predicted_category);

            const categoriaOriginal = imagen.predicted_category;

            const categoriaSeleccionada =
              categorias[imagen.id] ||
              (tienePrediccion ? categoriaOriginal : "");

            const categoriaModificada =
              tienePrediccion &&
              categoriaSeleccionada !== categoriaOriginal;

            const estaProcesando = procesando === imagen.id;

            const vistaPreviaDisponible = tieneVistaPrevia(imagen);

            return (
              <article
                className="revision-card"
                key={imagen.id}
              >
                <div className="revision-image-container">
                  {vistaPreviaDisponible ? (
                    <img
                      src={imagen.image_url}
                      alt={imagen.filename}
                      className="revision-image"
                    />
                  ) : (
                    <div className="revision-image-unavailable">
                      <ImageIcon size={36} />
                      <span>Vista previa no disponible</span>
                    </div>
                  )}

                  <span className="revision-pending-badge">
                    <Clock size={13} />
                    Pendiente
                  </span>
                </div>

                <div className="revision-card-content">
                  <h3 title={imagen.filename}>
                    {imagen.filename}
                  </h3>

                  <div className="revision-prediction">
                    <div>
                      <span>Predicción de IA</span>
                      <strong>
                        {tienePrediccion
                          ? getCategoryLabel(categoriaOriginal)
                          : "No disponible"}
                      </strong>
                    </div>

                    <div className="revision-confidence">
                      <span>Confianza</span>
                      <strong>
                        {tienePrediccion
                          ? `${Number(imagen.confidence).toFixed(2)}%`
                          : "N/A"}
                      </strong>
                    </div>
                  </div>

                  <div className="revision-confidence-track">
                    <div
                      className="revision-confidence-fill"
                      style={{
                        width: `${Math.min(
                          100,
                          Math.max(0, Number(imagen.confidence) || 0)
                        )}%`
                      }}
                    />
                  </div>

                  <label className="revision-category-label">
                    <Tags size={16} />
                    Categoría correcta
                  </label>

                  <select
                    value={categoriaSeleccionada}
                    onChange={(event) =>
                      cambiarCategoria(
                        imagen.id,
                        event.target.value
                      )
                    }
                    disabled={estaProcesando}
                  >
                    {CATEGORIES.map((categoria) => (
                      <option
                        key={categoria.value}
                        value={categoria.value}
                      >
                        {categoria.label}
                      </option>
                    ))}
                  </select>

                  {categoriaModificada && (
                    <p className="revision-correction-note">
                      La categoría será corregida.
                    </p>
                  )}

                  <button
                    className={`revision-submit ${categoriaModificada ? "revision-submit-correct" : ""
                      }`}
                    onClick={() => procesarRevision(imagen)}
                    disabled={
                      estaProcesando ||
                      procesando !== null ||
                      !vistaPreviaDisponible ||
                      !categoriaSeleccionada
                    }
                  >
                    {estaProcesando ? (
                      <>
                        <RefreshCw size={17} className="revision-spinner" />
                        Procesando...
                      </>
                    ) : (
                      <>
                        <Check size={18} />
                        {!tienePrediccion
                          ? "Asignar categoría"
                          : categoriaModificada
                            ? "Corregir categoría"
                            : "Aceptar predicción"}
                      </>
                    )}
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}

export default Revision;
