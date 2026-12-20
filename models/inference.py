"""
Motor de preprocesamiento de imágenes e inferencia diagnóstica.

Responsabilidades:
  1. Mantener en memoria (caché singleton) el modelo ResNet50V2 entrenado.
  2. Transformar una imagen PIL al tensor RGB normalizado `(1, 224, 224, 3)`.
  3. Ejecutar la predicción Softmax e integrarla con su ficha clínica.
"""

import os
from typing import Any, Dict, Optional

import numpy as np
import tensorflow as tf
from PIL import Image

from config import BEST_MODEL_PATH, CLASSES, IMG_SIZE
from models.clinical_data import get_disease_info

# Instancia en caché del modelo para evitar recargas desde disco en cada petición HTTP
_LOADED_MODEL: Optional[tf.keras.Model] = None


def load_trained_model() -> tf.keras.Model:
    """
    Carga una única vez el modelo ResNet50V2 desde `BEST_MODEL_PATH` y lo conserva en caché.

    Returns:
        Instancia compilada de `tf.keras.Model` lista para inferencia.

    Raises:
        FileNotFoundError: Si el archivo `.h5` no existe en la ruta configurada.
    """
    global _LOADED_MODEL
    if _LOADED_MODEL is not None:
        return _LOADED_MODEL

    if not os.path.exists(BEST_MODEL_PATH):
        raise FileNotFoundError(
            f"No se encontró el archivo del modelo entrenado en: {BEST_MODEL_PATH}"
        )

    print(f"[INFO] Cargando pesos entrenados desde: {BEST_MODEL_PATH}")
    _LOADED_MODEL = tf.keras.models.load_model(BEST_MODEL_PATH)
    return _LOADED_MODEL


def _preprocess_image(image: Image.Image) -> np.ndarray:
    """
    Convierte una imagen PIL al formato tensorial exacto con el que se entrenó ResNet50V2:
      1. Conversión a espacio de color RGB de 3 canales (descarta canal alfa si es PNG).
      2. Redimensionamiento bilineal a `224 x 224` píxeles.
      3. Reescalado radiométrico de `[0, 255]` al rango continuo `[0.0, 1.0]`.
      4. Adición de dimensión de lote para obtener forma `(1, 224, 224, 3)`.
    """
    image_rgb = image.convert("RGB")
    image_resized = image_rgb.resize(IMG_SIZE, Image.Resampling.BILINEAR)
    normalized_array = np.asarray(image_resized, dtype=np.float32) / 255.0
    return np.expand_dims(normalized_array, axis=0)


def predict_retinal_image(image: Image.Image) -> Dict[str, Any]:
    """
    Ejecuta la inferencia neuronal sobre una retinografía y construye el dictamen clínico.

    Args:
        image: Objeto `PIL.Image.Image` previamente decodificado.

    Returns:
        Diccionario serializable a JSON con la clase ganadora, porcentaje de confianza,
        distribución de probabilidades en las 4 clases y ficha médica asociada.
    """
    model = load_trained_model()
    input_tensor = _preprocess_image(image)

    # Propagación hacia adelante (Forward Pass) en modo inferencia sobre un lote unitario
    raw_scores = np.asarray(model(input_tensor, training=False))[0]

    # Determinar la categoría con mayor probabilidad Softmax
    winner_idx = int(np.argmax(raw_scores))
    predicted_key = CLASSES[winner_idx]
    confidence_pct = round(float(raw_scores[winner_idx]) * 100.0, 2)

    # Construir distribución porcentual para las barras de progreso del cliente
    probabilities: Dict[str, float] = {
        class_name: round(float(raw_scores[idx]) * 100.0, 2)
        for idx, class_name in enumerate(CLASSES)
    }

    # Integrar predicción cuantitativa con su ficha clínica descriptiva
    clinical_sheet = get_disease_info(predicted_key)

    return {
        "class_key": predicted_key,
        "confidence": confidence_pct,
        "probabilities": probabilities,
        **clinical_sheet,
    }
