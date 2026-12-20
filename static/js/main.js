/**
 * RetinaScan - Controlador Interactivo del Cliente
 *
 * Estructura del módulo:
 *   1. Constantes de validación y estado activo.
 *   2. Caché centralizada de nodos del DOM.
 *   3. Funciones de actualización visual y renderizado clínico.
 *   4. Petición asíncrona de inferencia (`POST /predict`) y eventos de usuario.
 */

"use strict";

document.addEventListener("DOMContentLoaded", () => {
    // =========================================================================
    // 1. CONSTANTES Y ESTADO LOCAL
    // =========================================================================
    const ALLOWED_MIME_TYPES = new Set(["image/jpeg", "image/png"]);
    let selectedFile = null;

    // =========================================================================
    // 2. CACHÉ CENTRALIZADA DE REFERENCIAS AL DOM
    // =========================================================================
    const dom = {
        dropzone: document.getElementById("dropzone"),
        fileInput: document.getElementById("fileInput"),
        previewContainer: document.getElementById("previewContainer"),
        previewImg: document.getElementById("previewImg"),
        scannerLine: document.getElementById("scannerLine"),
        analyzeBtn: document.getElementById("analyzeBtn"),
        printBtn: document.getElementById("printBtn"),

        placeholderState: document.getElementById("placeholderState"),
        resultContent: document.getElementById("resultContent"),
        severityTag: document.getElementById("severityTag"),
        diseaseTitle: document.getElementById("diseaseTitle"),
        diseaseEn: document.getElementById("diseaseEn"),
        confNumber: document.getElementById("confNumber"),
        medicalDescription: document.getElementById("medicalDescription"),
        symptomsList: document.getElementById("symptomsList"),
        recommendationsList: document.getElementById("recommendationsList"),
    };

    // =========================================================================
    // 3. FUNCIONES DE INTERFAZ Y RENDERIZADO CLÍNICO
    // =========================================================================

    /**
     * Restablece el panel derecho a su estado de espera para evitar mostrar
     * un diagnóstico previo junto a una nueva imagen recién cargada.
     */
    function resetDiagnosisView() {
        dom.resultContent.style.display = "none";
        dom.severityTag.style.display = "none";
        dom.placeholderState.style.display = "block";
    }

    /**
     * Valida el formato del archivo seleccionado, muestra su previsualización
     * y habilita el botón de análisis.
     * @param {File} file - Archivo proporcionado por selector o Drag & Drop.
     */
    function handleSelectedFile(file) {
        if (!ALLOWED_MIME_TYPES.has(file.type)) {
            alert("Formato no admitido. Selecciona una imagen JPG o PNG.");
            dom.fileInput.value = "";
            return;
        }

        selectedFile = file;
        resetDiagnosisView();

        const reader = new FileReader();
        reader.onload = (event) => {
            dom.previewImg.src = event.target.result;
            dom.previewContainer.style.display = "block";
            dom.analyzeBtn.disabled = false;
        };
        reader.readAsDataURL(file);
    }

    /**
     * Alterna la animación de escaneo y el bloqueo del botón durante la inferencia.
     * @param {boolean} isLoading - `true` mientras se espera respuesta del servidor.
     */
    function setLoadingState(isLoading) {
        dom.analyzeBtn.disabled = isLoading;
        dom.scannerLine.style.display = isLoading ? "block" : "none";
        dom.analyzeBtn.innerHTML = isLoading
            ? '<span class="spinner"></span> Analizando retina...'
            : "<span>Analizar</span>";
    }

    /**
     * Construye los elementos `<li>` dentro de una lista clínica (`<ul>`).
     * @param {HTMLUListElement} listElement - Contenedor `<ul>` destino.
     * @param {string[]} items - Lista de síntomas o recomendaciones médicas.
     */
    function populateList(listElement, items) {
        listElement.textContent = "";
        (items || []).forEach((itemText) => {
            const li = document.createElement("li");
            li.textContent = itemText;
            listElement.appendChild(li);
        });
    }

    /**
     * Vuelca en el panel derecho la predicción cuantitativa y la ficha clínica.
     * @param {Object} result - Objeto `result` retornado por `POST /predict`.
     */
    function renderDiagnosticResult(result) {
        dom.placeholderState.style.display = "none";
        dom.resultContent.style.display = "block";

        // Título diagnóstico y etiqueta coloreada de severidad
        dom.diseaseTitle.textContent = result.name_es;
        dom.diseaseEn.textContent = `${result.name_en} • Severidad: ${result.severity}`;

        dom.severityTag.style.display = "inline-block";
        dom.severityTag.style.backgroundColor = `${result.badge_color}22`;
        dom.severityTag.style.color = result.badge_color;
        dom.severityTag.style.border = `1px solid ${result.badge_color}66`;
        dom.severityTag.textContent = result.severity;

        // Porcentaje de confianza de la clase ganadora
        dom.confNumber.textContent = `${result.confidence}%`;
        dom.confNumber.style.color = result.badge_color;

        // Barras de probabilidad para las cuatro categorías
        Object.entries(result.probabilities || {}).forEach(([classKey, percentage]) => {
            const labelEl = document.getElementById(`prob-${classKey}`);
            const barEl = document.getElementById(`bar-${classKey}`);
            if (labelEl && barEl) {
                labelEl.textContent = `${percentage}%`;
                barEl.style.width = `${percentage}%`;
            }
        });

        // Ficha médica informativa
        dom.medicalDescription.textContent = result.description;
        populateList(dom.symptomsList, result.symptoms);
        populateList(dom.recommendationsList, result.recommendations);
    }

    // =========================================================================
    // 4. COMUNICACIÓN CON EL SERVIDOR Y REGISTRO DE EVENTOS
    // =========================================================================

    /**
     * Envía la retinografía seleccionada a `POST /predict` y gestiona el resultado.
     */
    async function executeInference() {
        if (!selectedFile) {
            return;
        }

        setLoadingState(true);

        const formData = new FormData();
        formData.append("file", selectedFile);

        try {
            const response = await fetch("/predict", {
                method: "POST",
                body: formData,
            });
            const payload = await response.json();

            if (response.ok && payload.success) {
                renderDiagnosticResult(payload.result);
            } else {
                alert("Error en el análisis: " + (payload.error || "Solicitud inválida."));
            }
        } catch (networkError) {
            alert("No fue posible comunicarse con el servidor: " + networkError.message);
        } finally {
            setLoadingState(false);
        }
    }

    // Selección mediante explorador de archivos
    dom.fileInput.addEventListener("change", (event) => {
        if (event.target.files && event.target.files[0]) {
            handleSelectedFile(event.target.files[0]);
        }
    });

    // Soporte Drag & Drop sobre la zona de carga
    dom.dropzone.addEventListener("dragover", (event) => {
        event.preventDefault();
        dom.dropzone.classList.add("dragover");
    });

    dom.dropzone.addEventListener("dragleave", () => {
        dom.dropzone.classList.remove("dragover");
    });

    dom.dropzone.addEventListener("drop", (event) => {
        event.preventDefault();
        dom.dropzone.classList.remove("dragover");
        if (event.dataTransfer.files && event.dataTransfer.files[0]) {
            handleSelectedFile(event.dataTransfer.files[0]);
        }
    });

    // Ejecución del diagnóstico e impresión clínica
    dom.analyzeBtn.addEventListener("click", executeInference);
    dom.printBtn.addEventListener("click", () => window.print());
});
