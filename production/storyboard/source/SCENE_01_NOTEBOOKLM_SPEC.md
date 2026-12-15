# ESCENA 1 (`00:00 – 03:16` · **196 s**)
## La Matriz Unitaria \\(\mathbf{U}_N\\), Raíces \\(W_N\\) y Conservación de Parseval en \\(\mathbb{C}^N\\)
*(Arco I — Núcleo Algebraico de la DFT, Fuga Espectral y Convolución)*

---

## 1. Objetivo Científico, Problema Real, Hipótesis y Resultados Demostrables

* **Objetivo científico:** Demostrar geométrica y algebraicamente que la Transformada Discreta de Fourier (DFT) de longitud \\(N\\) es un operador lineal sobre \\(\mathbb{C}^N\\) construido con las raíces \\(N\\)-ésimas de la unidad \\(W_N = e^{-i2\pi/N}\\), cuya versión sin normalizar \\(\mathbf{F}_N\\) escala la energía por un factor \\(N\\), mientras que su versión normalizada \\(\mathbf{U}_N = \mathbf{F}_N / \sqrt{N}\\) constituye una transformación **unitaria** exacta que preserva el producto interno y la norma euclidiana en \\(\mathbb{C}^N\\).
* **Problema real:** En cómputo científico, óptica computacional e ingeniería de señales, la DFT suele implementarse con la convención \\(\mathbf{F}_N\\) (sin factor \\(1/\sqrt{N}\\), como en `numpy.fft.fft`). Confundir \\(\mathbf{F}_N\\) con un operador unitario conduce a errores sistemáticos de escala en el balance energético de Parseval, en la inversión matricial (\\(\mathbf{F}_N^{-1} = \frac{1}{N}\mathbf{F}_N^H\\), no \\(\mathbf{F}_N^H\\)) y en el acoplamiento entre dominios. Adicionalmente, el guion de la escena debe aclarar la coexistencia notacional en las fuentes entre \\(\mathbf{F}_N\\) y \\(\mathbf{W}_N\\) para la misma matriz de Vandermonde-Fourier.
* **Hipótesis:** Si se define la raíz primitiva \\(W_N = e^{-i2\pi/N}\\) y la matriz \\((\mathbf{F}_N)_{k,n} = W_N^{kn}\\) para \\(k,n \in \{0,\dots,N-1\}\\), entonces:
  1. Las sumas de potencias \\(\sum_{k=0}^{N-1} W_N^{k(n-m)}\\) se anulan exactamente cuando \\(n \not\equiv m \pmod N\\) (formando polígonos cerrados en \\(\mathbb{C}\\)) y valen \\(N\\) cuando \\(n \equiv m \pmod N\\).
  2. Por tanto, \\(\mathbf{F}_N^H \mathbf{F}_N = N\mathbf{I}_N\\), de donde \\(\mathbf{U}_N = \mathbf{F}_N/\sqrt{N}\\) satisface \\(\mathbf{U}_N^H \mathbf{U}_N = \mathbf{I}_N\\) y conserva exactamente la energía \\(\|\mathbf{U}_N \mathbf{x}\|_2^2 = \|\mathbf{x}\|_2^2\\).
* **Resultados cuantitativos que se demostrarán en pantalla:**
  * Error de unitariedad \\(\|\mathbf{U}_N^H\mathbf{U}_N - \mathbf{I}_N\|_F\\) en precisión de máquina (\\(\sim 10^{-15}\\) en doble flotante `float64` para \\(N=8\\) y \\(N=64\\); valor exacto reportado dinámicamente desde la simulación).
  * Conservación exacta de energía: \\(\|\mathbf{F}_8 \mathbf{x}\|_2^2 / \|\mathbf{x}\|_2^2 = 8.000000\\) frente a \\(\|\mathbf{U}_8 \mathbf{x}\|_2^2 / \|\mathbf{x}\|_2^2 = 1.000000\\).
  * Reconstrucción inversa con error cuadrático relativo \\(\|\mathbf{x} - \mathbf{U}_N^H(\mathbf{U}_N\mathbf{x})\|_2 / \|\mathbf{x}\|_2 \sim 10^{-15}\\).

---

## 2. Guion Narrativo y Explicación Matemática Progresiva

> **Convención de pantalla:** Siguiendo el estándar de `DFT_Computational_Laboratory`, en pantalla solo aparecen objetos matemáticos, ecuaciones, símbolos, unidades, etiquetas breves y referencias de figura; la narración corre como pista de audio separada.

### Bloque 1 (`00:00 – 00:24`) — El vector discreto \\(\mathbf{x}\in\mathbb{C}^N\\) y el reloj \\(W_N\\)
* **Narración (Locución, ~55 palabras a 140 ppm):**
  *«Toda secuencia finita de \\(N\\) muestras complejas habita un espacio de dimensión finita: \\(\mathbb{C}^N\\). Para analizarla sin suposiciones externas, dividimos el círculo unitario en exactamente \\(N\\) pasos angulares iguales mediante la raíz primitiva de la unidad \\(W_N\\). Cada potencia \\(W_N^{kn}\\) es un fasor unitario que rota a una frecuencia discreta \\(\Omega_k = 2\pi k / N\\).»*
* **Derivación y variables:**
  \\[x[n] \in \mathbb{C} \quad (n = 0, 1, \dots, N-1), \qquad \mathbf{x} = \begin{bmatrix} x & x & \cdots & x[N-1] \end{bmatrix}^T \in \mathbb{C}^N\\]
  \\[W_N := e^{-i\frac{2\pi}{N}}, \qquad \Omega_k = \frac{2\pi k}{N}\;\text{rad/muestra}, \qquad (W_N^k)^N = e^{-i 2\pi k} = 1 \quad\\]

### Bloque 2 (`00:24 – 00:58`) — La matriz de Vandermonde-Fourier \\(\mathbf{F}_N\\) como detector de fase
* **Narración (~78 palabras):**
  *«Al reunir todas las potencias \\(W_N^{kn}\\) para cada frecuencia \\(k\\) y cada instante \\(n\\), emerge la matriz de Fourier \\(\mathbf{F}_N\\), un caso particular de matriz de Vandermonde. Su fila \\(k\\)-ésima multiplica muestra a muestra al vector \\(\mathbf{x}\\), midiendo su correlación con la exponencial compleja de frecuencia \\(\Omega_k\\). La DFT no es una fórmula aislada: es un operador lineal que proyecta \\(\mathbf{x}\\) sobre \\(N\\) direcciones complejas simultáneamente.»*
* **Ecuaciones:**
  \\[X[k] = \sum_{n=0}^{N-1} x[n]\,e^{-i\frac{2\pi kn}{N}} = \sum_{n=0}^{N-1} x[n]\,W_N^{kn} \quad (k = 0,\dots,N-1) \quad\\]
  \\[\mathbf{X} = \mathbf{F}_N \mathbf{x}, \qquad (\mathbf{F}_N)_{k,n} = W_N^{kn} = e^{-i\frac{2\pi kn}{N}} \quad\\]
  *(Nota de transparencia en pantalla: \\(\mathbf{F}_N \equiv \mathbf{W}_N\\) en la notación de Vandermonde-Fourier)*.

### Bloque 3 (`00:58 – 01:38`) — Ortogonalidad por suma geométrica y cancelación poligonal
* **Narración (~92 palabras):**
  *«¿Por qué estas \\(N\\) filas separan las frecuencias sin interferencia? Calculemos el producto hermítico \\(\mathbf{F}_N^H \mathbf{F}_N\\). Cada entrada \\((m,n)\\) suma los \\(N\\) fasores \\(W_N^{k(n-m)}\\). Cuando \\(m\\) es distinto de \\(n\\), la razón \\(r = W_N^{n-m}\\) es una raíz de la unidad distinta de uno: por la suma geométrica finita, los \\(N\\) vectores giran formando un polígono cerrado cuyo extremo regresa exactamente al origen. Solo en la diagonal, donde \\(m = n\\), todos los fasores apuntan a \\(1\\) y se alinean sumando \\(N\\).»*
* **Derivación completa:**
  \\[(\mathbf{F}_N^H \mathbf{F}_N)_{m,n} = \sum_{k=0}^{N-1} \overline{W_N^{km}}\,W_N^{kn} = \sum_{k=0}^{N-1} W_N^{-km} W_N^{kn} = \sum_{k=0}^{N-1} W_N^{k(n-m)} \quad\\]
  Sea \\(r = W_N^{n-m} = e^{-i2\pi(n-m)/N}\\):
  - **Caso \\(n \equiv m \pmod N\\):** \\(r = 1 \implies \sum_{k=0}^{N-1} 1 = N\\).
  - **Caso \\(n \not\equiv m \pmod N\\):** \\(r \neq 1\\) y \\(r^N = e^{-i2\pi(n-m)} = 1\\), luego:
    \\[\sum_{k=0}^{N-1} r^k = \frac{1 - r^N}{1 - r} = \frac{1 - 1}{1 - r} = 0 \quad \text{(hipótesis: } N \ge 2,\; n,m\in\{0,\dots,N-1\}\text{)}.\\]
  - **Conclusión matricial:**
    \\[(\mathbf{F}_N^H \mathbf{F}_N)_{m,n} = N\delta_{m,n} \implies \mathbf{F}_N^H \mathbf{F}_N = N\mathbf{I}_N \quad\\]

### Bloque 4 (`01:38 – 02:10`) — Unitariedad de \\(\mathbf{U}_N = \mathbf{F}_N / \sqrt{N}\\)
* **Narración (~74 palabras):**
  *«Esta identidad revela un matiz decisivo: la matriz estándar \\(\mathbf{F}_N\\) es ortogonal salvo escala, pero no es unitaria; multiplica la energía por \\(N\\). Para obtener una rotación pura en \\(\mathbb{C}^N\\), dividimos por la raíz cuadrada de \\(N\\). La matriz normalizada \\(\mathbf{U}_N\\) satisface \\(\mathbf{U}_N^H \mathbf{U}_N = \mathbf{I}_N\\). Su inversa coincide exactamente con su traspuesta conjugada, invirtiendo el análisis sin costo algebraico adicional.»*
* **Ecuaciones:**
  \\[\mathbf{U}_N := \frac{1}{\sqrt{N}}\mathbf{F}_N \implies \mathbf{U}_N^H \mathbf{U}_N = \frac{1}{N}\mathbf{F}_N^H \mathbf{F}_N = \mathbf{I}_N, \qquad \mathbf{U}_N^{-1} = \mathbf{U}_N^H \quad\\]
  \\[\mathbf{F}_N^{-1} = \frac{1}{N}\mathbf{F}_N^H \quad\\]

### Bloque 5 (`02:10 – 02:50`) — Teorema de Parseval finito e inversión exacta
* **Narración (~90 palabras):**
  *«Al ser \\(\mathbf{U}_N\\) unitaria, preserva la geometría euclidiana de \\(\mathbb{C}^N\\): el producto interno y la norma al cuadrado permanecen invariantes al cruzar al dominio espectral. En el experimento con \\(N=8\\) y \\(N=64\\), la energía total en frecuencia bajo \\(\mathbf{F}_N\\) crece proporcionalmente a \\(N\\), mientras que bajo \\(\mathbf{U}_N\\) iguala la energía temporal hasta la precisión de máquina. Aplicando \\(\mathbf{U}_N^H\\), cada componente regresa al dominio temporal reconstruyendo \\(\mathbf{x}\\) con residuo nulo.»*
* **Derivación de Parseval finito en \\(\mathbb{C}^N\\):**
  Para todo \\(\mathbf{x}, \mathbf{y} \in \mathbb{C}^N\\), definiendo \\(\tilde{\mathbf{X}} = \mathbf{U}_N \mathbf{x}\\) y \\(\tilde{\mathbf{Y}} = \mathbf{U}_N \mathbf{y}\\):
  \\[\langle \tilde{\mathbf{X}}, \tilde{\mathbf{Y}} \rangle = \tilde{\mathbf{Y}}^H \tilde{\mathbf{X}} = \mathbf{y}^H \mathbf{U}_N^H \mathbf{U}_N \mathbf{x} = \mathbf{y}^H \mathbf{I}_N \mathbf{x} = \langle \mathbf{x}, \mathbf{y} \rangle\\]
  Tomando \\(\mathbf{y} = \mathbf{x}\\):
  \\[\|\mathbf{U}_N \mathbf{x}\|_2^2 = \sum_{k=0}^{N-1} |\tilde{X}[k]|^2 = \sum_{n=0}^{N-1} |x[n]|^2 = \|\mathbf{x}\|_2^2, \qquad \sum_{k=0}^{N-1} |X[k]|^2 = N\sum_{n=0}^{N-1} |x[n]|^2 \quad (\text{con } \mathbf{X}=\mathbf{F}_N\mathbf{x})\\]
  \\[x[n] = \frac{1}{N}\sum_{k=0}^{N-1} X[k]\,W_N^{-kn} \iff \mathbf{x} = \mathbf{U}_N^H (\mathbf{U}_N \mathbf{x}) \quad\\]

### Bloque 6 (`02:50 – 03:16`) — Cierre cuantitativo y transición hacia el truncamiento (Escena 2)
* **Narración (~58 palabras):**
  *«En dimensión finita, sobre la rejilla exacta de las \\(N\\) raíces de la unidad, la ortogonalidad y la conservación de energía son exactas. Pero ¿qué ocurre cuando una señal física real no cabe en un múltiplo entero de períodos dentro de la ventana de observación? La respuesta rompe esta simetría perfecta y da origen a la fuga espectral.»*

---

## 3. Desglose de Planos Numerados (Total exacto: **196 s**)

| Plano | Tiempo | Duración | Encuadre y Composición | Movimiento de Cámara | Acciones, Elementos 2D/3D, Proyecciones y Transición |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **E1.1** | `00:00–00:24` | **24 s** | Plano dividido 50/50 en 2D/3D ligero: izquierda, círculo unitario \\(\|z\|=1\\) en \\(\mathbb{C}\\); derecha, secuencia discreta \\(\mathbf{x}\in\mathbb{C}^8\\) en tallos 3D (altura \\(=\|x[n]\|\\), color \\(=\arg x[n]\\)). | *Push-in* suave (5 %) sobre el círculo unitario al aparecer los vértices \\(W_8^k\\). | Se dibujan los 8 vértices \\(W_8^k = e^{-i2\pi k/8}\\) sobre \\(\|z\|=1\\) con arcos angulares \\(\Omega_k=2\pi k/8\\). Un puntero recorre los vértices en sentido horario mientras en la parte inferior aparece \\(W_N = e^{-i2\pi/N}\\). **Transición:** el círculo se despliega en 8 filas horizontales hacia el centro. |
| **E1.2** | `00:24–00:58` | **34 s** | Plano frontal centrado: mosaico matricial \\(8\times 8\\) de \\(\mathbf{F}_8\\) en el centro; vector columna \\(\mathbf{x}\\) a la derecha y vector resultado \\(\mathbf{X}\\) a la izquierda. | Estático con micro-paneo lateral hacia la fila \\(k=2\\) al resaltar la proyección espectral. | Cada celda \\((k,n)\\) muestra un pequeño fasor unitario \\(W_8^{kn}\\) y un fondo cromático cíclico de fase \\([-\pi,\pi)\\). La fila \\(k\\) se ilumina, desliza sobre \\(\mathbf{x}\\) multiplicando elemento a elemento y proyecta su suma vectorial en \\(X[k]\\). **Transición:** \\(\mathbf{F}_8\\) se duplica y conjuga-traspone hacia la izquierda para formar \\(\mathbf{F}_8^H \mathbf{F}_8\\). |
| **E1.3** | `00:58–01:38` | **40 s** | Composición 60/40: a la izquierda, la matriz producto \\(8\times 8\\) \\(\mathbf{F}_8^H \mathbf{F}_8\\); a la derecha, dos visores vectoriales cabeza-cola (superior: celda diagonal \\(m=n=2\\); inferior: celda fuera de diagonal \\(m=1, n=2\\)). | *Zoom-in* progresivo hacia los dos visores vectoriales durante el despliegue de los 8 fasores; retorno al plano general al completar la matriz. | En el visor inferior (\\(m\neq n\\)), los 8 fasores unitarios \\(W_8^{k(n-m)}\\) se concatenan cabeza-cola formando un octágono cerrado exacto en \\((0,0)\\), apagando la celda matricial a valor \\(0\\). En el visor superior (\\(m=n\\)), los 8 fasores apuntan a \\(+1\\) y alcanzan longitud \\(8.0\\). **Transición:** las 8 celdas diagonales se elevan en Z hasta altura \\(8\\). |
| **E1.4** | `01:38–02:10` | **32 s** | Vista isométrica 3D (elevación \\(35^\circ\\), azimut \\(-45^\circ\\)) sobre la superficie de alturas \\(\|(\mathbf{F}_8^H\mathbf{F}_8)_{m,n}\|\\). | Órbita lenta de \\(15^\circ\\) alrededor de la diagonal principal mientras cae la escala \\(1/N\\). | La diagonal muestra 8 columnas de altura \\(N=8\\) y ceros planos fuera de ella. Se aplica el factor \\(1/\sqrt{N}\\) a ambos operadores (\\(\mathbf{U}_8 = \mathbf{F}_8/\sqrt{8}\\)): las columnas descienden suavemente de altura \\(8\\) a altura exacta \\(1.0\\), formando la matriz identidad \\(\mathbf{I}_8\\) y exhibiendo \\(\mathbf{U}_N^{-1}=\mathbf{U}_N^H\\). **Transición:** barrido vertical a vista ortogonal para el balance energético. |
| **E1.5** | `02:10–02:50` | **40 s** | Composición tripartita: izquierda, barra de energía temporal \\(\|\mathbf{x}\|_2^2\\); centro, reconstrucción progresiva de \\(x[n]\\) en el plano complejo/temporal; derecha, barras comparativas \\(\|\mathbf{F}_N\mathbf{x}\|_2^2\\) vs. \\(\|\mathbf{U}_N\mathbf{x}\|_2^2\\). | Plano fijo en trípode virtual con *zoom* focal sobre las barras numéricas al escalar de \\(N=8\\) a \\(N=64\\). | Se acumulan los modos \\(k=0\dots N-1\\) de la IDFT reconstruyendo \\(\mathbf{x}\\) exactamente al llegar al último índice. La barra de \\(\mathbf{F}_8\mathbf{x}\\) marca \\(8\times\|\mathbf{x}\|_2^2\\) (y salta a \\(64\times\\) con \\(N=64\\)), mientras la barra de \\(\mathbf{U}_N\mathbf{x}\\) permanece anclada al mismo nivel que \\(\|\mathbf{x}\|_2^2\\) con error relativo \\(\sim 10^{-15}\\). **Transición:** las barras se comprimen en una tabla de telemetría inferior. |
| **E1.6** | `02:50–03:16` | **26 s** | Plano general limpio: espectro discreto de una sinusoide *on-picket* (\\(\Omega_0 = 2\pi\cdot 2/8\\)) en una única barra nítida, con panel inferior de métricas verificadas. | *Dolly-back* suave mientras la frecuencia \\(\Omega_0\\) comienza a desplazarse fuera del bin \\(k=2\\). | Se muestran los indicadores finales (\\(\|\mathbf{U}_N^H\mathbf{U}_N-\mathbf{I}_N\|_F\\), razón de energía \\(1.000000\\)). En los últimos 6 s, el pico único en \\(k=2\\) empieza a vibrar al desalinear \\(\Omega_0\\) hacia \\(k=2.5\\). **Transición:** corte limpio por continuidad espacial hacia la Escena 2 (eje de frecuencias en dB). |

**Verificación de suma:** \\(24 + 34 + 40 + 32 + 40 + 26 = \mathbf{196\text{ s}}\\) (`03:16` exactos).

---

## 4. Diseño de Experimentos Reproducibles

* **Experimento 1A — Ortogonalidad y Unitariedad Matricial (\\(N=8\\) y \\(N=64\\)):**
  * **Parámetros y condiciones iniciales:**
    - \\(N \in \{8, 64\}\\), tipo de dato `np.complex128` (doble precisión IEEE-754).
    - Señal de prueba determinista reproducible (semilla fija `seed=42` para la componente compleja): combinación de dos armónicos coherentes en \\(N=8\\) más una perturbación compleja normalizada:
      \\[x[n] = 1.2\,e^{i\frac{2\pi(1)n}{8}} + 0.7\,e^{-i\frac{2\pi(2)n}{8}} + 0.35\,e^{i(0.4n + 0.8)} \quad (n=0,\dots,N-1)\\]
  * **Algoritmo:**
    1. Generar rejilla de índices \\(k, n \in \{0,\dots,N-1\}\\) y matriz \\(\mathbf{F}_N[k,n] = \exp(-i 2\pi k n / N)\\).
    2. Definir \\(\mathbf{U}_N = \mathbf{F}_N / \sqrt{N}\\).
    3. Calcular \\(\mathbf{G}_F = \mathbf{F}_N^H \mathbf{F}_N\\) y \\(\mathbf{G}_U = \mathbf{U}_N^H \mathbf{U}_N\\).
    4. Calcular \\(\mathbf{X} = \mathbf{F}_N \mathbf{x}\\), \\(\tilde{\mathbf{X}} = \mathbf{U}_N \mathbf{x}\\), y reconstrucciones \\(\hat{\mathbf{x}}_F = \frac{1}{N}\mathbf{F}_N^H \mathbf{X}\\), \\(\hat{\mathbf{x}}_U = \mathbf{U}_N^H \tilde{\mathbf{X}}\\).
    5. Contrastar contra `np.fft.fft(x)` y `np.fft.fft(x, norm="ortho")`.
  * **Métricas verificables:**
    - Norma de Frobenius del error de unitariedad: \\(\varepsilon_{\text{unit}} = \|\mathbf{U}_N^H \mathbf{U}_N - \mathbf{I}_N\|_F\\).
    - Razón energética sin normalizar: \\(R_F = \|\mathbf{X}\|_2^2 / \|\mathbf{x}\|_2^2\\) (esperado \\(= N\\)).
    - Razón energética unitaria: \\(R_U = \|\tilde{\mathbf{X}}\|_2^2 / \|\mathbf{x}\|_2^2\\) (esperado \\(= 1\\)).
    - Error relativo de reconstrucción: \\(\varepsilon_{\text{rec}} = \|\mathbf{x} - \hat{\mathbf{x}}_U\|_2 / \|\mathbf{x}\|_2\\).
  * **Nota de rigor:** No se precalculan ni inventan dígitos específicos de salida fuera de la cota IEEE-754 (\\(\sim 10^{-15}\\)); la escena debe leer los valores reales calculados por el módulo numérico de `dft_studio` en tiempo de compilación del render.

---

## 5. Diseño Visual Cinematográfico

* **Paleta y mapa cromático de fase:**
  - Fondo técnico oscuro (`#0B101B` azul pizarra profundo) con retícula ortogonal al 8 % de opacidad.
  - **Mapa cíclico de fase \\(\arg(z) \in [-\pi, \pi)\\):** paleta perceptualmente uniforme (`twilight` / HSV calibrado en luminancia) para colorear cada celda de \\(\mathbf{F}_N\\) y cada tallo de \\(\mathbf{x}\\).
  - **Jerarquía de acentos:** Blanco marfil (`#F8FAFC`) para vectores de base y ecuaciones activas; cian (`#38BDF8`) para el dominio unitario \\(\mathbf{U}_N\\); ámbar (`#F59E0B`) para el factor de escala \\(N\\) en \\(\mathbf{F}_N\\); verde esmeralda (`#10B981`) para la coincidencia diagonal \\(m=n\\) y conservación energética.
* **Profundidad e iluminación:** En `E1.4`, las columnas de \\(\mathbf{F}_8^H \mathbf{F}_8\\) se renderizan en `ThreeDScene` con sombreado direccional suave, manteniendo las ecuaciones HUD fijadas a cámara (`add_fixed_in_frame_mobjects`) para evitar perspectiva ilegible.
* **Cero diapositivas estáticas:** Todo elemento matemático muta por transformación continua (`Transform`, `ReplacementTransform`, `UpdateFromAlphaFunc`, `ValueTracker`) acoplado a los datos reales de NumPy.

---

## 6. Sincronización de Ecuaciones y Fenómenos Visuales

| Instante | Fenómeno Visual en Pantalla | Ecuación / Dato Sincronizado en HUD |
| :---: | :--- | :--- |
| `00:08` | Aparición de los 8 vértices sobre \\(\|z\|=1\\) | \\(W_8 = e^{-i2\pi/8},\quad \Omega_k = \frac{2\pi k}{8}\\) |
| `00:28` | Despliegue del mosaico \\(8\times 8\\) de fasores | \\(\mathbf{X} = \mathbf{F}_8\mathbf{x},\quad (\mathbf{F}_8)_{k,n} = W_8^{kn}\\) |
| `01:08` | Cierre del octágono vectorial en \\((0,0)\\) para \\(m=1, n=2\\) | \\(\sum_{k=0}^{7} W_8^{k(2-1)} = \frac{1-W_8^8}{1-W_8} = 0\\) |
| `01:22` | Alineación colineal de 8 fasores hacia \\(+8\\) para \\(m=n=2\\) | \\(\sum_{k=0}^{7} W_8^{0} = 8 \implies \mathbf{F}_8^H\mathbf{F}_8 = 8\mathbf{I}_8\\) |
| `01:46` | Descenso 3D de columnas de altura \\(8 \to 1\\) | \\(\mathbf{U}_8 = \frac{1}{\sqrt{8}}\mathbf{F}_8,\quad \mathbf{U}_8^H\mathbf{U}_8 = \mathbf{I}_8\\) |
| `02:24` | Emparejamiento exacto de barras \\(\|\mathbf{x}\|_2^2\\) y \\(\|\mathbf{U}_N\mathbf{x}\|_2^2\\) | \\(\|\mathbf{U}_N\mathbf{x}\|_2^2 = \|\mathbf{x}\|_2^2,\quad \|\mathbf{F}_N\mathbf{x}\|_2^2 = N\|\mathbf{x}\|_2^2\\) |
| `02:56` | Telemetría de error y vibración inicial del bin \\(k=2\\) | \\(\|\mathbf{U}_N^H\mathbf{U}_N-\mathbf{I}_N\|_F \sim 10^{-15}\\) |

---

## 7. Diseño Sonoro, Narración y Ritmo Dramático

* **Narración:** Voz técnica sobria y articulada a **140 palabras/minuto** (~447 palabras totales para los 196 s, dejando ~4 s totales de respiración entre bloques para que el espectador lea la cancelación geométrica y la caída 3D de la diagonal).
* **Diseño sonoro (SFX físicos):**
  - *Pulso sutil de reloj discreto* en cada salto angular de \\(W_8^k\\) (`E1.1`).
  - *Acorde armónico progresivo* que se apaga a silencio limpio cuando el polígono fuera de la diagonal cierra en \\((0,0)\\) (`E1.3`), frente a un *unísono resonante* cuando \\(m=n\\) suma \\(N\\).
  - *Barrido grave descendente* sincronizado con el escalado 3D de altura \\(N \to 1\\) (`E1.4`).
* **Ritmo dramático:** Arranque contemplativo (`E1.1–E1.2`), clímax de demostración geométrica en la cancelación poligonal (`E1.3`), resolución elegante en la identidad 3D (`E1.4–E1.5`) y tensión de cierre al romper la coherencia del bin (`E1.6`).

---

## 8. Especificación Técnica para ManimCE (`1920×1080 · 60 FPS`)

* **Ubicación sugerida en el repositorio:** `production/manim/v5/scene_01_unitary_dft_parseval.py` (consumiendo el núcleo numérico de `src/dft_studio/`).
* **Clases y funciones principales:**
  - `Scene01UnitaryDFTParseval(ThreeDScene)`: escena maestra de 196 s orquestada mediante seis métodos privados (`_shot_e1_1_roots_of_unity`, ..., `_shot_e1_6_coherence_break`).
  - `compute_dft_unitary_experiment(n_points: int, seed: int = 42) -> UnitaryExperimentResult`: dataclass con `x`, `F`, `U`, `G_F`, `G_U`, `X_unnorm`, `X_unitary`, `x_rec`, `unitarity_err`, `energy_ratio_F`, `energy_ratio_U`, `rec_err`.
  - `build_phasor_mosaic(matrix: np.ndarray, cell_size: float) -> VGroup`: construye la matriz de fasores con flechas unitarias y fondo coloreado por fase.
  - `animate_head_to_tail_sum(vectors: np.ndarray, axes: Axes, color) -> VGroup`: anima la suma poligonal de raíces de la unidad.
* **Dependencias:** `manim>=0.22.1`, `numpy>=1.26`, `pytest>=8.0` (según `pyproject.toml` del repositorio).
* **Pseudocódigo de ejecución y secuencia:**
  ```python
  class Scene01UnitaryDFTParseval(ThreeDScene):
      def construct(self):
          exp8 = compute_dft_unitary_experiment(n_points=8, seed=42)
          exp64 = compute_dft_unitary_experiment(n_points=64, seed=42)
          self._shot_e1_1_roots_of_unity(exp8, duration=24.0)
          self._shot_e1_2_vandermonde_matrix(exp8, duration=34.0)
          self._shot_e1_3_orthogonality_polygons(exp8, duration=40.0)
          self._shot_e1_4_unitary_normalization_3d(exp8, duration=32.0)
          self._shot_e1_5_parseval_and_idft(exp8, exp64, duration=40.0)
          self._shot_e1_6_metrics_and_transition(exp8, duration=26.0)
  ```
* **Pruebas matemáticas obligatorias (`tests/test_scene01_math.py`):**
  1. `test_unitarity_frobenius_norm`: `np.linalg.norm(U.conj().T @ U - np.eye(N), 'fro') < 1e-12` para \\(N \in \{8, 64\}\\).
  2. `test_parseval_energy_conservation`: `abs(np.sum(np.abs(U @ x)**2) - np.sum(np.abs(x)**2)) < 1e-12` y `abs(np.sum(np.abs(F @ x)**2) - N * np.sum(np.abs(x)**2)) < 1e-11`.
  3. `test_matches_numpy_fft`: `np.allclose(U @ x, np.fft.fft(x, norm='ortho'))` y `np.allclose(U.conj().T @ (U @ x), x)`.

---

## 9. Continuidad (Entrada, Salida y Transición a Escena 2)

* **Estado visual de entrada:** Negro técnico (`#0B101B`) con retícula ortogonal tenue emergiendo en el primer segundo.
* **Estado visual de salida (`03:16`):** Espectro discreto de una sinusoide inicialmente *on-picket* en \\(k=2\\) cuya frecuencia acaba de desplazarse fuera del bin hacia \\(k=2.5\\), provocando la aparición incipiente de energía en los bins vecinos.
* **Transición exacta hacia Escena 2 (`Truncamiento, Núcleo Sinc, Fuga Espectral y el Límite del Zero-Padding`):** La cámara realiza un *morph* directo del eje vertical lineal de magnitudes \\(|X[k]|\\) hacia la escala logarítmica en decibelios (\\(\text{dB}\\)) de la Escena 2, revelando la envolvente continua \\(|\operatorname{sinc}|\\) responsable de la fuga espectral.

---

## Criterios de Aceptación Verificables (Escena 1)

- [ ] **Duración exacta:** El MP4 renderizado de `Scene01UnitaryDFTParseval` a `1920×1080 @ 60 FPS` (`H.264 / yuv420p`) dura exactamente **`196.0 s`** (`11 760` fotogramas \\(\pm 1\\) fotograma).
- [ ] **Pruebas matemáticas aprobadas:** `pytest` pasa al 100 % las aserciones de unitariedad, equivalencia con `np.fft.fft(..., norm="ortho")` y conservación de Parseval para \\(N=8\\) y \\(N=64\\).
- [ ] **Rigor de pantalla:** Cero texto narrativo largo en pantalla; únicamente ecuaciones, símbolos, valores experimentales calculados en tiempo de ejecución y unidades (`rad/muestra`).
- [ ] **Revisión visual humana:** Inspección del MP4 completo y su hoja de contacto confirmando: (a) cierre exacto en \\((0,0)\\) de los polígonos para \\(m\neq n\\); (b) legibilidad sin solapamientos de la superficie 3D en `E1.4`; (c) igualdad visual de alturas en las barras de \\(\|\mathbf{x}\|_2^2\\) y \\(\|\mathbf{U}_N\mathbf{x}\|_2^2\\) en `E1.5`.

---
⏸️ **Escena 1 completada.** Escribe **`CONTINUAR`** para desarrollar con el mismo nivel de detalle la **Escena 2** (*Truncamiento, Núcleo Sinc, Fuga Espectral y el Límite del Zero-Padding*, `03:30` · 210 s).