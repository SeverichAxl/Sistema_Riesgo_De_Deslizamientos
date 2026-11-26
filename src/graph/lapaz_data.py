"""
Datos Geotécnicos y Red Vial del Sector Bajo Llojeta - Kantutani - Cotahuma (La Paz, Bolivia).
Incluye también generador de grafos sintéticos escalables para análisis de complejidad empírica.
"""
from typing import Dict, List, Tuple
import random
import numpy as np

from src.graph.graph import WeightedDirectedGraph, NodeData


def build_lapaz_sector_graph() -> WeightedDirectedGraph:
    """
    Construye el grafo representativo del sector Bajo Llojeta - San Jorge - Cotahuma (La Paz).
    Basado en la morfología real de quebradas, laderas empinadas y puntos seguros elevados.
    
    Topología:
    - Zonas bajas/quebradas (alta vulnerabilidad geológica por lixiviación y desestabilización):
      N1 (Río Cotahuma), N2 (Bajo Llojeta Central), N3 (Curva Kantutani), N4 (Puente Abaroa Bajo).
    - Zonas de ladera intermedia:
      N5, N6, N7, N8, N9, N10, N11, N12.
    - Zonas seguras / Albergues oficiales (mesetas elevadas y equipamientos deportivos):
      S1 (Cancha Zapata / San Jorge), S2 (Plaza España / Sopocachi Alto), S3 (Complejo Deportivo Cotahuma Alto).
    """
    g = WeightedDirectedGraph()
    
    # 1. Definición de Nodos (ID, Nombre, X, Y, es_punto_seguro, pendiente, suelo, descripcion)
    nodos_info = [
        # Sector Quebrada y Bajo Llojeta
        ("N1", "Río Cotahuma - Base Quebrada", 120.0, 150.0, False, 38.0, 8.5, "Cauce susceptible a riadas y descalce de talud"),
        ("N2", "Bajo Llojeta Central", 280.0, 210.0, False, 34.0, 8.0, "Viviendas en suelo coluvial inestable"),
        ("N3", "Curva Av. Kantutani", 450.0, 180.0, False, 28.0, 7.5, "Vía troncal en media ladera"),
        ("N4", "Puente Abaroa Inferior", 600.0, 240.0, False, 25.0, 6.5, "Intersección de desagüe y vía arterial"),
        
        # Sector Ladera Media Kantutani y San Jorge
        ("N5", "Av. Mario Mercado Oeste", 220.0, 360.0, False, 24.0, 6.0, "Acceso vehicular hacia la meseta"),
        ("N6", "Acceso Puente Trillizos (Sur)", 410.0, 340.0, False, 20.0, 5.0, "Empalme de viaducto interbarrial"),
        ("N7", "Distribuidor Kantutani Alto", 560.0, 380.0, False, 18.0, 4.5, "Conexión hacia Sopocachi y San Jorge"),
        ("N8", "Ladera Inmaculada Concepción", 150.0, 480.0, False, 32.0, 7.8, "Zona con antecedentes de grietas"),
        
        # Sector Intermedio Hacia Albergues
        ("N9", "Subida Agustín Ugarte", 320.0, 510.0, False, 22.0, 5.5, "Calle secundaria asfaltada"),
        ("N10", "Av. Sánchez Lima Final", 500.0, 530.0, False, 14.0, 4.0, "Suelo más estable, transición a meseta"),
        ("N11", "Av. Arce - San Jorge", 700.0, 420.0, False, 10.0, 3.5, "Vía troncal pavimentada y consolidada"),
        ("N12", "Mirador San Gerónimo", 250.0, 650.0, False, 16.0, 4.0, "Punto alto de observación"),
        ("N13", "Av. Ecuador y Belisario Salinas", 580.0, 670.0, False, 8.0, 3.0, "Sector urbano plano de Sopocachi"),
        ("N14", "Calle Méndez Arcos", 420.0, 680.0, False, 12.0, 3.5, "Vía residencial de ancho medio"),

        # Puntos Seguros / Albergues Oficiales de Evacuación
        ("S1", "Albergue 1: Cancha Zapata (San Jorge)", 780.0, 580.0, True, 4.0, 2.0, "Espacio abierto amplio sobre terraza consolidada"),
        ("S2", "Albergue 2: Plaza España (Sopocachi Alto)", 480.0, 820.0, True, 5.0, 2.5, "Meseta estable protegida de deslizamientos"),
        ("S3", "Albergue 3: Polideportivo Cotahuma Alto", 160.0, 780.0, True, 6.0, 3.0, "Infraestructura techada y explanada elevada")
    ]
    
    for nid, nom, x, y, safe, pend, suelo, desc in nodos_info:
        g.add_node(NodeData(
            id=nid, nombre=nom, x=x, y=y,
            es_punto_seguro=safe, pendiente_terreno=pend,
            tipo_suelo=suelo, descripcion=desc
        ))
        
    # 2. Aristas (calles y conexiones viales) con distancias calculadas euclidianas aproximadas
    conexiones = [
        # De la zona crítica N1 hacia la red
        ("N1", "N2", 190.0, True),
        ("N1", "N5", 230.0, True),
        ("N1", "N8", 340.0, True),
        
        # Sector N2
        ("N2", "N3", 180.0, True),
        ("N2", "N5", 160.0, True),
        ("N2", "N6", 185.0, True),
        
        # Sector N3 y N4
        ("N3", "N4", 160.0, True),
        ("N3", "N6", 170.0, True),
        ("N4", "N7", 150.0, True),
        ("N4", "N11", 210.0, True),
        
        # Sector Medio (N5, N6, N7, N8)
        ("N5", "N8", 140.0, True),
        ("N5", "N9", 180.0, True),
        ("N6", "N7", 160.0, True),
        ("N6", "N9", 200.0, True),
        ("N6", "N10", 210.0, True),
        ("N7", "N10", 160.0, True),
        ("N7", "N11", 150.0, True),
        
        # Conexiones hacia San Jorge y S1
        ("N11", "S1", 180.0, True),
        ("N7", "S1", 290.0, True),
        ("N10", "S1", 285.0, True),
        
        # Conexiones medias hacia el Norte
        ("N8", "N12", 200.0, True),
        ("N8", "S3", 310.0, True),
        ("N9", "N12", 160.0, True),
        ("N9", "N10", 190.0, True),
        ("N9", "N14", 205.0, True),
        ("N10", "N13", 165.0, True),
        ("N10", "N14", 175.0, True),
        
        # Conexiones hacia S2 (Plaza España) y S3 (Cotahuma)
        ("N12", "S3", 160.0, True),
        ("N12", "N14", 180.0, True),
        ("N14", "S2", 155.0, True),
        ("N13", "S2", 180.0, True),
        ("N14", "S3", 280.0, True),
        ("N13", "S1", 230.0, True)
    ]
    
    for u, v, dist, bidi in conexiones:
        g.add_edge(u, v, distancia=dist, bidireccional=bidi)
        
    return g


def generate_synthetic_benchmark_graph(n_nodes: int, avg_degree: int = 4, seed: int = 42) -> WeightedDirectedGraph:
    """
    Genera un grafo conexo sintético reproducible de N nodos para pruebas de escalabilidad.
    Garantiza una topología representativa de red vial urbana (grado promedio k acotado).
    """
    random.seed(seed)
    np.random.seed(seed)
    
    g = WeightedDirectedGraph()
    side = int(np.ceil(np.sqrt(n_nodes)))
    
    # 1. Crear nodos en una grilla perturbada
    for i in range(n_nodes):
        nid = f"V_{i}"
        gx = (i % side) * 100.0 + random.uniform(-15.0, 15.0)
        gy = (i // side) * 100.0 + random.uniform(-15.0, 15.0)
        is_safe = (i % max(1, (n_nodes // 5)) == 0) and (i != 0)
        pend = random.uniform(5.0, 45.0)
        suelo = random.uniform(1.0, 9.0)
        
        g.add_node(NodeData(
            id=nid, nombre=f"Interseccion_{i}", x=gx, y=gy,
            es_punto_seguro=is_safe, pendiente_terreno=pend,
            tipo_suelo=suelo
        ))
        
    # 2. Garantizar conexidad conectando un árbol generador (i con i+1)
    for i in range(n_nodes - 1):
        u = f"V_{i}"
        v = f"V_{i+1}"
        dist = random.uniform(50.0, 250.0)
        g.add_edge(u, v, distancia=dist, bidireccional=True)
        
    # 3. Agregar aristas adicionales hasta alcanzar el grado deseado
    target_edges = (n_nodes * avg_degree) // 2
    current_edges = n_nodes - 1
    
    while current_edges < target_edges:
        u_idx = random.randint(0, n_nodes - 1)
        # Conectar preferentemente a nodos cercanos en la grilla
        offset = random.choice([-side, -1, 1, side, -side+1, side-1])
        v_idx = u_idx + offset
        
        if 0 <= v_idx < n_nodes and u_idx != v_idx:
            u = f"V_{u_idx}"
            v = f"V_{v_idx}"
            if v not in g.adj[u]:
                dist = random.uniform(60.0, 300.0)
                g.add_edge(u, v, distancia=dist, bidireccional=True)
                current_edges += 1
                
    return g
