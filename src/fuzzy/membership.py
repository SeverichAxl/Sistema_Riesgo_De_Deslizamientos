"""
Módulo de Funciones de Pertenencia Difusas (Membership Functions).
Implementación matemática pura sin dependencias de cajas negras externas.
"""
from typing import Union, Sequence
import numpy as np


def trimf(x: Union[float, np.ndarray], params: Sequence[float]) -> Union[float, np.ndarray]:
    """
    Función de pertenencia triangular.
    
    Parámetros:
        x: Valor escalar o arreglo NumPy donde se evalúa la función.
        params: Tupla o lista (a, b, c) donde:
                a: límite inferior (pertenencia 0)
                b: vértice o cúspide (pertenencia 1)
                c: límite superior (pertenencia 0)
                Se asume a <= b <= c.
                
    Retorna:
        Grado de pertenencia mu(x) en el intervalo [0, 1].
    """
    a, b, c = float(params[0]), float(params[1]), float(params[2])
    assert a <= b <= c, f"Parámetros inválidos para trimf: a={a}, b={b}, c={c}"
    
    is_scalar = np.isscalar(x)
    x_arr = np.asarray(x, dtype=float)
    y = np.zeros_like(x_arr)
    
    # Rampa ascendente: a <= x <= b
    if a != b:
        idx1 = (x_arr >= a) & (x_arr <= b)
        y[idx1] = (x_arr[idx1] - a) / (b - a)
    else:
        # Singularidad: borde vertical izquierdo
        y[x_arr == b] = 1.0
        
    # Rampa descendente: b < x <= c
    if b != c:
        idx2 = (x_arr > b) & (x_arr <= c)
        y[idx2] = (c - x_arr[idx2]) / (c - b)
    else:
        # Singularidad: borde vertical derecho
        y[x_arr == b] = 1.0
        
    y = np.clip(y, 0.0, 1.0)
    return float(y.item()) if is_scalar else y


def trapmf(x: Union[float, np.ndarray], params: Sequence[float]) -> Union[float, np.ndarray]:
    """
    Función de pertenencia trapezoidal.
    
    Parámetros:
        x: Valor escalar o arreglo NumPy donde se evalúa la función.
        params: Tupla o lista (a, b, c, d) donde:
                a: inicio de la rampa ascendente (pertenencia 0)
                b: inicio de la meseta (pertenencia 1)
                c: fin de la meseta (pertenencia 1)
                d: fin de la rampa descendente (pertenencia 0)
                Se asume a <= b <= c <= d.
                
    Retorna:
        Grado de pertenencia mu(x) en el intervalo [0, 1].
    """
    a, b, c, d = float(params[0]), float(params[1]), float(params[2]), float(params[3])
    assert a <= b <= c <= d, f"Parámetros inválidos para trapmf: a={a}, b={b}, c={c}, d={d}"
    
    is_scalar = np.isscalar(x)
    x_arr = np.asarray(x, dtype=float)
    y = np.zeros_like(x_arr)
    
    # Rampa ascendente: a <= x < b
    if a != b:
        idx1 = (x_arr >= a) & (x_arr < b)
        y[idx1] = (x_arr[idx1] - a) / (b - a)
    else:
        y[x_arr == a] = 1.0
        
    # Meseta superior: b <= x <= c
    idx2 = (x_arr >= b) & (x_arr <= c)
    y[idx2] = 1.0
    
    # Rampa descendente: c < x <= d
    if c != d:
        idx3 = (x_arr > c) & (x_arr <= d)
        y[idx3] = (d - x_arr[idx3]) / (d - c)
    else:
        y[x_arr == c] = 1.0
        
    y = np.clip(y, 0.0, 1.0)
    return float(y.item()) if is_scalar else y
