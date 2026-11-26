"""
Pipeline de Integración: Lógica Difusa Mamdani + Grafo Ponderado + Dijkstra.
Módulo 3: Flujo de extremo a extremo.
"""
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass

from src.fuzzy.engine import MamdaniFuzzyEngine
from src.graph.graph import WeightedDirectedGraph
from src.graph.lapaz_data import build_lapaz_sector_graph
from src.graph.dijkstra import find_nearest_safe_zone, dijkstra_heap, reconstruct_path


@dataclass
class EvacuationResult:
    """Estructura con los resultados consolidados de una simulación de evacuación."""
    source_id: str
    source_name: str
    target_safe_id: Optional[str]
    target_safe_name: Optional[str]
    path_nodes: List[str]
    path_names: List[str]
    costo_ponderado: float
    distancia_fisica_metros: float
    riesgo_promedio_ruta: float
    riesgo_maximo_ruta: float
    riesgo_por_nodo: Dict[str, float]
    aristas_bloqueadas: List[Tuple[str, str]]
    stats_algoritmo: Dict[str, Any]


class EvacuationPipeline:
    """
    Orquesta el flujo integral de evaluación de riesgo y enrutamiento seguro.
    """
    def __init__(self, fuzzy_engine: Optional[MamdaniFuzzyEngine] = None):
        self.fuzzy_engine = fuzzy_engine or MamdaniFuzzyEngine()
        self.graph = build_lapaz_sector_graph()
        self.node_risks: Dict[str, float] = {}

    def reset_graph(self) -> None:
        """Restablece el grafo original de La Paz."""
        self.graph = build_lapaz_sector_graph()

    def run_fuzzy_risk_assessment(
        self,
        lluvia_general_mm: float,
        override_lluvia: Optional[Dict[str, float]] = None,
        override_pendiente: Optional[Dict[str, float]] = None,
        override_suelo: Optional[Dict[str, float]] = None,
        factor_penalizacion: float = 3.5
    ) -> Dict[str, float]:
        """
        Calcula el riesgo difuso para cada nodo de la red y actualiza los pesos de las vías.
        """
        override_lluvia = override_lluvia or {}
        override_pendiente = override_pendiente or {}
        override_suelo = override_suelo or {}
        
        self.node_risks = {}
        for nid, node in self.graph.nodes.items():
            pend = override_pendiente.get(nid, node.pendiente_terreno)
            suelo = override_suelo.get(nid, node.tipo_suelo)
            lluvia = override_lluvia.get(nid, lluvia_general_mm)
            
            # Evaluación Mamdani
            riesgo = self.fuzzy_engine.compute_risk(pend, lluvia, suelo)
            self.node_risks[nid] = riesgo
            
        # Actualización de pesos en el grafo
        self.graph.update_edge_risks(self.node_risks, factor_penalizacion=factor_penalizacion)
        return self.node_risks

    def plan_evacuation(
        self,
        source_id: str,
        target_id: Optional[str] = None,
        bloquear_aristas: Optional[List[Tuple[str, str]]] = None
    ) -> EvacuationResult:
        """
        Calcula la ruta de evacuación óptima considerando el estado actual de riesgos y bloqueos.
        """
        bloquear_aristas = bloquear_aristas or []
        for u, v in bloquear_aristas:
            self.graph.block_edge(u, v, bidireccional=True)
            
        source_node = self.graph.nodes[source_id]
        
        if target_id is not None:
            # Destino específico seleccionado
            dist, prev, stats = dijkstra_heap(self.graph, source_id, target=target_id)
            target_safe_id = target_id
            cost = dist.get(target_id, float("inf"))
            path = reconstruct_path(prev, source_id, target_id)
        else:
            # Búsqueda automática del albergue / zona segura más accesible
            target_safe_id, cost, path, stats = find_nearest_safe_zone(self.graph, source_id)
            
        if not path or cost == float("inf"):
            # Sin ruta viable (nodo aislado o bloqueado)
            return EvacuationResult(
                source_id=source_id,
                source_name=source_node.nombre,
                target_safe_id=None,
                target_safe_name=None,
                path_nodes=[],
                path_names=[],
                costo_ponderado=float("inf"),
                distancia_fisica_metros=float("inf"),
                riesgo_promedio_ruta=0.0,
                riesgo_maximo_ruta=0.0,
                riesgo_por_nodo=self.node_risks,
                aristas_bloqueadas=bloquear_aristas,
                stats_algoritmo=stats
            )
            
        # Métricas del camino
        target_node = self.graph.nodes[target_safe_id]
        path_names = [self.graph.nodes[nid].nombre for nid in path]
        
        distancia_total = 0.0
        riesgos_camino = [self.node_risks.get(nid, 0.0) for nid in path]
        
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            if v in self.graph.adj[u]:
                distancia_total += self.graph.adj[u][v].distancia
                
        return EvacuationResult(
            source_id=source_id,
            source_name=source_node.nombre,
            target_safe_id=target_safe_id,
            target_safe_name=target_node.nombre,
            path_nodes=path,
            path_names=path_names,
            costo_ponderado=cost,
            distancia_fisica_metros=distancia_total,
            riesgo_promedio_ruta=float(sum(riesgos_camino) / len(riesgos_camino)),
            riesgo_maximo_ruta=float(max(riesgos_camino)),
            riesgo_por_nodo=self.node_risks,
            aristas_bloqueadas=bloquear_aristas,
            stats_algoritmo=stats
        )
