# Sistema de Evaluación de Riesgo de Deslizamientos y Rutas de Evacuación (La Paz, Bolivia)
**Materia:** MAT 361 - Análisis de Algoritmos  
**Institución:** Universidad Católica Boliviana "San Pablo" (UCB) - Carrera de Ingeniería de Sistemas  
**Algoritmos Centrales:** Lógica Difusa Mamdani & Algoritmo de Dijkstra con Cola de Prioridad Binaria (`heapq`)  

---

## 🚀 Instrucciones de Despliegue y Ejecución

Los comandos de despliegue y puesta en marcha del proyecto se ejecutan desde la terminal en el directorio raíz:

### 1. Clonar / Acceder al Proyecto
```bash
cd c:\2-26\algoritmos\tercera_parte
```

### 2. Instalar Dependencias del Sistema
```bash
py -m pip install -r requirements.txt
```

### 3. Ejecutar la Suite Completa de Pruebas Automatizadas (pytest)
```bash
py -m pytest -v
```

### 4. Ejecutar el Benchmark Empírico de Complejidad Algorítmica (100 a 10.000 nodos)
```bash
py -m src.analysis.benchmark
```

### 5. Desplegar la Aplicación Web Interactiva (Streamlit)
```bash
py -m streamlit run app.py
```
*Se abrirá automáticamente en su navegador web en `http://localhost:8501`.*

### 6. Ejecutar en Modo Consola / Script Autónomo de Demostración
```bash
py main.py
```

---

## 📁 Estructura del Proyecto

```text
tercera_parte/
├── README.md                          # Este archivo: instrucciones y comandos de despliegue
├── requirements.txt                   # Dependencias fijadas (NumPy, Pandas, Matplotlib, Streamlit, etc.)
├── app.py                             # Aplicación interactiva Streamlit (Mapas, Diagnóstico, Comparador)
├── main.py                            # Script autónomo de terminal para demostración rápida de extremo a extremo
├── src/
│   ├── __init__.py
│   ├── fuzzy/                         # MÓDULO 1: LÓGICA DIFUSA (MAMDANI)
│   │   ├── __init__.py
│   │   ├── membership.py              # Funciones trimf y trapmf manuales en NumPy
│   │   ├── rules.py                   # 48 reglas geotécnicas justificadas y universos de discurso
│   │   ├── engine.py                  # Inferencia Mamdani pura: T-norma mín, agregación máx, defuzzificación centroide
│   │   └── visualizer.py              # Generación de gráficos de pertenencia y superficie 3D
│   ├── graph/                         # MÓDULO 2: MODELADO DE GRAFOS Y DIJKSTRA
│   │   ├── __init__.py
│   │   ├── graph.py                   # Estructura del grafo ponderado y gestión de bloqueos por derrumbe
│   │   ├── dijkstra.py                # Dijkstra manual con min-heap binario O((V+E) log V) y multi-destino
│   │   ├── baseline_dijkstra.py       # Dijkstra ingenuo O(V^2) con arreglo y Bellman-Ford O(VE) para contraste
│   │   └── lapaz_data.py              # Red topológica de Bajo Llojeta - Sopocachi y generador sintético escalable
│   ├── integration/                   # MÓDULO 3: INTEGRACIÓN Y ENRUTAMIENTO SEGURO
│   │   ├── __init__.py
│   │   ├── pipeline.py                # Pipeline ambiental -> Mamdani -> Penalización dinámica de pesos -> Rutas
│   │   └── visualizer.py              # Renderizado de mapa 2D del grafo de La Paz con colores y rutas
│   └── analysis/                      # MÓDULO 4: ANÁLISIS DE ALGORITMOS Y BENCHMARK
│       ├── __init__.py
│       ├── complexity.py              # Demostraciones teóricas formales y perfiles de complejidad
│       └── benchmark.py               # Protocolo empírico automatizado, medición de tiempos y curvas teóricas
├── tests/                             # BATERÍA DE PRUEBAS AUTOMATIZADAS (13 TESTS)
│   ├── __init__.py
│   ├── test_fuzzy.py                  # Pruebas de pertenencia, monotonicidad y centroide Mamdani
│   ├── test_dijkstra.py               # Pruebas de Dijkstra manual vs NetworkX, bloqueos y multi-destino
│   └── test_scenarios.py              # 5 escenarios requeridos (lluvia baja, moderada, extrema, bloqueo, aislamiento)
└── docs/                              # ENTREGABLES ACADÉMICOS FORMALES
    ├── informe_tecnico.md             # Informe técnico completo en formato paper académico
    ├── tabla_reglas_geotecnicas.md    # Fundamentación y tabla completa de las 48 reglas geotécnicas
    ├── casos_de_prueba.md             # Matriz de 5 casos de prueba con entradas, salidas esperadas vs obtenidas
    ├── guion_defensa_5_min.md         # Guion estructurado minuto a minuto para la defensa oral (5-7 min)
    ├── benchmark_results.csv          # Datos brutos de tiempos medidos en el benchmark
    └── figures/                       # Figuras científicas y mapas generados
        ├── membership_functions.png
        ├── control_surface.png
        ├── mapa_evacuacion_demostracion.png
        ├── benchmark_dijkstra_heap_vs_teorico.png
        └── benchmark_comparativa_algoritmos.png
```

---

## 🧠 Aspectos Clave de la Implementación

1. **Implementación Transparente sin Cajas Negras**: Todo el motor difuso (`trimf`, `trapmf`, corte de Mamdani, agregación y centroide) y el algoritmo de Dijkstra fueron codificados desde cero con base matemática y algorítmica pura. `NetworkX` se emplea exclusivamente en los tests unitarios como oráculo de validación cruzada.
2. **Penalización Dinámica No Lineal**: Las aristas viales sufren una penalización de costo proporcional al nivel de riesgo difuso de las laderas que atraviesan ($W = \text{dist} \times (1 + k \cdot (R/100)^{1.5})$), obligando al algoritmo a evitar vías peligrosas aunque sean cortas.
3. **Escalabilidad Cuasilineal Demostrada**: Dijkstra con heap binario opera en $\mathcal{O}((V + E) \log V)$, logrando resolver una red de 10.000 nodos en **82.8 milisegundos**, comparado con los más de **5 segundos** que requeriría la versión con arreglo $\mathcal{O}(V^2)$.

---

## ⚠️ Declaración de Limitaciones y Ética Académica
Este software constituye un trabajo académico desarrollado para la materia **MAT 361 Análisis de Algoritmos** de la Universidad Católica Boliviana. **NO constituye un sistema oficial de alerta temprana** y no sustituye bajo ninguna circunstancia los comunicados oficiales del Gobierno Autónomo Municipal de La Paz (GAMLP), SENAMHI ni Defensa Civil.
