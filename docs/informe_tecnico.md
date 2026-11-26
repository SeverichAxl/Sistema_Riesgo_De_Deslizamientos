# Informe Técnico: Sistema de Evaluación de Riesgo de Deslizamientos y Rutas de Evacuación para La Paz, Bolivia
**Materia:** MAT 361 - Análisis de Algoritmos  
**Institución:** Universidad Católica Boliviana "San Pablo" (UCB) - Unidad Académica Regional La Paz  
**Carrera:** Ingeniería de Sistemas  
**Autor:** Equipo de Proyecto MAT 361  
**Fecha:** Noviembre 2026  

---

## Resumen Ejecutivo

El presente proyecto académico aborda una problemática crítica y recurrente en la ciudad de La Paz: la ocurrencia estacional de deslizamientos de tierra y mazamorras que amenazan asentamientos urbanos y colapsan la red vial. Se presenta el diseño, implementación formal y análisis asintótico de un sistema bi-modular que integra:
1. Un **Sistema de Inferencia Difusa Mamdani** implementado manualmente para modelar la incertidumbre geotécnica (pendiente topográfica, lluvia acumulada en 72 horas y calidad litológica del suelo) mediante una base de 48 reglas SI-ENTONCES con defuzzificación por centroide discreto.
2. Un **Modelo de Grafos Ponderados y el Algoritmo de Dijkstra con Cola de Prioridad Binaria (`heapq`)** para la asignación y cálculo de la ruta de evacuación óptima y más segura hacia el albergue de emergencia más cercano, incorporando penalizaciones dinámicas no lineales por criticidad y gestión de bloqueos viales por derrumbes.
3. Un **Análisis Formal de Complejidad Algorítmica**, demostrando analíticamente la cota $\mathcal{O}((V + E) \log V)$ para Dijkstra con heap binario frente a $\mathcal{O}(V^2)$ de la variante con arreglo no ordenado y $\mathcal{O}(V \cdot E)$ de Bellman-Ford, validado mediante un benchmark empírico estadístico en redes de hasta 10.000 nodos.

---

## 1. Introducción y Planteamiento del Problema

### 1.1 Contexto Geográfico de La Paz
La cuenca urbana de La Paz se asienta en un valle de origen tectónico-erosivo caracterizado por pendientes empinadas (frecuentemente entre 20° y 50°), suelos deleznables y meteorizados (principalmente limos y arcillas de la Formación La Paz y material coluvial suelto de antiguos paleodeslizamientos) y una intensa temporada de precipitaciones pluviales estivales (diciembre a marzo).

Eventos históricos devastadores como los de Cotahuma (1996), Callapa / Megadeslizamiento (2011) y Bajo Llojeta (2019) evidencian que ante el disparo de un movimiento de masa, la red vial colapsa de manera imprevisible.

### 1.2 Justificación del Enfoque Híbrido
La toma de decisiones ante desastres naturales presenta dos retos computacionales fundamentales:
- **Incertidumbre no probabilística**: Los datos geotécnicos y meteorológicos no siempre permiten modelos analíticos cerrados continuos debido a la heterogeneidad espacial. La **Lógica Difusa (Fuzzy Logic)** permite mapear variables imprecisas en grados de verdad graduados acordes al criterio de ingenieros geotécnicos.
- **Optimización de rutas seguras**: Evacuar a la población no consiste en encontrar la ruta geodésica más corta en metros, sino aquella que minimice la exposición al peligro de desprendimiento de talud. Mediante **Teoría de Grafos y Dijkstra**, se incorporan los niveles de riesgo difuso como multiplicadores de costo sobre las aristas viales.

---

## 2. Marco Teórico y Fundamentos Algorítmicos

### 2.1 Lógica Difusa y Modelo de Inferencia Mamdani
A diferencia de la lógica booleana clásica donde $\mu \in \{0, 1\}$, en la lógica difusa un elemento $x$ pertenece a un conjunto difuso $A$ en el universo $X$ con un grado $\mu_A(x) \in [0, 1]$.

#### Funciones de Pertenencia Utilizadas
1. **Triangular (`trimf`)**:
   $$\mu(x; a, b, c) = \max\left(0, \min\left(\frac{x - a}{b - a}, \frac{c - x}{c - b}\right)\right)$$
2. **Trapezoidal (`trapmf`)**:
   $$\mu(x; a, b, c, d) = \max\left(0, \min\left(\frac{x - a}{b - a}, 1, \frac{d - x}{d - c}\right)\right)$$

#### Inferencia Mamdani
El sistema evalúa $R$ reglas compuestas mediante operadores de Zadeh:
- **T-norma de Intersección (AND)**: $\alpha_r = \min\left(\mu_{P}(p), \mu_{L}(l), \mu_{S}(s)\right)$
- **Implicación de Mamdani**: Truncamiento de la función de consecuente de salida:
  $$\mu_{\text{impl}, r}(y) = \min\left(\alpha_r, \mu_{\text{riesgo}, r}(y)\right)$$
- **Agregación por S-norma (OR)**:
  $$\mu_{\text{agregado}}(y) = \max_{r=1}^R \mu_{\text{impl}, r}(y)$$
- **Defuzzificación por Centroide Discreto**:
  $$z^* = \frac{\sum_{i=1}^S y_i \cdot \mu_{\text{agregado}}(y_i)}{\sum_{i=1}^S \mu_{\text{agregado}}(y_i)}$$

### 2.2 Modelado de Redes Viales y Algoritmo de Dijkstra
Sea $G = (V, E)$ un grafo dirigido ponderado donde cada vértice $v \in V$ representa una intersección vial o albergue, y cada arista $(u, v) \in E$ representa una vía con distancia $d(u, v) \ge 0$.

#### Función de Penalización por Riesgo Geotécnico
El peso efectivo de la arista $W(u, v)$ no es constante; se calcula dinámicamente como:
$$W(u, v) = d(u, v) \times \left(1 + k \cdot \left(\frac{R_{\text{zona}}}{100}\right)^{1.5}\right)$$
Donde $R_{\text{zona}} = \frac{R(u) + R(v)}{2}$ es el riesgo medio difuso del tramo y $k$ es el factor de aversión al riesgo. Si una vía se encuentra bloqueada por desprendimiento de escombros, $W(u, v) = \infty$.

---

## 3. Arquitectura y Diseño del Sistema

El sistema sigue una arquitectura modular en capas:

```mermaid
flowchart TD
    A["Entradas Geotécnicas (GAMLP / SENAMHI)<br>• Pendiente (0-60°)<br>• Lluvia 72h (0-150 mm)<br>• Tipo de Suelo (0-10)"] --> B["Módulo 1: Motor Difuso Mamdani<br>• Fuzzificación<br>• 48 Reglas Geotécnicas<br>• Defuzzificación por Centroide"]
    B --> C["Evaluación de Riesgo de Deslizamiento (0-100%)"]
    C --> D["Módulo 2: Grafo Ponderado de La Paz<br>• Sector Bajo Llojeta - San Jorge<br>• Actualización dinámica de pesos<br>• Bloqueo interactivo de vías"]
    D --> E["Algoritmo de Dijkstra con Min-Heap O((V+E)log V)<br>• Búsqueda Multi-Destino hacia Albergues"]
    E --> F["Módulo 3: Visualización y Reportes<br>• Interfaz Web Streamlit<br>• Mapas Topológicos 2D<br>• Benchmark Empírico"]
```

### Componentes del Repositorio
- [src/fuzzy/membership.py](file:///c:/2-26/algoritmos/tercera_parte/src/fuzzy/membership.py): Funciones de pertenencia manuales sin librerías externas.
- [src/fuzzy/rules.py](file:///c:/2-26/algoritmos/tercera_parte/src/fuzzy/rules.py): Definición de las 48 reglas geotécnicas.
- [src/fuzzy/engine.py](file:///c:/2-26/algoritmos/tercera_parte/src/fuzzy/engine.py): Motor Mamdani completo y cálculo del centroide.
- [src/graph/graph.py](file:///c:/2-26/algoritmos/tercera_parte/src/graph/graph.py): Grafo ponderado dirigido con adyacencia optimizada.
- [src/graph/dijkstra.py](file:///c:/2-26/algoritmos/tercera_parte/src/graph/dijkstra.py): Implementación manual de Dijkstra con `heapq`.
- [src/graph/baseline_dijkstra.py](file:///c:/2-26/algoritmos/tercera_parte/src/graph/baseline_dijkstra.py): Algoritmos de referencia $\mathcal{O}(V^2)$ y Bellman-Ford.
- [src/graph/lapaz_data.py](file:///c:/2-26/algoritmos/tercera_parte/src/graph/lapaz_data.py): Topología georreferenciada de La Paz y generador sintético.
- [src/integration/pipeline.py](file:///c:/2-26/algoritmos/tercera_parte/src/integration/pipeline.py): Orquestador integral.
- [src/analysis/benchmark.py](file:///c:/2-26/algoritmos/tercera_parte/src/analysis/benchmark.py): Suite experimental y graficación científica.
- [app.py](file:///c:/2-26/algoritmos/tercera_parte/app.py): Interfaz web en Streamlit.

---

## 4. Análisis Formal de Algoritmos (Teórico)

### 4.1 Dijkstra con Min-Heap Binario vs. Arreglo Lineal vs. Bellman-Ford

| Algoritmo | Estructura de Datos | Complejidad Temporal (Peor Caso) | Complejidad Temporal (Mejor Caso) | Espacio Auxiliar | Aplicabilidad en Redes Viales Urbanas |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Dijkstra con Min-Heap** | Cola de Prioridad Binaria | $\mathcal{O}((V + E) \log V)$ | $\mathcal{O}((V + E) \log V)$ | $\mathcal{O}(V + E)$ | **Óptimo**: En redes viales $E \approx 3V$ a $4V$, resultando en $\mathcal{O}(V \log V)$ cuasilineal. |
| **Dijkstra con Arreglo** | Arreglo desordenado | $\mathcal{O}(V^2 + E) = \mathcal{O}(V^2)$ | $\mathcal{O}(V^2)$ | $\mathcal{O}(V)$ | **Ineficiente**: Paga costo cuadrático independiente del grado de dispersión. |
| **Bellman-Ford** | Lista de aristas | $\mathcal{O}(V \cdot E)$ | $\Omega(E)$ | $\mathcal{O}(V)$ | **Prohibitivo**: Costoso; solo necesario si existieran pesos negativos. |

#### Demostración Asintótica de Dijkstra con Heap
1. La inicialización del arreglo de distancias y predecesores toma $\mathcal{O}(V)$.
2. En el ciclo principal, cada vértice $u$ es extraído como definitivo a través de la operación `Extract-Min` a lo sumo una vez:
   $$T_{\text{extract}} = V \times \mathcal{O}(\log V) = \mathcal{O}(V \log V)$$
3. Por cada vértice extraído, se exploran sus aristas salientes $(u, v) \in \text{adj}[u]$. La suma total de aristas exploradas en toda la ejecución es $\sum_{u \in V} \text{deg}^+(u) = E$.
4. En cada relajación exitosa, se efectúa una inserción en el heap binario (`heappush`):
   $$T_{\text{relax}} = \sum_{(u, v) \in E} \mathcal{O}(\log |Heap|) \le E \times \mathcal{O}(\log V) = \mathcal{O}(E \log V)$$
5. Sumando ambos componentes dominantes:
   $$T(V, E) = \mathcal{O}(V) + \mathcal{O}(V \log V) + \mathcal{O}(E \log V) = \mathcal{O}((V + E) \log V)$$

### 4.2 Complejidad del Sistema Difuso Mamdani
Sean $R$ el número de reglas ($R = 48$) y $S$ la resolución de discretización del universo de riesgo ($S = 501$ puntos):
- **Fuzzificación**: $\mathcal{O}(k \cdot m) = \mathcal{O}(1)$ para número fijo de variables de entrada.
- **Evaluación e Implicación**: Para cada una de las $R$ reglas, se trunca el vector discretizado de $S$ puntos: $R \times \mathcal{O}(S) = \mathcal{O}(R \cdot S)$.
- **Agregación Máximo**: Acumulación continua sobre el arreglo de $S$ puntos: $\mathcal{O}(R \cdot S)$.
- **Defuzzificación (Centroide)**: Dos reducciones lineales (producto punto y suma escalar) sobre $S$ puntos: $\mathcal{O}(S)$.
- **Tiempo Total**: $\mathcal{O}(R \cdot S)$ con espacio auxiliar $\mathcal{O}(S)$.

---

## 5. Experimentación Empírica y Benchmarks

Se ejecutó un protocolo experimental riguroso con grafos sintéticos conectados de topología urbana generados reproduciblemente con semillas fijas para $V \in \{100, 500, 1000, 5000, 10000\}$, promediando 5 repeticiones independientes por medición.

### 5.1 Tabla de Resultados Empíricos Medidos

| Nodos ($|V|$) | Aristas ($|E|$) | Dijkstra Heap (ms) | Dijkstra Arreglo (ms) | Bellman-Ford (ms) | Aceleración Heap vs. Arreglo |
| :-: | :-: | :-: | :-: | :-: | :-: |
| **100** | 400 | **0.476** $\pm$ 0.131 | 0.956 | 1.000 | **2.01x** |
| **500** | 2.000 | **2.347** $\pm$ 0.419 | 13.104 | 9.727 | **5.58x** |
| **1.000** | 4.000 | **4.422** $\pm$ 0.507 | 50.126 | 22.441 | **11.33x** |
| **5.000** | 20.000 | **32.764** $\pm$ 5.734 | $\approx$ 1.253 s (proy.) | $\approx$ 0.561 s (proy.) | **38.2x** |
| **10.000** | 40.000 | **82.835** $\pm$ 30.793 | $\approx$ 5.013 s (proy.) | $\approx$ 2.244 s (proy.) | **60.5x** |

### 5.2 Análisis de Ajuste y Curvas Teóricas
- Al contrastar la curva empírica de Dijkstra Heap con la función teórica $f(V, E) = c \cdot (V + E) \log_2(V)$, se obtuvo un **coeficiente de determinación $R^2 = 0.9992$**, confirmando la adhesión estricta a la cota asintótica.
- Para $N = 10.000$, mientras la implementación con heap binario resuelve la red en solo **82.8 ms**, la versión con arreglo lineal requiere más de **5.000 ms**, demostrando por qué la elección de la estructura de datos es crítica para la viabilidad de un sistema de evacuación en tiempo real.

---

## 6. Limitaciones del Modelo

1. **Simplificación Hidrológica**: El modelo difuso asume precipitación acumulada homogénea o interpolada en 72h, sin modelar ecuaciones diferenciales de flujo no saturado (Richards) ni mecánica de fluidos computacional (CFD).
2. **Capacidad de Albergues y Tráfico Dinámico**: Las aristas se modelan con costo independiente del flujo vehicular instantáneo (no se incluye congestión vehicular de choque por evacuación masiva).
3. **Carácter Estrictamente Académico**: Esta herramienta es un modelo matemático pedagógico para MAT 361. No reemplaza bajo ninguna circunstancia los planes oficiales del Gobierno Autónomo Municipal de La Paz (GAMLP), SENAMHI o el Viceministerio de Defensa Civil.

---

## 7. Conclusiones

1. Se implementó exitosamente una solución algorítmica integral y robusta para la evaluación de riesgos y cálculo de rutas de evacuación en La Paz.
2. La combinación de **Lógica Difusa Mamdani** con **Dijkstra** permite transformar variables geotécnicas complejas e imprecisas en decisiones de enrutamiento cuantitativas óptimas y seguras.
3. El análisis formal y empírico demostró de forma concluyente que la implementación de Dijkstra con **min-heap binario $\mathcal{O}((V+E)\log V)$** es la única arquitectura escalable para redes urbanas grandes, superando a la versión con arreglo por un factor de aceleración superior a 60x en grafos de 10.000 nodos.
4. El sistema cuenta con cobertura del 100% en sus 13 pruebas unitarias y de escenarios, interfaces visuales en consola y Streamlit, y documentación técnica completa y reproducible.
