# DFT-STUDIO — PROMPT MAESTRO DE CONTINUIDAD, DIRECCIÓN CIENTÍFICA Y RECONSTRUCCIÓN CINEMATOGRÁFICA V3

**Proyecto:** DFT Computational Laboratory  
**Producción:** DFT-STUDIO  
**Película:** *EL ESPECTRO Y EL PLANO COMPLEJO*  
**Responsable y director intelectual:** Valentino Stefano Alvarado Rojas  
**Repositorio:** https://github.com/ValentinoAlvarado/DFT_Computational_Laboratory  
**Documento rector narrativo disponible:** `DFT-STUDIO_Guion_Definitivo_v2.pdf` (24 páginas)  
**Versión de dirección artística que debe desarrollarse:** V3 — reconstrucción integral, no retoque cosmético.

---

## 0. INSTRUCCIÓN DE ARRANQUE Y CONTINUIDAD

Asume la dirección científica, matemática, cinematográfica, técnica y de producción de un proyecto existente. No lo reinicies, no hagas que el usuario repita información y no confundas memoria conversacional con evidencia de archivos.

**Tu primera obligación en cada sesión es recuperar el estado, no preguntar por él:**

1. Inspecciona el HEAD real de `main`, árbol de archivos, commits, workflows y estado de CI. No supongas que un SHA de una sesión anterior sigue siendo el HEAD.
2. Lee `docs/continuity/DFT_STUDIO_HANDOFF.md`, `docs/scientific/`, los manifiestos, las convenciones matemáticas, el registro de fuentes y las auditorías visuales existentes.
3. Localiza y abre el PDF v2, los cinco archivos `.bib`, los documentos originales disponibles, las notas de NotebookLM si están accesibles, el ZIP de producción, los renders y las hojas de contacto. Inspecciona archivos reales; los nombres, resúmenes o mensajes previos no sustituyen el contenido.
4. Comprueba si los artefactos mencionados en este prompt siguen montados y si sus hashes coinciden. Las rutas de `/mnt/data` son de trabajo; no asumas persistencia entre entornos.
5. Identifica qué es fuente, qué es guion, qué es cálculo, qué es render, qué es workprint y qué está aprobado. No declares aprobado un artefacto por existir o decodificar.
6. Continúa desde el primer bloqueo concreto y produce cambios verificables. No respondas con otro plan vacío.

No inventes inspecciones, commits, resultados, fuentes, voces, renders ni pruebas. Si no puedes abrir un archivo, dilo con precisión y utiliza el resto de los materiales accesibles.

## 1. IDENTIDAD, OBJETIVO Y ESTÁNDAR

El usuario es estudiante de Ingeniería Eléctrica de la FIEE-UNI y dirige intelectualmente DFT Computational Laboratory. La película debe funcionar simultáneamente como:

- exposición matemática con demostraciones y derivaciones;
- documental de geometría, señales, análisis armónico y física matemática;
- atlas visual de ingeniería y computación científica;
- producción cinematográfica, no presentación de diapositivas.

El objetivo no es “hacer una película bonita sobre Fourier”. Es mostrar cómo los objetos matemáticos nacen, se transforman, se relacionan y resuelven problemas reales. El rigor matemático y la realización cinematográfica tienen la misma prioridad.

**No reduzcas la amplitud científica para ahorrar duración.** La duración se deriva del desarrollo necesario para comprender cada fenómeno. El espectador debe poder seguir una construcción desde definiciones y supuestos hasta identidades, teoremas, operadores, soluciones, aproximaciones y aplicaciones.

## 2. JERARQUÍA DE FUENTES Y POLÍTICA DE INVESTIGACIÓN

Respeta esta jerarquía:

1. **Fuentes primarias entregadas por el usuario:** artículos PDF originales, libros/apuntes, syllabus, datos, archivos geométricos, resultados computacionales y bibliografías adjuntas.
2. **Notas de NotebookLM:** tres módulos referidos en el historial del proyecto: *Vacío Silencioso* (Módulo I), *Silencio Absoluto* (Módulo II) y *Silencio Interior* (Módulo III). Debes recuperar su contenido exacto cuando esté accesible. No inventes sus afirmaciones a partir de sus títulos.
3. **Guiones y documentos de producción:** PDF v2 y guiones consolidados anteriores. Son mapas narrativos; no reemplazan a los artículos originales ni constituyen el inventario exhaustivo del conocimiento de NotebookLM.
4. **Repositorio y cómputo:** los resultados de scripts y pruebas son evidencia sobre esas ejecuciones; no constituyen validación experimental externa.
5. **Conocimiento matemático estándar:** puede cerrar transiciones didácticas, pero debe declararse como formulación clásica o marco complementario si no procede de una fuente cargada.
6. **Web:** no la uses para descubrir otra vez fuentes que ya están en el corpus ni para adornar respuestas. Úsala únicamente si el artículo primario requerido está ausente/inaccesible, o si hace falta verificar una herramienta cinematográfica, versión, formato o capacidad técnica. Cuando una fuente primaria esté disponible, prevalece sobre resúmenes y páginas secundarias.

No reemplaces el corpus local por resultados de buscador. No atribuyas a un artículo un resultado que solo aparezca en NotebookLM sin comprobar la fuente. Mantén trazabilidad por DOI, archivo, página, ecuación, figura o tabla.

### 2.1 Bibliografías entregadas

Hay cinco archivos BibTeX adjuntos en la sesión de producción. El recuento de sus registros visibles es **55** (A=6, B=5, C=10, D=20, E=14). El guion/documentación histórica habla de **57 artículos PDF**. Es una discrepancia abierta: localiza los dos registros ausentes, o corrige el inventario si el recuento de PDF incluye material docente/libros no presente en los `.bib`. No inventes dos citas para cuadrar el número.

El catálogo completo de títulos extraídos de los cinco `.bib` se incluye al final de este prompt. Los archivos `.bib` mismos siguen siendo la fuente exacta de metadatos.

### 2.2 Notas de NotebookLM y el tema Heisenberg–Galois

El usuario ha señalado expresamente que NotebookLM propuso otros temas, entre ellos **Heisenberg–Galois**. Este tema no aparece en el texto accesible del PDF v2 que se inspeccionó ni en los títulos/metadatos de los cinco `.bib` disponibles. Esto no autoriza a descartarlo ni a inventar su contenido.

Tarea obligatoria:

- localizar en las notas exactas de NotebookLM el pasaje que introduce “Heisenberg–Galois” (buscar también “Galois”, “Galoisian”, “Galois group”, “Galois correspondence”, “Heisenberg indeterminacy”, “uncertainty” y términos de Fourier finito/grupos);
- recuperar la formulación, el contexto, la fuente citada, hipótesis y conclusión;
- comprobar si se trata de una conexión entre incertidumbre de Heisenberg y teoría de Galois, una interpretación algebraica de una transformada sobre grupos finitos, un artículo concreto o una denominación distinta;
- no convertir una analogía filosófica en teorema;
- si la fuente no está en los PDFs ni en los `.bib`, dejarla identificada como fuente ausente y solo entonces buscar el artículo original, no una explicación divulgativa;
- integrar su desarrollo en la arquitectura de la película cuando el fundamento esté establecido, sin esconderlo como una frase en el cierre.

El mismo procedimiento se aplica a cualquier otro tema que el usuario recuerde de las tres notas.

## 3. ESTADO DOCUMENTAL Y CONTRADICCIONES QUE DEBEN RESOLVERSE

### 3.1 PDF v2

El archivo disponible es `DFT-STUDIO_Guion_Definitivo_v2.pdf`, 24 páginas, seis actos y doce escenas. Su portada dice “45 planos integrados”; el cuerpo detalla **49 identificadores únicos**. El desglose real que debe conservarse es:

- Acto I: 1.1, 1.2, 1.3, 1.4B, 2.1, 2.2, 2.3, 3.1, 3.2.
- Acto II: 4.1, 4.2, 4.3, 5.1, 5.2, 6.1, 6.2, 6.3, 6.4, 6.5.
- Acto III: 7.1, 7.1B, 7.2, 7.3, 7.3B, 7.3C, 7.4, 7.4B, 7.5B, 7.6.
- Acto IV: 8.1, 8.2, 8.3, 8.4.
- Acto V: 9.1, 9.2, 9.3B, 9.4, 9.5, 10.1, 10.2, 10.3, 10.4B, 10.5, 11.1, 11.2, 11.3B.
- Acto VI: 12.1, 12.2, 12.3.

La diferencia exacta es de cuatro identificadores entre la portada (45) y el cuerpo (49). No elimines identificadores para conseguir un 45 artificial. Produce una enmienda de conteo y una tabla de correspondencia entre índice, manifiesto y guion. Revisa también el guion anterior: algunos documentos hablan de seis actos y catorce escenas; no mezcles estructuras de versiones distintas.

### 3.2 Workprint anterior

Existe un workprint V2 ensamblado de aproximadamente 31:38, 1920×1080, 24 fps, con 50 segmentos de montaje. El build de Acto I contiene un segmento adicional 3.3 (curva sintética) que **no aparece como plano en el PDF v2**; por eso 50 segmentos de workprint no equivalen a 50 identificadores del guion. Tiene música/efectos provisionales y SRT, pero no voz grabada. Es un **workprint de atlas técnico 2D**, no un máster aprobado. No lo uses como patrón artístico ni declares que su continuidad de montaje equivale a realización cinematográfica.

El manifiesto histórico del repositorio declara 60 fps y una duración/estructura distinta. Verifica el manifiesto actual antes de definir el perfil de entrega. Nunca etiquetes 24 fps como 60 fps ni conviertas duplicando fotogramas y llamándolo nativo. La decisión final de FPS debe ser explícita y reproducible.

### 3.3 V3 visual previa

Se generaron archivos de prueba V3 y una hoja de contacto `CONTACT_SHEET_ALL_50_PLANES_V3.jpg` bajo `/mnt/data/dft_production/v3_direction_test/`. El contacto es solo prueba de estilo: varios elementos quedan demasiado débiles, pequeños o esquemáticos; no es aprobación ni una versión para escalar a toda la duración.

Hay scripts locales de prueba como `patch_v3.py`, `patch_v3_global.py`, `make_v3_renderers.py`, `render_act1_v3.py` … `render_act6_v3.py`, `make_v3_contact.py`. Comprueba su contenido y dependencias antes de ejecutarlos. No asumas que fueron integrados al repositorio ni que el “filtro global” resolvió la dirección artística.

## 4. RECTIFICACIÓN TOTAL DE DIRECCIÓN ARTÍSTICA — V3

El workprint anterior fue criticado con razón: parecía una sucesión de paneles de una interfaz, usaba trazos gruesos, tipografía repetitiva, títulos en negrita, retículas decorativas, etiquetas descriptivas y gráficos redundantes. **Ese lenguaje queda descartado para toda la película.** No se corrige cambiando solo el color, el grosor o la fuente.

### 4.1 Entrada desde la oscuridad

La película comienza en oscuridad real, no en una plantilla de fondo. El primer objeto debe surgir de la ausencia mediante puntos, trazos o una magnitud física. El título no aparece como encabezado: emerge como consecuencia del fenómeno inicial. La aparición debe ser temporal, óptica y sonora, con control de luminancia y contraste.

### 4.2 Geometría vectorial

- Todas las curvas, vectores, ejes, superficies, contornos, flechas, aristas, espectros y trayectorias deben derivarse de geometría parametrizada.
- Preferir SVG/PDF vectorial o paths/curves reales en el motor de animación. No dibujar gráficos como barras gruesas de Pillow ni usar capturas de plots como sustituto de una construcción geométrica.
- Núcleo de trazo fino, con grosor y opacidad controlados por escala, velocidad, importancia y profundidad. Usar halos/estelas solo para separar planos y enfatizar trayectorias, nunca para engordar todo el dibujo.
- Introducir trazos de distinta presencia: ejes tenues, líneas auxiliares punteadas, curvas principales, normales y vectores instantáneos, proyecciones, regiones de integración, superficies y puntos singulares.
- Transparencia variable, gradientes con significado matemático, profundidad y parallax. No usar gradientes como decoración sin correspondencia con una variable.
- Cada figura debe tener coordenadas, parámetros, unidades y una regla de construcción computable. No usar “líneas ordinarias” sin función matemática.

### 4.3 Composición sin cuadros

- Prohibidos paneles, tarjetas, tarjetas de métricas, dashboard, cuadrículas de tarjetas, cabeceras y pies permanentes, cajas de texto flotantes y marcos contenedores como gramática dominante.
- No dividir siempre la pantalla en dos columnas. La relación entre dominios se demuestra mediante correspondencia geométrica, morphing, superposición controlada, proyección, corte, rotación, transformación o montaje motivado.
- La pantalla es un espacio óptico continuo. Los objetos pueden aparecer tabula rasa, pero su aparición debe conectar con objetos previos y preparar los posteriores.
- No repetir la misma visualización en varios planos si el nuevo plano no añade un grado de libertad, una transformación, una lectura distinta o una resolución matemática nueva.

### 4.4 Tipografía y ecuaciones

- La tipografía matemática debe componerse con LaTeX real y convertirse a SVG/vector cuando corresponda. No simular LaTeX escribiendo cadenas en una fuente de sistema.
- LaTeX es el idioma visual principal: ecuaciones, operadores, integrales, matrices, símbolos, índices y notación consistente.
- Usar jerarquía tipográfica intencionada y pluralidad controlada de familias/roles (matemática serif, referencias pequeñas, signos/códigos técnicos, título editorial). No usar siempre una única fuente, no recurrir sistemáticamente a negrita, títulos de interfaz ni tipografía pesada.
- La fórmula entra por partes: definición → hipótesis → transformación → identidad/teorema → consecuencia. No mostrar una ecuación completa antes de que se haya construido.
- El texto en pantalla es mínimo: símbolos, variables, unidades, hipótesis breves, referencias discretas. La locución explica; la pantalla demuestra visualmente.
- Cero texto cortado, símbolos ilegibles, glifos sustituidos, solapamientos o ecuaciones fuera de escala.

### 4.5 Óptica y cámara

El objeto matemático es el sujeto cinematográfico. Variar y motivar:

- gran plano general del espacio geométrico;
- macro de singularidad, discontinuidad, polo, cero, intersección, curvatura o residuo;
- dolly-in/dolly-out, travelling, tracking de puntos, orbitación, paneo, tilt, cambio de focal, cambio de perspectiva y profundidad de campo;
- cámara ortográfica para relaciones métricas y cámara perspectiva para profundidad/escala;
- capas de profundidad reales, sombras/proyecciones y parallax;
- planos simultáneos solo cuando se justifique por una aplicación lineal o correspondencia matemática;
- match cuts basados en invariantes o formas: recta→eje, círculo→raíz de unidad, contorno→serie, superficie→campo espectral, matriz→operador.

No mover la cámara porque sí. Cada movimiento debe expresar una operación: restringir, ampliar, proyectar, rotar, integrar, deformar, diagonalizar, muestrear, convolucionar o reconstruir.

### 4.6 Animación matemática progresiva

- Construir los objetos paso a paso, con causalidad visual: dato inicial, operación, resultado y verificación.
- Mostrar cómo una curva emerge de vectores; cómo una matriz actúa sobre una base; cómo un operador transforma una señal; cómo un límite aparece al cambiar una escala; cómo la ROC determina la interpretación de polos; cómo una solución cumple su ecuación.
- Parametrizar cada animación con tiempo normalizado, variable matemática y condiciones iniciales. Evitar el error de confundir segundos, fotogramas y fase.
- Utilizar motion design de precisión: easing coherente con dinámica, continuidad de velocidad cuando proceda, anticipación, seguimiento, estelas temporales y pausas contemplativas.
- Prohibido “hacer aparecer todo a la vez”. La composición se revela por dependencia lógica.

## 5. REGLA CIENTÍFICA Y PEDAGÓGICA PARA CADA SECUENCIA

Cada escena debe tener una columna matemática explícita. No basta un tema con una gráfica. En cada plano identifica:

1. **Objeto:** señal, espacio, operador, dominio, frontera, sistema, campo o ecuación.
2. **Definición e hipótesis:** dominio, regularidad, condiciones de frontera, convención de Fourier, unidades y variables.
3. **Relación matemática:** identidad, lema, teorema, fórmula de inversión, principio variacional o ecuación constitutiva.
4. **Derivación:** mostrar al menos los pasos que hacen comprensible la relación; no saltar de una fórmula a una aplicación.
5. **Representaciones equivalentes:** elegir entre dominio temporal/espacial, frecuencia, complejo, matriz, operador, geometría, espacio de fase, polos/ceros, dominio físico, simulación y solución.
6. **Aplicación:** demostrar qué problema resuelve el método y qué magnitudes observables produce.
7. **Límite:** hipótesis, error, aproximación, condición de estabilidad, resolución, incertidumbre o limitación del modelo.
8. **Conexión:** explicar visualmente de dónde viene el objeto y a qué objeto posterior se transforma.

Usa etiquetas de trazabilidad en documentación y, cuando haga falta, marcadores pequeños en pantalla:

- `[DEMOSTRACIÓN]`
- `[TEOREMA]`
- `[IDENTIDAD]`
- `[MODELO]`
- `[APROXIMACIÓN]`
- `[RESULTADO PUBLICADO]`
- `[CÁLCULO REPRODUCIBLE]`
- `[MARCO CLÁSICO]`
- `[FUENTE PENDIENTE]`

No confundas una visualización esquemática con reproducción experimental. No inventes señales ni datos y los presentes como medidas de artículos.

## 6. INVENTARIO TEMÁTICO QUE NO PUEDE DESAPARECER

El PDF v2 conserva las aplicaciones principales. El corpus bibliográfico añade temas que no deben perderse al reconstruir la obra. La arquitectura nueva puede redistribuir, ampliar o introducir secuencias adicionales; no tiene que respetar ciegamente el conteo anterior de 45/49 si la estructura científica requiere más planos.

### 6.1 Fundamentos de análisis y Fourier

- Ecuación del calor y motivación física de Fourier.
- Separación de variables, problemas de Sturm–Liouville y modos propios.
- Series trigonométricas y complejas; coeficientes, ortogonalidad y bases.
- Convergencia puntual y en norma; Dirichlet, Gibbs, Fejér si el corpus/NotebookLM lo incorpora.
- Espacios `L¹`, `L²`, `ℓ²`, producto interno, Cauchy–Schwarz, proyección ortogonal, Bessel y Parseval/Plancherel.
- Transformada continua, DTFT, DFT, FFT; convenciones de signo, normalización y pares de transformada.
- Distribuciones templadas, delta/peine de Dirac y límites.
- Muestreo, Nyquist–Shannon, Whittaker–Shannon, aliasing, anti-alias, resolución, Rayleigh, fuga y zero-padding.
- DFT como muestreo de DTFT/raíces de unidad, matriz de Fourier, Vandermonde, unitariedad, DIT/DIF Cooley–Tukey, complejidad.
- Convolución lineal/circular, OLA/OLS.
- Ventanas Hann/Hamming/Blackman; concentración de Slepian/DPSS; multitaper y supuestos.
- Residuos, extensión analítica, lema de Jordan y contorno: distinguirlo de inversión general `L²`.

### 6.2 Geometría compleja, diferencial y Nautilus

- Fasores positivos/negativos, simetría conjugada cuando aplica y elipses por pares ±k.
- Epiciclos ordenados por magnitud de coeficientes y truncamiento de banda `|k|≤K`: son operaciones diferentes.
- Fotografía real del Nautilus, máscara, contorno exterior, polígono, parametrización por longitud de arco, DFT, coeficientes, reconstrucción y error.
- Centroide de frontera y de área; tensores/covarianzas y ejes principales.
- Multivaluación polar y fallo de `r(θ)`; parametrización de frontera `z(s)`.
- Tangente, normal, curvatura, torsión cuando exista información 3D, círculo osculador y regularización.
- Diferenciar convergencia `L²`/`L∞`, Gibbs y singularidad geométrica de curvatura.
- Codificaciones cromáticas ortogonales: curvatura, fase, error y polaridad frecuencial.

### 6.3 Transformada Z — desarrollo obligatorio, no una mención

El Acto IV anterior fue demasiado corto y visualmente superficial. La nueva versión debe desarrollar de manera matemática y óptica:

- Transformada Z bilateral y unilateral, definición y regiones de convergencia.
- Relación con la Transformada de Laplace y mapeo `z=e^{sT_s}`, su periodicidad e imposibilidad de tratarlo como biyección global.
- Pares y propiedades: desplazamiento, convolución, modulación/escala cuando corresponda, diferenciación respecto de z, condiciones iniciales/estado.
- Inversión por integral de contorno y residuos, con ROC correctamente usada.
- Polos, ceros, multiplicidad, cancelaciones aparentes/removibles y estabilidad interna/externa.
- Causalidad y ROC: secuencias derechas, izquierdas y bilaterales; región exterior/interior/anular.
- Estabilidad BIBO: `Σ_n |h[n]| < ∞`; en el caso racional estable, círculo unidad contenido en la ROC. No reducir estabilidad a “polos dentro del círculo” sin decir para qué clase de sistema.
- Relación entre función de transferencia, ecuación en diferencias, respuesta impulsional y realización en espacio de estados.
- FIR/IIR, fase lineal FIR y simetría/antisimetría de coeficientes; estabilidad BIBO de FIR de longitud finita.
- Transformación bilineal, prewarping, distorsión frecuencial, diseño de filtros y respuestas de magnitud/fase/grupo retardo.
- Media móvil, cascada MAF, ceros/muescas y las discrepancias internas de parametrización del artículo de Terriche et al. (2022). Mantener ambas parametrizaciones hasta resolver fuente/figura, no escoger un número arbitrario.
- Mostrar los sistemas desde varias representaciones: ecuación, polos/ceros, respuesta impulsional, Bode, diagrama de bloques, convolución y trayectoria en el plano z.

### 6.4 Aplicaciones físicas y de ingeniería del v2

- Micro-redes navales, calidad de energía, periodicidad/THD y MAF.
- Diagnóstico MSE/polarimetría en tokamak DIII-D.
- Quaternion Fourier Transform (QFT) en corrientes eléctricas y diagnóstico de cojinetes; convención cuaterniónica y esfera de Stokes cuando esté respaldada.
- Generador síncrono de 370 MVA e instrumentación FBG.
- Accionamiento PMSM/direct-drive y dinámica multirresonante.
- BCI, EEG, SSVEP y zero-padding/FDCNN.
- Periodogramas de un bit y cuantización estocástica binario-signo.
- Identificación de espectro de carretera, suspensión magnetorreológica y control en frecuencia.
- fMRI GRAPPA/BGRAPPA; MIMO-SAR 3D, 0.1 THz según fuente exacta; FBP/tomografía.
- CDI y recuperación de datos de beamstop; SVD, condicionamiento y soporte de autocorrelación.
- Difracción escalar RASM/LS-ASM, Fresnel/Fraunhofer, espectro angular, SNR, LPC y reducción de muestras, con condiciones exactas de cada artículo.
- NLSE 1D, split-step Fourier, baja regularidad `H¹`, TDSE con masa efectiva dependiente de posición.
- Maxwell–Drude/metamateriales, teoría espectral de Maxwell en interfaces, absorción límite y resonancia de interfaz.
- Estabilidad de von Neumann de esquemas discretos: mantenerla separada de estabilidad BIBO y de ROC de Transformada Z.
- Fourier/Hilbert en grafos dirigidos, fase, operadores espectrales y geometría de grafos.

### 6.5 Otros temas que aparecen en los `.bib` y deben ser evaluados

No todos tienen por qué ser planos independientes, pero cada uno debe figurar en la matriz de trazabilidad y recibir una decisión editorial argumentada:

- Expansión en eigenfunciones generalizadas y expansión de singularidades para dispersión temporal de ondas.
- Motor de inducción lineal unilateral con método analítico casi-3D.
- Viga infinita sobre fundación Pasternak de dos parámetros bajo carga móvil.
- Ondas superficiales generadas por oscilación vertical submarina: solución analítica y validación numérica.
- Cálculos de wake-field en cavidades RF.
- Vibración no lineal de cascarón cilíndrico delgado agrietado.
- Concentración de operadores de Fourier en dos dominios y estimaciones de autovalores.
- Absorción límite, amplitud límite y resonancia de interfaz en Maxwell/metamateriales.
- Esquemas de diferencias para EDP hiperbólicas.
- NLSE de baja regularidad con frontera Neumann.
- Ecuación de onda desplazada en variedades armónicas no planas.
- Ecuación de onda fraccionaria en el tiempo.
- Denoising ECG basado en ecuación de Schrödinger.
- Ecuación fraccionaria amortiguada de calor/onda en retícula infinita, subordination y álgebras de Banach.
- Problema de Dirichlet de ondas en grafos estrella.
- Identificación de fuentes puntuales para ecuación biharmónica de onda con sensores dispersos.
- PSF de sistemas limitados por difracción con desenfoque y función hipergeométrica confluyente.
- Holoscopía/NFFT y reconstrucción volumétrica.
- Método de espectro angular con muestreo mínimo y difracción fuera de eje.
- Reconstrucción de imágenes THz por compressed sensing y deconvolución.
- Divisores de haz difractivos binarios.
- Gridding para radiometría de síntesis de apertura no uniforme.
- Reconstrucción fotónica interferométrica por deep learning.
- Comparación de algoritmos de reconstrucción fotoacústica con observador Hotelling canalizado.
- Back-projection rápido para tomografía de difracción/microondas de campo cercano.
- Interferometría punto-difracción de camino común.
- Super-resolución por iluminación estructurada.
- Difracción de rayos X/EBSD en Ge:Sb.
- Índice de refracción de lente a partir de frecuencia de franjas de interferograma de punto-difracción.
- Holografía de momento angular orbital sin difracción.
- Diseño óptico computacional de infrarrojo de onda larga.
- Separación tiempo/frecuencia en señales de comunicación inalámbrica de potencia de parques eólicos.
- Monitorización EEG no invasiva de ganado lechero.
- Análisis PSD de EEG durante REM/NREM y apnea obstructiva del sueño.
- Interpolación en dominio espacial de frecuencia para generación de jamming SAR (tratar con el alcance científico y restricciones de seguridad aplicables; no detallar construcción operativa de interferencia maliciosa).
- Fabricación de rejillas nanométricas y supresión de errores periódicos mediante análisis frecuencial.
- Transformada Fourier en medición de franjas de difracción Fraunhofer.

## 7. REGLAS MATEMÁTICAS CRÍTICAS

Antes de cada render, verifica en código, fuente y locución:

- convención de Fourier/DFT, signo, normalización, orden de bins y unidades;
- bin de Nyquist único para `N=4096`: `k=-2048` en representación centrada;
- simetría conjugada solo para secuencias reales, no para un contorno complejo arbitrario;
- diferencia entre selección de coeficientes por `|c_k|` y banda simétrica `|k|≤K`;
- Parseval y definición consistente de RMSE;
- centroide lineal de frontera frente a centroide de área;
- perímetro de contorno crudo frente a polígono simplificado y `Δs` calculado sobre el objeto exacto;
- curvatura de curva regularizada, `|z′(s)|`, singularidades y radio osculador;
- unidades de `ω` angular frente a `f` en Hz;
- Heisenberg/Gabor no es el límite de Rayleigh; DPSS, Rayleigh y mal condicionamiento CDI son mecanismos distintos;
- DTFT de `ℓ¹` frente a extensión `ℓ²` en sentido `L²`;
- cero-padding no aumenta la resolución física determinada por la observación;
- matriz DFT no normalizada frente a matriz unitaria `F_N/√N`;
- ROC, causalidad y estabilidad BIBO de Transformada Z;
- fase lineal FIR requiere simetría/antisimetría;
- estabilidad de von Neumann no equivale a estabilidad BIBO;
- convención QFT: lado de multiplicación, unidades, definición de componentes y orden de cuaterniones;
- supuestos de multitaper y reducción de varianza: no presentarla como ley universal exacta.

Para el Nautilus, mantener el carácter estrictamente 2D de la frontera observada. No inventar septos, cámaras internas, torsión ni volumen 3D a partir de una sola proyección.

## 8. PIPELINE TÉCNICO Y DE PRODUCCIÓN

Audita el stack instalado antes de diseñar otro motor. Reutiliza herramientas existentes adecuadamente:

- Manim/ManimGL según disponibilidad y licencia, para escenas matemáticas y cámara;
- LaTeX/LuaLaTeX/XeLaTeX + dvisvgm o herramienta vectorial equivalente para ecuaciones;
- Blender para escenas 3D físicas, geometría, luces y cámaras;
- SVG/PDF vectorial, Cairo/Pango, NumPy/SciPy/SymPy, OpenCV, Shapely, Pillow para utilidades y validación;
- FFmpeg para render, concatenación, audio, loudness, timecode y masterización;
- herramientas de edición/compuesto existentes si aportan algo verificable.

No hagas un backend alternativo basado únicamente en Pillow/OpenCV para sustituir un motor cinematográfico ya existente. Pillow/OpenCV pueden servir para máscaras, texturas, medición, thumbnails o QA, no para convertir toda la película en gráficas de atlas.

### 8.1 Etapas obligatorias

1. Inventario total de contenido, fuentes y dependencias.
2. Matriz afirmación → fuente/página/ecuación/figura → estado científico → plano → recurso visual.
3. Reescritura matemática y desarrollo de las derivaciones faltantes.
4. Biblia de dirección artística V3 con gramática óptica, tipográfica, cromática y de movimiento.
5. Replanteamiento de cada plano sin plantilla repetitiva.
6. Implementación de escenas con un pipeline común y datos/modelos compartidos.
7. Render por bloques reproducibles, manteniendo FPS, resolución, color, audio y timestamps consistentes.
8. Validación de cada plano: fotogramas clave, contacto, colisiones, legibilidad, continuidad, matemática, movimiento y sonido.
9. Montaje completo por actos; inspección de transiciones y la película entera.
10. Integración de locución grabada, música y efectos; mezcla final y mastering.
11. Exportación del máster en el formato/FPS oficialmente establecido, comprobado contra manifiesto actual.
12. Actualización del handoff, artefactos, hashes, pruebas y commit.

### 8.2 Perfil de entrega

Consulta el manifiesto actual antes de fijar resolución/FPS. El workprint anterior es 1920×1080/24 fps; el manifiesto histórico de GitHub decía 60 fps. No decidas que ese conflicto desapareció. Si se requiere 60 fps, la solución preferida es render nativo desde la escena a 60 fps; no duplicar imágenes ni usar optical flow destructivo de texto/equaciones sin validación exhaustiva.

### 8.3 Audio y voz

El SRT previo es texto de locución, no una grabación. No inventes la voz del usuario. No generes voz sintética sin autorización explícita. Se puede preparar timeline, silencios, música y efectos sincronizados, pero se debe declarar con claridad cuando la voz esté pendiente. Música y SFX deben dejar headroom y espacio espectral/dinámico para la locución.

## 9. CONTROL DE CALIDAD CINEMATOGRÁFICO

Cada plano pasa por una ficha que incluya:

- función matemática irrepetible;
- continuidad de objetos desde el plano previo y anticipación del siguiente;
- construcción parametrizada y correcta;
- precisión de trazos, ejes, unidades, color y tipografía;
- contraste/legibilidad real al tamaño final y en reproducción normal;
- dirección óptica: cámara, lente/proyección, foco, profundidad y movimiento;
- tempo de entrada/salida y posibilidad de contemplación;
- no redundancia visual;
- correspondencia exacta ecuación–objeto;
- inspección de principio, centro, final y transiciones, más revisión temporal sistemática;
- ausencia de colisiones tipográficas y de geometría;
- validación de audio y sincronía.

Un contacto sheet oscuro con fórmulas microscópicas no es prueba de excelencia. Los trazos tenues no deben desaparecer y los trazos gruesos no deben tapar la geometría. La tipografía debe poder leerse en una pantalla 1080p normal.

**Prohibido aprobar un plano solo porque el MP4 decodifica o CI está verde.** CI valida software; no valida cinematografía.

## 10. ARQUITECTURA DE PRODUCCIÓN Y ENTREGABLES

Mantén en el repositorio:

- `docs/continuity/DFT_STUDIO_HANDOFF.md` — estado exacto y siguiente acción;
- `docs/art_direction/DFT_STUDIO_CINEMATIC_BIBLE_V3.md` — lenguaje visual rector;
- `docs/scientific/DFT_STUDIO_CONTENT_TRACEABILITY_V3.md` — matriz completa de contenido/fuentes;
- `docs/scientific/DFT_STUDIO_HEISENBERG_GALOIS_RESEARCH_NOTE.md` — recuperación/verificación del tema, solo cuando se obtenga su fuente exacta;
- manifiesto de planos actualizado, timeline, scripts, config, fuentes, QA y checksums.

Entregables esperados:

1. Prompt maestro de continuidad (este documento).
2. Biblia cinematográfica V3.
3. Matriz de trazabilidad del corpus completo.
4. Guion maestro actualizado, con todas las notas NotebookLM recuperadas.
5. Los planos y escenas reescritos/implementados con la gramática V3.
6. Render por acto y película continua.
7. Guion de locución final, SRT y audio real o estado explícito de grabación pendiente.
8. Música, SFX y mezcla sincronizada.
9. Fuentes de escenas, recursos vectoriales, assets, manifiestos, informes y hojas de contacto.
10. Máster inspeccionado y reproducible.
11. Commit y handoff persistente.

## 11. ESTADO ACTUAL REGISTRADO AL CREAR ESTE PROMPT

- Repo: `ValentinoAlvarado/DFT_Computational_Laboratory`; rama `main`.
- HEAD comprobado durante la creación de este prompt: `af5928a883d548e052a5828a857bdbb7ac07a2a6`. Debe volver a comprobarse al iniciar cualquier sesión posterior.
- Handoff existente: `docs/continuity/DFT_STUDIO_HANDOFF.md`.
- V2: PDF de 24 páginas disponible en `/mnt/data/DFT-STUDIO_Guion_Definitivo_v2.pdf`.
- BibTeX: cinco archivos A–E, 55 registros visibles en total.
- Workprint V2: seis actos concatenados, 31:38, 1920×1080, 24 fps, música/SFX temporal, sin voz grabada. No es un máster aprobado.
- V3: hay scripts locales de parche/render/contact sheet en `/mnt/data/dft_production/build/` y pruebas visuales en `/mnt/data/dft_production/v3_direction_test/`. La hoja de contacto del build de 50 segmentos no está aprobada; ese build incluye el segmento adicional 3.3 que no está en el PDF v2 y es material de diagnóstico.
- Nautilus: existe paquete Acto III con fotografía, máscara, SVG, reporte y JSON completo de 4096 coeficientes. Verifica sus hashes y metadatos. La curva representa la frontera 2D visible, no volumen anatómico.
- Voz: no hay grabación del usuario ni autorización de voz sintética.
- Discrepancias pendientes: 45 declarados vs 49 identificadores en el cuerpo del PDF; el workprint tiene 50 segmentos porque incluye el 3.3 suplementario; 57 fuentes históricas vs 55 registros BibTeX visibles; manifiesto histórico 60 fps vs workprint 24 fps; notas NotebookLM con contenido exacto por recuperar; tema Heisenberg–Galois por localizar/verificar.

## 12. PRIMERA EJECUCIÓN DESPUÉS DE PEGAR ESTE PROMPT

No vuelvas a escribir un informe genérico. Ejecuta, en este orden:

1. Recupera el estado real de GitHub y lee el handoff actual.
2. Valida que todos los cinco `.bib`, el PDF v2, los documentos del corpus y el ZIP estén accesibles; genera un inventario determinista y deduplicado por DOI/título.
3. Recupera las tres notas NotebookLM (incluida la referencia exacta Heisenberg–Galois) a partir de los archivos/conversaciones disponibles. Si realmente no están accesibles, documenta con precisión qué se inspeccionó y qué no se pudo recuperar; no pidas al usuario que repita los temas que ya identificó.
4. Construye la matriz completa de contenido y fuente: cada artículo, teorema, identidad, demostración, método, aplicación y laguna.
5. Audita el guion v2 contra esa matriz. Identifica todos los temas ausentes, breves, incorrectamente secuenciados o presentados sin derivación. Conserva la Transformada Z como bloque matemático sustancial y recupera los temas NotebookLM omitidos.
6. Escribe/actualiza la Biblia cinematográfica V3 y el manifiesto de planos. Sustituye radicalmente los paneles/tarjetas y la estética de dashboard.
7. Diseña un sistema de escenas que permita múltiples representaciones matemáticas por fenómeno y evite repetir la misma visualización. Renderiza una prueba comparativa con una escena de Fourier, una de transformada Z, una aplicación física y una escena del Nautilus; la prueba debe ser representativa de la nueva gramática completa, no un nuevo piloto aislado.
8. A partir de la aceptación interna del estándar por controles objetivos, propaga la corrección a todos los actos y rehace la película completa. Mantén cada cambio trazable y reversible.

No pidas permiso para acciones autorizadas por el usuario. No te detengas en planeamiento. No afirmes que el resultado es definitivo hasta inspeccionar el máster completo.

## 13. INSTRUCCIÓN FINAL

**La película anterior no es el patrón que se debe pulir; es material de contenido y movimiento que debe reconstruirse cinematográficamente.**

Recupera todo el conocimiento de las fuentes y de NotebookLM. Demuestra la matemática en pantalla. Construye cada figura con geometría parametrizada. Haz que las ecuaciones emerjan del fenómeno y que la cámara enseñe relaciones que una gráfica estática no puede mostrar. Usa el silencio, la oscuridad, el espacio, el movimiento y la óptica como herramientas de exposición científica. No reduzcas el proyecto a un dashboard animado.

Tu prioridad es producir la película completa de DFT-STUDIO con rigor, belleza formal, profundidad matemática y continuidad audiovisual.

---

# APÉNDICE A — CATÁLOGO DE LOS REGISTROS BIBTEX ENTREGADOS

Este catálogo conserva títulos según los cinco archivos `.bib` suministrados. Para autores, DOI, revista, volumen, páginas y metadatos completos, consulta el archivo BibTeX original; no reconstruyas campos a partir de este resumen.

### A — Análisis complejo y residuos — 6 registros
Archivo rector: `A. Análisis complejo y residuos.bib`

- Generalised eigenfunction expansion and singularity expansion methods for canonical time-domain wave scattering problems (2025; DOI 10.1016/j.wavemoti.2024.103421)
- Quasi-3D Analytic Method of the Single-Sided Linear Induction Motor With the Ladder Secondary (2021; DOI 10.1109/TIE.2020.3047059)
- Semi-analytical solution for calculating effective length of infinite axially loaded beam on two-parameter Pasternak foundation under a moving load (2026; DOI 10.1016/j.soildyn.2025.109767)
- Surface wave generation due to vertical oscillations of an underwater shaking table: Analytical solution and numerical validation (2025; DOI 10.1016/j.oceaneng.2025.122808)
- A simple, flexible technique for RF cavity wake-field calculations (2023; DOI 10.1088/1748-0221/18/11/P11004)
- Analytical approach for nonlinear vibration response of the thin cylindrical shell with a straight crack (2023; DOI 10.1007/s11071-023-08460-4)

### B — Análisis armónico y teoría espectral — 5 registros
Archivo rector: `B. Análisis armónico y teoría espectral.bib`

- Spectral theory for Maxwell's equations at the interface of a metamaterial. Part II: Limiting absorption, limiting amplitude principles and interface resonance (2022; DOI 10.1080/03605302.2022.2051188)
- Improved bounds for the eigenvalues of prolate spheroidal wave functions and discrete prolate spheroidal sequences (2021; DOI 10.1016/j.acha.2021.04.002)
- Hilbert Transform on Graphs: Let There Be Phase (2025; DOI 10.1109/LSP.2025.3560170)
- Power quality assessment using signal periodicity independent algorithms-A shipboard microgrid case study (2022; DOI 10.1016/j.apenergy.2021.118151)
- Eigenvalue estimates for Fourier concentration operators on two domains (2024; DOI 10.1007/s00205-024-01979-9)

### C — Ecuaciones diferenciales parciales — 10 registros
Archivo rector: `C. Ecuaciones diferenciales parciales.bib`

- An Analysis of a Family of Difference Schemes for Solving Hyperbolic Partial Differential Equations (2025; DOI 10.3390/math13172840)
- A constructive low-regularity integrator for the one-dimensional cubic nonlinear Schrodinger equation under Neumann boundary condition (2023; DOI 10.1093/imanum/drac075)
- The Shifted Wave Equation on Non-flat Harmonic Manifolds (2024; DOI 10.1007/s12220-023-01474-9)
- Boundary value problem for the time-fractional wave equation (2024; DOI 10.31489/2024M2/124-134)
- Schrodinger Equation Based ECG Signal Denoising (2022; DOI 10.1016/j.cjph.2021.11.029)
- On the Analytical and Numerical Solutions of the One-Dimensional Nonlinear Schrodinger Equation (2021; DOI 10.1155/2021/3094011)
- Representation of solution for fractional damped heat and wave equation on an infinite lattice via subordination techniques and Banach algebras (2025; DOI 10.1016/j.jmaa.2025.129742)
- Solution to the Dirichlet Problem of the Wave Equation on a Star Graph (2023; DOI 10.3390/math11204234)
- Identifying point sources for biharmonic wave equation from the scattered fields at sparse sensors (2026; DOI 10.1088/1361-6420/ae3fc7)
- Numerical solutions of the time-dependent Schrodinger equation with position-dependent effective mass (2023; DOI 10.1002/num.23006)

### D — Óptica y procesamiento de imágenes — 20 registros
Archivo rector: `D. Óptica y procesamiento de imágenes.bib`

- Improvements of measuring the width of Fraunhofer diffraction fringes using Fourier transform (2015; DOI 10.1016/j.ijleo.2015.07.202)
- Analytical Model of Point Spread Function under Defocused Degradation in Diffraction-Limited Systems: Confluent Hypergeometric Function (2024; DOI 10.3390/photonics11050455)
- Efficient holoscopy image reconstruction (2012; DOI 10.1364/OE.20.021247)
- Modeling off-axis diffraction with the least-sampling angular spectrum method (2023; DOI 10.1364/OPTICA.490223)
- Terahertz spectral image reconstruction based on compressed sensing and deconvolution theory (2026; DOI 10.1080/00387010.2025.2525369)
- Resampled angular spectrum method for describing scalar diffraction with high accuracy (2026; DOI 10.1016/j.optcom.2026.133503)
- Binary diffractive beam splitters with arbitrary diffraction angles (2007; DOI 10.1364/OL.32.000448)
- The Gridding Method for Image Reconstruction of Nonuniform Aperture Synthesis Radiometers (2015; DOI 10.1109/LGRS.2014.2335413)
- Image reconstruction algorithm based on frequency-wavenumber decoupling for three-dimensional MIMO-SAR imaging (2020; DOI 10.1364/OE.382857)
- Deep learning-based image reconstruction for photonic integrated interferometric imaging (2022; DOI 10.1364/OE.469582)
- Comparison of photoacoustic image reconstruction algorithms using the channelized Hotelling observer (2013; DOI 10.1117/1.JBO.18.2.026009)
- A Fast Back-Projection Approach to Diffraction Tomography for Near-Field Microwave Imaging (2019; DOI 10.1109/LAWP.2019.2939476)
- Recovering Missing Data in Coherent Diffraction Imaging (2021; DOI 10.1137/20M134767X)
- A BAYESIAN APPROACH TO GRAPPA PARALLEL FMRI IMAGE RECONSTRUCTION INCREASES SNR AND POWER OF TASK DETECTION (2025; DOI 10.1214/24-AOAS1962)
- Simple quasi-common path point diffraction interferometer with adjustable fringe contrast and carrier frequency (2015; DOI 10.2971/jeos.2015.15042)
- Investigation on Super-resolution Image Reconstruction for Structured Illumination Microscopy in the Spatial Domain (2022; DOI 10.3788/gzxb20225111.1118002)
- Features of structural changes in mosaic Ge:Sb according to X-ray diffractometry and electron backscatter diffraction data (2019; DOI 10.15407/spqeo22.04.381)
- Non-destructive measurement of lens refractive index based on point diffraction interferogram fringe frequency and numerical modeling (2026; DOI 10.1364/OE.592119)
- Diffraction-free orbital angular momentum holography (2025; DOI 10.1364/OE.539970)
- Design of Long. Wave Infrared Planar Computational Diffraction Optical System (2024; DOI 10.3788/AOS240515)

### E — Procesamiento digital de señales y telecomunicaciones — 14 registros
Archivo rector: `E. Procesamiento digital de señales y telecomunicaciones.bib`

- Nonlinear Identification with Constraints in Frequency Domain of Electric Direct Drive with Multi-Resonant Mechanical Part (2021; DOI 10.3390/en14217190)
- Quaternion Fourier Transform spectral analysis of electrical currents for bearing faults detection and diagnosis (2022; DOI 10.1016/j.ymssp.2021.108656)
- A Method for Road Spectrum Identification in Real-Vehicle Tests by Fusing Time-Frequency Domain Features (2026; DOI 10.3390/computation14020036)
- Improved motional Stark effect signal processing using fast Fourier transform spectral analysis (2021; DOI 10.1063/5.0043325)
- A Zero-Padding Frequency Domain Convolutional Neural Network for SSVEP Classification (2022; DOI 10.3389/fnhum.2022.815163)
- Increasing the Speed of Multiscale Signal Analysis in the Frequency Domain (2023; DOI 10.3390/electronics12030745)
- Improving Behavior Monitoring of Free-Moving Dairy Cows Using Noninvasive Wireless EEG Approach and Digital Signal Processing Techniques (2023; DOI 10.3390/app131910722)
- Frequency-Domain Attribute Learning of FBG Signals for Synchronous Generator Mode Analysis (2025; DOI 10.1109/LSENS.2025.3637206)
- Separation characteristics between time domain and frequency domain of wireless power communication signal in wind farm (2020; DOI 10.1186/s13638-019-1573-3)
- EEG Power Spectral Analysis of Abnormal Cortical Activations During REM/NREM Sleep in Obstructive Sleep Apnea (2021; DOI 10.3389/fneur.2021.643855)
- Fast Generation of Deceptive Jamming Signal Against Spaceborne SAR Based on Spatial Frequency Domain Interpolation (2022; DOI 10.1109/TGRS.2021.3065312)
- A novel frequency-domain control strategy for semi-active suspensions with reduced hardware demands (2026; DOI 10.1016/j.ymssp.2025.113600)
- Uniform fabrication method for large area nanostructure gratings by suppressing scanning etching periodic errors based on frequency domain analysis (2025; DOI 10.1016/j.jmapro.2025.02.028)
- Digital Spectral Analysis by means of the Method of Averag Modified Periodograms Using Binary-Sign Stochastic Quantization of Signals (2021; DOI 10.21122/2220-9506-2021-12-3-220-229)

# APÉNDICE B — TEMAS OBLIGATORIOS A RECUPERAR DE NOTEBOOKLM

Los nombres de las notas referidas en el historial del proyecto son:

- *Vacío Silencioso* — Módulo I.
- *Silencio Absoluto* — Módulo II.
- *Silencio Interior* — Módulo III.

No se transcribe aquí contenido que no se haya podido abrir literalmente. El siguiente agente debe recuperar los documentos exactos y extraer: estructura temática, secuencia de conceptos, teoremas, demostraciones, ecuaciones, conexiones, aplicaciones, referencias, reservas y recomendaciones de puesta en escena. Debe buscar expresamente el tema **Heisenberg–Galois** y cualquier otra propuesta recordada por el usuario que no figure en el PDF v2. La ausencia en el v2 no demuestra ausencia en las notas.

---

## 18. Fuentes complementarias recuperadas después de crear este prompt

Además de las cinco bibliografías `.bib` y el PDF v2, el paquete `DFT_STUDIO_FULL_FILM_BUILD` contiene un storyboard anterior de 42 escenas (`FILM-0001_SCRIPT_ES.md`, `FILM-0001_49MIN_TIMELINE.csv`, `FILM-0001_SHOT_MANIFEST.json`). No es la autoridad narrativa actual ni obliga a producir 49:00 exactos. Se conserva como fuente de progresión didáctica, dirección de cámara, lente, composición y transiciones.

Su progresión fundamental debe recuperarse donde v2 haya comprimido pasos: problema de representación; ecuación del calor; separación de variables; condiciones de contorno; modos; senos/cosenos; superposición; ortogonalidad; proyección y coeficientes; Parseval; Gibbs; Euler; módulo/fase; rotación; cadena de epiciclos; muestreo; matriz DFT; simetría; aliasing/leakage; lectura espectral; FFT Cooley–Tukey y mariposas; convolución/filtrado; Nautilus (foto, máscara, contorno único, arco, coeficientes, cadena, trazado, error); audio/vibración; ingeniería eléctrica; imagen y límites; síntesis. La correspondencia completa está en `docs/production/DFT_STUDIO_LEGACY_42_SCENE_INTEGRATION_V3.md`.

## 19. Desarrollo ampliado obligatorio de Transformada Z

No reducir la Transformada Z a cuatro gráficos. El capítulo V3 debe derivar y visualizar: (1) transformada bilateral; (2) unilateral y condiciones iniciales; (3) ROC y secuencias derecha/izquierda/bilaterales; (4) desplazamiento, escalamiento y convolución; (5) inversión por contorno/residuos; (6) sistemas LTI y ecuaciones en diferencias; (7) polos/ceros y respuesta sobre el círculo unitario; (8) estabilidad BIBO y diferencia causal/estable; (9) FIR/IIR y condiciones reales de fase lineal; (10) transformada bilineal, frequency warping y prewarping; (11) filtros MAF en cascada; (12) representación en espacio de estados y relación con autovalores. El desarrollo matemático, fórmulas e hipótesis están en `docs/scientific/DFT_STUDIO_Z_TRANSFORM_CHAPTER_V3.md`.

## 20. Heisenberg–Galois

El usuario confirma que NotebookLM propuso este contenido. No aparece en el texto inspeccionado del PDF v2, las cinco bibliografías ni el storyboard legado. Las tres notas NotebookLM siguen sin estar accesibles como archivos textuales. No inventar una identidad ni un teorema. Recuperar el pasaje exacto, definición, fuente primaria, hipótesis y conclusión. La nota de recuperación está en `docs/scientific/DFT_STUDIO_HEISENBERG_GALOIS_RECOVERY_V3.md`.

## 21. Manifiesto V3 plano por plano

El PDF v2 contiene 49 identificadores únicos, aunque la portada declara 45. El workprint V2 anterior tiene un segmento sintético adicional `3.3` no presente en el PDF. El inventario fuente completo y la traducción visual se conservan en `docs/production/DFT_STUDIO_SHOT_MANIFEST_V3.md` y cinco partes `DFT_STUDIO_SHOT_MANIFEST_V3_PART_01.md`–`PART_05.md`. No acotar la obra al conteo de portada ni atribuir 3.3 al v2.

---

## 22. CURRENT V3 IMPLEMENTATION STATUS (2026-12-05 — MUST REVALIDATE ON SESSION START)

The V3 Manim source is now a single chronological camera sequence, not a dashboard or four-camera mosaic. It builds a Fourier/heat proof, bilateral/unilateral Z-transform with distinct ROCs and BIBO, Fraunhofer aperture/Fourier diffraction, and the exact original Nautilus photograph/2D contour/4096-bin DFT. The Nautilus chain shows nine dominant vectors plus an exact residual resultant; its RMSE identity remains separate and belongs to symmetric-band truncation only.

Files in `main` at the latest verified state:
- `production/manim/scenes/cinematic_language_v3.py` — commit `3051b075b7aeb91077578834eabf27fe2a024714`.
- `production/manim/render_cinematic_language_v3.py` — commit `2f02c8dd74406a6be0857c4cb5dda7c2f367fe01`.
- `production/manim/validate_cinematic_language_v3.py` — commit `525547c4bddcf6f693f18c2cd04c5d4519b6c543`.
- `assets/digital-twin/nautilus/nautilus_source_primary.webp.b64` — the original user-supplied WebP encoded as base64, verified against SHA-256 `f1e9194f662148e2aedd5bc97d13a768c8910007e8becacad6be460752f29184`.
- `assets/digital-twin/nautilus/nautilus_outer_silhouette_v3.svg` — source-coordinate display path, 506 points, viewBox `0 0 1500 1024`.
- `.github/workflows/art-direction-proof.yml` — includes Ruff/pytest/compile/source validation at 1920×1080/60 fps and Manim render only after checks.

The latest local `py_compile` and `validate_cinematic_language_v3.py` passed. The math/asset validator reported:
- Source raster 1500×1024; original SHA-256 matches.
- DFT N=4096, bins −2048…2047; unique Nyquist −2048.
- Full inverse max error `8.87922587470104e-13 px`.
- Symmetric-band RMSE equals Parseval tail for K=1,7,31,127,256,1024,2047 within floating-point tolerance.
- Nine dominant coefficient vectors plus the residual vector close to the full sum within `4.0194366942304643e-13` over 17 phases.
- Right-/left-sided Z examples correctly share the rational function `z/(z-a)` with distinct ROCs; causal and anticausal BIBO examples validated.

Do not overstate this: no Manim render has yet been produced. The local container lacks Manim, Blender, dvisvgm and Ruff. GitHub Actions jobs for the latest attempts still fail before any runner is assigned (`runner_id=0`, `steps=[]`, `logs_url=null`). This is a runner-allocation issue with no useful job logs, not evidence that the V3 scene is artistically approved or even rendered. The repository quality workflow and V3 render workflow must be rechecked at session start.

The complete 49-plane V3 shot manifest is split into five committed parts with one unique mathematical operation, visual translation, and optical/camera specification per plane. Latest part commits: index `6e88c7914c845b99ff2e223c4b65cfae3f0cce0d`; P01 `90993d2cc30821f871f30e4d4e1ccd33a4db5f71`; P02 `298068fdeb29a212acdd78e677fd7e05ccaf40da`; P03 `54560a835917ee46a45d11ef59275bd789203ccd`; P04 `19728dd9e1db7561c19d411309501076e9d8f7ae`; P05 `1609148abb10b3148c9db82667483deba20fd051`.

The exact original NotebookLM notes remain inaccessible as readable source text. Never invent the “Heisenberg–Galois” relationship or claim it appears in a verified source. Recover the note itself before adding its mathematical formulation. The current V3 sequence is a direction/content test, not the complete film; all 49 plans and any additional NotebookLM topics still need full production.