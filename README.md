# 👁️ RetinaScan — Diagnóstico de Enfermedades Oculares con Deep Learning

Aplicación web clínica desarrollada con **Flask** y **TensorFlow/Keras** para la clasificación automatizada de patologías oculares a partir de imágenes de fondo de ojo (retinografías), utilizando un modelo **ResNet50V2** previamente entrenado y validado en **Google Colab**.

---

## 📌 1. Patologías Clasificadas

El sistema clasifica fotografías retinianas RGB (`224 × 224 px`) en cuatro categorías diagnósticas:
1. **Catarata (`cataract`)**
2. **Retinopatía Diabética (`diabetic_retinopathy`)**
3. **Glaucoma (`glaucoma`)**
4. **Retina Normal (`normal`)**

---

## 📁 2. Estructura del Proyecto

```text
METODOLOGIA/
├── app.py                       # Servidor web Flask y endpoints de diagnóstico
├── config.py                    # Configuración de rutas, clases y servidor
├── requirements.txt             # Dependencias de ejecución
├── README.md                    # Documentación de uso
│
├── models/                      # Motor de inferencia y catálogo clínico
│   ├── __init__.py              # Interfaz pública del paquete
│   ├── inference.py             # Carga en caché del modelo, preprocesamiento RGB [0,1] e inferencia
│   ├── clinical_data.py         # Fichas médicas (descripción, severidad, síntomas y recomendaciones)
│   └── best_resnet50.h5         # Modelo ResNet50V2 entrenado en Google Colab
│
├── templates/                   # Plantillas HTML (Jinja2)
│   └── index.html               # Interfaz clínica de RetinaScan
│
└── static/                      # Recursos estáticos del frontend
    ├── css/
    │   └── styles.css           # Hoja de estilos de la interfaz
    └── js/
        └── main.js              # Controlador cliente (Drag & Drop, Fetch API y renderizado)
```

---

## 🚀 3. Puesta en Marcha

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Iniciar la plataforma web RetinaScan
```bash
python app.py
```
Abrir en el navegador: **`http://localhost:5000`**
