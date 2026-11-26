"""
Marco Teórico y Demostraciones Formales de Complejidad Algorítmica.
Módulo 4: Análisis de Algoritmos (MAT 361 - UCB).
"""
from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class ComplexityProfile:
    nombre: str
    tiempo_peor: str
    tiempo_mejor: str
    tiempo_promedio: str
    espacio_auxiliar: str
    descripcion_formal: str


PERFILES_COMPLEJIDAD: Dict[str, ComplexityProfile] = {
    "dijkstra_heap": ComplexityProfile(
        nombre="Dijkstra con Min-Heap Binario",
        tiempo_peor="O((V + E) * log(V))",
        tiempo_mejor="O((V + E) * log(V))",
        tiempo_promedio="Theta((V + E) * log(V))",
        espacio_auxiliar="O(V + E)",
        descripcion_formal=(
            "Demostración formal:\n"
            "1. Inicialización de distancias y heap: O(V) tiempo y espacio.\n"
            "2. En el bucle principal, cada vértice es extraído del heap a lo sumo una vez como definitivo (Extract-Min): "
            "V * O(log V) = O(V log V).\n"
            "3. Cada arista (u, v) in E es examinada durante la relajación de sus vecinos salientes. En el peor caso, "
            "cada relajación exitosa inserta un par (dist, v) en el heap binario (lazy decrease-key): E * O(log |Heap|) <= E * O(log V).\n"
            "4. Sumando ambos componentes: T(V, E) = O(V log V + E log V) = O((V + E) log V).\n"
            "En grafos dispersos (sparse graphs) como las redes viales urbanas donde E = O(V), "
            "la complejidad resulta en O(V log V), siendo cuasilineal y altamente escalable."
        )
    ),
    "dijkstra_array": ComplexityProfile(
        nombre="Dijkstra Clásico con Arreglo Lineal",
        tiempo_peor="O(V^2 + E) = O(V^2)",
        tiempo_mejor="O(V^2)",
        tiempo_promedio="Theta(V^2)",
        espacio_auxiliar="O(V)",
        descripcion_formal=(
            "Demostración formal:\n"
            "1. La búsqueda del vértice no visitado con distancia mínima se realiza mediante un barrido lineal "
            "sobre el arreglo de tamaño |V|: en la iteración k toma O(V - k) comparaciones.\n"
            "2. El número total de búsquedas lineales es V, lo que resulta en: sum_{k=1}^V O(k) = O(V^2).\n"
            "3. La relajación de aristas a través de la lista de adyacencia totaliza O(E) inspecciones en total.\n"
            "4. Tiempo total: T(V, E) = O(V^2 + E). Para grafos donde E < V^2, domina el término cuadrático O(V^2).\n"
            "En redes viales dispersas (E ~ 3V a 4V), esta variante es ineficiente al pagar el costo cuadrático "
            "incluso cuando la conectividad es baja."
        )
    ),
    "bellman_ford": ComplexityProfile(
        nombre="Algoritmo de Bellman-Ford",
        tiempo_peor="O(V * E)",
        tiempo_mejor="Omega(E)",
        tiempo_promedio="Theta(V * E)",
        espacio_auxiliar="O(V)",
        descripcion_formal=(
            "Demostración formal:\n"
            "1. Realiza |V| - 1 pasadas sobre el conjunto completo de aristas E.\n"
            "2. En cada pasada se intenta relajar cada arista (u, v) in E, lo cual toma O(1) tiempo por arista.\n"
            "3. En el peor caso (grafo lineal donde el origen está en un extremo y el orden de evaluación es inverso), "
            "se requieren las V - 1 pasadas completas: (V - 1) * E = O(V * E).\n"
            "4. En el mejor caso (con bandera de parada temprana cuando ninguna arista se relaja), requiere 1 pasada: Omega(E).\n"
            "Permite pesos negativos, pero su costo computacional O(V * E) lo vuelve prohibitivo para redes grandes."
        )
    ),
    "inferencia_mamdani": ComplexityProfile(
        nombre="Sistema de Inferencia Difusa Mamdani",
        tiempo_peor="O(R * S)",
        tiempo_mejor="O(R * S)",
        tiempo_promedio="Theta(R * S)",
        espacio_auxiliar="O(S)",
        descripcion_formal=(
            "Demostración formal:\n"
            "Sean R el número de reglas en la base de conocimiento y S el número de puntos de discretización del universo de salida.\n"
            "1. Fuzzificación: Para k variables de entrada con m términos lingüísticos cada una, se evalúan "
            "k * m funciones de pertenencia continuas en tiempo constante: O(k * m) = O(1).\n"
            "2. Evaluación de antecedentes: Cada regla evalúa la T-norma Min entre sus k antecedentes: R * O(k) = O(R).\n"
            "3. Implicación y Agregación: Por cada regla con fuerza de disparo alpha > 0, se aplica el truncamiento "
            "min(alpha, mu_consecuente(y)) sobre los S puntos discretizados, y se acumula mediante la S-norma max: R * O(S) = O(R * S).\n"
            "4. Defuzzificación por Centroide: Calcula la suma discreta sum(y * mu(y)) / sum(mu(y)) sobre S puntos: O(S).\n"
            "Tiempo total: T(R, S) = O(1) + O(R) + O(R * S) + O(S) = O(R * S).\n"
            "Espacio auxiliar: O(S) para almacenar el vector discretizado de pertenencia agregada."
        )
    )
}
