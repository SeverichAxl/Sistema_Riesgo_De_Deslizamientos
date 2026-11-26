"""
Batería Formal de Casos de Prueba de Integración (Mínimo 5 Escenarios Requeridos).
Compara resultados esperados vs. obtenidos para el informe técnico y defensa oral.
"""
import pytest
from src.integration.pipeline import EvacuationPipeline
from src.fuzzy.engine import MamdaniFuzzyEngine


@pytest.fixture
def pipeline():
    return EvacuationPipeline()


def test_escenario_1_lluvia_baja(pipeline):
    """
    Escenario 1: Temporada seca (10 mm).
    Esperado: Riesgo bajo generalizado, la ruta minimiza casi puramente la distancia métrica.
    """
    risks = pipeline.run_fuzzy_risk_assessment(lluvia_general_mm=10.0)
    res = pipeline.plan_evacuation(source_id="N2")
    
    # En lluvia baja el albergue S3 o S2 es alcanzado rápidamente
    assert res.target_safe_id in ["S1", "S2", "S3"]
    assert res.distancia_fisica_metros > 0
    assert res.costo_ponderado > 0
    # En lluvia baja el factor de penalización es casi 1.0 (costo muy cercano a distancia)
    ratio = res.costo_ponderado / res.distancia_fisica_metros
    assert ratio < 1.8, f"En lluvia seca la penalización debe ser baja, ratio={ratio}"
    assert risks["N13"] < 25.0


def test_escenario_2_lluvia_moderada(pipeline):
    """
    Escenario 2: Lluvia moderada estacional (45 mm).
    Esperado: Riesgo medio en laderas, evacuación viable y estable.
    """
    risks = pipeline.run_fuzzy_risk_assessment(lluvia_general_mm=45.0)
    res = pipeline.plan_evacuation(source_id="N6")
    
    assert res.target_safe_id in ["S1", "S2"]
    assert len(res.path_nodes) >= 2
    assert 25.0 <= risks["N6"] <= 75.0


def test_escenario_3_lluvia_extrema(pipeline):
    """
    Escenario 3: Lluvia extrema / Alerta Roja (130 mm).
    Esperado: Quebrada N1 y Llojeta N2 alcanzan criticidad > 85%.
    Las rutas castigan severamente vías de alta pendiente y suelo inestable.
    """
    risks = pipeline.run_fuzzy_risk_assessment(lluvia_general_mm=130.0, factor_penalizacion=5.0)
    res = pipeline.plan_evacuation(source_id="N1")
    
    assert risks["N1"] > 80.0
    assert MamdaniFuzzyEngine.clasificar_categoria(risks["N1"]) == "Crítico"
    assert res.target_safe_id is not None
    # El costo ponderado se dispara significativamente por encima de la distancia
    assert res.costo_ponderado > res.distancia_fisica_metros * 2.0


def test_escenario_4_ruta_directa_bloqueada(pipeline):
    """
    Escenario 4: Vía principal directa N1-N2 bloqueada por derrumbe de talud.
    Esperado: El algoritmo detecta el bloqueo, evita N1-N2 y toma vía alternativa (N1-N5).
    """
    pipeline.run_fuzzy_risk_assessment(lluvia_general_mm=70.0)
    
    # 1. Sin bloqueo
    res_normal = pipeline.plan_evacuation(source_id="N1")
    
    # 2. Con bloqueo de arista N1 <-> N2
    pipeline.reset_graph()
    pipeline.run_fuzzy_risk_assessment(lluvia_general_mm=70.0)
    res_bloqueado = pipeline.plan_evacuation(source_id="N1", bloquear_aristas=[("N1", "N2")])
    
    assert "N2" not in res_bloqueado.path_nodes[:2]
    assert res_bloqueado.path_nodes[1] in ["N5", "N8"]
    assert res_bloqueado.target_safe_id is not None


def test_escenario_5_nodo_completamente_aislado(pipeline):
    """
    Escenario 5: Nodo N1 completamente aislado por derrumbes en todos sus accesos (N1-N2, N1-N5, N1-N8).
    Esperado: El sistema identifica que no hay camino viable, retornando lista vacía y costo infinito sin colapso.
    """
    pipeline.run_fuzzy_risk_assessment(lluvia_general_mm=90.0)
    
    bloqueos_totales = [("N1", "N2"), ("N1", "N5"), ("N1", "N8")]
    res = pipeline.plan_evacuation(source_id="N1", bloquear_aristas=bloqueos_totales)
    
    assert res.target_safe_id is None
    assert res.path_nodes == []
    assert res.costo_ponderado == float("inf")
    assert res.distancia_fisica_metros == float("inf")
