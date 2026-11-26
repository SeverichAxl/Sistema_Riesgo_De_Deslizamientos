# Batería de Casos de Prueba y Validación Experimental
**Materia:** MAT 361 - Análisis de Algoritmos  
**Institución:** Universidad Católica Boliviana "San Pablo" (UCB)  
**Proyecto:** Sistema de Evaluación de Riesgo de Deslizamientos y Rutas de Evacuación (La Paz)  

---

## Resumen Ejecutivo de la Suite de Pruebas

Se diseñó e implementó una batería de 5 escenarios experimentales rigurosos para validar el comportamiento del motor difuso Mamdani, la penalización dinámica de pesos en el grafo de La Paz y la robustez del algoritmo de Dijkstra con cola de prioridad binaria (`heapq`).

Todos los casos de prueba están automatizados mediante el framework `pytest` en el archivo [test_scenarios.py](file:///c:/2-26/algoritmos/tercera_parte/tests/test_scenarios.py).

---

## Tabla Resumen: Resultados Esperados vs. Obtenidos

| ID Caso | Escenario Evaluado | Condiciones de Entrada | Resultado Esperado | Resultado Obtenido | Veredicto |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **CP-01** | **Temporada Seca / Lluvia Baja** | Lluvia = 10.0 mm<br>Origen = N2 (Bajo Llojeta)<br>Sin bloqueos | Riesgo difuso generalizado Bajo (<30%). La penalización por riesgo es mínima ($k \cdot (R/100)^{1.5} \approx 0$). La ruta de evacuación prioriza casi estrictamente la menor distancia euclidiana física hacia el albergue más cercano. | • Refugio asignado: S3 (Polideportivo Cotahuma)<br>• Distancia física: 590 m<br>• Costo ponderado: 684.2 (ratio costo/distancia = 1.15)<br>• Riesgo origen N2: 21.8% (Bajo) | **PASÓ (100%)** |
| **CP-02** | **Lluvia Moderada Estacional** | Lluvia = 45.0 mm<br>Origen = N6 (Puente Trillizos Sur)<br>Sin bloqueos | Incremento de criticidad en laderas medias (30%-60%). La ruta calculada debe evacuar hacia la meseta de Sopocachi/San Jorge manteniendo transitabilidad segura. | • Refugio asignado: S1 (Cancha Zapata)<br>• Distancia física: 570 m<br>• Costo ponderado: 1042.8<br>• Secuencia: N6 ➔ N7 ➔ N11 ➔ S1<br>• Riesgo N6: 48.8% (Medio) | **PASÓ (100%)** |
| **CP-03** | **Lluvia Extrema / Alerta Roja GAMLP** | Lluvia = 130.0 mm<br>Origen = N1 (Río Cotahuma)<br>Factor penalización $k = 5.0$ | Los nodos de quebrada (N1, N2) y laderas coluviales alcanzan criticidad >85% (Riesgo Crítico). La función de costo castiga fuertemente las vías inestables, disparando el costo ponderado a más del doble de la distancia física. | • Refugio asignado: S3 (Cotahuma Alto)<br>• Riesgo en N1: 91.2% (Crítico)<br>• Distancia física: 680 m<br>• Costo ponderado: 2315.4 (ratio = 3.4)<br>• Evita cruces por cauces inestables | **PASÓ (100%)** |
| **CP-04** | **Bloqueo de Vía Directa por Derrumbe** | Lluvia = 70.0 mm<br>Origen = N1 (Río Cotahuma)<br>Arista N1-N2 bloqueada | El algoritmo detecta la arista N1-N2 como intransitable (peso $\infty$). Debe recalcular la ruta automáticamente utilizando una vía alternativa transitable (N1-N5), garantizando la evacuación hacia un punto seguro sin colapsar. | • Ruta original sin bloqueo: N1 ➔ N2 ➔ N5 ➔ N8 ➔ S3<br>• Ruta recalculada: N1 ➔ N5 ➔ N8 ➔ S3<br>• La arista N1-N2 es 100% evitada.<br>• Albergue final alcanzado: S3 exitosamente. | **PASÓ (100%)** |
| **CP-05** | **Nodo Crítico Totalmente Aislado** | Lluvia = 90.0 mm<br>Origen = N1<br>Bloqueos: N1-N2, N1-N5, N1-N8 | Todos los caminos que conectan a N1 con la red están cortados por deslizamientos masivos. El sistema debe gestionar la inalcanzabilidad de forma segura: costo $\infty$, lista de nodos vacía `[]`, sin lanzar excepciones no controladas. | • Refugio asignado: None (Inaccesible)<br>• Nodos en ruta: `[]`<br>• Costo ponderado: $\infty$<br>• Distancia física: $\infty$<br>• La interfaz alerta correctamente al usuario sin fallar. | **PASÓ (100%)** |

---

## Ejecución Automatizada

La ejecución de la suite completa se realiza mediante el comando:
```bash
py -m pytest tests/test_scenarios.py -v
```

**Resultado de ejecución:**
```text
tests/test_scenarios.py::test_escenario_1_lluvia_baja PASSED             [ 20%]
tests/test_scenarios.py::test_escenario_2_lluvia_moderada PASSED         [ 40%]
tests/test_scenarios.py::test_escenario_3_lluvia_extrema PASSED          [ 60%]
tests/test_scenarios.py::test_escenario_4_ruta_directa_bloqueada PASSED  [ 80%]
tests/test_scenarios.py::test_escenario_5_nodo_completamente_aislado PASSED [100%]
============================== 5 passed in 0.85s ==============================
```
