# Clasificador de Diseños Publicitarios

Sistema web para clasificar, organizar y gestionar diseños publicitarios mediante técnicas de Machine Learning. Desarrollado para facilitar la identificación y búsqueda de recursos gráficos utilizados en el ámbito publicitario.

## Descripción del proyecto

El **Clasificador de Diseños Publicitarios** es una aplicación que utiliza un modelo de Machine Learning para identificar automáticamente imágenes publicitarias y organizarlas en diferentes categorías.

El sistema también incorpora un módulo para registrar empresas y sus respectivos logotipos, utilizando embeddings visuales para realizar comparaciones de similitud.

El objetivo es facilitar la organización de archivos gráficos y reducir el tiempo dedicado a buscar diseños dentro de grandes colecciones de imágenes.

## Funcionalidades

### Clasificación de diseños
- Carga de una o varias imágenes.
- Clasificación automática mediante un modelo entrenado con Teachable Machine.
- Identificación de tres categorías:
  - Flyers publicitarios.
  - Banners publicitarios.
  - Diseños para redes sociales.
- Visualización del porcentaje de confianza.
- Identificación de imágenes que requieren revisión.
- Almacenamiento de los resultados en SQLite.

### Biblioteca de imágenes
- Visualización de imágenes clasificadas.
- Organización por categorías.
- Búsqueda por nombre de archivo.
- Consulta del nivel de confianza.
- Identificación de resultados pendientes de revisión.

### Gestión de logotipos
- Registro de empresas.
- Carga de uno o varios logotipos por empresa.
- Almacenamiento de referencias visuales.
- Generación de embeddings mediante DINOv2.
- Comparación de similitud entre logotipos.

## Tecnologías utilizadas

| Área | Tecnologías |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python 3.12, FastAPI |
| Machine Learning | TensorFlow, Teachable Machine |
| Visión por computadora | PyTorch, Transformers, DINOv2 |
| Base de datos | SQLite |
| Procesamiento de imágenes | Pillow, NumPy |
| Iconografía | Lucide React |

## Arquitectura del proyecto

```text
clasificador-publicidad/
│
├── backend/
│   ├── app/
│   │   ├── data/
│   │   ├── ml/
│   │   │   ├── keras_model.h5
│   │   │   ├── labels.txt
│   │   │   └── dinov2.py
│   │   │
│   │   ├── routes/
│   │   │   ├── classification.py
│   │   │   └── logos.py
│   │   │
│   │   ├── services/
│   │   │   ├── classifier.py
│   │   │   ├── image_storage_service.py
│   │   │   ├── logo_comparison_service.py
│   │   │   └── logo_embedding_service.py
│   │   │
│   │   ├── database.py
│   │   └── main.py
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── styles/
│   │
│   ├── package.json
│   └── vite.config.js
│
└── .gitignore
```

## Requisitos previos

Para ejecutar el proyecto necesitas:

- **Python 3.12.x** (requerido para las dependencias actuales del backend).
- Node.js y npm.
- Git.
- Conexión a Internet para instalar dependencias y descargar el modelo DINOv2 la primera vez que se utilice.

> Importante: Si tienes varias versiones de Python instaladas, utiliza `py -3.12` para crear el entorno virtual. No utilices simplemente `python -m venv venv`, ya que Windows podría seleccionar otra versión, como Python 3.14.

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/RaulEscalante/clasificador-publicidad.git

cd clasificador-publicidad
```

### 2. Configurar el backend

Ingresar a la carpeta:

```bash
cd backend
```

Crear el entorno virtual utilizando Python 3.12:

```powershell
py -3.12 -m venv venv
```

Activar el entorno virtual en Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Verificar la versión de Python:

```powershell
python --version
```

Debe mostrar una versión `Python 3.12.x`.

Actualizar pip e instalar las dependencias:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Iniciar el servidor:

```powershell
uvicorn app.main:app --reload
```

El backend estará disponible en:

- API: http://127.0.0.1:8000
- Documentación Swagger: http://127.0.0.1:8000/docs

### 3. Configurar el frontend

Abrir otra terminal y acceder a la carpeta:

```bash
cd frontend
```

Instalar las dependencias:

```bash
npm install
```

Iniciar el servidor de desarrollo:

```bash
npm run dev
```

El frontend estará disponible en:

http://localhost:5173

## Modelo de Machine Learning

El sistema utiliza un modelo exportado desde **Google Teachable Machine**, entrenado para reconocer tres tipos de diseños publicitarios.

Los archivos del modelo se encuentran en:

```text
backend/app/ml/
├── keras_model.h5
└── labels.txt
```

Para la comparación visual de logotipos se utiliza **DINOv2**, un modelo de visión por computadora desarrollado por Meta AI, que permite generar representaciones vectoriales de imágenes para calcular su similitud.

## Almacenamiento de información

El backend utiliza SQLite para almacenar información de empresas, logotipos, embeddings y resultados de clasificación.

Las imágenes procesadas se almacenan localmente en:

```text
backend/app/storage/
├── logos/
├── clasificados/
└── revision/
```

La base de datos y los archivos generados localmente no se incluyen en el repositorio.

## Estado del desarrollo

El proyecto se encuentra en desarrollo e incorpora progresivamente nuevas funcionalidades para mejorar la clasificación, organización y búsqueda de diseños publicitarios.

## Autor

**Raúl Escalante**

GitHub: [@RaulEscalante](https://github.com/RaulEscalante)

Repositorio: [clasificador-publicidad](https://github.com/RaulEscalante/clasificador-publicidad)

---

Desarrollado como proyecto de aplicación de Machine Learning y desarrollo de software.