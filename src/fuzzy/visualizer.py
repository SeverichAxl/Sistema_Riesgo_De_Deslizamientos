"""
Visualizador de funciones de pertenencia y superficie de control difusa 3D.
Genera figuras para el informe técnico y componentes reutilizables en Streamlit.
"""
import os
from typing import Optional, Tuple
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np

from src.fuzzy.rules import UNIVERSOS, MEMBERSHIP_PARAMS
from src.fuzzy.membership import trimf, trapmf
from src.fuzzy.engine import MamdaniFuzzyEngine


def plot_membership_functions(save_path: Optional[str] = None) -> plt.Figure:
    """
    Genera un panel de 4 subgráficos con las funciones de pertenencia de todas las variables.
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Sistema Difuso Mamdani: Funciones de Pertenencia (Riesgo de Deslizamientos)", fontsize=14, fontweight="bold")
    
    colores = {
        "baja": "#2ecc71", "media": "#f1c40f", "alta": "#e67e22", "muy_alta": "#e74c3c",
        "escasa": "#3498db", "moderada": "#9b59b6", "intensa": "#e67e22", "extrema": "#c0392b",
        "estable": "#27ae60", "intermedio": "#d35400", "inestable": "#8e44ad",
        "bajo": "#2ecc71", "medio": "#f39c12", "alto": "#e67e22", "critico": "#c0392b"
    }
    
    titulos = {
        "pendiente": "Pendiente del Terreno (°)",
        "lluvia": "Lluvia Acumulada 72h (mm)",
        "suelo": "Susceptibilidad del Suelo (0-10)",
        "riesgo": "Nivel de Riesgo Resultante (0-100)"
    }
    
    orden = [("pendiente", axes[0, 0]), ("lluvia", axes[0, 1]), ("suelo", axes[1, 0]), ("riesgo", axes[1, 1])]
    
    for var_name, ax in orden:
        min_v, max_v, pts = UNIVERSOS[var_name]
        x = np.linspace(min_v, max_v, pts)
        
        for term, (mf_type, params) in MEMBERSHIP_PARAMS[var_name].items():
            if mf_type == "trimf":
                y = trimf(x, params)
            else:
                y = trapmf(x, params)
            color = colores.get(term, "#333333")
            ax.plot(x, y, label=f"{term}", color=color, linewidth=2.2)
            ax.fill_between(x, y, alpha=0.12, color=color)
            
        ax.set_title(titulos[var_name], fontweight="semibold")
        ax.set_xlabel("Valor en el Universo de Discurso")
        ax.set_ylabel("Grado de Pertenencia (μ)")
        ax.set_ylim(-0.05, 1.05)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(loc="upper right", framealpha=0.9)
        
    plt.tight_layout()
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=200, bbox_inches="tight")
    return fig


def plot_control_surface(suelo_fijo: float = 6.0, resolucion: int = 25, save_path: Optional[str] = None) -> plt.Figure:
    """
    Genera la superficie de control 3D (Pendiente vs Lluvia -> Riesgo) para un valor fijo de suelo.
    """
    engine = MamdaniFuzzyEngine(resolucion_riesgo=301)
    
    pendientes = np.linspace(0.0, 60.0, resolucion)
    lluvias = np.linspace(0.0, 150.0, resolucion)
    P, L = np.meshgrid(pendientes, lluvias)
    R = np.zeros_like(P)
    
    for i in range(P.shape[0]):
        for j in range(P.shape[1]):
            R[i, j] = engine.compute_risk(P[i, j], L[i, j], suelo_fijo)
            
    fig = plt.figure(figsize=(12, 8))
    ax = fig.add_subplot(111, projection="3d")
    
    surf = ax.plot_surface(P, L, R, cmap="coolwarm", edgecolor="none", alpha=0.88, antialiased=True)
    ax.set_title(f"Superficie de Inferencia Difusa (Mamdani)\nPendiente vs Lluvia vs Riesgo (Suelo = {suelo_fijo})", 
                 fontsize=13, fontweight="bold", pad=15)
    ax.set_xlabel("Pendiente (°)", labelpad=10)
    ax.set_ylabel("Lluvia 72h (mm)", labelpad=10)
    ax.set_zlabel("Riesgo (0-100)", labelpad=10)
    ax.view_init(elev=28, azim=225)
    
    cbar = fig.colorbar(surf, ax=ax, shrink=0.55, aspect=12, pad=0.1)
    cbar.set_label("Nivel de Riesgo Calculado", rotation=270, labelpad=15)
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=200, bbox_inches="tight")
    return fig
