"""
Visualizador Cartográfico y Topológico para Evacuación ante Deslizamientos.
Genera mapas 2D del grafo con criticidad de zonas y rutas de escape resaltadas.
"""
import os
from typing import Optional, List, Tuple, Dict
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import numpy as np

from src.graph.graph import WeightedDirectedGraph
from src.integration.pipeline import EvacuationResult


def get_risk_color(risk: float) -> str:
    """Retorna código de color según semáforo de riesgo geotécnico."""
    if risk < 25.0:
        return "#2ecc71"  # Verde: Bajo
    elif risk < 50.0:
        return "#f1c40f"  # Amarillo: Medio
    elif risk < 75.0:
        return "#e67e22"  # Naranja: Alto
    else:
        return "#e74c3c"  # Rojo: Crítico


def plot_evacuation_map(
    graph: WeightedDirectedGraph,
    result: Optional[EvacuationResult] = None,
    save_path: Optional[str] = None,
    titulo: Optional[str] = None
) -> plt.Figure:
    """
    Dibuja el mapa topológico del sector de La Paz con colores de riesgo y ruta de evacuación.
    """
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_facecolor("#f8f9fa")
    
    # 1. Dibujar todas las aristas viales
    aristas_dibujadas = set()
    ruta_edges = set()
    if result and result.path_nodes and len(result.path_nodes) > 1:
        for i in range(len(result.path_nodes) - 1):
            ruta_edges.add((result.path_nodes[i], result.path_nodes[i + 1]))
            
    for u in graph.adj:
        node_u = graph.nodes[u]
        for v, edge in graph.adj[u].items():
            pair_key = tuple(sorted([u, v]))
            node_v = graph.nodes[v]
            
            # Si la arista es parte de la ruta calculada
            is_in_route = (u, v) in ruta_edges or (v, u) in ruta_edges
            
            if edge.bloqueada:
                # Arista bloqueada
                ax.plot([node_u.x, node_v.x], [node_u.y, node_v.y],
                        color="#c0392b", linestyle="--", linewidth=2.8, alpha=0.85, zorder=2)
                # Marcar cruz en el punto medio
                mx, my = 0.5 * (node_u.x + node_v.x), 0.5 * (node_u.y + node_v.y)
                ax.scatter([mx], [my], color="#c0392b", marker="x", s=140, linewidths=3, zorder=4)
            elif not is_in_route and pair_key not in aristas_dibujadas:
                # Arista regular
                ax.plot([node_u.x, node_v.x], [node_u.y, node_v.y],
                        color="#bdc3c7", linestyle="-", linewidth=1.8, alpha=0.9, zorder=1)
                # Etiqueta de distancia en el centro
                mx, my = 0.5 * (node_u.x + node_v.x), 0.5 * (node_u.y + node_v.y)
                ax.text(mx, my, f"{int(edge.distancia)}m", fontsize=8, color="#7f8c8d",
                        ha="center", va="center", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.7))
                aristas_dibujadas.add(pair_key)
                
    # 2. Resaltar aristas de la ruta de evacuación con flechas direccionales
    if result and result.path_nodes and len(result.path_nodes) > 1:
        for i in range(len(result.path_nodes) - 1):
            u = result.path_nodes[i]
            v = result.path_nodes[i + 1]
            nu, nv = graph.nodes[u], graph.nodes[v]
            
            # Línea de ruta principal
            ax.plot([nu.x, nv.x], [nu.y, nv.y],
                    color="#2980b9", linestyle="-", linewidth=4.5, alpha=0.95, zorder=3)
            
            # Flecha de dirección
            dx = nv.x - nu.x
            dy = nv.y - nu.y
            ax.annotate("", xy=(nv.x - dx*0.25, nv.y - dy*0.25), xytext=(nu.x + dx*0.25, nu.y + dy*0.25),
                        arrowprops=dict(arrowstyle="-|>", color="#1b4f72", lw=2.5, mutation_scale=18),
                        zorder=4)

    # 3. Dibujar nodos
    for nid, node in graph.nodes.items():
        riesgo = result.riesgo_por_nodo.get(nid, 20.0) if result else 20.0
        color = get_risk_color(riesgo)
        
        if node.es_punto_seguro:
            # Marcador especial para Albergue / Zona Segura (Estrella verde esmeralda)
            ax.scatter([node.x], [node.y], color="#27ae60", marker="*", s=550, edgecolors="#145a32", linewidths=2.5, zorder=6)
            ax.text(node.x, node.y + 24.0, f"★ {node.nombre}\n(Zona Segura)", fontsize=9.5, fontweight="bold",
                    color="#145a32", ha="center", va="bottom",
                    bbox=dict(boxstyle="round,pad=0.3", fc="#e8f8f5", ec="#27ae60", alpha=0.9))
        else:
            # Nodo regular
            is_source = (result and result.source_id == nid)
            size = 340 if is_source else 240
            edge_color = "#2c3e50" if not is_source else "#962d00"
            line_w = 2.5 if is_source else 1.5
            
            ax.scatter([node.x], [node.y], color=color, marker="o", s=size, edgecolors=edge_color, linewidths=line_w, zorder=5)
            
            # Etiqueta de ID y Riesgo
            txt = f"{nid} ({int(riesgo)}%)"
            if is_source:
                txt = f"[ORIGEN] {txt}"
            ax.text(node.x, node.y - 18.0, txt, fontsize=8.5, fontweight="bold" if is_source else "normal",
                    color="#2c3e50", ha="center", va="top")

    # 4. Título y panel de resumen
    main_title = titulo or "Sistema de Evacuación Ante Deslizamientos - Red Vial La Paz"
    ax.set_title(main_title, fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Coordenada Este Relativa (m)", fontsize=10)
    ax.set_ylabel("Coordenada Norte Relativa (m)", fontsize=10)
    ax.grid(True, linestyle=":", alpha=0.6)
    
    # Leyenda
    legend_elements = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#2ecc71", markersize=10, label="Riesgo Bajo (<25%)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#f1c40f", markersize=10, label="Riesgo Medio (25-50%)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#e67e22", markersize=10, label="Riesgo Alto (50-75%)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#e74c3c", markersize=10, label="Riesgo Crítico (>75%)"),
        Line2D([0], [0], marker="*", color="w", markerfacecolor="#27ae60", markeredgecolor="#145a32", markersize=15, label="Punto Seguro / Albergue"),
        Line2D([0], [0], color="#2980b9", lw=4, label="Ruta Óptima de Evacuación"),
        Line2D([0], [0], color="#c0392b", lw=2.5, linestyle="--", label="Vía Bloqueada por Derrumbe")
    ]
    ax.legend(handles=legend_elements, loc="upper left", framealpha=0.92, fontsize=9)
    
    # Cuadro informativo de ruta
    if result and result.path_nodes:
        info_text = (
            f"RUTA DE EVACUACIÓN:\n"
            f"• Origen: {result.source_name} ({result.source_id})\n"
            f"• Refugio asignado: {result.target_safe_name}\n"
            f"• Distancia física: {result.distancia_fisica_metros:.0f} m\n"
            f"• Costo ponderado: {result.costo_ponderado:.1f}\n"
            f"• Riesgo prom. en ruta: {result.riesgo_promedio_ruta:.1f}%\n"
            f"• Tramos transitados: {len(result.path_nodes) - 1}"
        )
        ax.text(0.98, 0.03, info_text, transform=ax.transAxes, fontsize=9,
                verticalalignment="bottom", horizontalalignment="right",
                bbox=dict(boxstyle="round,pad=0.5", fc="#ebf5fb", ec="#2980b9", alpha=0.95))
                
    plt.tight_layout()
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=200, bbox_inches="tight")
        
    return fig
