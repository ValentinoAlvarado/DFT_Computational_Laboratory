# Informe de control visual — Fourier Epicycles Film Pilot

| Requisito | Plano previsto |
|---|---|
| General cenital | 01 |
| Dolly-in a coeficiente | 02 |
| Macro módulo/argumento | 03 |
| Rotación positiva/negativa simultánea | 04 |
| Simetría conjugada del caso real | 05 |
| Seguimiento cabeza-cola | 06 |
| Cuatro vistas vivas y sincronizadas | 07 |
| Toma de pantalla A→B→C→D | 08 |
| Perspectiva oblicua 3D | 09 |
| Error / Parseval | 10 |
| Síntesis sin FadeOut global | 11 |

## Control del máster
El workflow exige 1920×1080, 60 FPS y metadatos FFprobe. Se registra explícitamente la presencia o ausencia de audio. El MP4 no debe presentarse como locutado: el guion y el SRT son externos.

## Aceptación
CI y render satisfactorios solo prueban ejecución. La aceptación visual requiere revisar el MP4 completo y los once fotogramas de corte. Se rechaza cualquier panel inmóvil, corte sin motivación matemática, solapamiento, ilegibilidad, discontinuidad o final en negro.

**Estado:** pendiente de render e inspección. El rechazo del piloto previo se mantiene.


## Revisión de primera pasada — 2026-12-04

La primera pasada 1080p60 se inspeccionó completa a 1 FPS. Se rechazó visualmente por:
1. Stills de corte tomados al inicio de las transiciones; algunos mostraban el plano precedente.
2. El plano Hermitiano y la cadena cabeza-cola ocupaban demasiado poco encuadre.
3. El travelling se ejecutaba al final del recorrido en vez de acompañar al extremo.
4. El radio orbital de \(k=\pm2\) no estaba ligado al módulo del coeficiente.

La segunda pasada vincula el radio a \(|c_2|\cdot3.45\), sigue las puntas de los vectores positivo y negativo con cuatro movimientos de cámara y sigue el extremo acumulado mediante cinco segmentos de travelling. Las capturas A–D se generan en el centro de cada takeover, no al comienzo de la transición. Se agregan etiquetas de variable y unidades a las cuatro vistas.

**Estado de la segunda pasada:** pendiente de render e inspección; no hereda aprobación de la primera.


## Revisión de segunda pasada — 2026-12-04

La segunda pasada confirmó que los cuatro paneles actualizan fase y orden y que los takeovers A, C y D son legibles. Persistieron defectos localizados:
1. La macro polar conservaba el rótulo del plano 02 y recortaba el módulo.
2. Los rótulos de velocidad angular del plano 04 no se eliminaban al cortar; contaminaban los planos 05–11.
3. El vector-chain de la vista B seguía pequeño.
4. Los takeovers mostraban bordes de paneles vecinos.
5. La síntesis final no identificaba cada índice armónico.

La tercera pasada asigna caption independiente a la descomposición polar, recoloca el módulo, elimina expresamente los rótulos de 04 al cortar, aumenta la escala del vector-chain B, estrecha el campo de los takeovers y rotula los índices \(k\) de las barras espectrales. El travelling de la cadena conserva una estela de menor opacidad y duración para que no domine la composición.

**Estado de la tercera pasada:** pendiente de render e inspección completa. No se declara aprobación por el resultado del segundo render.


## Naturaleza de la composición simultánea

La implementación revisada compone cuatro paneles dinámicos dentro de una única instancia de ThreeDScene y una única cámara global. Los cuatro paneles comparten fase y orden de armónicos y se actualizan en vivo. Esto se clasifica como **multivista sincronizada**, no como cuatro cámaras independientes ni como cuatro render passes. La aceptación de multicámara real queda pendiente de una arquitectura de captura independiente y sincronización por fotograma.
