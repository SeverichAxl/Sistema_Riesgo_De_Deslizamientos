"""
Módulo de Lógica Difusa Mamdani.
Exportación limpia de clases y utilidades.
"""
from src.fuzzy.membership import trimf, trapmf
from src.fuzzy.rules import REGLAS_GEOTECNICAS, FuzzyRule, UNIVERSOS, MEMBERSHIP_PARAMS
from src.fuzzy.engine import MamdaniFuzzyEngine
from src.fuzzy.visualizer import plot_membership_functions, plot_control_surface

__all__ = [
    "trimf",
    "trapmf",
    "REGLAS_GEOTECNICAS",
    "FuzzyRule",
    "UNIVERSOS",
    "MEMBERSHIP_PARAMS",
    "MamdaniFuzzyEngine",
    "plot_membership_functions",
    "plot_control_surface"
]
