
import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Images,
  ScanSearch,
  ClipboardCheck,
  History,
  Settings,
  Tags
} from "lucide-react";

const menuItems = [
  { label: "Panel principal", path: "/", icon: LayoutDashboard },
  { label: "Clasificación", path: "/clasificacion", icon: ScanSearch },
  { label: "Imágenes clasificadas", path: "/imagenes", icon: Images },
  /* { label: "Logos de empresas", path: "/logos", icon: Tags }, */
  { label: "Revisión manual", path: "/revision", icon: ClipboardCheck },
  { label: "Historial", path: "/historial", icon: History }
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <img
          src="/logo-vaya-valla.png"
          alt="Vaya Valla Publicidad"
          className="brand-logo"
        />
      </div>

      <div className="sidebar-section">
        <span className="sidebar-label">MENÚ PRINCIPAL</span>

        <nav className="sidebar-nav">
          {menuItems.map(({ label, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              end={path === "/"}
              className={({ isActive }) =>
                `sidebar-link ${isActive ? "active" : ""}`
              }
            >
              <Icon size={19} strokeWidth={1.9} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="sidebar-bottom">
        <NavLink to="/configuracion" className="sidebar-link">
          <Settings size={19} />
          <span>Configuración</span>
        </NavLink>

        <div className="sidebar-version">
          <div className="version-indicator" />
          <span>Sistema de clasificación</span>
        </div>
      </div>
    </aside>
  );
}
