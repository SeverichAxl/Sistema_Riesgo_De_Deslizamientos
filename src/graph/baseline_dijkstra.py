"""
Algoritmos de línea base para análisis comparativo de complejidad.
Incluye Dijkstra ingenuo con arreglo O(V^2) y Bellman-Ford O(V * E).
"""
import time
from typing import Dict, Optional, Tuple, Any
from src.graph.graph import WeightedDirectedGraph


def dijkstra_array(
    graph: WeightedDirectedGraph,
    source: str
) -> Tuple[Dict[str, float], Dict[str, Optional[str]], Dict[str, Any]]:
    """
    Dijkstra clásico con arreglo no ordenado. Complejidad temporal teórica: O(V^2 + E) = O(V^2).
    En cada paso busca el mínimo recorriendo todos los nodos aún no visitados en O(V).
    """
    if source not in graph.nodes:
        raise KeyError(f"El nodo '{source}' no existe.")
        
    t_start = time.perf_counter()
    nodes_list = list(graph.nodes.keys())
    dist: Dict[str, float] = {u: float("inf") for u in nodes_list}
    prev: Dict[str, Optional[str]] = {u: None for u in nodes_list}
    dist[source] = 0.0
    
    unvisited = set(nodes_list)
    comparisons = 0
    relaxations = 0
    
    while unvisited:
        # Búsqueda lineal del nodo con menor distancia en unvisited -> O(|unvisited|)
        min_node = None
        min_dist = float("inf")
        
        for u in unvisited:
            comparisons += 1
            if dist[u] < min_dist:
                min_dist = dist[u]
                min_node = u
                
        if min_node is None or min_dist == float("inf"):
            # Todos los nodos restantes son inalcanzables
            break
            
        unvisited.remove(min_node)
        
        # Relajación de aristas
        for v, edge in graph.adj[min_node].items():
            if edge.bloqueada:
                continue
            peso = edge.calcular_peso_efectivo()
            if peso == float("inf"):
                continue
                
            alt = min_dist + peso
            if alt < dist[v]:
                dist[v] = alt
                prev[v] = min_node
                relaxations += 1
                
    elapsed = time.perf_counter() - t_start
    stats = {
        "comparisons": comparisons,
        "relaxations": relaxations,
        "execution_time_sec": elapsed
    }
    return dist, prev, stats


def bellman_ford(
    graph: WeightedDirectedGraph,
    source: str
) -> Tuple[Dict[str, float], Dict[str, Optional[str]], Dict[str, Any]]:
    """
    Algoritmo de Bellman-Ford. Complejidad temporal teórica: O(V * E).
    Realiza |V| - 1 iteraciones sobre el conjunto completo de aristas.
    """
    if source not in graph.nodes:
        raise KeyError(f"El nodo '{source}' no existe.")
        
    t_start = time.perf_counter()
    nodes_list = list(graph.nodes.keys())
    dist: Dict[str, float] = {u: float("inf") for u in nodes_list}
    prev: Dict[str, Optional[str]] = {u: None for u in nodes_list}
    dist[source] = 0.0
    
    # Extraer lista de todas las aristas activas
    edges = []
    for u in graph.adj:
        for v, edge_data in graph.adj[u].items():
            if not edge_data.bloqueada:
                edges.append((u, v, edge_data.calcular_peso_efectivo()))
                
    v_count = len(nodes_list)
    relaxations = 0
    early_stop_iteration = v_count - 1
    
    for i in range(v_count - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] != float("inf") and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                prev[v] = u
                updated = True
                relaxations += 1
        if not updated:
            early_stop_iteration = i + 1
            break  # Optimización de parada temprana si no hubo cambios
            
    elapsed = time.perf_counter() - t_start
    stats = {
        "iterations": early_stop_iteration,
        "total_edges": len(edges),
        "relaxations": relaxations,
        "execution_time_sec": elapsed
    }
    return dist, prev, stats
