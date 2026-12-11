import { useEffect, useRef, useState } from "react";
import {
  UploadCloud,
  ImagePlus,
  X,
  FileImage,
  Trash2,
  ScanSearch,
  ArrowRight,
  Info,
  CheckCircle2,
  AlertTriangle,
  LoaderCircle
} from "lucide-react";

import { classifyImages } from "../services/classificationService";

import "../styles/Clasificacion.css";

export default function Clasificacion() {
  const [imagenes, setImagenes] = useState([]);
  const [resultados, setResultados] = useState([]);
  const [analizando, setAnalizando] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef(null);
  const [progreso, setProgreso] = useState({
    completed: 0,
    total: 0,
    filename: ""
  });

  const imagenesRef = useRef([]);

  useEffect(() => {
    imagenesRef.current = imagenes;
  }, [imagenes]);

  useEffect(() => {
    return () => {
      imagenesRef.current.forEach((imagen) => {
        URL.revokeObjectURL(imagen.preview);
      });
    };
  }, []);

  const agregarImagenes = (archivos) => {
    const archivosValidos = Array.from(archivos).filter((archivo) =>
      archivo.type.startsWith("image/")
    );

    const nuevasImagenes = archivosValidos.map((archivo) => ({
      id: `${archivo.name}-${archivo.lastModified}-${Math.random()}`,
      archivo,
      preview: URL.createObjectURL(archivo)
    }));

    setImagenes((actuales) => [...actuales, ...nuevasImagenes]);
  };

  const eliminarImagen = (id) => {
    setImagenes((actuales) => {
      const imagenEliminada = actuales.find((imagen) => imagen.id === id);

      if (imagenEliminada) {
        URL.revokeObjectURL(imagenEliminada.preview);
      }
      setResultados([]);
      return actuales.filter((imagen) => imagen.id !== id);
    });
  };

  const limpiarImagenes = () => {
    imagenes.forEach((imagen) => URL.revokeObjectURL(imagen.preview));
    setImagenes([]);
    setResultados([]);
    setError("");
    if (inputRef.current) inputRef.current.value = "";

  };

  const manejarDrop = (evento) => {
    evento.preventDefault();
    agregarImagenes(evento.dataTransfer.files);
  };


  const analizarImagenes = async () => {
    try {
      setAnalizando(true);
      setError("");
      setResultados([]);

      setProgreso({
        completed: 0,
        total: imagenes.length,
        filename: ""
      });

      const respuesta = await classifyImages(imagenes, (avance) => {
        setProgreso(avance);
      });

      // El servicio ya devuelve cada resultado con su vista previa.
      setResultados(respuesta.results);

    } catch (error) {
      console.error("Error de clasificación:", error);
      setError(error.message || "Ocurrió un error al analizar las imágenes.");
    } finally {
      setAnalizando(false);
    }
  };


  return (
    <div className="classification-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">PROCESAMIENTO INTELIGENTE</span>
          <h1>Clasificación de imágenes</h1>
          <p>
            Carga tus diseños publicitarios para identificarlos y
            organizarlos automáticamente.
          </p>
        </div>
      </div>

      <section className="classification-summary">
        <div className="summary-icon">
          <ScanSearch size={24} />
        </div>
        <div>
          <strong>Clasificador de diseños publicitarios</strong>
          <p>
            El modelo analizará cada imagen y determinará si corresponde
            a un flyer, banner o diseño para redes sociales.
          </p>
        </div>
      </section>

      <section className="panel upload-panel">
        <div className="panel-heading">
          <div>
            <h2>Cargar imágenes</h2>
            <p>Selecciona los archivos que deseas analizar.</p>
          </div>
          <FileImage size={22} />
        </div>

        <div
          className="upload-zone"
          onDragOver={(evento) => evento.preventDefault()}
          onDrop={manejarDrop}
          onClick={() => inputRef.current?.click()}
          role="button"
          tabIndex={0}
          onKeyDown={(evento) => {
            if (evento.key === "Enter" || evento.key === " ") {
              inputRef.current?.click();
            }
          }}
        >
          <div className="upload-icon">
            <UploadCloud size={32} />
          </div>

          <h3>Arrastra tus imágenes aquí</h3>
          <p>o haz clic para seleccionar archivos desde tu equipo</p>

          <span className="upload-button">
            <ImagePlus size={17} />
            Seleccionar imágenes
          </span>

          <span className="upload-formats">
            Formatos permitidos: JPG, JPEG, PNG y WEBP
          </span>

          <input
            ref={inputRef}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            multiple
            hidden
            onChange={(evento) => {
              agregarImagenes(evento.target.files);
              evento.target.value = "";
            }}
          />
        </div>

        <div className="upload-information">
          <Info size={16} />
          <span>
            Las imágenes seleccionadas se mostrarán como vista previa.
            Todavía no se enviarán al modelo.
          </span>
        </div>
      </section>

      <section className="panel selected-panel">
        <div className="selected-heading">
          <div>
            <h2>Imágenes seleccionadas</h2>
            <p>
              {imagenes.length} {imagenes.length === 1 ? "imagen cargada" : "imágenes cargadas"}
            </p>
          </div>

          {imagenes.length > 0 && (
            <button
              className="clear-button"
              onClick={limpiarImagenes}
            >
              <Trash2 size={16} />
              Limpiar todo
            </button>
          )}
        </div>

        {imagenes.length === 0 ? (
          <div className="selected-empty">
            <div className="selected-empty-icon">
              <ImagePlus size={27} />
            </div>
            <strong>No hay imágenes seleccionadas</strong>
            <span>
              Cuando cargues tus diseños, aparecerán en esta sección.
            </span>
          </div>
        ) : (
          <div className="image-preview-grid">
            {imagenes.map((imagen) => (
              <article className="image-preview-card" key={imagen.id}>
                <div className="preview-image">
                  <img src={imagen.preview} alt={imagen.archivo.name} />
                  <button
                    className="remove-image"
                    onClick={() => eliminarImagen(imagen.id)}
                    aria-label={`Eliminar ${imagen.archivo.name}`}
                  >
                    <X size={16} />
                  </button>
                </div>

                <div className="preview-details">
                  <strong title={imagen.archivo.name}>
                    {imagen.archivo.name}
                  </strong>
                  <span>
                    {(imagen.archivo.size / (1024 * 1024)).toFixed(2)} MB
                  </span>
                </div>
              </article>
            ))}
          </div>
        )}

        <div className="classification-footer">
          <span>
            {imagenes.length > 0
              ? `${imagenes.length} imágenes listas para analizar`
              : "Carga imágenes para habilitar el análisis"}
          </span>

          <button
            className="analyze-button"
            disabled={imagenes.length === 0 || analizando}
            onClick={analizarImagenes}
          >
            {analizando ? (
              <>
                <LoaderCircle size={18} className="spin-icon" />
                Analizando...
              </>
            ) : (
              <>
                <ScanSearch size={18} />
                Analizar imágenes
                <ArrowRight size={17} />
              </>
            )}
          </button>
        </div>
      </section>


      {analizando && (
        <section className="panel processing-panel">
          <div className="processing-heading">
            <div>
              <h2>Procesando imágenes</h2>
              <p>
                {progreso.completed} de {progreso.total} imágenes procesadas
              </p>
            </div>

            <LoaderCircle size={23} className="spin-icon" />
          </div>

          <div className="processing-progress-track">
            <div
              className="processing-progress-fill"
              style={{
                width: `${progreso.total > 0
                    ? (progreso.completed / progreso.total) * 100
                    : 0
                  }%`
              }}
            />
          </div>

          <div className="processing-information">
            <span>
              {progreso.total > 0
                ? `${Math.round(
                  (progreso.completed / progreso.total) * 100
                )}% completado`
                : "Preparando análisis..."}
            </span>

            {progreso.filename && (
              <span title={progreso.filename}>
                Procesado: {progreso.filename}
              </span>
            )}
          </div>
        </section>
      )}

      {error && (
        <div className="classification-error">
          <AlertTriangle size={19} />
          <span>{error}</span>
        </div>
      )}

      {resultados.length > 0 && (
        <section className="panel results-panel">
          <div className="panel-heading">
            <div>
              <h2>Resultados de clasificación</h2>
              <p>
                El modelo ha analizado {resultados.length} imágenes.
              </p>
            </div>
            <CheckCircle2 size={23} color="#16A36A" />
          </div>

          <div className="results-grid">
            {resultados.map((resultado, index) => (
              <article className="result-card" key={`${resultado.filename}-${index}`}>
                {resultado.preview && (
                  <div className="result-image">
                    <img src={resultado.preview} alt={resultado.filename} />
                  </div>
                )}

                <div className="result-details">
                  <strong title={resultado.filename}>
                    {resultado.filename}
                  </strong>

                  {resultado.error ? (
                    <span className="result-error">
                      {resultado.error}
                    </span>
                  ) : (
                    <>
                      <span className="result-category">
                        {resultado.category.replaceAll("_", " ")}
                      </span>

                      <div className="confidence-row">
                        <span>Confianza</span>
                        <strong>{resultado.confidence}%</strong>
                      </div>

                      <div className="confidence-track">
                        <div
                          className="confidence-fill"
                          style={{ width: `${resultado.confidence}%` }}
                        />
                      </div>

                      <span
                        className={
                          resultado.requires_review
                            ? "result-status review"
                            : "result-status approved"
                        }
                      >
                        {resultado.requires_review
                          ? "Requiere revisión manual"
                          : "Clasificación aceptada"}
                      </span>
                    </>
                  )}
                </div>
              </article>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
