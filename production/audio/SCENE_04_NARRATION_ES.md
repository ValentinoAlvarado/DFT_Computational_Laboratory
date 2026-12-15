# SC04 — Locución en español y diseño sonoro

**Duración:** 200 s (10:16–13:36) · Voz independiente · Render Manim silencioso.  
**Dirección:** voz sobria, técnica y articulada, cercana a 140 palabras/minuto. Dejar silencios breves en las ecuaciones clave y no leer cada etiqueta en pantalla.

## E4.1 · 10:16–10:48 · 32 s

«Al final de la escena anterior vimos una anomalía desconcertante: cuadruplicar la longitud N de una señal aleatoria no suavizó su espectro. Para señales deterministas, más muestras significan mayor precisión. Pero para procesos estacionarios, el valor esperado del periodograma es la densidad espectral verdadera suavizada por la ventana finita, mientras su varianza no tiende a cero al crecer N. Ganamos resolución en frecuencia, pero el estimador es estadísticamente inconsistente».

**SFX:** ruido blanco filtrado con resonancias; aspereza granular sostenida aunque aumente N. La referencia teórica permanece estable.

## E4.2 · 10:48–11:30 · 42 s

«Peter Welch resolvió esta inconsistencia en mil novecientos sesenta y siete intercambiando resolución por estabilidad estadística. Dividimos el registro en K segmentos solapados de longitud L con desplazamiento D. Multiplicamos cada bloque por una ventana w de energía promedio U para controlar la fuga espectral y promediamos los K periodogramas modificados. Si los segmentos fueran independientes, la varianza caería exactamente como uno sobre K. Pero acortar L ensancha el lóbulo principal de la ventana y el solapamiento induce correlación parcial entre bloques vecinos».

**SFX:** textura ruidosa que evoluciona gradualmente hacia un acorde estable al acumularse los segmentos. No sugerir independencia perfecta entre ventanas solapadas.

## E4.3 · 11:30–12:12 · 42 s

«¿Podemos calcular estos promedios de Welch sin convertidores multinivel ni multiplicadores de punto flotante? Sumemos a la señal centrada un ruido auxiliar uniforme, llamado dither, acotado entre menos A y más A, y conservemos únicamente el signo de la suma: más uno o menos uno. Dentro del rango dinámico, este comparador de un solo bit posee una propiedad notable: su valor esperado condicional es exactamente proporcional a la señal original. El dither aleatorio ha linealizado una no linealidad extrema».

**SFX:** pulsos digitales discretos y suaves al cambiar el comparador; evitar sonidos de saturación o recorte analógico.

## E4.4 · 12:12–12:56 · 44 s

«En el enfoque discreto-evento documentado por Yakimov, la señal binaria solo cambia entre más uno y menos uno en instantes discretos de transición, que podemos representar mediante una secuencia de saltos. Al integrar por partes sobre cada ventana, las transformadas coseno y seno pueden evaluarse a partir de esos instantes de cruce usando sumas y restas. Además, como el signo al cuadrado siempre vale uno, no hace falta almacenar el valor inicial del segmento para recuperar los eventos posteriores. Sin embargo, cuidado: la linealidad en esperanza no iguala directamente ambas densidades espectrales; la autocorrelación en retardo cero difiere y exige normalización específica».

**SFX:** cada transición activa un pulso ámbar corto; cada salto suma o resta una contribución. Reservar una pausa al mostrar \(E[y\mid x]=x/A\not\Rightarrow P_{yy}=P_{xx}/A^2\).

## E4.5 · 12:56–13:36 · 40 s

«Al comparar los tres métodos sobre nuestra señal con dos resonancias ocultas en ruido, el periodograma único entierra los picos bajo fluctuaciones aleatorias. Welch despeja ambas resonancias con suavidad controlada, y el estimador binario-signo de un bit recupera la misma estructura espectral, una vez corregido el término de retardo cero. Dominada la estadística del espectro, pasaremos ahora a un laboratorio extremo: medir el campo magnético en un reactor de fusión tokamak, donde las frecuencias físicas caen fuera de la rejilla y exigen una ventana temporal muy breve».

**SFX:** el ruido se limpia sobre los picos; durante los últimos ocho segundos, barrido ascendente discreto que acompaña el acortamiento de la ventana. Final sin golpe de cierre para permitir continuidad con SC05.

## Nota metodológica

Los resultados y gráficos son una demostración sintética S1. La sección de eventos implementa una descomposición discreta exacta de la secuencia binaria cuantizada, inspirada en la metodología discreto-evento de Yakimov; no debe narrarse como una reproducción numérica de su experimento ni como medición del tokamak DIII-D.
