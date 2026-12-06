
import { useEffect, useMemo, useState } from "react";
import {
  Search,
  Image as ImageIcon,
  RefreshCw,
  LoaderCircle,
  AlertCircle,
  CheckCircle2,
  Images
} from "lucide-react";

import { getClassifiedImages } from "../services/classificationService";

import "../styles/imagenes.css";

const CATEGORIES = [
  { label: "Todos", value: "" },
  { label: "Flyers", value: "Flyer_publicitario" },
  { label: "Banners", value: "Banner_publicitario" },
  { label: "Redes", value: "redes" }
];

export default function Imagenes() {
  const [imagenes, setImagenes] = useState([]);
  const [categoria, setCategoria] = useState("");
  const [busqueda, setBusqueda] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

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
    return imagenes.filter((imagen) => {
      const coincideCategoria =
        !categoria || imagen.category === categoria;

      const coincideBusqueda = imagen.filename
        .toLowerCase()
        .includes(busqueda.toLowerCase());

      return coincideCategoria && coincideBusqueda;
    });
  }, [imagenes, categoria, busqueda]);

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
                onClick={() => setCategoria(item.value)}
              >
                {item.label}
              </button>
            ))}
          </div>

          <div className="imagenes-search">
            <Search size={18} />
            <input
              type="text"
              placeholder="Buscar por nombre..."
              value={busqueda}
              onChange={(e) => setBusqueda(e.target.value)}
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
            {imagenesFiltradas.map((imagen) => (
              <article className="imagen-card" key={imagen.id}>
                <div className="imagen-preview">
                  <img
                    src={imagen.image_url}
                    alt={imagen.filename}
                    loading="lazy"
                  />

                  <span className={`imagen-category ${
                    imagen.requires_review ? "pending" : ""
                  }`}>
                    {imagen.category.replaceAll("_", " ")}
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
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
