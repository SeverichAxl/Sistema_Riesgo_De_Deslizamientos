# Guion de Defensa Oral del Proyecto (5 a 7 Minutos)
**Materia:** MAT 361 - Análisis de Algoritmos  
**Carrera:** Ingeniería de Sistemas - Universidad Católica Boliviana "San Pablo" (UCB)  
**Proyecto:** Sistema de Evaluación de Riesgo de Deslizamientos y Rutas de Evacuación para Zonas de La Paz usando Lógica Difusa (Mamdani) y el Algoritmo de Dijkstra  

---

### Estructura Temporal de la Presentación

```text
[0:00 - 1:00]  1. Introducción y Problemática Geotécnica de La Paz
[1:00 - 2:30]  2. Módulo Difuso Mamdani: De la Geología al Riesgo Numérico
[2:30 - 4:00]  3. Grafo Ponderado y Algoritmo de Dijkstra Manual (Min-Heap)
[4:00 - 5:30]  4. Análisis Formal de Algoritmos y Resultados Empíricos (Benchmark)
[5:30 - 6:30]  5. Demostración en Vivo: Simulación y Bloqueo por Derrumbe
[6:30 - 7:00]  6. Limitaciones Académicas y Conclusiones Finales
```

---

### Minuto a Minuto con Diálogos Sugeridos

#### 🎙️ Minuto 0:00 - 1:00 | Introducción y Problemática Real de La Paz
> *"Buenos días docente y compañeros. La ciudad de La Paz tiene una de las topografías urbanas más complejas del mundo. Suelos coluviales inestables de la Formación La Paz, pendientes que superan los 40 grados y precipitaciones torrenciales concentradas entre diciembre y marzo provocan deslizamientos recurrentes como los históricos en Bajo Llojeta o Callapa.*  
>  
> *El problema al evacuar a la población no es únicamente encontrar el camino más corto en metros, sino el camino más seguro: cruzar una vía más larga sobre roca consolidada es preferible a cruzar un atajo corto al borde de un talud a punto de colapsar. Nuestro objetivo en este proyecto de Análisis de Algoritmos fue diseñar, implementar y analizar formalmente un sistema que combine Lógica Difusa Mamdani para clasificar el riesgo geotécnico y el Algoritmo de Dijkstra con cola de prioridad para encontrar la ruta de evacuación óptima hacia zonas seguras."*

---

#### 🎙️ Minuto 1:00 - 2:30 | Módulo 1: Inferencia Difusa Mamdani
> *"En el primer módulo implementamos de forma matemática pura en Python —sin depender de librerías tipo caja negra— un Sistema de Inferencia Difusa tipo Mamdani.*  
>  
> *Contamos con tres variables de entrada: la pendiente del terreno en grados de 0 a 60, la lluvia acumulada en 72 horas de 0 a 150 milímetros según datos de alerta del SENAMHI, y la susceptibilidad del suelo en escala de 0 a 10 según la litología del mapa de riesgos del GAMLP.*  
>  
> *Diseñamos funciones de pertenencia triangulares y trapezoidales, y construimos una base de conocimiento exhaustiva de 48 reglas geotécnicas fundamentadas en el Factor de Seguridad de taludes. Para la inferencia aplicamos la T-norma Mínimo en los antecedentes, implicación por corte de Mamdani, agregación por S-norma Máximo y defuzzificación continua mediante el método del Centroide discreto: $\frac{\sum y \cdot \mu(y)}{\sum \mu(y)}$. La complejidad de este módulo es $\mathcal{O}(R \cdot S)$, donde $R$ es el número de reglas y $S$ los puntos de discretización."*

---

#### 🎙️ Minuto 2:30 - 4:00 | Módulo 2: Grafo Ponderado y Dijkstra con Heap
> *"Modelamos un sector real de alta vulnerabilidad en La Paz: Bajo Llojeta, Kantutani y Sopocachi, con 17 nodos interconectados que incluyen puntos críticos en quebradas y tres zonas seguras oficiales: el albergue de Cancha Zapata en San Jorge, Plaza España y el Polideportivo Cotahuma Alto.*  
>  
> *Cada arista vial posee un peso dinámico calculado como:  
> $$W = \text{distancia} \times \left(1 + k \cdot \left(\frac{\text{riesgo}}{100}\right)^{1.5}\right)$$  
> De esta forma, zonas con alerta roja o riesgo crítico penalizan fuertemente el avance.*  
>  
> *Implementamos Dijkstra manualmente con una cola de prioridad basada en un min-heap binario utilizando `heapq`. Implementamos la búsqueda multi-destino, de modo que el algoritmo identifica automáticamente cuál de todos los albergues es el más accesible en un solo pase. Además, el sistema soporta el bloqueo dinámico de aristas por derrumbe, recalculando la ruta de escape en tiempo real."*

---

#### 🎙️ Minuto 4:00 - 5:30 | Módulo 4: Análisis Formal de Algoritmos y Benchmark
> *"La parte central de nuestra materia es el Análisis de Algoritmos. Demostramos teóricamente que Dijkstra con heap binario opera en $\mathcal{O}((V + E) \log V)$, lo cual en redes viales donde el grado es acotado ($E = \mathcal{O}(V)$) se reduce a $\mathcal{O}(V \log V)$, una complejidad cuasilineal.*  
>  
> *Para validar la teoría frente a la práctica, construimos un módulo de benchmark empírico midiendo tiempos de ejecución sobre grafos sintéticos con repeticiones estadísticas en 100, 500, 1.000, 5.000 y 10.000 nodos. Contrastamos los resultados con la implementación clásica de Dijkstra con arreglo lineal $\mathcal{O}(V^2)$ y Bellman-Ford $\mathcal{O}(V \cdot E)$.*  
>  
> *Los resultados empíricos fueron contundentes: para 1.000 nodos, Dijkstra Heap ejecutó en apenas 4.4 milisegundos, mientras que la versión con arreglo tardó 50.1 milisegundos (11 veces más lenta). Para 10.000 nodos, el heap resolvió la red en 82.8 milisegundos, mientras que la versión cuadrática proyecta más de 5 segundos. La curva empírica ajustó con un coeficiente de determinación $R^2$ de 0.999 frente a la cota teórica $(V+E) \log_2 V$."*

---

#### 🎙️ Minuto 5:30 - 6:30 | Demostración en Vivo (Streamlit / Consola)
> *(En la pantalla se proyecta la aplicación en Streamlit)*  
> *"Aquí pueden observar la aplicación interactiva. Si seleccionamos el escenario de Alerta Naranja con 85 milímetros de lluvia, vemos cómo el mapa colorea en rojo crítico las quebradas de Bajo Llojeta. Al solicitar evacuar desde el Río Cotahuma, el sistema calcula la ruta hacia el Polideportivo Cotahuma Alto.*  
>  
> *Si ahora simulamos un derrumbe bloqueando la vía directa N1-N2, el algoritmo detecta el obstáculo en vivo y recalcula inmediatamente un desvío seguro por la avenida Mario Mercado sin interrupciones."*

---

#### 🎙️ Minuto 6:30 - 7:00 | Limitaciones y Conclusiones
> *"Para concluir, debemos ser honestos con las limitaciones: este es un modelo académico que simplifica la física de fluidos y no sustituye los sistemas de alerta oficiales del GAMLP ni de Defensa Civil.*  
>  
> *Sin embargo, demuestra con rigor que la integración de Lógica Difusa para cuantificar incertidumbre geotécnica y Dijkstra con cola de prioridad para optimización sobre grafos ofrece una herramienta computacionalmente escalable, formalmente analizada y directamente aplicable a la gestión de desastres en nuestra ciudad. Quedamos atentos a sus preguntas. Muchas gracias."*
