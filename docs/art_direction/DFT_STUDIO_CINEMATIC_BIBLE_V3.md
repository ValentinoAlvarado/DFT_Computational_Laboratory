# DFT-STUDIO — Biblia cinematográfica V3

**Estado:** norma de dirección artística en ejecución; sustituye la gramática visual de los workprints V2/V3-test.  
**Principio rector:** la matemática no se coloca dentro de cuadros; se convierte en el espacio, la materia y el movimiento del plano.

## 1. Diagnóstico que cierra la etapa anterior

Los workprints V2 y el contacto V3 de 50 planos son material de continuidad narrativa y de datos, no un patrón estético aceptado. La gramática anterior falló por panelización tipo dashboard, trazos gruesos, tipografía repetitiva, fórmulas pequeñas, aparición simultánea de objetos, etiquetas descriptivas, poca variación óptica y ausencia de demostraciones progresivas.

La revisión es integral. No se aprueba una escena por cambiar grosor, color o fuente; debe cambiar la lógica de exposición, construcción, cámara y relación con los planos vecinos.

## 2. Espacio escénico: oscuridad y aparición

El estado inicial es oscuridad real, no plantilla con retícula. Un punto, señal, frontera o campo aparece primero. El título emerge solo cuando el fenómeno ya produjo una relación reconocible.

Cada objeto nace desde su estructura mínima: punto → vector → extremo → trayectoria; muestra → secuencia → base → suma; polo/cero → circunferencia → ROC → respuesta; contorno → parámetro → derivadas → curvatura; ecuación → operador → solución → residuo.

La aparición progresiva debe enseñar qué genera qué. No introducir una figura terminada para luego escribir su nombre.

## 3. Geometría vectorial

Todos los elementos proceden de parametrizaciones, operadores, mallas, campos o datos. Preferir paths SVG/PDF y objetos vectoriales de Manim; no usar capturas de plots ni splines de conveniencia para sustituir curvas matemáticas.

### 3.1 Gramática de línea para 1920×1080

| Función | Ancho visual de referencia | Presencia |
|---|---:|---|
| construcción auxiliar | 0.45–0.7 px | baja, discontinua |
| ejes/referencias | 0.7–0.9 px | tenue |
| curva de contexto | 0.8–1.1 px | media-baja |
| curva principal | 1.2–1.6 px | nítida |
| vector activo | 1.4–1.8 px | nítido, punta pequeña |
| énfasis excepcional | hasta 2.2 px | breve y motivado |

No usar 5–10 px como trazo normal. Separar el núcleo del halo. La opacidad puede depender de edad, profundidad, error o relevancia, siempre con una regla explícita.

### 3.2 Tipos geométricos

Trayectoria: línea continua; eje: línea tenue; proyección: discontinua fina; región ROC/integración: contorno fino y relleno de alpha bajo; residuo: color propio; vector: línea y punta pequeñas; estela: segmentos temporales con decaimiento explícito. Superficies: mostrar malla, normales, campos y secciones solo si explican variables.

## 4. Tipografía matemática

Las ecuaciones se componen con LaTeX real y se renderizan como objetos vectoriales. En Manim, MathTex/Tex; en el flujo vectorial alternativo, LaTeX→PDF/SVG. No imprimir cadenas LaTeX en fuentes de sistema.

La tipografía matemática es la voz principal. Usar roles diferentes para ecuación, operador, referencia, símbolo auxiliar y título editorial. Evitar negrita automática y una única familia para todo. La fórmula se construye: definición → hipótesis → transformación → identidad/teorema → consecuencia. Texto mínimo; variables, unidades, condiciones y referencias discretas.

## 5. Color semántico

- señal original: plata/blanco frío;
- frecuencia positiva: cian;
- frecuencia negativa: ámbar;
- coeficiente/amplitud: oro tenue;
- reconstrucción: verde azulado;
- residuo/error: magenta/carmín;
- construcción: gris azulado;
- inestabilidad/singularidad: carmín controlado.

Curvatura con signo, fase, error y polaridad frecuencial usan codificaciones ortogonales. Ningún gradiente es decorativo: representa una variable.

## 6. Óptica y cámara

Cada movimiento expresa una operación:

| Movimiento | Función conceptual |
|---|---|
| dolly-in | aislar singularidad, polo, residuo o detalle |
| dolly-out | recuperar la estructura global |
| orbit | mostrar fase, orientación o simetría |
| pan/tilt | recorrer dominio, modos o frontera |
| tracking | seguir muestra, vector, frente de onda o punto trazador |
| macro | inspeccionar intersección, curvatura, aliasing o error |
| cambio de focal | expresar escala e invariantes |
| ortográfica | preservar relaciones métricas |
| perspectiva | representar profundidad física |
| rack focus | cambiar de fenómeno físico a operador espectral |

Usar parallax solo con capas geométricas reales. Las cámaras independientes se montan como tomas secuenciales, no como mosaico 2×2 por defecto. Cada movimiento tiene propósito matemático y continuidad narrativa.

## 7. Arquitectura matemática de cada plano

Cada plano identifica: objeto, dominio, hipótesis, unidades, ecuación, derivación, consecuencia, límite, fuente y conexión con el siguiente. Debe construir una relación y no limitarse a nombrar un tema. Se elige entre varias representaciones: temporal/espacial, frecuencia, complejo, matriz, operador, superficie, espacio de fase, polos/ceros, respuesta impulsional o solución. No presentarlas todas como paneles: transformarlas mediante morphing, proyección, corte o cambio de cámara.

## 8. Familias visuales no redundantes

Alternar geometría espacial, álgebra construida, matrices y bases, campos, espectros, polos/ceros/ROC, autovalores, óptica física, reconstrucción inversa e instrumentación. Antes de reutilizar una familia, registrar qué añade: invariante, condición, dominio, dimensión, operador o aplicación. Si no añade nada, sustituir la visualización.

## 9. Implementación

El repositorio declara Manim Community como extra cinema y tiene un workflow que instala Manim, LaTeX, dvisvgm y FFmpeg. En el contenedor actual Manim, Blender y dvisvgm no están instalados; sí están LaTeX, pdftocairo, FFmpeg, Cairo/CairoCFFI, SVGWrite, NumPy, SciPy, SymPy, Shapely y OpenCV. No afirmar renders locales de Manim/Blender.

La escena existente engineering_art_direction.py es recuperable, pero el estado actual usa mosaico de cuatro cámaras, grid recurrente y trazos de 3–5 px. Debe reescribirse. Pillow/OpenCV se reservan para análisis, máscaras, medición y QA; no serán el backend cinematográfico dominante.

## 10. Aceptación

Un plano solo se acepta si la matemática es correcta, la geometría es parametrizada, el LaTeX se lee a escala normal, no hay paneles de interfaz, la composición aparece progresivamente, la cámara expresa una operación, no se repite sin aporte, no hay colisiones y se inspeccionan principio/desarrollo/final/transición. CI verde y MP4 decodificable no equivalen a aprobación artística.

**Estándar V3:** cuatro secuencias distintas —Fourier desde la definición a la identidad, Transformada Z con ROC/BIBO, una aplicación física sustentada y Nautilus 2D real— montadas como cortes cinematográficos, no como tablero de cámaras. Luego propagar a los seis actos.