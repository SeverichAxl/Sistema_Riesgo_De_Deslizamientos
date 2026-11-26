"""
Estructura de Grafo Ponderado Dirigido para Redes Viales Urbanas y Evacuación.
Módulo 2: Modelado de Grafos.
"""
from typing import Dict, List, Tuple, Optional, Set, Any
from dataclasses import dataclass, field


@dataclass
class EdgeData:
    """Información asociada a una arista (calle o vía de evacuación)."""
    distancia: float            # Longitud física en metros
    riesgo_zona: float = 0.0    # Nivel de riesgo difuso [0, 100] de la zona atravesada
    bloqueada: bool = False     # Estado de transitabilidad (derrumbe / colapso)
    factor_penalizacion: float = 1.0  # Peso efectivo calculado

    def calcular_peso_efectivo(self, factor_riesgo: float = 3.0) -> float:
        """
        Calcula el peso efectivo de la arista considerando la distancia y el riesgo.
        W = distancia * (1 + factor_riesgo * (riesgo / 100)^1.5)
        Si está bloqueada, el peso tiende a infinito.
        """
        if self.bloqueada:
            return float("inf")
        # Penalización no-lineal: riesgos altos se castigan severamente
        ratio = max(0.0, min(1.0, self.riesgo_zona / 100.0))
        self.factor_penalizacion = 1.0 + factor_riesgo * (ratio ** 1.5)
        return self.distancia * self.factor_penalizacion


@dataclass
class NodeData:
    """Información asociada a un nodo (intersección, albergue o punto crítico)."""
    id: str
    nombre: str
    x: float                     # Coordenada este / relativa X
    y: float                     # Coordenada norte / relativa Y
    es_punto_seguro: bool = False # Indicador de albergue o zona segura
    pendiente_terreno: float = 15.0  # Pendiente local en grados
    tipo_suelo: float = 5.0          # Susceptibilidad de suelo (0 - 10)
    descripcion: str = ""


class WeightedDirectedGraph:
    """
    Grafo dirigido ponderado con lista de adyacencia optimizada.
    Diseñado para cálculo de rutas de evacuación ante desastres naturales.
    """
    def __init__(self):
        self.adj: Dict[str, Dict[str, EdgeData]] = {}
        self.nodes: Dict[str, NodeData] = {}

    def add_node(self, node: NodeData) -> None:
        """Agrega o actualiza un nodo en el grafo."""
        self.nodes[node.id] = node
        if node.id not in self.adj:
            self.adj[node.id] = {}

    def add_edge(self, u: str, v: str, distancia: float, riesgo_zona: float = 0.0, bidireccional: bool = False) -> None:
        """
        Agrega una arista dirigida ponderada desde u hacia v.
        Si bidireccional es True, agrega también la arista v -> u.
        """
        if u not in self.nodes:
            raise KeyError(f"El nodo origen '{u}' no está registrado en el grafo.")
        if v not in self.nodes:
            raise KeyError(f"El nodo destino '{v}' no está registrado en el grafo.")
            
        edge = EdgeData(distancia=distancia, riesgo_zona=riesgo_zona)
        edge.calcular_peso_efectivo()
        self.adj[u][v] = edge
        
        if bidireccional:
            edge_rev = EdgeData(distancia=distancia, riesgo_zona=riesgo_zona)
            edge_rev.calcular_peso_efectivo()
            self.adj[v][u] = edge_rev

    def block_edge(self, u: str, v: str, bidireccional: bool = True) -> bool:
        """Marca una arista como bloqueada por deslizamiento o escombros."""
        modified = False
        if u in self.adj and v in self.adj[u]:
            self.adj[u][v].bloqueada = True
            modified = True
        if bidireccional and v in self.adj and u in self.adj[v]:
            self.adj[v][u].bloqueada = True
            modified = True
        return modified

    def unblock_edge(self, u: str, v: str, bidireccional: bool = True) -> bool:
        """Habilita nuevamente el tránsito en una arista."""
        modified = False
        if u in self.adj and v in self.adj[u]:
            self.adj[u][v].bloqueada = False
            modified = True
        if bidireccional and v in self.adj and u in self.adj[v]:
            self.adj[v][u].bloqueada = False
            modified = True
        return modified

    def update_edge_risks(self, node_risks: Dict[str, float], factor_penalizacion: float = 3.0) -> None:
        """
        Actualiza el riesgo de las aristas en función del riesgo difuso de las zonas conectadas.
        El riesgo de la vía u->v se pondera como el promedio de criticidad de ambos nodos.
        """
        for u in self.adj:
            risk_u = node_risks.get(u, 20.0)
            for v, edge in self.adj[u].items():
                risk_v = node_risks.get(v, 20.0)
                edge.riesgo_zona = 0.5 * (risk_u + risk_v)
                edge.calcular_peso_efectivo(factor_riesgo=factor_penalizacion)

    def get_safe_nodes(self) -> List[str]:
        """Retorna la lista de identificadores de todos los puntos seguros registrados."""
        return [nid for nid, node in self.nodes.items() if node.es_punto_seguro]

    @property
    def num_vertices(self) -> int:
        return len(self.nodes)

    @property
    def num_edges(self) -> int:
        return sum(len(neighbors) for neighbors in self.adj.values())
