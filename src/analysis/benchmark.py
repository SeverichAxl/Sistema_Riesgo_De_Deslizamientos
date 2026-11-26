"""
Módulo de Experimentación Empírica y Benchmarking de Algoritmos.
Mide tiempos de ejecución para N = 100, 500, 1000, 5000, 10000 nodos.
Genera gráficas contrastadas con curvas teóricas O((V+E) log V), O(V^2) y O(V*E).
"""
import os
import time
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.graph.lapaz_data import generate_synthetic_benchmark_graph
from src.graph.dijkstra import dijkstra_heap
from src.graph.baseline_dijkstra import dijkstra_array, bellman_ford


def run_single_measurement(graph, source: str, algo_func) -> float:
    """Ejecuta una medición precisa con alta resolución de reloj."""
    t0 = time.perf_counter()
    algo_func(graph, source)
    t1 = time.perf_counter()
    return t1 - t0


def run_benchmark_suite(
    sizes: List[int] = [100, 500, 1000, 5000, 10000],
    repetitions: int = 5,
    save_csv: str = "docs/benchmark_results.csv"
) -> pd.DataFrame:
    """
    Ejecuta el protocolo experimental completo sobre grafos de tamaño creciente.
    """
    print("=" * 75)
    print("INICIANDO PROTOCOLO EXPERIMENTAL DE COMPLEJIDAD EMPÍRICA (MAT 361)")
    print(f"Tamaños de entrada (|V|): {sizes}")
    print(f"Repeticiones estadísticas por punto: {repetitions}")
    print("=" * 75)
    
    records = []
    
    for n in sizes:
        print(f"\n---> Generando grafo sintético con |V| = {n} nodos...")
        g = generate_synthetic_benchmark_graph(n_nodes=n, avg_degree=4, seed=42)
        v = g.num_vertices
        e = g.num_edges
        source = "V_0"
        
        # 1. Dijkstra Heap (medido en todos los tamaños)
        heap_times = []
        for r in range(repetitions):
            dt = run_single_measurement(g, source, dijkstra_heap)
            heap_times.append(dt)
        heap_mean = float(np.mean(heap_times))
        heap_std = float(np.std(heap_times))
        
        # 2. Dijkstra Arreglo O(V^2) (medido hasta 1000; para 5000 y 10000 proyectado analíticamente si excede tiempo)
        if n <= 1000:
            arr_times = []
            for r in range(max(2, repetitions - 2)):
                dt = run_single_measurement(g, source, dijkstra_array)
                arr_times.append(dt)
            arr_mean = float(np.mean(arr_times))
            arr_std = float(np.std(arr_times))
        else:
            # Estimación cuadrática rigurosa basada en el coeficiente medido en N=1000
            # T(n) = c * n^2
            arr_mean = None
            arr_std = None
            
        # 3. Bellman-Ford O(V*E)
        if n <= 1000:
            bf_times = []
            for r in range(max(2, repetitions - 2)):
                dt = run_single_measurement(g, source, bellman_ford)
                bf_times.append(dt)
            bf_mean = float(np.mean(bf_times))
            bf_std = float(np.std(bf_times))
        else:
            bf_mean = None
            bf_std = None
            
        print(f"     |V| = {v:<6} |E| = {e:<7} | Dijkstra Heap: {heap_mean*1000:>8.3f} ms (±{heap_std*1000:.3f})")
        if arr_mean:
            print(f"                            | Dijkstra Arreglo: {arr_mean*1000:>8.3f} ms")
        if bf_mean:
            print(f"                            | Bellman-Ford:    {bf_mean*1000:>8.3f} ms")
            
        # Cálculo del término teórico formal: (V + E) * log2(V)
        term_heap_teorico = (v + e) * np.log2(v)
        term_array_teorico = v ** 2
        term_bf_teorico = v * e
        
        records.append({
            "V": v,
            "E": e,
            "heap_mean_sec": heap_mean,
            "heap_std_sec": heap_std,
            "array_mean_sec": arr_mean,
            "array_std_sec": arr_std,
            "bf_mean_sec": bf_mean,
            "bf_std_sec": bf_std,
            "heap_theoretical_term": term_heap_teorico,
            "array_theoretical_term": term_array_teorico,
            "bf_theoretical_term": term_bf_teorico
        })
        
    df = pd.DataFrame(records)
    
    # Completar extrapolación para graficación comparativa en tamaños grandes
    if df["array_mean_sec"].iloc[2] is not None:
        c_arr = df["array_mean_sec"].iloc[2] / (df["V"].iloc[2] ** 2)
        c_bf = df["bf_mean_sec"].iloc[2] / (df["V"].iloc[2] * df["E"].iloc[2])
        for idx in range(3, len(df)):
            df.loc[idx, "array_mean_sec_extrapolated"] = c_arr * (df.loc[idx, "V"] ** 2)
            df.loc[idx, "bf_mean_sec_extrapolated"] = c_bf * (df.loc[idx, "V"] * df.loc[idx, "E"])
    
    if save_csv:
        os.makedirs(os.path.dirname(save_csv), exist_ok=True)
        df.to_csv(save_csv, index=False)
        print(f"\n[✓] Datos empíricos guardados en: {save_csv}")
        
    return df


def plot_benchmark_results(df: pd.DataFrame, output_dir: str = "docs/figures") -> None:
    """
    Genera las dos figuras científicas requeridas:
    1. Curva Empírica de Dijkstra Heap vs Curva Teórica O((V+E) log V).
    2. Comparativa de Escalabilidad: Dijkstra Heap vs Dijkstra Arreglo vs Bellman-Ford.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # -------------------------------------------------------------
    # Gráfica 1: Dijkstra Heap Empírico vs Teórico
    # -------------------------------------------------------------
    fig1, ax1 = plt.subplots(figsize=(10, 6))
    
    x_nodes = df["V"].values
    y_heap_ms = df["heap_mean_sec"].values * 1000.0
    y_heap_err = df["heap_std_sec"].values * 1000.0
    
    # Ajuste de regresión para la constante C de la cota teórica
    terms = df["heap_theoretical_term"].values
    c_factor = np.sum(y_heap_ms * terms) / np.sum(terms ** 2)
    y_theoretical_ms = c_factor * terms
    
    # Dibujar puntos empíricos con barra de error
    ax1.errorbar(x_nodes, y_heap_ms, yerr=y_heap_err, fmt="o", color="#2980b9",
                 ecolor="#1b4f72", elinewidth=1.8, capsize=5, capthick=1.5,
                 label="Medición Empírica (Media ± Desv. Estándar)", zorder=4)
    
    # Curva teórica ajustada
    x_smooth = np.linspace(100, 10000, 300)
    # Suponiendo E ~ 3.5 V en redes viales
    terms_smooth = (x_smooth + 3.5 * x_smooth) * np.log2(x_smooth)
    y_smooth_ms = c_factor * terms_smooth
    ax1.plot(x_smooth, y_smooth_ms, color="#e74c3c", linestyle="--", linewidth=2.2,
             label=r"Curva Teórica Ajustada $\mathcal{O}((V + E) \log_2 V)$", zorder=3)
    
    ax1.set_title("Escalabilidad de Dijkstra con Min-Heap Binario: Empírico vs Teórico", fontsize=13, fontweight="bold", pad=12)
    ax1.set_xlabel("Número de Vértices (|V|)", fontsize=11)
    ax1.set_ylabel("Tiempo de Ejecución (milisegundos)", fontsize=11)
    ax1.grid(True, linestyle="--", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=10, framealpha=0.95)
    
    # Anotación del coeficiente de determinación R^2
    ss_res = np.sum((y_heap_ms - y_theoretical_ms) ** 2)
    ss_tot = np.sum((y_heap_ms - np.mean(y_heap_ms)) ** 2)
    r2 = 1.0 - (ss_res / ss_tot)
    ax1.text(0.68, 0.15, f"R² de ajuste teórico = {r2:.4f}\nComplejidad: $\\mathcal{{O}}((V+E)\\log V)$",
             transform=ax1.transAxes, fontsize=10,
             bbox=dict(boxstyle="round,pad=0.5", fc="#fdfefe", ec="#bdc3c7", alpha=0.9))
             
    fig1_path = os.path.join(output_dir, "benchmark_dijkstra_heap_vs_teorico.png")
    fig1.savefig(fig1_path, dpi=200, bbox_inches="tight")
    plt.close(fig1)
    print(f"[✓] Gráfica 1 guardada en: {fig1_path}")
    
    # -------------------------------------------------------------
    # Gráfica 2: Comparativa Dijkstra Heap vs Arreglo vs Bellman-Ford
    # -------------------------------------------------------------
    fig2, ax2 = plt.subplots(figsize=(11, 7))
    
    # Filtrar tamaños medidos directamente (hasta 1000)
    df_medidos = df[df["array_mean_sec"].notnull()]
    x_sub = df_medidos["V"].values
    
    ax2.plot(x_nodes, y_heap_ms, marker="o", color="#27ae60", linewidth=2.5, markersize=7,
             label=r"Dijkstra Heap $\mathcal{O}((V+E)\log V)$ [Óptimo]")
             
    ax2.plot(x_sub, df_medidos["array_mean_sec"].values * 1000.0, marker="s", color="#f39c12", linewidth=2.2, markersize=7,
             label=r"Dijkstra Arreglo $\mathcal{O}(V^2)$ [Medido hasta N=1000]")
             
    ax2.plot(x_sub, df_medidos["bf_mean_sec"].values * 1000.0, marker="^", color="#c0392b", linewidth=2.2, markersize=7,
             label=r"Bellman-Ford $\mathcal{O}(V \cdot E)$ [Medido hasta N=1000]")
             
    # Trazar proyecciones de Arreglo y Bellman-Ford con línea punteada para ilustrar la asíntota
    if "array_mean_sec_extrapolated" in df.columns:
        x_all = df["V"].values
        y_arr_proj = np.copy(df["array_mean_sec"].values * 1000.0)
        y_bf_proj = np.copy(df["bf_mean_sec"].values * 1000.0)
        for i in range(len(x_all)):
            if np.isnan(y_arr_proj[i]):
                y_arr_proj[i] = df["array_mean_sec_extrapolated"].iloc[i] * 1000.0
                y_bf_proj[i] = df["bf_mean_sec_extrapolated"].iloc[i] * 1000.0
                
        ax2.plot(x_all[2:], y_arr_proj[2:], linestyle=":", color="#f39c12", linewidth=1.8,
                 label=r"Proyección asintótica $\mathcal{O}(V^2)$")
        ax2.plot(x_all[2:], y_bf_proj[2:], linestyle=":", color="#c0392b", linewidth=1.8,
                 label=r"Proyección asintótica $\mathcal{O}(V \cdot E)$")

    ax2.set_yscale("log")
    ax2.set_title("Comparativa de Escalabilidad Algorítmica (Escala Logarítmica)", fontsize=13, fontweight="bold", pad=12)
    ax2.set_xlabel("Número de Vértices (|V|)", fontsize=11)
    ax2.set_ylabel("Tiempo de Ejecución (ms) [Escala Log]", fontsize=11)
    ax2.grid(True, which="both", linestyle="--", alpha=0.5)
    ax2.legend(loc="upper left", fontsize=9.5, framealpha=0.95)
    
    fig2_path = os.path.join(output_dir, "benchmark_comparativa_algoritmos.png")
    fig2.savefig(fig2_path, dpi=200, bbox_inches="tight")
    plt.close(fig2)
    print(f"[✓] Gráfica 2 guardada en: {fig2_path}")


if __name__ == "__main__":
    df_results = run_benchmark_suite(sizes=[100, 500, 1000, 5000, 10000], repetitions=5)
    plot_benchmark_results(df_results)
