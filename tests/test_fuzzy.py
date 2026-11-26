"""
Pruebas unitarias para el Módulo 1: Lógica Difusa Mamdani.
Verifica funciones de pertenencia, agregación, defuzzificación y comportamiento monotónico básico.
"""
import pytest
import numpy as np
from src.fuzzy.membership import trimf, trapmf
from src.fuzzy.engine import MamdaniFuzzyEngine
from src.fuzzy.rules import REGLAS_GEOTECNICAS


def test_trimf_evaluations():
    """Prueba valores clave de la función triangular."""
    params = [10.0, 20.0, 30.0]
    assert trimf(5.0, params) == 0.0
    assert trimf(10.0, params) == 0.0
    assert trimf(15.0, params) == pytest.approx(0.5)
    assert trimf(20.0, params) == 1.0
    assert trimf(25.0, params) == pytest.approx(0.5)
    assert trimf(30.0, params) == 0.0
    assert trimf(35.0, params) == 0.0


def test_trapmf_evaluations():
    """Prueba valores clave de la función trapezoidal."""
    params = [10.0, 20.0, 30.0, 40.0]
    assert trapmf(5.0, params) == 0.0
    assert trapmf(10.0, params) == 0.0
    assert trapmf(15.0, params) == pytest.approx(0.5)
    assert trapmf(20.0, params) == 1.0
    assert trapmf(25.0, params) == 1.0
    assert trapmf(30.0, params) == 1.0
    assert trapmf(35.0, params) == pytest.approx(0.5)
    assert trapmf(40.0, params) == 0.0
    assert trapmf(45.0, params) == 0.0


def test_reglas_geotecnicas_count():
    """El requerimiento exige al menos 20 reglas justificadas."""
    assert len(REGLAS_GEOTECNICAS) >= 20


def test_monotonicity_and_extremes():
    """
    Verifica que condiciones benignas den riesgo bajo y condiciones extremas den riesgo crítico.
    """
    engine = MamdaniFuzzyEngine()
    
    # Escenario seguro: plano, sin lluvia, suelo firme
    riesgo_seguro, det_seguro = engine.compute_risk(pendiente=2.0, lluvia=5.0, suelo=1.0, return_details=True)
    assert riesgo_seguro < 25.0, f"Riesgo seguro esperado < 25, obtenido {riesgo_seguro}"
    assert det_seguro["categoria"] == "Bajo"
    
    # Escenario crítico: pendiente vertical, lluvia torrencial, relleno inestable
    riesgo_critico, det_critico = engine.compute_risk(pendiente=55.0, lluvia=130.0, suelo=9.5, return_details=True)
    assert riesgo_critico > 75.0, f"Riesgo crítico esperado > 75, obtenido {riesgo_critico}"
    assert det_critico["categoria"] == "Crítico"
    
    # Comportamiento monótono creciente del riesgo con la lluvia
    r1 = engine.compute_risk(pendiente=30.0, lluvia=10.0, suelo=6.0)
    r2 = engine.compute_risk(pendiente=30.0, lluvia=60.0, suelo=6.0)
    r3 = engine.compute_risk(pendiente=30.0, lluvia=120.0, suelo=6.0)
    assert r1 < r2 < r3, f"Monotonicidad falló: r1={r1}, r2={r2}, r3={r3}"
