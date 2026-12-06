
import {
  Images,
  CheckCircle2,
  AlertCircle,
  FolderCheck,
  ArrowUpRight,
  ImagePlus,
  ScanSearch
} from "lucide-react";

import { Link } from "react-router-dom";

const stats = [
  {
    title: "Imágenes procesadas",
    value: "0",
    description: "Total de imágenes analizadas",
    icon: Images,
    color: "blue"
  },
  {
    title: "Clasificadas",
    value: "0",
    description: "Predicciones aceptadas",
    icon: CheckCircle2,
    color: "green"
  },
  {
    title: "Pendientes de revisión",
    value: "0",
    description: "Requieren validación manual",
    icon: AlertCircle,
    color: "orange"
  },
  {
    title: "Archivos organizados",
    value: "0",
    description: "Imágenes distribuidas",
    icon: FolderCheck,
    color: "purple"
  }
];

const categories = [
  { name: "Flyers publicitarios", count: 0, color: "category-blue" },
  { name: "Banners publicitarios", count: 0, color: "category-purple" },
  { name: "Diseños para redes", count: 0, color: "category-green" }
];

export default function Dashboard() {
  return (
    <div className="dashboard">
      <div className="page-heading">
        <div>
          <span className="eyebrow">VAYA VALLA PUBLICIDAD</span>
          <h1>Panel principal</h1>
          <p>Resumen general de la clasificación de diseños publicitarios.</p>
        </div>

        <div className="system-status">
          <span className="status-dot" />
          Sistema preparado
        </div>
      </div>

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

              <strong className="stat-value">{stat.value}</strong>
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
              <h2>Distribución por categorías</h2>
              <p>Imágenes clasificadas por el modelo</p>
            </div>
            <Images size={21} />
          </div>

          <div className="category-list">
            {categories.map((category) => (
              <div className="category-item" key={category.name}>
                <div className="category-info">
                  <span className={`category-marker ${category.color}`} />
                  <span>{category.name}</span>
                  <strong>{category.count}</strong>
                </div>
                <div className="category-track">
                  <div className={`category-fill ${category.color}`} />
                </div>
              </div>
            ))}
          </div>

          <div className="empty-note">
            Los resultados aparecerán aquí después del primer análisis.
          </div>
        </article>

        <article className="panel quick-panel">
          <div className="panel-heading">
            <div>
              <h2>Acciones rápidas</h2>
              <p>Accede a las funciones principales</p>
            </div>
            <ArrowUpRight size={21} />
          </div>

          <Link  href="/clasificacion" className="quick-action">
            <div className="quick-icon">
              <ImagePlus size={21} />
            </div>
            <div>
              <strong>Analizar imágenes</strong>
              <span>Cargar diseños para clasificarlos</span>
            </div>
            <ArrowUpRight size={18} />
          </Link >

          <Link  href="/revision" className="quick-action">
            <div className="quick-icon">
              <ScanSearch size={21} />
            </div>
            <div>
              <strong>Revisión manual</strong>
              <span>Consultar imágenes pendientes</span>
            </div>
            <ArrowUpRight size={18} />
          </Link >
        </article>
      </section>

      <section className="panel activity-panel">
        <div className="panel-heading">
          <div>
            <h2>Actividad reciente</h2>
            <p>Últimos procesos de clasificación</p>
          </div>
          <span className="activity-tag">Historial</span>
        </div>

        <div className="activity-empty">
          <div className="activity-empty-icon">
            <Images size={27} />
          </div>
          <strong>Aún no hay actividad</strong>
          <span>
            Cuando realices tu primera clasificación,
            podrás consultar aquí los resultados.
          </span>
        </div>
      </section>
    </div>
  );
}
