
import { Routes, Route } from "react-router-dom";
import { Bell, UserRound } from "lucide-react";
import Sidebar from "./components/layout/Sidebar";
import Dashboard from "./pages/Dashboard";
import Clasificacion from "./pages/Clasificacion";
//import Logos from "./pages/Logos";
import Imagenes from "./pages/Imagenes";
import Revision from "./pages/Revision";

function Placeholder({ title }) {
  return (
    <div className="placeholder-page">
      <h1>{title}</h1>
      <p>Esta sección estará disponible próximamente.</p>
    </div>
  );
}

export default function App() {
  return (
    <div className="app-layout">
      <Sidebar />

      <main className="main-area">
        <header className="topbar">
          <span className="topbar-title">
            Clasificador de diseños publicitarios
          </span>

          <div className="topbar-actions">
            <button className="icon-button" aria-label="Notificaciones">
              <Bell size={19} />
            </button>

            <div className="user-profile">
              <div className="user-avatar">
                <UserRound size={19} />
              </div>
              <div className="user-info">
                <strong>Administrador</strong>
                <span>Vaya Valla Publicidad</span>
              </div>
            </div>
          </div>
        </header>

        <div className="page-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/clasificacion" element={<Clasificacion />} />
            <Route path="/imagenes" element={<Imagenes />} />
            <Route path="/revision" element={<Revision />} />
            <Route path="/historial" element={<Placeholder title="Historial de procesos" />} />
            <Route path="/configuracion" element={<Placeholder title="Configuración" />} />
            {/* <Route path="/logos" element={<Logos />} /> */}
          </Routes>
        </div>
      </main>
    </div>
  );
}
