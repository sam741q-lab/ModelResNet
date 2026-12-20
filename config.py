"""
Configuración centralizada de la aplicación RetinaScan.

Actúa como única fuente de verdad (Single Source of Truth) para:
  1. Rutas del sistema de archivos (plantillas, recursos estáticos y modelo).
  2. Parámetros de entrada del modelo neuronal y clases diagnósticas.
  3. Límites de seguridad y red del servidor web Flask.
"""

import os
from typing import Tuple

# =============================================================================
# 1. RUTAS DEL SISTEMA DE ARCHIVOS
# =============================================================================
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))

STATIC_DIR: str = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR: str = os.path.join(BASE_DIR, "templates")

# Ruta al modelo ResNet50V2 preentrenado y exportado desde Google Colab
BEST_MODEL_PATH: str = os.path.join(BASE_DIR, "models", "best_resnet50.h5")

# =============================================================================
# 2. ESPECIFICACIÓN DE ENTRADA DEL MODELO Y CLASES DIAGNÓSTICAS
# =============================================================================
IMG_WIDTH: int = 224
IMG_HEIGHT: int = 224
IMG_SIZE: Tuple[int, int] = (IMG_WIDTH, IMG_HEIGHT)

# El orden alfabético debe mantenerse fijo: coincide exactamente con los
# índices de salida [0, 1, 2, 3] de la capa Softmax entrenada en Colab.
CLASSES: Tuple[str, ...] = (
    "cataract",
    "diabetic_retinopathy",
    "glaucoma",
    "normal",
)

# Extensiones de archivo permitidas en la carga de retinografías
ALLOWED_EXTENSIONS: Tuple[str, ...] = (".jpg", ".jpeg", ".png")

# =============================================================================
# 3. CONFIGURACIÓN DEL SERVIDOR WEB FLASK
# =============================================================================
MAX_UPLOAD_MB: int = 16
MAX_CONTENT_LENGTH: int = MAX_UPLOAD_MB * 1024 * 1024  # Límite HTTP en bytes
SERVER_HOST: str = "0.0.0.0"
SERVER_PORT: int = 5000
