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
| Backend | Python, FastAPI |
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
│   │   └── styles