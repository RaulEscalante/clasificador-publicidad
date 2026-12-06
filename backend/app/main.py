
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import init_database, STORAGE_DIR
from app.routes.logos import router as logos_router
from app.routes.classification import router as classification_router

app = FastAPI(
    title="Clasificador de Diseños Publicitarios",
    description="API para clasificar imágenes publicitarias mediante Machine Learning.",
    version="1.0.0"
)

init_database()

STORAGE_DIR.mkdir(parents=True, exist_ok=True)

# Exponer logos y diseños clasificados.
app.mount(
    "/storage",
    StaticFiles(directory=STORAGE_DIR),
    name="storage"
)

# Comunicación con React.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar rutas.
app.include_router(classification_router)
app.include_router(logos_router)


@app.get("/")
def home():
    return {
        "message": "API del Clasificador de Publicidad funcionando correctamente."
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "clasificador-publicidad"
    }
