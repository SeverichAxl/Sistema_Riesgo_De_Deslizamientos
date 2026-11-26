# Base de Reglas Geotécnicas Difusas (Sistema Mamdani)
**Materia:** MAT 361 - Análisis de Algoritmos  
**Institución:** Universidad Católica Boliviana "San Pablo" (UCB) - La Paz  
**Proyecto:** Sistema de Evaluación de Riesgo de Deslizamientos y Rutas de Evacuación  

---

## 1. Fundamentación Geotécnica del Modelo en la Cuenca de La Paz

La ciudad de La Paz se emplaza en una cuenca de topografía abrupta, caracterizada por quebradas profundas, laderas con pendientes de entre 15° y más de 50°, y una geología compleja dominada por la **Formación La Paz** (limos y arcillas preconsolidadas), depósitos glaciolacustres y coluvios sueltos producto de paleodeslizamientos.

Los deslizamientos en esta región obedecen al principio físico del **Factor de Seguridad ($FS$)** en equilibrio límite de taludes:
$$FS = \frac{\text{Fuerzas Resistentes}}{\text{Fuerzas Desestabilizadoras}} = \frac{c' + (\sigma_n - u)\tan\phi'}{\tau}$$

Donde:
- $\tau$: Esfuerzo cortante inducido por el peso de la masa y la **pendiente del terreno**.
- $u$: Presión intersticial o presión de poros generada por la **precipitación pluvial acumulada**. Al saturarse el suelo ($u > 0$), se reduce drásticamente el esfuerzo normal efectivo $\sigma' = \sigma_n - u$.
- $c', \phi'$: Cohesión y ángulo de fricción interna dependientes de la **litología y calidad del suelo**.

### Clasificación de Variables de Entrada y Salida

| Variable | Universo de Discurso | Términos Lingüísticos | Tipo de Función | Parámetros Geométricos |
| :--- | :--- | :--- | :--- | :--- |
| **Pendiente** | $[0^\circ, 60^\circ]$ | Baja, Media, Alta, Muy Alta | Trapezoidal / Triangular | Baja: `[0, 0, 10, 18]`, Media: `[12, 22, 32]`, Alta: `[26, 36, 46]`, Muy Alta: `[40, 50, 60, 60]` |
| **Lluvia 72h** | $[0, 150]\text{ mm}$ | Escasa, Moderada, Intensa, Extrema | Trapezoidal / Triangular | Escasa: `[0, 0, 15, 30]`, Moderada: `[20, 40, 65]`, Intensa: `[55, 80, 110]`, Extrema: `[95, 120, 150, 150]` |
| **Suelo** | $[0, 10]$ | Estable, Intermedio, Inestable | Trapezoidal / Triangular | Estable: `[0, 0, 2, 4]`, Intermedio: `[3, 5.5, 7.5]`, Inestable: `[6.5, 8.5, 10, 10]` |
| **Riesgo (Salida)**| $[0, 100]\%$ | Bajo, Medio, Alto, Crítico | Trapezoidal / Triangular | Bajo: `[0, 0, 15, 30]`, Medio: `[20, 40, 60]`, Alto: `[50, 70, 85]`, Crítico: `[75, 90, 100, 100]` |

---

## 2. Tabla Completa de Reglas Geotécnicas (48 Reglas SI-ENTONCES)

| # | Pendiente | Lluvia 72h | Suelo | Riesgo Consecuente | Justificación Geotécnica y Mecánica de Suelos |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **1** | Baja | Escasa | Estable | **Bajo** | Topografía plana, matriz seca y macizo competente. Máximo margen de seguridad. |
| **2** | Baja | Escasa | Intermedio | **Bajo** | Escasa componente tangencial de corte; suelo cohesivo estable en seco. |
| **3** | Baja | Escasa | Inestable | **Bajo** | Suelo suelto o relleno en planicie no experimenta empuje gravitacional activo. |
| **4** | Baja | Moderada | Estable | **Bajo** | La capacidad de infiltración y drenaje superficial evita presiones críticas. |
| **5** | Baja | Moderada | Intermedio | **Bajo** | Infiltración pluvial moderada en llanura sin talud de falla. |
| **6** | Baja | Moderada | Inestable | **Medio** | Posibilidad de asentamientos diferenciales o deformaciones plásticas en rellenos. |
| **7** | Baja | Intensa | Estable | **Bajo** | Escorrentía pluvial superficial; macizo firme sin alteración basal. |
| **8** | Baja | Intensa | Intermedio | **Medio** | Humectación prolongada y anegamiento somero con pérdida de succión matriz. |
| **9** | Baja | Intensa | Inestable | **Medio** | Saturación del suelo coluvial genera reblandecimiento superficial. |
| **10** | Baja | Extrema | Estable | **Medio** | Inundación y erosión basal puntual por crecida de caudales adyacentes. |
| **11** | Baja | Extrema | Intermedio | **Medio** | Nivel freático colgado aflorante en fondo de valle; riesgo por socavación. |
| **12** | Baja | Extrema | Inestable | **Alto** | Licuefacción estática o flujo de lodo por sobresaturación en depósitos sueltos. |
| **13** | Media | Escasa | Estable | **Bajo** | Ladera semi-plana sobre roca o grava compacta; factor de seguridad $FS > 2.0$. |
| **14** | Media | Escasa | Intermedio | **Bajo** | Cohesión no drenada suficiente para mantener equilibrio en estático. |
| **15** | Media | Escasa | Inestable | **Medio** | Talud habitado con rellenos no compactados; deformaciones lentas (creep). |
| **16** | Media | Moderada | Estable | **Bajo** | Drenaje natural por fracturas sin elevación de la línea piezométrica. |
| **17** | Media | Moderada | Intermedio | **Medio** | Reducción de la cohesión efectiva y leve incremento de presión de poros. |
| **18** | Media | Moderada | Inestable | **Alto** | Presión hidrostática activa en grietas de tensión preexistentes en laderas. |
| **19** | Media | Intensa | Estable | **Medio** | Sobrecarga de agua y lavado superficial en contacto suelo-roca. |
| **20** | Media | Intensa | Intermedio | **Alto** | Rotura circular o traslacional somera; $FS \approx 1.0$. |
| **21** | Media | Intensa | Inestable | **Alto** | Pérdida sustancial de fricción interna en laderas pobladas de La Paz. |
| **22** | Media | Extrema | Estable | **Alto** | Erosión remontante severa y descalce de pie de talud. |
| **23** | Media | Extrema | Intermedio | **Crítico** | Saturación completa y desarrollo de superficie de falla continua. |
| **24** | Media | Extrema | Inestable | **Crítico** | Colapso masivo rotacional catastrófico tipo deslizamiento Bajo Llojeta/Callapa. |
| **25** | Alta | Escasa | Estable | **Medio** | Gravedad induce tracción elevada; estabilidad depende exclusivamente de roca sana. |
| **26** | Alta | Escasa | Intermedio | **Medio** | Equilibrio límite en taludes pronunciados aún en condición estacional seca. |
| **27** | Alta | Escasa | Inestable | **Alto** | Material coluvial en pendiente fuerte experimenta reptación activa. |
| **28** | Alta | Moderada | Estable | **Medio** | Filtración pluvial por diaclasas; lubricación de planos de discontinuidad. |
| **29** | Alta | Moderada | Intermedio | **Alto** | Empuje desestabilizador supera la resistencia cortante residual disponible. |
| **30** | Alta | Moderada | Inestable | **Crítico** | Desprendimiento súbito de masa coluvial sin aviso previo. |
| **31** | Alta | Intensa | Estable | **Alto** | Presión de cuña de agua en fracturas; desprendimiento de bloques rocosos. |
| **32** | Alta | Intensa | Intermedio | **Crítico** | Reactivación de planos de deslizamiento históricos por lluvia continua de 72h. |
| **33** | Alta | Intensa | Inestable | **Crítico** | Factor de seguridad crítico $FS < 0.85$; movimiento inminente de masa. |
| **34** | Alta | Extrema | Estable | **Crítico** | Flujos torrenciales, caída masiva de rocas y desintegración de soporte. |
| **35** | Alta | Extrema | Intermedio | **Crítico** | Falla global destructiva y desborde de quebradas hacia laderas habitadas. |
| **36** | Alta | Extrema | Inestable | **Crítico** | Flujo de detritos masivo de alta velocidad con poder destructivo severo. |
| **37** | Muy Alta | Escasa | Estable | **Medio** | Farallón escarpado (>45°); riesgo de caída gravitacional de piedras. |
| **38** | Muy Alta | Escasa | Intermedio | **Alto** | Despegue por gravedad en estratos con buzamiento desfavorable hacia el vacío. |
| **39** | Muy Alta | Escasa | Inestable | **Alto** | Imposibilidad física de retención sin obras de contención ancladas. |
| **40** | Muy Alta | Moderada | Estable | **Alto** | Desconfinamiento acelerado de cuñas rocosas por ingreso de humedad. |
| **41** | Muy Alta | Moderada | Intermedio | **Crítico** | Colapso abrupto de corona de deslizamiento. |
| **42** | Muy Alta | Moderada | Inestable | **Crítico** | Desmoronamiento generalizado instantáneo; vía completamente intransitable. |
| **43** | Muy Alta | Intensa | Estable | **Crítico** | Socavamiento severo de coronas y farallones por lluvias persistentes. |
| **44** | Muy Alta | Intensa | Intermedio | **Crítico** | Arrastre y flujo de laderas completas hacia el fondo de quebrada. |
| **45** | Muy Alta | Intensa | Inestable | **Crítico** | Evacuación de emergencia obligatoria; colapso inminente de plataformas. |
| **46** | Muy Alta | Extrema | Estable | **Crítico** | Desplome estructural de acantilados y cierre de vías troncales. |
| **47** | Muy Alta | Extrema | Intermedio | **Crítico** | Flujos hiperconcentrados destructivos con socavación de puentes. |
| **48** | Muy Alta | Extrema | Inestable | **Crítico** | Destrucción territorial mayor y arrastre de infraestructura civil. |
