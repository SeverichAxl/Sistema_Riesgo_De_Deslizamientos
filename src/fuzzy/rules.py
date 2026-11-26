"""
Definición de variables lingüísticas, universos de discurso y base de reglas difusas Mamdani.
Fundamentación geotécnica basada en la morfología y litología de la cuenca de La Paz.
"""
from dataclasses import dataclass
from typing import Dict, List, Tuple
from src.fuzzy.membership import trimf, trapmf


@dataclass
class FuzzyRule:
    """Representa una regla difusa Mamdani SI-ENTONCES."""
    rule_id: int
    pendiente: str   # 'baja', 'media', 'alta', 'muy_alta'
    lluvia: str      # 'escasa', 'moderada', 'intensa', 'extrema'
    suelo: str       # 'estable', 'intermedio', 'inestable'
    riesgo: str      # 'bajo', 'medio', 'alto', 'critico'
    justificacion: str


# Definición de universos de discurso y parámetros de funciones de pertenencia
UNIVERSOS = {
    "pendiente": (0.0, 60.0, 601),   # 0° a 60° con paso 0.1°
    "lluvia": (0.0, 150.0, 601),     # 0 a 150 mm en 72h
    "suelo": (0.0, 10.0, 201),       # Escala de susceptibilidad litológica 0 a 10
    "riesgo": (0.0, 100.0, 1001)     # Escala de riesgo porcentual 0 a 100
}

# Parámetros geométricos de las funciones de pertenencia
MEMBERSHIP_PARAMS = {
    "pendiente": {
        "baja": ("trapmf", [0.0, 0.0, 10.0, 18.0]),
        "media": ("trimf", [12.0, 22.0, 32.0]),
        "alta": ("trimf", [26.0, 36.0, 46.0]),
        "muy_alta": ("trapmf", [40.0, 50.0, 60.0, 60.0])
    },
    "lluvia": {
        "escasa": ("trapmf", [0.0, 0.0, 15.0, 30.0]),
        "moderada": ("trimf", [20.0, 40.0, 65.0]),
        "intensa": ("trimf", [55.0, 80.0, 110.0]),
        "extrema": ("trapmf", [95.0, 120.0, 150.0, 150.0])
    },
    "suelo": {
        "estable": ("trapmf", [0.0, 0.0, 2.0, 4.0]),
        "intermedio": ("trimf", [3.0, 5.5, 7.5]),
        "inestable": ("trapmf", [6.5, 8.5, 10.0, 10.0])
    },
    "riesgo": {
        "bajo": ("trapmf", [0.0, 0.0, 15.0, 30.0]),
        "medio": ("trimf", [20.0, 40.0, 60.0]),
        "alto": ("trimf", [50.0, 70.0, 85.0]),
        "critico": ("trapmf", [75.0, 90.0, 100.0, 100.0])
    }
}


def evaluate_membership(variable: str, term: str, value: float) -> float:
    """Evalúa el grado de pertenencia mu(x) para una variable y término dados."""
    mf_type, params = MEMBERSHIP_PARAMS[variable][term]
    if mf_type == "trimf":
        return trimf(value, params)
    elif mf_type == "trapmf":
        return trapmf(value, params)
    else:
        raise ValueError(f"Tipo de función desconocido: {mf_type}")


# Base de reglas geotécnicas representativas con cobertura exhaustiva
REGLAS_GEOTECNICAS: List[FuzzyRule] = [
    # --- PENDIENTE BAJA (0° - 18°) ---
    FuzzyRule(1, "baja", "escasa", "estable", "bajo", "Plano, seco y suelo competente; seguridad máxima."),
    FuzzyRule(2, "baja", "escasa", "intermedio", "bajo", "Plano y seco en limo/arcilla; sin solicitación de corte."),
    FuzzyRule(3, "baja", "escasa", "inestable", "bajo", "Suelo suelto en planicie; estable en estático seco."),
    FuzzyRule(4, "baja", "moderada", "estable", "bajo", "Drenaje adecuado en suelo firme."),
    FuzzyRule(5, "baja", "moderada", "intermedio", "bajo", "Infiltración moderada en llanura."),
    FuzzyRule(6, "baja", "moderada", "inestable", "medio", "Asentamientos locales leves en rellenos."),
    FuzzyRule(7, "baja", "intensa", "estable", "bajo", "Escorrentía superficial sin desestabilización."),
    FuzzyRule(8, "baja", "intensa", "intermedio", "medio", "Acumulación de humedad y reducción de succión."),
    FuzzyRule(9, "baja", "intensa", "inestable", "medio", "Saturación de rellenos con deformaciones plásticas."),
    FuzzyRule(10, "baja", "extrema", "estable", "medio", "Inundación y socavación basal potencial."),
    FuzzyRule(11, "baja", "extrema", "intermedio", "medio", "Manto freático aflorante en valle."),
    FuzzyRule(12, "baja", "extrema", "inestable", "alto", "Licuefacción o flujo de lodo en materiales coluviales."),

    # --- PENDIENTE MEDIA (12° - 32°) ---
    FuzzyRule(13, "media", "escasa", "estable", "bajo", "Ladere semi-plana en roca firme; margen alto."),
    FuzzyRule(14, "media", "escasa", "intermedio", "bajo", "Suelo cohesivo seco en ladera."),
    FuzzyRule(15, "media", "escasa", "inestable", "medio", "Talud habitado sobre relleno con riesgo latente."),
    FuzzyRule(16, "media", "moderada", "estable", "bajo", "Roca con infiltración normal sin presiones críticas."),
    FuzzyRule(17, "media", "moderada", "intermedio", "medio", "Humedecimiento estacional reduce resistencia."),
    FuzzyRule(18, "media", "moderada", "inestable", "alto", "Presión hidrostática en grietas de tracción."),
    FuzzyRule(19, "media", "intensa", "estable", "medio", "Saturación de suelo residual sobre roca."),
    FuzzyRule(20, "media", "intensa", "intermedio", "alto", "Deslizamiento traslacional somero en ladera media."),
    FuzzyRule(21, "media", "intensa", "inestable", "alto", "Colapso de taludes no estabilizados."),
    FuzzyRule(22, "media", "extrema", "estable", "alto", "Erosión severa y desprendimientos."),
    FuzzyRule(23, "media", "extrema", "intermedio", "critico", "Sobresaturación y pérdida masiva de cohesión."),
    FuzzyRule(24, "media", "extrema", "inestable", "critico", "Deslizamiento rotacional masivo catastrófico."),

    # --- PENDIENTE ALTA (26° - 46°) ---
    FuzzyRule(25, "alta", "escasa", "estable", "medio", "Talud escarpado; componente de gravedad elevada."),
    FuzzyRule(26, "alta", "escasa", "intermedio", "medio", "Equilibrio límite seco en taludes pronunciados."),
    FuzzyRule(27, "alta", "escasa", "inestable", "alto", "Material suelto en fuerte pendiente; reptación activa."),
    FuzzyRule(28, "alta", "moderada", "estable", "medio", "Filtraciones por fracturas en pared rocosa."),
    FuzzyRule(29, "alta", "moderada", "intermedio", "alto", "Fuerza desestabilizadora supera rozamiento interno."),
    FuzzyRule(30, "alta", "moderada", "inestable", "critico", "Desprendimiento repentino de masa coluvial."),
    FuzzyRule(31, "alta", "intensa", "estable", "alto", "Lavado de juntas y caída de bloques rocosos."),
    FuzzyRule(32, "alta", "intensa", "intermedio", "critico", "Falla geológica reactivada por lluvia constante."),
    FuzzyRule(33, "alta", "intensa", "inestable", "critico", "Deslizamiento generalizado inminente FS < 0.9."),
    FuzzyRule(34, "alta", "extrema", "estable", "critico", "Torrentes de lodo y socavación acelerada."),
    FuzzyRule(35, "alta", "extrema", "intermedio", "critico", "Falla global destructiva en laderas de cuenca."),
    FuzzyRule(36, "alta", "extrema", "inestable", "critico", "Flujo de detritos masivo de alta velocidad."),

    # --- PENDIENTE MUY ALTA (40° - 60°) ---
    FuzzyRule(37, "muy_alta", "escasa", "estable", "medio", "Farallón rocoso vertical con riesgo de desprendimiento."),
    FuzzyRule(38, "muy_alta", "escasa", "intermedio", "alto", "Pared casi vertical en material semi-cohesivo."),
    FuzzyRule(39, "muy_alta", "escasa", "inestable", "alto", "Inestabilidad geométrica inmediata sin soporte."),
    FuzzyRule(40, "muy_alta", "moderada", "estable", "alto", "Lubricación pluvial en planos de discontinuidad."),
    FuzzyRule(41, "muy_alta", "moderada", "intermedio", "critico", "Caída masiva y colapso gravitacional."),
    FuzzyRule(42, "muy_alta", "moderada", "inestable", "critico", "Falla abrupta sin previo aviso."),
    FuzzyRule(43, "muy_alta", "intensa", "estable", "critico", "Rotura en coronas de cuenca y cuñas rocosas."),
    FuzzyRule(44, "muy_alta", "intensa", "intermedio", "critico", "Desprendimiento torrencial de ladera."),
    FuzzyRule(45, "muy_alta", "intensa", "inestable", "critico", "Condición extrema de evacuación inmediata."),
    FuzzyRule(46, "muy_alta", "extrema", "estable", "critico", "Colapso estructural de farallones."),
    FuzzyRule(47, "muy_alta", "extrema", "intermedio", "critico", "Flujos hiperconcentrados y destrucción de vías."),
    FuzzyRule(48, "muy_alta", "extrema", "inestable", "critico", "Desastre geomorfológico mayor en cuenca.")
]
