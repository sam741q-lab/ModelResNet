"""
Catálogo de conocimiento clínico oftalmológico de RetinaScan.

Contiene las fichas médicas estáticas asociadas a cada etiqueta diagnóstica del
modelo neuronal (nombres en español/inglés, color semántico, nivel de severidad,
descripción fisiopatológica, cuadro sintomático y recomendaciones clínicas).
"""

from typing import Dict, List, TypedDict


class ClinicalSheet(TypedDict):
    """Estructura tipada de una ficha clínica por categoría diagnóstica."""

    name_es: str
    name_en: str
    badge_color: str
    severity: str
    description: str
    symptoms: List[str]
    recommendations: List[str]


# Base de conocimiento indexada por las claves definidas en `config.CLASSES`
DISEASE_INFO: Dict[str, ClinicalSheet] = {
    "cataract": {
        "name_es": "Catarata",
        "name_en": "Cataract",
        "badge_color": "#E67E22",
        "severity": "Moderada a Severa",
        "description": (
            "Opacificación progresiva del cristalino natural del ojo. Impide el paso "
            "adecuado de la luz hacia la retina, provocando visión borrosa, pérdida de "
            "contraste y deslumbramiento con luces intensas."
        ),
        "symptoms": [
            "Visión nublada, borrosa o tenue",
            "Dificultad creciente con la visión nocturna",
            "Sensibilidad a la luz y al resplandor (halos en faros de noche)",
            "Los colores se ven desvanecidos o amarillentos",
        ],
        "recommendations": [
            "Programar evaluación oftalmológica completa con lámpara de hendidura.",
            "Considerar cirugía de extracción de catarata con implante de lente intraocular (LIO) si afecta la calidad de vida.",
            "Uso de gafas de sol con filtro UV de alta protección para prevenir progresión.",
            "Evitar la conducción nocturna si experimenta halos o pérdida de contraste.",
        ],
    },
    "diabetic_retinopathy": {
        "name_es": "Retinopatía Diabética",
        "name_en": "Diabetic Retinopathy",
        "badge_color": "#E74C3C",
        "severity": "Alta / Crítica",
        "description": (
            "Complicación microvascular de la diabetes mellitus causada por daño crónico "
            "a los vasos sanguíneos de la retina. Puede evolucionar de no proliferativa a "
            "proliferativa con riesgo de hemorragia vítrea y desprendimiento traccional de retina."
        ),
        "symptoms": [
            "Manchas flotantes o hilos oscuros en el campo visual (moscas volantes)",
            "Visión fluctuante y pérdida gradual de agudeza visual",
            "Áreas oscuras o vacías en el centro de la visión",
            "Dificultad para percibir colores adecuadamente",
        ],
        "recommendations": [
            "Control glucémico estricto (mantener HbA1c dentro del rango objetivo) y control de presión arterial.",
            "Examen de fondo de ojo con pupila dilatada y angiografía fluoresceínica urgente.",
            "Consulta con especialista en retina médica/quirúrgica para valorar fotocoagulación con láser o inyecciones intravítreas anti-VEGF.",
            "Monitoreo oftalmológico periódico al menos cada 6 a 12 meses.",
        ],
    },
    "glaucoma": {
        "name_es": "Glaucoma",
        "name_en": "Glaucoma",
        "badge_color": "#9B59B6",
        "severity": "Muy Alta / Silenciosa",
        "description": (
            "Neuropatía óptica progresiva caracterizada por la pérdida gradual de fibras "
            "nerviosas de la retina y excavación del nervio óptico, comúnmente ligada a "
            "presión intraocular (PIO) elevada. Es una de las principales causas de ceguera "
            "irreversible en el mundo."
        ),
        "symptoms": [
            "Pérdida lenta e indolora de la visión periférica o lateral (visión en túnel)",
            "Puntos ciegos dispersos en la visión lateral o central",
            "En glaucoma de ángulo cerrado: dolor ocular intenso, cefalea y halos de arcoíris",
            "Náuseas o vómitos asociados a elevación súbita de PIO",
        ],
        "recommendations": [
            "Consulta oftalmológica urgente para tonometría (medición de PIO) y gonioscopia.",
            "Realizar campimetría visual computarizada y Tomografía de Coherencia Óptica (OCT) de nervio óptico.",
            "Adherencia estricta al tratamiento farmacológico hipotensor (gotas oculares diarias).",
            "Valoración de trabeculoplastia láser selectiva (SLT) o cirugía filtrante si la PIO no cede.",
        ],
    },
    "normal": {
        "name_es": "Retina Normal (Sana)",
        "name_en": "Normal",
        "badge_color": "#2ECC71",
        "severity": "Saludable",
        "description": (
            "El fondo de ojo presenta estructuras anatómicas íntegras. El disco óptico "
            "tiene márgenes nítidos, la mácula y fóvea no evidencian edema ni exudados, y "
            "la vasculatura retiniana mantiene calibre y trayectoria uniformes."
        ),
        "symptoms": [
            "Agudeza visual normal conservada",
            "Sin defectos o escotomas en campo visual",
            "Discriminación cromática adecuada",
            "Sin fotopsias ni cuerpos flotantes anómalos",
        ],
        "recommendations": [
            "Continuar con exámenes oftalmológicos preventivos de rutina cada 1 o 2 años.",
            "Mantener hábitos de vida saludables y dieta rica en antioxidantes (luteína y zeaxantina).",
            "Usar protección ocular adecuada contra radiación ultravioleta (UV400).",
            "Descansar la vista periódicamente aplicando la regla 20-20-20 durante el uso de pantallas digitales.",
        ],
    },
}


def get_disease_info(class_key: str) -> ClinicalSheet:
    """
    Recupera la ficha clínica correspondiente a una clase diagnóstica.

    Args:
        class_key: Identificador interno de la patología (p. ej. `'glaucoma'`).

    Returns:
        Diccionario tipado `ClinicalSheet` con la información médica completa.

    Raises:
        KeyError: Si `class_key` no existe en `DISEASE_INFO`.
    """
    if class_key not in DISEASE_INFO:
        raise KeyError(f"Clase diagnóstica no registrada en el catálogo clínico: '{class_key}'.")
    return DISEASE_INFO[class_key]
