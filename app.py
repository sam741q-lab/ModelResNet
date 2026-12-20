"""
Servidor web principal de RetinaScan (Flask).

Responsabilidades:
  1. Inicializar la aplicación Flask y precargar en memoria el modelo ResNet50V2.
  2. Servir la interfaz clínica principal (`GET /`).
  3. Validar la extensión e integridad binaria de las retinografías subidas y
     retornar el dictamen diagnóstico en formato JSON (`POST /predict`).
"""

from typing import Optional

from flask import Flask, jsonify, render_template, request
from PIL import Image, UnidentifiedImageError
from werkzeug.datastructures import FileStorage
from werkzeug.exceptions import RequestEntityTooLarge

from config import (
    ALLOWED_EXTENSIONS,
    MAX_CONTENT_LENGTH,
    MAX_UPLOAD_MB,
    SERVER_HOST,
    SERVER_PORT,
    STATIC_DIR,
    TEMPLATES_DIR,
)
from models import load_trained_model, predict_retinal_image


# =============================================================================
# 1. FUNCIONES AUXILIARES DE VALIDACIÓN DE ENTRADA
# =============================================================================
def _has_allowed_extension(filename: str) -> bool:
    """Comprueba si el nombre del archivo termina en una extensión permitida (`.jpg`, `.jpeg`, `.png`)."""
    return bool(filename) and filename.lower().endswith(ALLOWED_EXTENSIONS)


def _validate_and_decode_image(uploaded_file: Optional[FileStorage]) -> Image.Image:
    """
    Verifica que el archivo recibido exista, tenga extensión válida y pueda
    decodificarse íntegramente como imagen real (evitando archivos corruptos o falsos).

    Raises:
        ValueError: Si la petición carece de archivo, el formato no es válido o el binario está dañado.
    """
    if uploaded_file is None or not uploaded_file.filename:
        raise ValueError("No se proporcionó ninguna imagen para analizar.")

    if not _has_allowed_extension(uploaded_file.filename):
        raise ValueError("Formato no admitido. Utiliza únicamente imágenes JPG o PNG.")

    try:
        image = Image.open(uploaded_file.stream)
        image.load()  # Fuerza la decodificación completa para detectar truncamientos
        return image
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("El archivo subido no es una imagen válida o está dañado.") from exc


# =============================================================================
# 2. FACTORÍA DE LA APLICACIÓN FLASK
# =============================================================================
def create_app() -> Flask:
    """Construye, configura y registra los endpoints y manejadores de errores de Flask."""
    flask_app = Flask(
        __name__,
        static_folder=STATIC_DIR,
        template_folder=TEMPLATES_DIR,
    )
    flask_app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

    # Precarga única del modelo en RAM al arrancar el proceso del servidor
    print("[STARTUP] Inicializando motor de inferencia ResNet50V2...")
    load_trained_model()
    print("[STARTUP] Motor listo para recibir peticiones.")

    @flask_app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(_error: RequestEntityTooLarge):
        """Garantiza respuesta JSON (HTTP 413) cuando la imagen excede `MAX_CONTENT_LENGTH`."""
        return (
            jsonify(
                {
                    "success": False,
                    "error": f"La imagen supera el tamaño máximo permitido ({MAX_UPLOAD_MB} MB).",
                }
            ),
            413,
        )

    @flask_app.route("/", methods=["GET"])
    def index():
        """Renderiza la interfaz clínica principal de RetinaScan."""
        return render_template("index.html")

    @flask_app.route("/predict", methods=["POST"])
    def predict():
        """
        Procesa una retinografía enviada en `multipart/form-data` (campo `file`)
        y retorna la clasificación Softmax junto con su ficha clínica.
        """
        try:
            image = _validate_and_decode_image(request.files.get("file"))
            diagnosis = predict_retinal_image(image)
            return jsonify({"success": True, "result": diagnosis}), 200

        except ValueError as validation_err:
            # Errores de validación atribuibles al archivo enviado por el cliente
            return jsonify({"success": False, "error": str(validation_err)}), 400

        except Exception as internal_err:
            # Errores internos inesperados durante la inferencia
            return (
                jsonify(
                    {
                        "success": False,
                        "error": f"Error interno al procesar la imagen: {internal_err}",
                    }
                ),
                500,
            )

    return flask_app


# =============================================================================
# 3. INSTANCIA WSGI Y PUNTO DE ENTRADA
# =============================================================================
app = create_app()

if __name__ == "__main__":
    app.run(host=SERVER_HOST, port=SERVER_PORT, debug=False)
