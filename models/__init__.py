"""
Fachada pública del paquete `models` de RetinaScan.

Expone únicamente las funciones de alto nivel requeridas por el servidor web:
precarga del modelo neuronal e inferencia diagnóstica sobre retinografías.
"""

from models.inference import load_trained_model, predict_retinal_image

__all__ = [
    "load_trained_model",
    "predict_retinal_image",
]
