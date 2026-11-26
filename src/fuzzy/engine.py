"""
Motor de Inferencia Difusa Mamdani (Mamdani Fuzzy Inference System).
Implementación transparente y manual con discretización numérica y centroide.
"""
from typing import Dict, Any, Tuple
import numpy as np
from src.fuzzy.rules import (
    UNIVERSOS,
    MEMBERSHIP_PARAMS,
    REGLAS_GEOTECNICAS,
    evaluate_membership,
    FuzzyRule
)
from src.fuzzy.membership import trimf, trapmf


class MamdaniFuzzyEngine:
    """
    Sistema de inferencia difusa tipo Mamdani para cálculo de riesgo de deslizamiento.
    
    Flujo algorítmico:
    1. Fuzzificación: cálculo de grados de pertenencia de entradas continuas.
    2. Evaluación de reglas: aplicación de T-norma min en antecedentes.
    3. Implicación: truncamiento (corte min) sobre funciones de pertenencia de salida.
    4. Agregación: S-norma max combinando todas las reglas activas.
    5. Defuzzificación: cálculo del centroide sobre el universo de riesgo discretizado.
    """
    
    def __init__(self, resolucion_riesgo: int = 501):
        """
        Inicializa el motor con una discretización específica del universo de salida.
        
        Parámetros:
            resolucion_riesgo: Número de puntos de discretización en el universo de [0, 100].
        """
        min_val, max_val, _ = UNIVERSOS["riesgo"]
        self.y_disc = np.linspace(min_val, max_val, resolucion_riesgo)
        self.resolucion_riesgo = resolucion_riesgo
        
        # Precomputación de curvas de salida en la malla discreta para máxima eficiencia O(1)
        self.output_mfs = {}
        for term in MEMBERSHIP_PARAMS["riesgo"]:
            mf_type, params = MEMBERSHIP_PARAMS["riesgo"][term]
            if mf_type == "trimf":
                self.output_mfs[term] = trimf(self.y_disc, params)
            elif mf_type == "trapmf":
                self.output_mfs[term] = trapmf(self.y_disc, params)

    def compute_risk(self, pendiente: float, lluvia: float, suelo: float, return_details: bool = False) -> Any:
        """
        Calcula el nivel de riesgo difuso dado un triplete de variables geotécnicas.
        
        Parámetros:
            pendiente: Inclinación en grados (0 - 60).
            lluvia: Precipitación acumulada en 72h en mm (0 - 150).
            suelo: Índice de susceptibilidad litológica (0 - 10).
            return_details: Si es True, retorna detalles internos (fuerzas de disparo, curva agregada).
            
        Retorna:
            float con el riesgo [0, 100], o tupla (riesgo, detalles).
        """
        # 1. Clamping de seguridad para evitar evaluar fuera de rango
        p = float(np.clip(pendiente, UNIVERSOS["pendiente"][0], UNIVERSOS["pendiente"][1]))
        l = float(np.clip(lluvia, UNIVERSOS["lluvia"][0], UNIVERSOS["lluvia"][1]))
        s = float(np.clip(suelo, UNIVERSOS["suelo"][0], UNIVERSOS["suelo"][1]))
        
        # 2. Fuzzificación: calcular pertenencias de cada entrada
        mu_pendiente = {
            term: evaluate_membership("pendiente", term, p)
            for term in MEMBERSHIP_PARAMS["pendiente"]
        }
        mu_lluvia = {
            term: evaluate_membership("lluvia", term, l)
            for term in MEMBERSHIP_PARAMS["lluvia"]
        }
        mu_suelo = {
            term: evaluate_membership("suelo", term, s)
            for term in MEMBERSHIP_PARAMS["suelo"]
        }
        
        # 3. Evaluación de antecedentes e implicación
        firing_strengths = []
        aggregated_output = np.zeros_like(self.y_disc)
        
        for rule in REGLAS_GEOTECNICAS:
            # T-norma Min en el antecedente: SI pendiente Y lluvia Y suelo
            alpha = min(
                mu_pendiente[rule.pendiente],
                mu_lluvia[rule.lluvia],
                mu_suelo[rule.suelo]
            )
            firing_strengths.append((rule.rule_id, alpha, rule.riesgo))
            
            if alpha > 0.0:
                # Implicación de Mamdani: min(alpha, mu_consecuente(y))
                consequent_curve = self.output_mfs[rule.riesgo]
                implied_curve = np.minimum(alpha, consequent_curve)
                
                # Agregación S-norma Max
                aggregated_output = np.maximum(aggregated_output, implied_curve)
                
        # 4. Defuzzificación por Centroide: z* = sum(y * mu(y)) / sum(mu(y))
        sum_mu = np.sum(aggregated_output)
        if sum_mu > 1e-9:
            centroid = float(np.sum(self.y_disc * aggregated_output) / sum_mu)
        else:
            # En el caso singular de que ninguna regla dispare (no ocurre con partición completa)
            centroid = 20.0  # Nivel base por defecto
            
        centroid = float(np.clip(centroid, 0.0, 100.0))
        
        if return_details:
            details = {
                "inputs": {"pendiente": p, "lluvia": l, "suelo": s},
                "fuzzified": {
                    "pendiente": mu_pendiente,
                    "lluvia": mu_lluvia,
                    "suelo": mu_suelo
                },
                "firing_strengths": firing_strengths,
                "y_disc": self.y_disc,
                "aggregated_curve": aggregated_output,
                "centroid": centroid,
                "categoria": self.clasificar_categoria(centroid)
            }
            return centroid, details
            
        return centroid

    @staticmethod
    def clasificar_categoria(riesgo: float) -> str:
        """Determina la categoría cualitativa del riesgo según el valor defuzzificado."""
        if riesgo < 25.0:
            return "Bajo"
        elif riesgo < 50.0:
            return "Medio"
        elif riesgo < 75.0:
            return "Alto"
        else:
            return "Crítico"
