"""
Pruebas unitarias para el Módulo 2: Grafos y Algoritmo de Dijkstra.
Valida la implementación manual con Heap frente a NetworkX, el bloqueo de aristas
y la consistencia con Dijkstra Arreglo y Bellman-Ford.
"""
import pytest
import networkx as nx
from src.graph.graph import WeightedDirectedGraph
from src.graph.lapaz_data import build_lapaz_sector_graph
from src.graph.dijkstra import dijkstra_heap, reconstruct_path, find_nearest_safe_zone
from src.graph.baseline_dijkstra import dijkstra_array, bellman_ford


def test_dijkstra_heap_vs_networkx():
    """
    Compara las distancias calculadas por nuestra implementación manual de Dijkstra (heapq)
    frente a la implementación de referencia de NetworkX.
    """
    g = build_lapaz_sector_graph()
    
    # Construir grafo equivalente en NetworkX
    nx_g = nx.DiGraph()
    for u in g.adj:
        for v, edge in g.adj[u].items():
            if not edge.bloqueada:
                w = edge.calcular_peso_efectivo()
                nx_g.add_edge(u, v, weight=w)
                
    source = "N1"
    my_dist, my_prev, _ = dijkstra_heap(g, source)
    nx_dist = nx.single_source_dijkstra_path_length(nx_g, source, weight="weight")
    
    for node in g.nodes:
        if node in nx_dist:
            assert my_dist[node] == pytest.approx(nx_dist[node], rel=1e-5), \
                f"Discrepancia en nodo {node}: mío={my_dist[node]}, nx={nx_dist[node]}"
        else:
            assert my_dist[node] == float("inf")


def test_dijkstra_heap_vs_array_and_bellman_ford():
    """
    Verifica que las tres implementaciones (Heap, Arreglo y Bellman-Ford)
    arriben exactamente a la misma distancia para cada nodo.
    """
    g = build_lapaz_sector_graph()
    source = "N2"
    
    dist_heap, _, _ = dijkstra_heap(g, source)
    dist_arr, _, _ = dijkstra_array(g, source)
    dist_bf, _, _ = bellman_ford(g, source)
    
    for u in g.nodes:
        assert dist_heap[u] == pytest.approx(dist_arr[u], rel=1e-5)
        assert dist_heap[u] == pytest.approx(dist_bf[u], rel=1e-5)


def test_blocked_edge_and_rerouting():
    """
    Verifica que al bloquear una arista crítica de la ruta, el algoritmo recalcule
    y encuentre una ruta alternativa transitable más larga o diferente.
    """
    g = build_lapaz_sector_graph()
    source = "N1"
    target = "N2"
    
    # 1. Ruta inicial directa
    dist1, prev1, _ = dijkstra_heap(g, source)
    path1 = reconstruct_path(prev1, source, target)
    assert path1 == ["N1", "N2"]
    cost1 = dist1[target]
    
    # 2. Bloquear la arista N1 <-> N2
    g.block_edge("N1", "N2", bidireccional=True)
    
    # 3. Recalcular ruta
    dist2, prev2, _ = dijkstra_heap(g, source)
    path2 = reconstruct_path(prev2, source, target)
    cost2 = dist2[target]
    
    assert "N2" in path2
    assert path2 != ["N1", "N2"], "La ruta debió cambiar al estar bloqueada la vía directa"
    assert cost2 > cost1, "El desvío alternativo debe tener mayor costo que la vía directa"
    assert path1[1] != path2[1], "El primer salto debe tomar una vía diferente"


def test_find_nearest_safe_zone():
    """
    Verifica que la función multi-destino identifique correctamente el albergue más accesible.
    """
    g = build_lapaz_sector_graph()
    
    # Desde N11 (Av. Arce San Jorge), el albergue S1 (Cancha Zapata) está inmediatamente al lado
    best_safe, cost, path, _ = find_nearest_safe_zone(g, "N11")
    assert best_safe == "S1"
    assert path == ["N11", "S1"]
    
    # Desde N12 (Mirador San Gerónimo), el albergue más cercano es S3 (Cotahuma)
    best_safe_12, cost_12, path_12, _ = find_nearest_safe_zone(g, "N12")
    assert best_safe_12 == "S3"
    assert path_12 == ["N12", "S3"]
