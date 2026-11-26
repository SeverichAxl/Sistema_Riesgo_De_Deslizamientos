"""
Script Principal Autónomo (Modo Consola / Batch).
Demostración de extremo a extremo del Sistema de Evaluación de Riesgos y Rutas de Evacuación.
Materia: MAT 361 Análisis de Algoritmos - UCB.
"""
import sys
import os

from src.fuzzy.engine import MamdaniFuzzyEngine
from src.integration.pipeline import EvacuationPipeline
from src.integration.visualizer import plot_evacuation_map


def main():
    print("=" * 80)
    print("SISTEMA DE EVALUACIÓN DE RIESGO DE DESLIZAMIENTOS Y RUTAS DE EVACUACIÓN")
    print("Sector: Bajo Llojeta - Kantutani - Cotahuma (La Paz, Bolivia)")
    print("Algoritmos: Inferencia Difusa Mamdani + Dijkstra con Heap Binario")
    print("MAT 361 - Análisis de Algoritmos | Universidad Católica Boliviana")
    print("=" * 80)
    
    # 1. Configuración de parámetros de prueba
    lluvia_test = 85.0  # Tormenta severa (Alerta Naranja)
    origen_test = "N1"  # Río Cotahuma (punto crítico)
    bloqueos = [("N1", "N2")]  # Derrumbe simulado en la vía principal directa
    
    print(f"\n[1] CONDICIONES AMBIENTALES Y GEOTÉCNICAS:")
    print(f"    • Precipitación acumulada (72h): {lluvia_test} mm")
    print(f"    • Zona origen de evacuación:     {origen_test} (Río Cotahuma - Base Quebrada)")
    print(f"    • Vías colapsadas por derrumbe:  {bloqueos}")
    
    # 2. Inicialización del Pipeline
    pipeline = EvacuationPipeline()
    print("\n[2] EVALUANDO RIESGO DE DESLIZAMIENTO CON LÓGICA DIFUSA MAMDANI...")
    risks = pipeline.run_fuzzy_risk_assessment(lluvia_general_mm=lluvia_test)
    
    print("\n    Resumen de Criticidad por Nodo:")
    print("    " + "-" * 65)
    print(f"    {'ID':<5} {'Nombre del Sector':<35} {'Riesgo':<10} {'Alerta'}")
    print("    " + "-" * 65)
    for nid, node in pipeline.graph.nodes.items():
        r = risks[nid]
        cat = MamdaniFuzzyEngine.clasificar_categoria(r)
        safe_tag = " [ZONA SEGURA]" if node.es_punto_seguro else ""
        print(f"    {nid:<5} {node.nombre[:33] + safe_tag:<35} {r:>5.1f}%    {cat}")
    print("    " + "-" * 65)
    
    # 3. Planificación de Evacuación con Dijkstra
    print("\n[3] CALCULANDO RUTA DE EVACUACIÓN ÓPTIMA CON DIJKSTRA (HEAP BINARIO)...")
    resultado = pipeline.plan_evacuation(source_id=origen_test, bloquear_aristas=bloqueos)
    
    if not resultado.path_nodes:
        print("    [!] ERROR: No se encontró camino transitable hacia ninguna zona segura.")
        return
        
    print(f"\n    ¡RUTA ENCONTRADA EXITOSAMENTE HACIA ZONA SEGURA!")
    print(f"    • Albergue Asignado:      {resultado.target_safe_name} ({resultado.target_safe_id})")
    print(f"    • Distancia Real Física:  {resultado.distancia_fisica_metros:.1f} metros")
    print(f"    • Costo Ponderado Total:  {resultado.costo_ponderado:.2f}")
    print(f"    • Riesgo Promedio Ruta:   {resultado.riesgo_promedio_ruta:.1f}%")
    print(f"    • Número de Tramos:       {len(resultado.path_nodes) - 1}")
    print(f"    • Secuencia de Nodos:     {' -> '.join(resultado.path_nodes)}")
    
    print("\n    Detalle tramo por tramo:")
    for i in range(len(resultado.path_nodes) - 1):
        u, v = resultado.path_nodes[i], resultado.path_nodes[i + 1]
        edge = pipeline.graph.adj[u][v]
        print(f"      Paso {i+1}: {u} -> {v} | Distancia: {edge.distancia:.0f}m | Riesgo tramo: {edge.riesgo_zona:.1f}% | Factor penalización: {edge.factor_penalizacion:.2f}")
        
    # 4. Generación y exportación de mapa visual
    os.makedirs("docs/figures", exist_ok=True)
    map_path = "docs/figures/mapa_evacuacion_demostracion.png"
    print(f"\n[4] GENERANDO MAPA VISUAL EN: {map_path} ...")
    plot_evacuation_map(pipeline.graph, resultado, save_path=map_path, titulo=f"Evacuación desde {origen_test} (Lluvia: {lluvia_test}mm)")
    print("    [✓] Mapa generado y guardado exitosamente.")
    print("\n" + "=" * 80)
    print("PROCESO COMPLETADO EXITOSAMENTE.")
    print("Para iniciar la interfaz interactiva web, ejecute: py -m streamlit run app.py")
    print("=" * 80)


if __name__ == "__main__":
    main()
