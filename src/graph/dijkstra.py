"""
Implementación Manual del Algoritmo de Dijkstra con Min-Heap (Cola de Prioridad).
Cumple con la cota de complejidad temporal formal O((V + E) log V).
"""
import heapq
import time
from typing import Dict, List, Tuple, Optional, Set, Any
from src.graph.graph import WeightedDirectedGraph


def dijkstra_heap(
    graph: WeightedDirectedGraph,
    source: str,
    target: Optional[str] = None
) -> Tuple[Dict[str, float], Dict[str, Optional[str]], Dict[str, Any]]:
    """
    Ejecuta el algoritmo de Dijkstra usando un Heap Binario min-priority.
    
    Parámetros:
        graph: Grafo ponderado dirigido con lista de adyacencia.
        source: Identificador del nodo origen de evacuación.
        target: Identificador de nodo destino opcional para parada temprana.
        
    Retorna:
        dist: Diccionario con la distancia mínima acumulada desde source a cada nodo.
        prev: Diccionario de predecesores para reconstruir rutas.
        stats: Métricas de complejidad empírica (relajaciones, extracciones del heap).
    """
    if source not in graph.nodes:
        raise KeyError(f"El nodo origen '{source}' no existe en el grafo.")
        
    # Inicialización de distancias y predecesores
    dist: Dict[str, float] = {node_id: float("inf") for node_id in graph.nodes}
    prev: Dict[str, Optional[str]] = {node_id: None for node_id in graph.nodes}
    dist[source] = 0.0
    
    # Min-Heap de tuplas: (distancia_acumulada, nodo_id)
    # En Python heapq ordena por el primer elemento de la tupla
    pq: List[Tuple[float, str]] = []
    heapq.heappush(pq, (0.0, source))
    
    # Conjunto de nodos con distancia mínima definitiva ya fijada (S en la teoría clásica)
    visited: Set[str] = set()
    
    # Métricas de ejecución
    heap_pushes = 1
    heap_pops = 0
    relaxations = 0
    t_start = time.perf_counter()
    
    while pq:
        current_dist, u = heapq.heappop(pq)
        heap_pops += 1
        
        # Optimización de heap perezoso (lazy deletion): si ya tenemos un camino más corto, descartar
        if u in visited:
            continue
        visited.add(u)
        
        # Parada temprana si se solicitó un destino puntual y ya fue fijado
        if target is not None and u == target:
            break
            
        # Exploración de aristas salientes (u -> v)
        for v, edge in graph.adj[u].items():
            if edge.bloqueada:
                continue  # Arista intransitable por deslizamiento
                
            peso = edge.calcular_peso_efectivo()
            if peso == float("inf"):
                continue
                
            distancia_alternativa = current_dist + peso
            
            # Paso de Relajación (Relaxation step)
            if distancia_alternativa < dist[v]:
                dist[v] = distancia_alternativa
                prev[v] = u
                heapq.heappush(pq, (distancia_alternativa, v))
                heap_pushes += 1
                relaxations += 1
                
    elapsed_time = time.perf_counter() - t_start
    
    stats = {
        "heap_pushes": heap_pushes,
        "heap_pops": heap_pops,
        "relaxations": relaxations,
        "nodes_visited": len(visited),
        "execution_time_sec": elapsed_time
    }
    
    return dist, prev, stats


def reconstruct_path(prev: Dict[str, Optional[str]], source: str, target: str) -> List[str]:
    """Reconstruye el camino desde el nodo origen hasta el nodo destino."""
    if source == target:
        return [source]
        
    path: List[str] = []
    curr: Optional[str] = target
    
    while curr is not None:
        path.append(curr)
        if curr == source:
            break
        curr = prev.get(curr)
        
    path.reverse()
    # Si el camino no comienza en source, significa que el nodo destino es inalcanzable
    if not path or path[0] != source:
        return []
    return path


def find_nearest_safe_zone(
    graph: WeightedDirectedGraph,
    source: str
) -> Tuple[Optional[str], float, List[str], Dict[str, Any]]:
    """
    Encuentra el punto seguro más cercano desde un nodo origen (Dijkstra Multi-Destino).
    
    Retorna:
        best_safe_node: Identificador del punto seguro más accesible.
        min_cost: Costo ponderado mínimo hacia dicho punto.
        path: Secuencia de nodos que componen la ruta de evacuación.
        stats: Métricas de ejecución del algoritmo.
    """
    safe_nodes = set(graph.get_safe_nodes())
    if not safe_nodes:
        return None, float("inf"), [], {}
        
    # Si el origen ya es un punto seguro
    if source in safe_nodes:
        return source, 0.0, [source], {"info": "El nodo origen ya es una zona segura"}
        
    dist, prev, stats = dijkstra_heap(graph, source)
    
    best_safe_node: Optional[str] = None
    min_cost = float("inf")
    
    for safe_id in safe_nodes:
        d = dist.get(safe_id, float("inf"))
        if d < min_cost:
            min_cost = d
            best_safe_node = safe_id
            
    if best_safe_node is None or min_cost == float("inf"):
        return None, float("inf"), [], stats
        
    path = reconstruct_path(prev, source, best_safe_node)
    return best_safe_node, min_cost, path, stats
