
import { useEffect, useMemo, useState } from "react";

import {
  Images,
  CheckCircle2,
  AlertCircle,
  FolderCheck,
  ArrowUpRight,
  ImagePlus,
  ScanSearch,
  FileImage,
  RefreshCw
} from "lucide-react";

import { Link } from "react-router-dom";
import { getClassifiedImages } from "../services/classificationService";

const categoryConfig = [
  {
    name: "Flyers publicitarios",
    value: "Flyer_publicitario",
    color: "category-blue"
  },
  {
    name: "Banners publicitarios",
    value: "Banner_publicitario",
    color: "category-purple"
  },
  {
    name: "Diseños para redes",
    value: "redes",
    color: "category-green"
  }
];

function formatDate(date) {
  if (!date) return "Fecha no disponible";

  const parsedDate = new Date(date.replace(" ", "T"));

  if (Number.isNaN(parsedDate.getTime())) {
    return "Fecha no disponible";
  }

  return parsedDate.toLocaleString("es-PE", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit"
  });
}

function parseDate(date) {
  if (!date) return null;

  const parsedDate = new Date(date.replace(" ", "T"));

  return Number.isNaN(parsedDate.getTime())
    ? null
    : parsedDate;
}

export default function Dashboard() {
  const [imagenes, setImagenes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function cargarDatos() {
      try {
        setLoading(true);
        setError("");

        const data = await getClassifiedImages();
        setImagenes(data);
      } catch (err) {
        setError("No se pudo cargar la información del panel.");
      } finally {
        setLoading(false);
      }
    }

    cargarDatos();
  }, []);

  const stats = useMemo(() => [
    {
      title: "Archivos registrados",
      value: imagenes.length,
      description: "Diseños originales almacenados",
      icon: Images,
      color: "blue"
    },
    {
      title: "Vistas previas generadas",
      value: imagenes.filter((img) => img.has_preview).length,
      description: "Versiones optimizadas en WebP",
      icon: FileImage,
      color: "green"
    },
    {
      title: "Pendientes de revisión",
      value: imagenes.filter((img) => img.requires_review).length,
      description: "Necesitan validación manual",
      icon: AlertCircle,
      color: "orange"
    },
    {
      title: "Diseños clasificados",
      value: imagenes.filter((img) => !img.requires_review).length,
      description: "Clasificaciones aceptadas",
      icon: FolderCheck,
      color: "purple"
    }
  ], [imagenes]);

  const categories = useMemo(() => {
    return categoryConfig.map((category) => ({
      ...category,
      count: imagenes.filter(
        (img) => img.category === category.value
      ).length
    }));
  }, [imagenes]);

  const recentImages = useMemo(() => {
    return [...imagenes]
      .sort((a, b) => {
        const fechaA = parseDate(a.created_at)?.getTime() ?? 0;
        const fechaB = parseDate(b.created_at)?.getTime() ?? 0;

        return fechaB - fechaA;
      })
      .slice(0, 5);
  }, [imagenes]);

  const totalCategorized = categories.reduce(
    (total, category) => total + category.count,
    0
  );

  return (
    <div className="dashboard">
      <div className="page-heading">
        <div>
          <span className="eyebrow">VAYA VALLA PUBLICIDAD</span>
          <h1>Panel principal</h1>
          <p>
            Gestiona, optimiza y organiza los diseños publicitarios
            de la empresa.
          </p>
        </div>

        <div className="system-status">
          <span className="status-dot" />
          {loading ? "Consultando información" : "Panel actualizado"}
        </div>
      </div>

      {error && (
        <div className="dashboard-error">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      <section className="stats-grid">
        {stats.map((stat) => {
          const Icon = stat.icon;

          return (
            <article className="stat-card" key={stat.title}>
              <div className="stat-top">
                <span>{stat.title}</span>
                <div className={`stat-icon ${stat.color}`}>
                  <Icon size={21} />
                </div>
              </div>

              <strong className="stat-value">
                {loading ? "—" : stat.value}
              </strong>

              <span className="stat-description">
                {stat.description}
              </span>
            </article>
          );
        })}
      </section>

      <section className="dashboard-grid">
        <article className="panel category-panel">
          <div className="panel-heading">
            <div>
              <h2>Diseños por categoría</h2>
              <p>Distribución de los diseños registrados</p>
            </div>
            <Images size={21} />
          </div>

          <div className="category-list">
            {categories.map((category) => (
              <div className="category-item" key={category.name}>
                <div className="category-info">
                  <span className={`category-marker ${category.color}`} />
                  <span>{category.name}</span>
                  <strong>{loading ? "—" : category.count}</strong>
                </div>

                <div className="category-track">
                  <div
                    className={`category-fill ${category.color}`}
                    style={{
                      width: loading || totalCategorized === 0
                        ? "0%"
                        : `${(category.count / totalCategorized) * 100}%`
                    }}
                  />
                </div>
              </div>
            ))}
          </div>

          {!loading && imagenes.length === 0 && (
            <div className="empty-note">
              Todavía no hay diseños registrados.
            </div>
          )}
        </article>

        <article className="panel quick-panel">
          <div className="panel-heading">
            <div>
              <h2>Gestión de diseños</h2>
              <p>Accede a las principales herramientas</p>
            </div>
            <ArrowUpRight size={21} />
          </div>

          <Link to="/clasificacion" className="quick-action">
            <div className="quick-icon">
              <ImagePlus size={21} />
            </div>
            <div>
              <strong>Cargar diseños</strong>
              <span>Registrar y analizar nuevos archivos</span>
            </div>
            <ArrowUpRight size={18} />
          </Link>

          <Link to="/imagenes" className="quick-action">
            <div className="quick-icon">
              <Images size={21} />
            </div>
            <div>
              <strong>Biblioteca de diseños</strong>
              <span>Consultar y descargar archivos originales</span>
            </div>
            <ArrowUpRight size={18} />
          </Link>

          <Link to="/revision" className="quick-action">
            <div className="quick-icon">
              <ScanSearch size={21} />
            </div>
            <div>
              <strong>Revisión manual</strong>
              <span>Validar clasificaciones pendientes</span>
            </div>
            <ArrowUpRight size={18} />
          </Link>
        </article>
      </section>

      <section className="panel activity-panel">
        <div className="panel-heading">
          <div>
            <h2>Últimos archivos registrados</h2>
            <p>Diseños incorporados recientemente a la biblioteca</p>
          </div>

          <Link to="/imagenes" className="activity-tag">
            Ver biblioteca <ArrowUpRight size={14} />
          </Link>
        </div>

        {loading ? (
          <div className="activity-empty">
            <RefreshCw size={24} />
            <strong>Cargando actividad...</strong>
          </div>
        ) : recentImages.length === 0 ? (
          <div className="activity-empty">
            <div className="activity-empty-icon">
              <Images size={27} />
            </div>
            <strong>Aún no hay archivos registrados</strong>
            <span>
              Cuando cargues tus primeros diseños, aparecerán aquí.
            </span>
            <Link to="/clasificacion" className="activity-link">
              Cargar primer diseño
              <ArrowUpRight size={16} />
            </Link>
          </div>
        ) : (
          <div className="recent-images-list">
            {recentImages.map((imagen) => (
              <div className="recent-image-item" key={imagen.id}>
                <img
                  src={imagen.image_url}
                  alt={imagen.filename}
                />

                <div className="recent-image-info">
                  <strong>{imagen.filename}</strong>
                  <span>
                    {imagen.category || "Sin categoría"} ·{" "}
                    {formatDate(imagen.created_at)}
                  </span>
                </div>

                <span
                  className={`recent-image-status ${imagen.requires_review ? "pending" : "classified"
                    }`}
                >
                  {imagen.requires_review ? "Por revisar" : "Clasificado"}
                </span>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

