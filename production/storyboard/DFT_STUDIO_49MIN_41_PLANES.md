# AUDITORÍA Y GUIÓN INTEGRAL: *EL ESPECTRO Y EL PLANO COMPLEJO* (DFT-STUDIO)

**Convenciones Epistémicas:**
* **`[A]` Explícito:** Ecuación, teorema, parámetro o resultado publicado textualmente en las fuentes del cuaderno.
* **`[B]` Derivado:** Deducción matemática directa a partir de ecuaciones o teoremas explícitos del corpus.
* **`[C]` No sustentado / Laguna:** Formulación estándar de la literatura requerida para completar el arco curricular (p. ej., desarrollo analítico formal de la Transformada Z), ausente como derivación explícita en los artículos de investigación del corpus.

**Regla Visual Innegociable:** En pantalla **no existen diapositivas, párrafos ni pantallas de texto explicativo**. Toda demostración ocurre mediante geometría paramétrica 2D/3D, epiciclos, fasores, matrices cromáticas, superficies $|H(z)|$, mapas de fase, diagramas de polos/ceros, espectrogramas y tablas de métricas. En pantalla solo se renderizan fórmulas con su convención, símbolos, unidades, etiquetas breves y referencias. Toda explicación verbal reside exclusivamente en la **Locución**.

---

## 1. AUDITORÍA MATEMÁTICA Y CORRECCIONES CRÍTICAS

| Objeto Auditado | Error / Imprecisión Detectada | Evidencia Documental | Formulación Corregida y Etiqueta |
| :--- | :--- | :--- | :--- |
| **Inversión de Fourier vs. Integración por Residuos** | Confundir la fórmula general de inversión en $L^2(\mathbb{R})$ con la evaluación por residuos en $\mathbb{C}$. | *Schrodinger Equation Based ECG Signal Denoising*; *Fourier.pdf*; *Generalised eigenfunction expansion...*. | **`[A]`** En $L^2(\mathbb{R})$, la inversión $\mathcal{F}^{-1}$ se define como límite en media (`l.i.m.`) sobre $\mathbb{R}$ sin requerir extensión compleja. La integración por residuos exige: (i) extensión meromorfa en $\mathbb{C}$, (ii) anulación del arco exterior $C_R$ (Lema de Jordan para $t>0$ o $t<0$), (iii) semi-residuos $\pm i\pi\operatorname{Res}$ si hay polos reales, y (iv) en SEM puede fallar para tiempos tempranos $t < t_0$ o en presencia de cortes de ramificación. |
| **Convergencia DTFT en $\ell^2(\mathbb{Z})$** | Asumir convergencia puntual uniforme de la serie DTFT para toda señal de energía finita. | *Improved bounds for the eigenvalues...*; *Eigenvalue estimates...*. | **`[A]`** Para $x \in \ell^1(\mathbb{Z})$ la serie converge absoluta y uniformemente a una función continua en $\mathbb{T}$. Para $x \in \ell^2(\mathbb{Z}) \setminus \ell^1(\mathbb{Z})$ (p. ej., filtro ideal $\text{sinc}$), la DTFT converge **en norma $L^2([-1/2, 1/2])$** (`l.i.m.`) y satisface la identidad de Parseval-Plancherel. |
| **Fuga Espectral Exacta vs. Aproximación Asintótica** | Presentar $\operatorname{sinc}(k-k_p-\alpha_p)$ como fórmula exacta sin restringir el entorno del pico ni el residuo dipolar. | *Improved motional Stark effect...* (Makowski & Victor, 2021) Ecs. (6), (8)–(9), (18)–(22). | **`[A]`** La expresión **exacta** de la DFT rectangular de $M$ puntos es la suma geométrica de Dirichlet (Ec. 6) con polos en $\pm f_p$. La forma $\operatorname{sinc}$ (Ecs. 8–9, 21–22) es una **aproximación asintótica** válida para $k \simeq k_p$ ($|\epsilon_p| = |\pi(k_p-k+\alpha_p)/M| \ll 1$) con término de error dipolar $\mathcal{O}(1/\min[k_p])$. |
| **Muescas del Filtro MAF, ROC y Estabilidad BIBO** | Situar erróneamente muescas o omitir la cancelación polo-cero en $z=1$ y la ROC exacta. | *Power quality assessment...* (Terriche et al., 2022) Ecs. (19)–(23), Figs. 5–8 [132–137]. | **`[B]`** $H_{\text{MAF}}(z) = \frac{1}{N_k}\frac{1-z^{-N_k}}{1-z^{-1}}$ posee ceros en $z_m = e^{j 2\pi m/N_k}$ ($m=1,\dots,N_k-1$); el polo aparente en $z=1$ se cancela con el cero en $z=1$ ($H_{\text{MAF}}(1)=1$). Todos los polos residen en $z=0 \implies \text{ROC} = \{z\in\mathbb{C} : |z|>0\}$, que incluye $|z|=1$ (estabilidad BIBO incondicional). Tras demodulación síncrona, los armónicos $6h\pm 1$ se mapean a órdenes pares ($100, 200, 300\dots\text{ Hz}$ para $50\text{ Hz}$), anulados por la cascada $T_W = 0.02/2, 0.02/4, 0.02/2\text{ s}$. |
| **Etiquetas `[A]`/`[B]`/`[C]` en Transformada Z** | Etiquetar como `[A]` fórmulas de Transformada Z no impresas textualmente en el corpus. | *Syllabus ee410-analisis-de-sistemas.pdf* Caps. 6, 7, 9 [651–655]. | **`[C]`** El Syllabus lista temáticamente Transformada Z bilateral/unilateral, pares, propiedades, ED, función de transferencia, polos/ceros y espacios de estado, remitiendo a Oppenheim & Schafer (1989), pero **no imprime las ecuaciones explícitas**. Por tanto, las fórmulas generales de Transformada Z, inversión por contorno Z y transformada bilineal se etiquetan **`[C]`** (laguna explícita del corpus), mientras $H_{\text{MAF}}(z)$ es **`[B]`**. |
| **Parámetros FBG, QFT, SSVEP y Naval** | Errores previos en notas: $f_s=2\text{ kHz}$ en FBG, omisión de factor $2$ en $S_3$, $35$ sujetos en BETA:SSVEP. | Dureck et al. (2025); Egole Rikam et al. (2022); Gao et al. (2022); Terriche et al. (2022). | **`[A]`** Corregido: FBG usa **$f_s=1000\text{ Hz}$**, 4 transductores (12 FBGs), $21\text{ h}$, generador **$370\text{ MVA}$** ($310\text{ MW} \to -5.6\text{ MW}$), ventanas $50\text{ Hz}$ y $2\text{ Hz}$ sin filtro previo [299–301]; QFT usa $S_3(f) = 2\operatorname{Im}_j\{P_{uv}(f)\}$; BETA:SSVEP tiene **70 sujetos** (40 clases, $89.99\%$ y $167.36\text{ bpm}$ a $1.0\text{ s}$); Naval usa $5\text{ kHz}$ (Fluke) y $100\text{ kHz}$ (dSPACE-1006) con transitorio de **$0.025\text{ s}$**. |

---

## 2. TESIS NARRATIVA Y MAPA CURRICULAR

### 2.1 Tesis Narrativa
La Transformada de Fourier, la DFT, la Transformada Z y sus extensiones hipercomplejas o sobre grafos son **manifestaciones geométricas de un único principio espectral**: proyectar señales y operadores sobre modos propios en el círculo unitario $\mathbb{T}$ y su extensión analítica al plano complejo $\mathbb{C}$. El tránsito del continuo al computador digital introduce discretización, soporte finito y cuantización; las fracturas resultantes (aliasing, fuga espectral, efecto de rejilla y mal condicionamiento exponencial) gobiernan tanto el control de un reactor de fusión y una micro-red naval como la reconstrucción fMRI, el radar de terahercios y las ondas en metamateriales.

### 2.2 Mapa Curricular y Presupuesto Exacto de Tiempo (**49:00** = 2940 s)

| Acto | Rango Temporal | Duración | Escenas | Planos | Suma Verificada |
| :--- | :---: | :---: | :--- | :--- | :---: |
| **Acto I: Intuición, Continuo y Epiciclos** | `00:00 – 07:30` | **07:30** | Esc. 1 (`03:30`), Esc. 2 (`04:00`) | `P01–P06` | $450\text{ s}$ |
| **Acto II: Discretización, DTFT en $\ell^2$, DFT y Parseval** | `07:30 – 13:30` | **06:00** | Esc. 3 (`06:00`) | `P07–P10` | $360\text{ s}$ |
| **Acto III: FFT, Fuga, Zero-Padding, Welch y Slepian/DPSS** | `13:30 – 23:00` | **09:30** | Esc. 4 (`05:30`), Esc. 5 (`04:00`) | `P11–P17` | $570\text{ s}$ |
| **Acto IV: Plano Z, ROC, Polos/Ceros y Filtros FIR/IIR** | `23:00 – 29:00` | **06:00** | Esc. 6 (`06:00`) | `P18–P21` | $360\text{ s}$ |
| **Acto V: Fronteras Físicas e Ingenieriles (1 plano/caso)** | `29:00 – 46:00` | **17:00** | Esc. 7 (`05:30`), Esc. 8 (`07:00`), Esc. 9 (`04:30`) | `P22–P39` | $1020\text{ s}$ |
| **Acto VI: Límites Fundamentales y Lagunas del Corpus** | `46:00 – 49:00` | **03:00** | Esc. 10 (`03:00`) | `P40–P41` | $180\text{ s}$ |
| **TOTAL PELÍCULA** | `00:00 – 49:00` | **49:00** | **10 Escenas** | **41 Planos** | **$2940\text{ s}$** |

---

## 3. GUION ESCENA POR ESCENA Y STORYBOARD PLANO POR PLANO

### ACTO I: INTUICIÓN, CONTINUO Y EPICICLOS COMPLEJOS (`00:00 – 07:30` | **07:30**)

#### ESCENA 1: Del Espacio Funcional $L^2(\mathbb{R})$ al Contorno Complejo (`00:00 – 03:30` | **03:30**)
* **Objetivo:** Formalizar $\mathcal{F}$ en $L^1 \cap L^2$ y $L^2(\mathbb{R})$ (`l.i.m.`) y distinguir la inversión de Fourier sobre $\mathbb{R}$ de la evaluación por residuos en $\mathbb{C}$.
* **Ecuaciones en Pantalla:**
  * `[A]` $\hat{f}(\omega) = \int_{-\infty}^{\infty} f(t)e^{-i\omega t}\,dt$, $\; f(t) = \underset{N\to\infty}{\text{l.i.m.}} \frac{1}{2\pi}\int_{-N}^{N}\hat{f}(\omega)e^{i\omega t}\,d\omega$ ($f \in L^2(\mathbb{R})$).
  * `[A]` $\mathcal{F}\{\delta(t)\}=1$, $\mathcal{F}\{1\}=2\pi\delta(\omega)$ ($\mathcal{S}'(\mathbb{R})$).
  * `[A]` Evaluación meromorfa ($t>0$, Lema de Jordan): $f(t) = i\sum_{\operatorname{Im} z_k > 0} \operatorname{Res}[\hat{f}(z)e^{izt}, z_k]$; si $\operatorname{Im} z_0 = 0$: $\text{P.V.} + i\pi\operatorname{Res}$.

| Plano | Dur. | Figura | Construcción Geométrica, Transformaciones y Escala | Cámara y Trayectoria | Transición |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P01** | `01:00` | `[1.a]` | Vector $\mathbf{v}\in\mathbb{R}^3 \to \mathbb{R}^N$ ($N=8,32,256$) refinando su grilla hasta converger a $f(t)\in L^2(\mathbb{R})$; truncamientos $f_N(t)=\operatorname{sinc}(t)\mathbb{1}_{[-N,N]}$ convergiendo en norma $L^2$ hacia $\Pi(\omega)$. Escala $t\in[-10,10]$. | *Dolly-in* suave desde $\mathbb{R}^3$ hacia el plano $(t, f(t))$ con *tracking* de la norma $\|f-f_N\|_2 \to 0$. | Corte por simetría sobre $\Pi(\omega) \to \mathcal{S}'(\mathbb{R})$. |
| **P02** | `01:15` | `[1.b]` | Superficie 3D $|\hat{f}(z)|$ sobre $z=u+iv\in\mathbb{C}$ ($\operatorname{Re} z \in [-6,6], \operatorname{Im} z \in [-4,4]$). El eje real $\operatorname{Im} z=0$ se ilumina como sección transversal; contorno semicircular $C_R^+$ ($t>0$) se cierra rodeando polos $z_k$ y se deforma en micro-círculos $\gamma_k$. | Órbita cenital de $45^\circ$ descendiendo hacia el plano $z$; *zoom* en el cierre del arco $C_R^+ \to 0$. | El arco $C_R^+$ se invierte a $C_R^-$ para $t<0$ y un polo toca $\operatorname{Im} z = 0$. |
| **P03** | `01:15` | `[1.c]` | Indentación de contorno $C_\epsilon$ bordeando polo real $x_0$ (semi-residuo $-i\pi\operatorname{Res}$); al lado, contraejemplo SEM donde $C_R$ no se anula para $t < t_0$ (frente de onda directo). | *Split-screen* ortogonal 2D: plano $z$ (izquierda) vs. onda causal $u(x,t)$ (derecha). | Un único polo conjugado se desdobla en dos fasores rotatorios sobre $\mathbb{T}$. |

* **Locución:** *"En $L^2(\mathbb{R})$, la transformada inversa converge en energía cuadrática sobre el eje real. Solo cuando el espectro admite extensión meromorfa y el arco al infinito se anula, Cauchy transforma la integral impropia en una suma exacta de residuos."*

---

#### ESCENA 2: Secuencia Protagonista de Epiciclos Complejos (`03:30 – 07:30` | **04:00**)
* **Objetivo:** Demostrar la síntesis armónica discreta mediante epiciclos complejos: frecuencias positivas vs. negativas, trazado de curvas cerradas en $\mathbb{C}$ y convergencia del error RMS.
* **Ecuaciones en Pantalla:**
  * `[B]` $z[n] = \sum_{k=-K}^{K} c_k e^{j \frac{2\pi}{N} k n}$, $\; c_k = \frac{1}{N} \sum_{n=0}^{N-1} z[n] e^{-j \frac{2\pi}{N} k n}$ (convención centrada $k \in \{-N/2,\dots,N/2-1\}$).
  * `[B]` Error RMS de reconstrucción truncada a orden $K$: $\text{RMSE}(K) = \sqrt{\frac{1}{N}\sum_{n=0}^{N-1} |z[n] - z_K[n]|^2} = \sqrt{\sum_{|k|>K} |c_k|^2}$ (Parseval).

| Plano | Dur. | Figura | Construcción Geométrica, Transformaciones y Escala | Cámara y Trayectoria | Transición |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P04** | `01:20` | `[2.a]` | Par de fasores conjugados $c_k e^{+j\omega_k t}$ (antihorario, cian) y $c_{-k} e^{-j\omega_k t}$ (horario, ámbar) rotando sobre circunferencias de radio $|c_k|$. Para $z(t)\in\mathbb{R}$, las partes imaginarias se cancelan proyectando $\cos(\omega_k t)$ sobre $\operatorname{Re}(z)$; para $z(t)\in\mathbb{C}$, $|c_k|\neq |c_{-k}|$ rompe la simetría y traza elipses. | Vista cenital 2D en $\mathbb{C}$ ($[-2,2]^2$); *pan* hacia la proyección real. | La suma de dos vectores se encadena cabeza-cola formando una torre de circunferencias. |
| **P05** | `01:20` | `[2.b]` | Cadena articulada de epiciclos: circunferencias concéntricas de radio $|c_k|$ ordenadas decrecientemente ($k=0, +1, -1, +2, -2, \dots$) encadenadas cabeza-cola. El extremo final traza una curva cerrada continua $z(t)\in\mathbb{C}$ (contorno asimétrico de sección aerodinámica/letra). | *Tracking* dinámico siguiendo la punta trazadora con *zoom* adaptativo mientras la estela luminosa cierra el lazo en $t=T_0$. | *Zoom-out* revelando simultáneamente $K=1, 3, 9, 32$ epiciclos en paralelo. |
| **P06** | `01:20` | `[2.c]` | Reconstrucción armónica progresiva: $K=1$ (elipse), $K=3$, $K=9$, $K=32$ superpuestas al contorno objetivo $z[n]$ ($N=256$). Panel inferior en tiempo real grafica $\text{RMSE}(K)$ en escala logarítmica decayendo conforme $\sum_{|k|>K}|c_k|^2 \to 0$. | *Split-screen* horizontal: plano $\mathbb{C}$ arriba ($70\%$), curva $\text{RMSE}(K)$ abajo ($30\%$). | El contorno continuo se muestrea en $N$ puntos discretos equiespaciados. |

#### Sub-secuencia de álgebra lineal integrada en P05–P06 (sin ampliar la duración de la escena)

La cadena de epiciclos debe derivarse visualmente de una estructura de coordenadas, no aparecer como una colección de flechas sin relación:

1. **Vector de coeficientes.** Mostrar y recorrer la columna
   \[
   \mathbf c=[c_{-K},\ldots,c_{-1},c_0,c_1,\ldots,c_K]^T.
   \]
   Cada entrada se selecciona, amplía y vincula con su índice armónico y su vector rotatorio.

2. **Vector de funciones base.** Construir
   \[
   \boldsymbol\phi(t)=
   [e^{-jK\omega_0t},\ldots,e^{-j\omega_0t},1,
   e^{j\omega_0t},\ldots,e^{jK\omega_0t}]^T.
   \]
   Se activa una función base a la vez y se muestra cómo el coeficiente correspondiente pondera su fasor.

3. **Operador de síntesis.** Ejecutar la combinación
   \[
   z_K(t)=\boldsymbol\phi(t)^T\mathbf c
   =\sum_{k=-K}^{K}c_ke^{jk\omega_0t}.
   \]
   La transposición es ordinaria, no conjugada: la síntesis suma los productos escalares tal como aparecen en la serie. Cada término se incorpora a la cadena cabeza-cola y el extremo es la suma.

4. **Linealidad.** Usar dos vectores de coeficientes con identidades cromáticas estables y comprobar
   \[
   S(a\mathbf c_1+b\mathbf c_2)
   =aS(\mathbf c_1)+bS(\mathbf c_2).
   \]
   Deben verse las dos salidas, sus escalados y la suma final; el residual entre ambos lados se calcula numéricamente y se representa como cero dentro de tolerancia.

5. **Matriz de síntesis.** Construir la matriz rectangular
   \[
   \Phi_{n,k}=e^{jk\omega_0t_n},\qquad \mathbf z=\mathbf\Phi\mathbf c.
   \]
   Las columnas corresponden a armónicos y las filas a instantes. Se ilumina una fila, se calculan sus productos con las coordenadas de \(\mathbf c\) y se forma la muestra \(z[n]\); después se recorren las filas para construir el vector \(\mathbf z\).

La cámara debe enlazar la entrada seleccionada de \(\mathbf c\), su función base, su vector y la celda de la columna correspondiente en \(\mathbf\Phi\).
* **Locución:** *"Cada coeficiente complejo define una circunferencia y una velocidad angular. Los índices positivos giran en sentido antihorario; los negativos, en sentido horario. Encadenados en serie, estos epiciclos reconstruyen cualquier contorno cerrado mientras el error cuadrático medio colapsa al ritmo dictado por Parseval."*

---

### ACTO II: DISCRETIZACIÓN, DTFT EN $\ell^2$, DFT Y PARSEVAL (`07:30 – 13:30` | **06:00**)

#### ESCENA 3: Muestreo, Cilindro DTFT, Raíces de la Unidad y Matriz $\mathbf{F}_N$ (`07:30 – 13:30` | **06:00**)
* **Objetivo:** Deducir la DTFT periódica en $\ell^2(\mathbb{Z})$, discretizarla en $W_N^{kn}$ para obtener la DFT, demostrar $\mathbf{F}_N^H \mathbf{F}_N = N\mathbf{I}_N$, Parseval y la condición de convolución lineal.
* **Ecuaciones en Pantalla:**
  * `[A]` $\hat{X}(e^{i\Omega}) = \sum_{n=-\infty}^{\infty} x[n] e^{-i\Omega n}$ ($\ell^2(\mathbb{Z}) \leftrightarrow L^2([-\pi,\pi])$ en norma $L^2$).
  * `[A]` $X[k] = \sum_{n=0}^{N-1} x[n] W_N^{kn}$, $\; x[n] = \frac{1}{N}\sum_{k=0}^{N-1} X[k] W_N^{-kn}$, $\; W_N = e^{-j2\pi/N}$.
  * `[A]` $\mathbf{U}_N = \frac{1}{\sqrt{N}}\mathbf{F}_N \implies \mathbf{U}_N^H \mathbf{U}_N = \mathbf{I}_N$; $\sum_{n=0}^{N-1}|x[n]|^2 = \frac{1}{N}\sum_{k=0}^{N-1}|X[k]|^2$.
  * `[B]` $x_1[n] \circledast x_2[n] \xleftrightarrow{\text{DFT}} X_1[k]X_2[k]$; linealidad sin *wraparound* $\iff N \ge N_1 + N_2 - 1$.

| Plano | Dur. | Figura | Construcción Geométrica, Transformaciones y Escala | Cámara y Trayectoria | Transición |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P07** | `01:30` | `[3.a]` | Tren de impulsos $\sum \delta(t-nT_s)$ multiplica $x(t)$; en frecuencia, el espectro se replica cada $\omega_s = 2\pi/T_s$. El eje $\Omega\in[-\pi,\pi]$ se enrolla en un cilindro 3D exhibiendo periodicidad $2\pi$ y la convergencia en norma $L^2$ de sumas parciales de la DTFT. | *Dolly-back* del eje $\omega$ al cilindro 3D de radio $1$; rotación axial $360^\circ$. | El cilindro se aplasta en un disco 2D sobre el círculo unitario $\mathbb{T}$. |
| **P08** | `01:30` | `[3.b]` | Muestreo del círculo unitario $\mathbb{T}$ en $N=8$ raíces $W_8^k$. Demostración vectorial de $\sum_{k=0}^{N-1} W_N^{k(m-n)} = N\delta_{mn}$: para $m\neq n$, los 8 fasores forman un polígono regular cerrado (suma $= \mathbf{0}$); para $m=n$, se alinean sobre $\operatorname{Re}(z)>0$ sumando $N$. | Cenital 2D sobre $[-1.5,1.5]^2$; translación cabeza-cola animada de los 8 vectores. | Los vectores de $\mathbb{T}$ se ordenan como filas de una matriz $N \times N$. |
| **P09** | `01:30` | `[3.c]` | Matriz de Vandermonde-Fourier $\mathbf{F}_8$ codificada por mapa de fase HSV ($\arg W_8^{kn} \in [-\pi,\pi]$); producto $\mathbf{F}_8^H \mathbf{F}_8$ colapsando a $8\mathbf{I}_8$ (diagonal brillante, ceros fuera). Barra de energía lateral verifica $\|\mathbf{x}\|_2^2 = \frac{1}{N}\|\mathbf{X}\|_2^2$. | *Pan* horizontal de $\mathbf{F}_8$ hacia $\mathbf{F}_8^H \mathbf{F}_8 = 8\mathbf{I}_8$. | Las columnas de $\mathbf{F}_8$ se enrollan en un toro discreto para convolución. |
| **P10** | `01:30` | `[3.d]` | Convolución circular sobre un toro discreto de $N=8$ nodos ($N < N_1+N_2-1$) mostrando el *wraparound aliasing* en los bordes, frente a la extensión con ceros a $N \ge N_1+N_2-1$ donde las colas no se solapan. | Vista isométrica 3D del toro desdoblándose en una cinta lineal al añadir ceros. | La matriz $\mathbf{F}_8$ se permuta por paridad (pares/impares) para la FFT. |

#### Operación matricial, ortogonalidad y normalización integradas en P08–P09

- **Ortogonalidad y proyección (P08).** La suma de raíces de unidad se acompaña de la demostración de producto interno entre columnas: si \(m\neq n\), la suma de fasores cierra el polígono y el producto cruzado vale cero; si \(m=n\), la suma vale \(N\). La proyección sobre una columna distinta desaparece; la proyección sobre sí misma conserva su norma.

- **Matriz DFT (P09).** La convención de análisis se define sin ambigüedad:
  \[
  F_{k,n}=e^{-j2\pi kn/N},\qquad \mathbf X=\mathbf F\mathbf x.
  \]
  La cámara selecciona una fila \(k\), multiplica cada entrada por la muestra correspondiente y acumula el producto interno para obtener \(X[k]\). Recorre las filas para formar \(\mathbf X\).

- **Inversa y ortogonalidad matricial.** Se ejecuta
  \[
  \mathbf x=\frac{1}{N}\mathbf F^H\mathbf X,\qquad
  \mathbf F^H\mathbf F=N\mathbf I.
  \]
  La identidad \(N\mathbf I\) debe emerger del producto de matrices; diagonal y términos fuera de diagonal tienen tratamientos geométricos diferentes.

- **Convención unitaria separada.** En una toma distinta se define
  \[
  \mathbf U=\frac{1}{\sqrt N}\mathbf F,\qquad
  \mathbf U^H\mathbf U=\mathbf I.
  \]
  No se mezclan las ecuaciones de la DFT no normalizada con las de la matriz unitaria. Parseval se muestra con la normalización correspondiente a cada convención.

- **Conexión de bases.** El espectador debe reconocer que las raíces de unidad de P08 son las fases de los elementos de \(\mathbf F\) en P09; la matriz no es una decoración, sino el operador que calcula las coordenadas espectrales.
* **Locución:** *"Muestrear el tiempo vuelve periódico al espectro; muestrear el espectro en $N$ raíces de la unidad convierte la transformada en una matriz unitaria que conserva la energía. Pero su álgebra vive sobre un círculo: sin relleno de ceros hasta $N_1 + N_2 - 1$, la convolución rápida se muerde la cola."*

---

### ACTO III: FFT, FUGA, *ZERO-PADDING*, WELCH Y SLEPIAN/DPSS (`13:30 – 23:00` | **09:30**)

#### ESCENA 4: FFT Cooley-Tukey, Fuga Exacta vs. Asintótica, *Zero-Padding* y Welch/1-Bit (`13:30 – 19:00` | **05:30**)
* **Objetivo:** Visualizar la factorización $\mathcal{O}(N\log_2 N)$, contrastar fuga exacta (Dirichlet) vs. asintótica ($\operatorname{sinc}$), probar que el *zero-padding* no aumenta la resolución de Rayleigh, y comparar Welch con cuantización estocástica de 1 bit.
* **Ecuaciones en Pantalla:**
  * `[A]` $X[k] = E[k] + W_N^k O[k]$, $\; X[k+N/2] = E[k] - W_N^k O[k]$ ($N=2^\nu$).
  * `[A]` Fuga exacta (Dirichlet, Ec. 6) vs. asintótica ($k\simeq k_p$, $M\gg 1$): $\operatorname{Re}(X_k) = \sum_p \cos[\pi(k-\alpha_p)-\phi_p]U_p(k) + \mathcal{O}(1/\min[k_p])$.
  * `[B]` $\Delta f_{\text{Rayleigh}} = \frac{1}{T_{\text{obs}}} = \frac{f_s}{N}$ vs. $\Delta f_{\text{bin}} = \frac{f_s}{M}$ ($M>N$).
  * `[B/A]` $\hat{P}_{\text{Welch}}(f) = \frac{1}{L}\sum_{l=1}^L \frac{T_s}{M U_w}\left|\sum_{n=0}^{M-1} x^{(l)}[n]w[n]e^{-j2\pi fnT_s}\right|^2$ $[U^2/\text{Hz}]$; 1-bit: $z(t)=\operatorname{sign}(x(t)-\xi(t))$.

| Plano | Dur. | Figura | Construcción Geométrica, Transformaciones y Escala | Cámara y Trayectoria | Transición |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P11** | `01:15` | `[4.a]` | Permutación *bit-reversal* sobre $\mathbf{F}_8$ revelando bloques idénticos $\mathbf{F}_4$; despliegue 3D del grafo mariposa Cooley-Tukey Radix-2 con factores $W_N^k$ y contador de operaciones $N^2 \to N\log_2 N$. | *Travelling* axial siguiendo el flujo de izquierda a derecha por $\log_2 N$ etapas. | El espectro discreto de la etapa final se superpone a una sinusoide truncada. |
| **P12** | `01:30` | `[4.b]` | Fuga espectral: comparación superpuesta entre el núcleo exacto de Dirichlet (Ec. 6, incluyendo cola dipolar) y su aproximación asintótica $\operatorname{sinc}(k-k_1-\alpha_1)$ (Ec. 19). Al deslizar $\alpha_1$ de $0$ a $0.5$, los ceros salen de los bins y la energía inunda el espectro. | *Zoom-in* en $k\in[k_1-6, k_1+6]$; barrido paramétrico continuo de $\alpha_1\in[0, 0.5]$. | Se aplica ventana Hamming ($-42.7\text{ dB}$) y se añade bloque de ceros. |
| **P13** | `01:15` | `[4.c]` | Dos tonos separados por $\delta f = 0.6 / T_{\text{obs}} < \Delta f_{\text{Rayleigh}}$. Al pasar de $N$ a $M=4N$ con *zero-padding*, los bins se vuelven 4 veces más densos sobre la **misma** envolvente continua DTFT fusionada: un único lóbulo interpolado, sin separación física. | *Split-screen* sincrónico ($N$ arriba, $M=4N$ abajo) con marcadores de Rayleigh fijos. | La envolvente continua pasa a promediarse en bloques solapados (Welch). |
| **P14** | `01:30` | `[4.d]` | Periodograma de Welch (10 segmentos, $50\%$ solapamiento) vs. cuantización estocástica binaria-signo $z(t)=\pm 1$ con *dither* $\xi(t)$ y cruces por cero $t_i^Z$ sobre señal de 9 tonos hasta $-26.02\text{ dB}$ sin multiplicaciones en el bucle. | *Pan* vertical desde la señal $z(t)\in\{-1,+1\}$ hacia el espectro normalizado en dB. | La ventana rectangular da paso al problema variacional óptimo en banda. |

---

#### ESCENA 5: Sección Doctoral — Slepian / DPSS, Concentración Espectral y Multitaper (`19:00 – 23:00` | **04:00**)
* **Objetivo:** Formular el problema de concentración tiempo-frecuencia de Slepian-Landau-Pollak, los autovalores de la matriz prolata, el agrupamiento escalonado no asintótico y el estimador Multitaper de Thomson.
* **Ecuaciones en Pantalla:**
  * `[A]` Continuo (PSWF, $B_\Omega T_T B_\Omega \psi_k = \lambda_k \psi_k$): $\int_{-T/2}^{T/2} \frac{\sin[\Omega(t-t')]}{\pi(t-t')}\psi_k(t')\,dt' = \lambda_k \psi_k(t)$.
  * `[A]` Discreto (DPSS / matriz prolata $\mathbf{B}\in\mathbb{R}^{N\times N}$): $\mathbf{B} s_k = \lambda_k s_k$, $\; B[m,n] = \frac{\sin[2\pi W(m-n)]}{\pi(m-n)}$ ($0<W<1/2$).
  * `[A]` Traza y región de transición: $\sum_{k=0}^{N-1}\lambda_k = 2NW$; $\; \#\{k : \epsilon < \lambda_k < 1-\epsilon\} = \mathcal{O}\!\left(\log(NW)\log\frac{1}{\epsilon}\right)$.
  * `[A]` Dominios generales $E,F\subseteq\mathbb{R}^d$: $S = \chi_F \mathcal{F}^{-1}\chi_E \mathcal{F}\chi_F$; Multitaper de Thomson: $\hat{P}_{\text{MT}}(f) = \frac{1}{K}\sum_{k=0}^{K-1}\left|\sum_{n=0}^{N-1} x[n]v_k[n]e^{-i2\pi fn}\right|^2$ ($K \approx 2NW-1$).

| Plano | Dur. | Figura | Construcción Geométrica, Transformaciones y Escala | Cámara y Trayectoria | Transición |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P15** | `01:20` | `[5.a]` | Operadores alternados $T_N$ (corte en $\{0,\dots,N-1\}$) y $B_W$ (corte en $[-W,W]$) actuando iterativamente sobre una señal hasta estabilizarse en los autovectores prolatos $s_0, s_1, s_2, s_3$. | *Split* tiempo/frecuencia sincronizado mostrando la máxima energía dentro de $[-W,W]$. | Las 4 secuencias ortogonales se proyectan sobre su espectro de autovalores $\lambda_k$. |
| **P16** | `01:20` | `[5.b]` | Curva de autovalores DPSS $\lambda_k$ para $N=1000, W=1/8$ ($2NW=250$): meseta en $\approx 1$ hasta $k=243$ ($\lambda_{243}\approx 0.9997$), caída abrupta en $k\approx 250$ (solo 12 autovalores en $(0.001, 0.999)$) y cola en $\approx 0$. En paralelo, extensión 2D a dominios no convexos $E, F \subseteq \mathbb{R}^2$ (Marceca et al., 2024). | *Zoom-in* en la zona de transición $k\in$; *morphing* del intervalo 1D a dominio 2D $E,F$. | Los $K$ autovectores de la meseta se aplican como banco de ventanas ortogonales. |
| **P17** | `01:20` | `[5.c]` | Estimador Multitaper de Thomson: $K$ autoespectros independientes $|X_k(f)|^2$ ponderados por las DPSS ortogonales $v_k[n]$ se promedian en $\hat{P}_{\text{MT}}(f)$, colapsando la varianza en factor $1/K$ sin ensanchar el lóbulo principal más allá de $[-W,W]$. | Apilamiento 3D de las $K$ capas espectrales colapsando por promedio hacia $\hat{P}_{\text{MT}}(f)$. | El intervalo $[-W,W]$ sobre $\mathbb{T}$ se expande radialmente hacia todo el plano $z\in\mathbb{C}$. |

* **Locución:** *"Ninguna señal no nula puede ser simultáneamente limitada en tiempo y en banda. Las secuencias DPSS de Slepian resuelven el máximo variacional de concentración energética: $2NW$ grados de libertad dominan la meseta unitaria y permiten promediar espectros ortogonales sin sacrificar la longitud de la señal."*

---

### ACTO IV: TRANSFORMADA Z, ROC, POLOS/CEROS Y FILTROS FIR/IIR (`23:00 – 29:00` | **06:00**)

#### ESCENA 6: Plano $z$, Mapeo Conforme, Estabilidad BIBO y Filtros MAF vs. IIR (`23:00 – 29:00` | **06:00**)
* **Objetivo:** Formalizar la Transformada Z (`[C]` respecto a artículos del corpus, alineada con `Syllabus EE-410`), vincular $Z\to\text{DTFT}\to\text{DFT}$, demostrar causalidad/estabilidad BIBO mediante ROC y analizar $H_{\text{MAF}}(z)$ (`[B]`) frente a IIR bilineal (`[C]`).
* **Ecuaciones en Pantalla:**
  * `[C]` $X(z) = \sum_{n=-\infty}^{\infty} x[n]z^{-n}$ ($z\in\text{ROC}$); $\; X_I(z) = \sum_{n=0}^{\infty} x[n]z^{-n}$; $\; x[n] = \frac{1}{2\pi j}\oint_C X(z)z^{n-1}\,dz$.
  * `[C]` $\sum_{k=0}^N a_k y[n-k] = \sum_{m=0}^M b_m x[n-m] \iff H(z) = \frac{\sum_{m=0}^M b_m z^{-m}}{\sum_{k=0}^N a_k z^{-k}} = G\frac{\prod(1-c_i z^{-1})}{\prod(1-d_k z^{-1})}$.
  * `[B]` $X_{\text{DTFT}}(\Omega) = X(z)|_{z=e^{j\Omega}}$ (si $|z|=1\subset\text{ROC}$); $\; X_{\text{DFT}}[k] = X(z)|_{z=e^{j 2\pi k/N}}$.
  * `[B]` Filtro FIR MAF: $H_{\text{MAF}}(z) = \frac{1}{N_k}\frac{1-z^{-N_k}}{1-z^{-1}}$ (ceros en $z_m = e^{j 2\pi m/N_k}$, polos en $z=0$, cancelación en $z=1$, $\text{ROC}: |z|>0$).
  * `[C]` Transformada Bilineal IIR: $s = \frac{2}{T_s}\frac{1-z^{-1}}{1+z^{-1}}$, $\; \Omega_a = \frac{2}{T_s}\tan\left(\frac{\omega_d T_s}{2}\right)$.

| Plano | Dur. | Figura | Construcción Geométrica, Transformaciones y Escala | Cámara y Trayectoria | Transición |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P18** | `01:30` | `[6.a]` | Mapeo conforme $z = e^{sT_s}$: el semiplano izquierdo $\operatorname{Re}(s)<0$ se pliega al interior del disco unitario $|z|<1$; el eje $j\omega$ se enrolla periódicamente sobre $|z|=1$ y $\operatorname{Re}(s)>0$ pasa a $|z|>1$. Comparación lateral con transformación bilineal $s=\frac{2}{T_s}\frac{1-z^{-1}}{1+z^{-1}}$ (sin aliasing, con *warping*). | *Morphing* topológico 3D continuo de la grilla cartesiana $s$ a coordenadas polares $z$. | El disco unitario se eleva como superficie $|H(z)|$ sobre el plano $z$. |
| **P19** | `01:30` | `[6.b]` | Superficie 3D $|H(z)|$ con anillos de ROC sombreados: (i) sistema causal con polos $|d_k|=0.85 < 1 \implies \text{ROC}: |z|>0.85 \supset \{|z|=1\}$ (respuesta impulsiva $h[n]$ decae: BIBO estable); (ii) polo migra a $|d_k|=1.15 > 1 \implies |z|=1 \not\subset \text{ROC}$ (divergencia exponencial: inestable). | Órbita inclinada $35^\circ$ sincronizada con el osciloscopio temporal $h[n]$ en esquina inferior. | Un punto luminoso desciende a la frontera $|z|=1$ para evaluar $|H(e^{j\Omega})|$. |
| **P20** | `01:30` | `[6.c]` | Construcción geométrica de Bode sobre $|z|=1$: vectores $(e^{j\Omega}-c_i)$ y $(e^{j\Omega}-d_k)$ rotando mientras $\Omega$ recorre $[0,\pi]$. Contraste entre filtro IIR (polos cercanos a $|z|=1$ con fase no lineal) y FIR (polos en $z=0$, estabilidad incondicional). | *Tracking* polar siguiendo el vector $e^{j\Omega}$ con trazado simultáneo de magnitud (dB) y fase. | Los ceros múltiples se distribuyen simétricamente sobre $|z|=1$ formando un MAF. |
| **P21** | `01:30` | `[6.d]` | Plano Z y Bode de la cascada de 3 MAF ($T_W = 0.02/2, 0.02/4, 0.02/2\text{ s}$): cancelación del polo en $z=1$, acumulación de polos en $z=0$ ($\text{ROC}: |z|>0$), y ceros sobre $|z|=1$ en $100, 200, 300\dots\text{ Hz}$ produciendo muescas ensanchadas y profundas ($<-150\text{ dB}$, Fig. 6–8 de Terriche et al.) [134–137]. | *Split* Plano Z (izquierda) / Diagrama de Bode acumulativo de 1, 2 y 3 MAF (derecha). | El Bode de los 3 MAF se aplica directamente sobre la corriente de un buque real. |

* **Locución:** *"En el plano Z, la estabilidad BIBO de un sistema causal equivale a mantener todos los polos dentro del círculo unitario. Al ubicar ceros directamente sobre la circunferencia unitaria mediante tres filtros de media móvil en cascada, excavamos muescas profundas en los armónicos sin comprometer jamás la estabilidad."*

---

### ACTO V: FRONTERAS FÍSICAS E INGENIERILES (`29:00 – 46:00` | **17:00**)

> **Regla de Desagregación:** Cada aplicación relevante del corpus ocupa un plano independiente con su geometría física, ecuaciones, parámetros con unidades, métricas verificables y referencia documental.

#### ESCENA 7: Energía, Fusión Nuclear y Máquinas Eléctricas (`29:00 – 34:30` | **05:30**)

| Plano | Dur. | Figura | Caso y Fuente `[A]` | Ecuaciones, Parámetros, Unidades y Métricas en Pantalla | Geometría, Animación y Cámara |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P22** | `01:15` | `[7.a]` | **Micro-redes Navales (THD / ST-FFT / MAF)**<br>Terriche et al. (2022), *Appl. Energy* 307, `10.1016/j.apenergy.2021.118151`. | **S-TPAS:** $[G_2]-\lambda[G_1]=0 \implies \hat{f}=\frac{f_s}{2\pi}\operatorname{Im}(\log\lambda_{1,2})$. **L-TPAS:** $3\text{ MAF}$ ($T_W=0.02/2, 0.02/4, 0.02/2\text{ s}$) $\to A_{xy}, x_{\text{TRMS}}, \text{THD}$.<br>**Parámetros:** $f_s=5\text{ kHz}$ (Fluke buque) / $100\text{ kHz}$ (dSPACE-1006); deriva $60\to 64\text{ Hz}$.<br>**Métrica:** Transitorio **$0.025\text{ s}$** (1 ciclo) vs. 12 ciclos IEC 61000-4-7. | Esquema eléctrico del buque + espectrograma 3D (Fig. 10d/14d) eliminando fuga y *picket-fence* + curva THD en $t\in\text{ s}$. Órbita 3D sobre el espectrograma. Transición: haz neutro hacia Tokamak. |
| **P23** | `01:15` | `[7.b]` | **Tokamak DIII-D Polarimetría MSE**<br>Makowski & Victor (2021), *Rev. Sci. Instrum.*, `10.1063/5.0043325` [82–87, 96–101]. | **Ec.:** $\gamma_p = \frac{1}{2}\arctan(A_{2f_1}/A_{2f_2})-\frac{\pi}{8}$; ajuste complejo de 5 picos (Tabla I) en 9 bins (18 valores Re/Im).<br>**Parámetros:** $f_s=500\text{ kHz}$, $f_1=20\text{ kHz}$, $f_2=22.3\text{ kHz}$, $M \ge 100$.<br>**Métricas:** Respuesta **$4.3\text{–}5\text{ kHz}$** ($10\times$ sobre *lock-in* $500\text{ Hz}$); preciso hasta $M\approx 115$ ($\delta\hat{k}\approx 1.4$). | Toroide DIII-D $\to$ espectro 5 picos ($2f_1, 2f_2, 3f_2-f_1, f_1+f_2, 3f_1-f_2$) $\to$ curva $\gamma_p$ vs. $M$ (Fig. 2a) y $R_{\text{red}}^2$ (Fig. 2b). *Zoom* en el colapso del ajuste de 2 picos para $M<800$. |
| **P24** | `01:00` | `[7.c]` | **Motores: QFT y Stokes en Cojinetes**<br>Egole Rikam et al. (2022), *MSSP* 168, `10.1016/j.ymssp.2021.108656` [153, 355–361, 377–379]. | **Ecs.:** $v_q(t)=i_\alpha+\mathbf{i}i_\beta$; $\;\Gamma_{xx}(f)=S_0+\mathbf{i}S_3+\mathbf{j}S_1+\mathbf{k}S_2$; $\;S_0=P_{uu}+P_{vv}$, $S_3=2\operatorname{Im}_j\{P_{uv}\}$.<br>**Parámetros:** $f_0=67.17\text{ Hz}$, $f_\phi=3.45\text{ Hz}$ ($20\text{ rpm}$), banda $54\text{ Hz}$, Hamming $512$.<br>**Métricas:** $r(I_{S3}, I_{S0})=0.99991$; LDA **$94.2\%$** ($I_{S0}$), **$93.8\%$** ($I_{S3}$) vs. $82.6\text{–}85.5\%$ monofásico. | Órbita de Concordia $(i_\alpha, i_\beta)$ deformándose de círculo a elipse inclinada bajo desequilibrio, proyectada en espectro QPSD simétrico por debajo de Nyquist (Fig. 4). Rotación 3D en $\mathbb{H}$. |
| **P25** | `01:00` | `[7.d]` | **Generador Sincrónico 370 MVA (FBG)**<br>Dureck et al. (2025), *IEEE Sensors Lett.*, `10.1109/LSENS.2025.3637206` [292–304, 804–805]. | **Ec.:** $\Delta\lambda_B(t)=K_\epsilon\epsilon(t)+K_T\Delta T(t)$; atributos PSD ($50\text{ Hz}$ en $2\text{–}500\text{ Hz}$; $2\text{ Hz}$ en $2\text{–}21\text{ Hz}$) + K-means/Gini.<br>**Parámetros:** $370\text{ MVA}$, $f_s=1000\text{ Hz}$, 4 transductores (12 FBGs), $21\text{ h}$ (Salto Santiago).<br>**Métrica:** Separación de modo generador ($310\text{ MW}$) vs. compensador ($-5.6\text{ MW}$) sin usar temperatura. | Estator del generador con 12 FBGs $\to$ espectrograma 21 h (Fig. 2) $\to$ gráfica radial de burbujas (Fig. 6) separando clústeres C1/C2 por Gini. *Pan* radial. |
| **P26** | `01:00` | `[7.e]` | **Accionamiento Directo Multirresonante**<br>Łuczak (2021), *Energies* 14(21):7190, `10.3390/en14217190` [110, 333–340]. | **Ec.:** $H_{\text{medido}}(i\omega_k) = \frac{\text{DFT}\{\omega_M\}}{\text{DFT}\{T_M\}}$; ajuste NLS con restricciones de banda sobre $Z_{\text{dB}}$ de CTTF de 4 masas (3 resonancias, 3 antirresonancias).<br>**Parámetros:** *Chirp* $50\text{–}500\text{ Hz}$ ($819.2\text{ ms}$), $T_s=100\,\mu\text{s}$, PWM $10\text{ kHz}$, $k_T=17.5\text{ Nm/A}$. | Motor PMSM 12 pares de polos $\to$ diagrama de Bode $Z_{\text{dB}}$ con ajuste NLS convergiendo sobre las 3 resonancias/antirresonancias en $\text{ Hz}$ (Fig. 5). *Zoom* en picos modales. |

---

#### ESCENA 8: Bioseñales, Control Vehicular e Imagen Computacional 2D/3D (`34:30 – 41:30` | **07:00**)

| Plano | Dur. | Figura | Caso y Fuente `[A]` | Ecuaciones, Parámetros, Unidades y Métricas en Pantalla | Geometría, Animación y Cámara |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P27** | `00:50` | `[8.a]` | **EEG-SSVEP con *Zero-Padding* CNN**<br>Gao et al. (2022), *Front. Hum. Neurosci.*, `10.3389/fnhum.2022.815163` [227–246]. | **Ec.:** $X_{zp}[k] = \sum_{n=0}^{N-1}x[n]e^{-i2\pi kn/M}$ ($\Delta f_{\text{bin}}=0.2\text{ Hz}$, $\Delta f_{\text{Rayleigh}}=1.0\text{ Hz}$).<br>**Parámetros:** BETA (70 sujetos, 40 clases $8\text{–}15.8\text{ Hz}$), $f_s=250\text{ Hz}$, 9 canales, matriz $80\times 9$.<br>**Métricas:** **$89.99\%$** ACC e ITR **$167.36\text{ bit/min}$** a $1.0\text{ s}$ (vs. $85.73\%$ FDCNN, $24.57\%$ CNN). | Señal EEG 9 canales $\to$ *zero-padding* $\to$ mapa calor $80\times 9$ (Fig. 4) $\to$ capas Conv2D ($32, 64$ kernels $3\times 3$) $\to$ matriz de confusión $40\times 40$ (Fig. 6). |
| **P28** | `00:50` | `[8.b]` | **Espectro de Carretera (IFFT + db4)**<br>Qiu & Jettanasen (2026), *Computation* 14(2):36, `10.3390/computation14020036` [734–760]. | **Ecs.:** $G_q(f)=G_e + \frac{v^2 G_s}{(2\pi f)^2} + \frac{v^4 G_a}{(2\pi f)^4}$; $G_q(f)=\frac{1}{T}|X_g(f)|^2$.<br>**Parámetros:** $f_s=512\text{ Hz}$, $60\text{ s}$, $v=20\text{ km/h}$, wavelet `db4` (3 niveles, $\text{ Hz}$), *Surrogateopt* (200 iter.).<br>**Métricas:** $G_s=32\times 10^{-6}\text{ m/ciclo}$, $G_e=0.8819\times 10^{-6}\text{ m}^3/\text{ciclo}$; error RMS $<15\%$ ($1.15\%$ no suspendida, $-7.39\%$ suspendida). | Camión minero + acelerómetros $\to$ descomposición wavelet 3 capas $\to$ reconstrucción temporal IFFT $z_g(t)$ (Fig. 14). *Tracking* temporal sincronizado con PSD. |
| **P29** | `00:50` | `[8.c]` | **Suspensión Semi-Activa MR (STFT)**<br>Wang et al. (2026), *MSSP* 242:113600, `10.1016/j.ymssp.2025.113600` [262–272, 786–790]. | **Ecs.:** $A_{r,m}[k] = \sum \tilde{a}_r[n]w[n]e^{j2\pi(n-1)(k-1)/LD}$ (Hamming); $c_i^* = \frac{\sum \|g_{\text{SMA}}\| A_{r,i} c_{\text{in}}}{\sum \|g_{\text{SMA}}\| A_{r,i}}$.<br>**Parámetros:** $\Delta f = 0.39\text{ Hz}$, $f_s = 1.64\text{ Hz}$ ($\omega_s=10.31\text{ rad/s}$), MR $0\text{–}0.5\text{ A}$ ($2000\text{–}4000\text{ N/(m/s)}$), Raspberry Pi 4B a **$1\text{ Hz}$**.<br>**Métricas:** Mejora $\ge \mathbf{31.6\%}$ SMA, $\ge \mathbf{46.3\%}$ SWS, $\ge \mathbf{20.7\%}$ DTD. | Banco vertical 2-DOF + lazo I2C/RS485 (Fig. 15) $\to$ espectrograma STFT $\to$ curva de transmisibilidad AFR atenuada a $1\text{ Hz}$. |
| **P30** | `00:50` | `[8.d]` | **fMRI Paralelo BGRAPPA ($k$-space)**<br>Sakitis & Rowe (2024) [656–710]. | **Ecs.:** Isomorfismo real $(f_{eR}, f_{eI})^T = W (f_{kR}, f_{kI})^T + \eta$; ICM MAP $\hat{f}_k = (W'W+n_k I)^{-1}(W'f_e+n_k f_{k0})$, seguido de 2D IFT.<br>**Parámetros:** 3.0 T, $n_C=8$ bobinas, $96\times 96$, FOV $24\text{ cm}$, $n_A=2,3,4,8$, $n_{\text{cal}}=30$.<br>**Métricas:** Menor MSE y entropía que GRAPPA; mayor $t$-stat en ROI motora (p. ej. $21/28$ vs. $16/28$ vóxeles en $n_A=2$ experimental). | 8 bobinas en espacio-$k$ submuestreado ($n_A=3$) $\to$ llenado Bayesiano MAP $\to$ IFT 2D revelando mapa de activación BOLD sin aliasing (Fig. 2, 15). |
| **P31** | `00:55` | `[8.e]` | **MIMO-SAR 3D $0.1\text{ THz}$ ($k\text{–}\omega$)**<br>Gao et al. (2020), *Optics Express* [311–325, 809–811]. | **Ecs.:** $\hat{k}_z = \sqrt{k^2-k_{xt}^2-k_y^2/4} + \sqrt{k^2-k_{xr}^2-k_y^2/4}$; expansión de Taylor $\hat{k}_z \approx 2k - k_1$ evitando interpolación Stolt 3D; 3D-FFT + IFFT 1D + IFFT 2D.<br>**Parámetros:** $0.1\text{ THz}$, BW $15.75\text{ GHz}$ (31 pasos), 6 Tx / 39 Rx ($0.3\text{ m}$), blanco a $1\text{ m}$.<br>**Métricas:** **$0.3\times 10^{10}$ FLOPs** ($0.3\times 10\text{ s}$) vs. BP $431.8\times 10^{10}$ FLOPs ($5085.8\times 10\text{ s}$). | Arreglo lineal MIMO escaneando en $Y$ (Fig. 1) $\to$ transformación 3D en $(k_{xt}, k_{xr}, k_y)$ $\to$ cubo 3D focalizado de 9 dispersores (Fig. 2). |
| **P32** | `00:50` | `[8.f]` | **Tomografía FBP Campo Cercano**<br>Ren et al. [1–4, 224–226]. | **Ecs.:** Fase estacionaria $g(k_x'',k_y'',\omega,z) = \frac{j\pi k_z''^2 z}{4k_0}P^2(k_x''/2, k_y''/2, \omega)e^{jk_z'' z}$; $\;\sigma(\mathbf{r}) = \frac{\text{IFFT}_{2\text{D}}\{\tilde{\sigma}\}}{\text{PSF}(\mathbf{r},\mathbf{r})}$.<br>**Parámetros:** Dipolo Hertziano en $y$, paso $1.27\text{ cm}$, patrón $P = k_z''/k_0 \in$.<br>**Métrica:** Eliminación de singularidades $1/P$ mediante normalización por $\text{PSF}(\mathbf{r},\mathbf{r})$ precalculada. | Onda incidente y dispersada en campo cercano $\to$ integración por fase estacionaria $\to$ mapa $\sigma(\mathbf{r})$ sin división por ceros del patrón de antena. |
| **P33** | `00:55` | `[8.g]` | **CDI con *Beamstop* y SVD**<br>Barmherzig et al. (2020) [162–168, 384–393]. | **Ec.:** $F_{R,W}^* \boldsymbol{\alpha}_W = -F_{R,W^c}^* a_{W^c}$ ($R = J \setminus S_{\text{AC}}$), donde $|\hat{\rho}_k|^2$ es DFT de la autocorrelación $[\rho\star\rho]$.<br>**Parámetros:** Agujero $W$ de tamaño $49$ u $81$, *oversampling* $\text{OS}=2$.<br>**Métricas:** $\kappa(F_{R,W}^*) = \mathbf{1.0929\times 10^5}$ (Fig. 4); con $W=49$, $\text{CN}=3.902\times 10^5$, error DFT $= 1.46\times 10^{-12}$ (Fig. 11). | Patrón de difracción $|\hat{\rho}(\mathbf{k})|^2$ con *beamstop* blanco central $W$ (Fig. 2) $\to$ espectro de valores singulares cayendo exponencialmente $\to$ relleno gaussiano del agujero. |
| **P34** | `01:00` | `[8.h]` | **Difracción Escalar RASM / Parseval**<br>Wu & Li (2026), *Opt. Commun.* 618, `10.1016/j.optcom.2026.133503` [395–409]. | **Ecs.:** $\sum_{-M}^M |U_i(m\Delta f_x)|^2\Delta f_x = \eta \sum_{-N}^{N-1} |U_i|^2\Delta f_x$; $\Delta x_{\text{new}}=\gamma\Delta x$, $N'=(\beta/\gamma)N$ sin NUFFT.<br>**Parámetros:** $\lambda=500\text{ nm}$, $N=512$, $\Delta x=\lambda$, $z=1000a$, $\eta\in[0.950, 0.999]$.<br>**Métricas:** SNR **$50\text{–}75\text{ dB}$** a $z=1000(2a)$ ($>30\text{ dB}$ sobre BEASM, Fig. 6a). | Apertura $a$ con muestreo remuestreado $\Delta x_{\text{new}}$ (Fig. 1) $\to$ campo 2D convergiendo a la integral exacta RSI al subir $\eta$ de $0.950$ a $0.999$ (Fig. 5). |

---

#### ESCENA 9: EDPs, Metamateriales, Estabilidad de von Neumann y Grafos (`41:30 – 46:00` | **04:30**)

| Plano | Dur. | Figura | Caso y Fuente `[A]` | Ecuaciones, Parámetros, Unidades y Métricas en Pantalla | Geometría, Animación y Cámara |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P35** | `00:55` | `[9.a]` | **NLSE 1D Split-Step Fourier (SSFT)**<br>Farag et al. (2021) [543–563]; Bai et al. (2023) [420–422]. | **Ecs.:** $i\Psi_t = -\Psi_{xx} - |\Psi|^2\Psi$; $\;\Psi(x,t+\Delta t)=\mathcal{F}^{-1}\{e^{-i\omega^2\Delta t}\mathcal{F}\{e^{i\Delta t|\Psi|^2}\Psi\}\}$ ($\mathcal{O}(N\ln N)$).<br>**Parámetros:** $\Psi(x,0)=\sqrt{2}e^{i0.5x}\operatorname{sech}(x)$, $x\in[-10,10]$, $\Delta t=0.001$.<br>**Métrica:** Estabilidad incondicional y conservación de $\|\Psi\|_{L^2}$ vs. divergencia de FPSM explícito. | Superficie 3D del solitón brillante $|\Psi(x,t)|$ (Fig. 2) alternando rotación de fase en $x$ y propagación parabólica en $\omega$. |
| **P36** | `00:55` | `[9.b]` | **TDSE Masa Efectiva Variable + PML**<br>Gao, Mayfield & Luo (2023), *Numer. Methods Partial Differ. Eq.* 39, `10.1002/num.23006` [508–533]. | **Ecs.:** $i\epsilon\partial_t\phi = -\frac{\epsilon^2}{2}\nabla\cdot\left(\frac{1}{m(\mathbf{x})}\nabla\phi\right)+v(\mathbf{x})\phi$; estiramiento complejo PML $\partial_{x_i} \to s_i(x_i)\partial_{x_i}$ + Krylov/WKBJ-Green.<br>**Parámetros:** $\Omega=[0,1.5]^3$, $\epsilon=1/100$, $\Delta t/\Delta x = 1/8$, complejidad $\mathcal{O}(N\log N)$ por paso. | Paquete de ondas gaussiano propagándose en medio heterogéneo $m(\mathbf{x})$ y absorbiéndose sin reflexiones al entrar en la capa PML. |
| **P37** | `00:55` | `[9.c]` | **Maxwell en Interfaz Metamaterial Drude**<br>Cassier, Hazard & Joly (2021) [181–197, 635–644]. | **Ecs.:** $\epsilon_\lambda^+ = \epsilon_0(1-\Omega_e^2/\lambda^2)$, $\mu_\lambda^+ = \mu_0(1-\Omega_m^2/\lambda^2)$; Transformada de Fourier Generalizada $\mathcal{F}\mathbf{U}(k,\lambda,j)=\langle \mathbf{U}, \mathbb{W}_{k,\lambda,j}\rangle_s$ sobre zonas $\Lambda_{dd}, \Lambda_{de}, \Lambda_{di}, \Lambda_{ei}, \Lambda_{ee}$.<br>**Métrica:** En $\epsilon_+/\epsilon_0 = \mu_+/\mu_0 = -1$ ($\pm\Omega_p$), autovalor embebido de multiplicidad infinita $\implies$ crecimiento **lineal en $t$**. | Plano $(k,\lambda)$ con cortes espectrales y curva plasmónica $\Lambda_{ee}$ (Fig. 1); campo eléctrico localizado en $x=0$ amplificándose linealmente en $t$. |
| **P38** | `00:50` | `[9.d]` | **Estabilidad de von Neumann en EDPs Hiperbólicas**<br>Atanasova & Georgiev [12–13, 427–433]. | **Ecs.:** Modos de Fourier espaciales $u_k^n = \xi^n e^{2ij\frac{x_k-a}{b-a}\pi}$; matriz de amplificación $\mathbf{G}(\xi)$ ($\rho(\mathbf{G}(\xi))\le 1$).<br>**Parámetros:** $K=150, N=600, \gamma=25 \implies$ convergente $\iff \sigma \ge 0.24$ (error $\mathcal{O}(\tau^2)+\mathcal{O}(h^2)\approx 10^{-5}$).<br>**Etiqueta:** *Análisis de von Neumann = Modos de Fourier espaciales, NO Transformada Z*. | Círculo unidad en el plano $\xi$ conteniendo los autovalores de $\mathbf{G}(\xi)$ para $\sigma=0.25$ frente a autovalor escapando fuera del círculo para $\sigma=0.20$ con explosión de la malla $u_k^n$. |
| **P39** | `00:55` | `[9.e]` | **GFT y Transformada de Hilbert en Grafos Dirigidos**<br>Chan, Cionca & Van De Ville [463–484]. | **Ecs.:** Perturbación mínima $\mathbf{A}'=\mathbf{U}\mathbf{\Lambda}\mathbf{U}^{-1}$ (cobertura de ciclos); $\;\hat{\mathbf{H}}[k,k]=\mp j\operatorname{sgn}(\operatorname{Im}\lambda_k)$; señal analítica $\tilde{\mathbf{x}} = \mathbf{x} + j\mathcal{H}(\mathbf{x})$.<br>**Parámetros:** Grafo rosáceo ($N_C=20, N_F=20$); Manhattan midtown ($1970 + 252$ aristas verdes). | Grafo rosáceo dirigido (Fig. 1): aristas verdes mínimas desmantelan bloques de Jordan de $\lambda=0$, activando amplitud $\mathcal{A}(\mathbf{x})[k]$ y fase $\varphi(\mathbf{x})[k]$ en todos los abanicos. |

---

### ACTO VI: LÍMITES FUNDAMENTALES Y LAGUNAS DEL CORPUS (`46:00 – 49:00` | **03:00**)

#### ESCENA 10: Límites Físicos, Condicionamiento y Lagunas Declaradas (`46:00 – 49:00` | **03:00**)
* **Objetivo:** Consolidar los límites infranqueables de la teoría espectral y declarar explícitamente las carencias del corpus.
* **Ecuaciones en Pantalla:**
  * `[A]` Incertidumbre tiempo-frecuencia: $\Delta t \cdot \Delta \omega \ge \frac{1}{2}$ (Gabor-Heisenberg, extensible a QFT).
  * `[A]` Mal condicionamiento exponencial en extrapolación espectral: $\kappa(F_{R,W}^*) \sim \exp(c\,\beta k_0)$.
  * `[C]` Lagunas declaradas del corpus: (i) sin derivación impresa de Transformada Z ni diseño IIR en artículos (solo Syllabus EE-410); (ii) sin algoritmos Radix-4 / Bluestein; (iii) sin datasets crudos binarios adjuntos en PDFs (reproducción vía S1/R2).

| Plano | Dur. | Figura | Construcción Geométrica, Transformaciones y Escala | Cámara y Trayectoria | Transición |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **P40** | `01:30` | `[10.a]` | Caja de incertidumbre $(\Delta t, \Delta\omega)$ de área mínima $1/2$ deformándose hiperbólicamente; al lado, curva exponencial del número de condición $\kappa(F_{R,W}^*)$ de CDI ($10^5 \to 10^7$) al agrandar el agujero $W$ de $49$ a $81$. | *Split-screen* de ambos límites fundamentales en escala logarítmica. | Ambas curvas se proyectan como fronteras sobre el diagrama maestro del curso. |
| **P41** | `01:30` | `[10.b]` | Síntesis topológica final: los 4 espacios ($\mathbb{T}$ epiciclos, Cilindro DTFT, Plano $z\in\mathbb{C}$ y $k$-space) convergen en la cadena `Fenómeno → Sensor → Anti-alias → ADC → Ventana → DFT/FFT/Z → PSD → Validación`, con marcadores visuales `[A]`, `[B]` y `[C]` (lagunas). | *Pull-back* cenital lento integrando los 4 espacios en un único mapa orbital. | *Fade to black* sobre el círculo unitario $|z|=1$. |

* **Locución:** *"Ninguna transformada vence al principio de incertidumbre ni al mal condicionamiento exponencial de frecuencias faltantes. Y la honestidad científica exige declarar dónde termina el corpus: la Transformada Z formal y los datos brutos de campo quedan como puente abierto hacia la implementación reproducible."*

---

## 4. INVENTARIO COMPLETO DE FIGURAS ROTULADAS

* **Acto I:** `[1.a]` Discretización $\mathbb{R}^N \to L^2(\mathbb{R})$ y convergencia `l.i.m.` (`[A]`,); `[1.b]` Superficie $|\hat{f}(z)|$ y contorno $C_R^+$ (`[A]`,); `[1.c]` Semi-residuo real vs. frente de onda SEM (`[A]`,); `[2.a]` Fasores conjugados $\pm k$ (`[B]`,); `[2.b]` Cadena de epiciclos complejos trazando curva cerrada (`[B]`); `[2.c]` Reconstrucción progresiva $K=1,3,9,32$ y curva $\text{RMSE}(K)$ (`[B]`).
* **Acto II:** `[3.a]` Muestreo y cilindro DTFT $2\pi$-periódico en $\ell^2$ (`[A]`,); `[3.b]` Polígono de fasores $W_N^{k(m-n)}$ en $\mathbb{T}$ (`[A]`,); `[3.c]` Mapa de fase $\mathbf{F}_8$ y $\mathbf{F}_8^H \mathbf{F}_8 = 8\mathbf{I}_8$ (`[A]`,); `[3.d]` Convolución circular en toro vs. lineal con $N \ge N_1+N_2-1$ (`[B]`,).
* **Acto III:** `[4.a]` Mariposa Cooley-Tukey Radix-2 3D (`[A]`,); `[4.b]` Fuga exacta (Dirichlet) vs. asintótica ($\operatorname{sinc}$) (`[A]`, [88–91]); `[4.c]` *Zero-padding* $N \to 4N$ vs. resolución de Rayleigh (`[B]`,); `[4.d]` Welch vs. periodograma estocástico de 1 bit (`[A]`,); `[5.a]` Operadores $T_N, B_W$ y secuencias DPSS $s_0\dots s_3$ (`[A]`,); `[5.b]` Meseta de autovalores DPSS ($N=1000, W=1/8$) y dominios 2D $E,F$ (`[A]`, [26–27, 70]); `[5.c]` Apilamiento Multitaper de Thomson (`[A]`,).
* **Acto IV:** `[6.a]` Mapeo conforme $z=e^{sT_s}$ y bilineal (`[C/B]`, [650–653]); `[6.b]` Superficie $|H(z)|$, ROC y estabilidad BIBO (`[C]`,); `[6.c]` Vectores polares en $|z|=1$ y Bode FIR/IIR (`[C]`,); `[6.d]` Plano Z y Bode de 3 MAF en cascada (`[A/B]`, [133–137]).
* **Acto V:** `[7.a]` Espectrograma 3D naval y THD $25\text{ ms}$ (`[A]`, [143–146]); `[7.b]` DIII-D MSE 5 picos y $\gamma_p$ vs. $M$ (`[A]`, [86, 100–101]); `[7.c]` Órbita de Concordia y QPSD $S_0, S_3$ (`[A]`,); `[7.d]` Burbujas radiales FBG 1–12 (`[A]`,); `[7.e]` Bode $Z_{\text{dB}}$ PMSM 4 masas (`[A]`,); `[8.a]` Matriz $80\times 9$ SSVEP y matriz de confusión (`[A]`,); `[8.b]` Wavelet `db4` + perfil $z_g(t)$ IFFT (`[A]`,); `[8.c]` Banco MR 2-DOF y AFR FDC a $1\text{ Hz}$ (`[A]`,); `[8.d]` Espacio-$k$ BGRAPPA y activación BOLD (`[A]`,); `[8.e]` Arreglo MIMO-SAR y cubo 3D $0.1\text{ THz}$ (`[A]`,); `[8.f]` FBP normalizado por PSF (`[A]`,); `[8.g]` CDI *beamstop* SVD y $\text{CN}$ (`[A]`,); `[8.h]` RASM 2D vs. RSI para $\eta\in[0.950,0.999]$ (`[A]`,); `[9.a]` Solitón NLSE 3D SSFT (`[A]`,); `[9.b]` TDSE $m(\mathbf{x})$ con capa PML (`[A]`, [524–527]); `[9.c]` Cortes espectrales Maxwell-Drude (`[A]`,); `[9.d]` Autovalores $\mathbf{G}(\xi)$ von Neumann (`[A]`,); `[9.e]` Grafo rosáceo dirigido y fase GHT (`[A]`,).
* **Acto VI:** `[10.a]` Incertidumbre $\Delta t\Delta\omega \ge 1/2$ y $\kappa(F_{R,W}^*)$ exponencial (`[A]`,); `[10.b]` Mapa orbital unificado y lagunas `[C]` (`[A/B/C]`,).

---

## 5. MATRIZ DE TRAZABILIDAD Y LAGUNAS DEL CORPUS

| Bloque / Aplicación | Fuente Primaria del Cuaderno | Ecuaciones / Secciones / Figuras | Evidencia | Lagunas Declaradas |
| :--- | :--- | :--- | :---: | :--- |
| **Syllabus y Marco LTI/Z** | `Syllabus ee410-analisis-de-sistemas.pdf` [648–655] | Caps. 1–9; Tareas 1–6 | `[A]` temático / `[C]` fórmulas Z | No imprime ecuaciones explícitas de $\mathcal{Z}$, ROC ni diseño IIR. |
| **Núcleo FT/DTFT/DFT/SEM** | `Fourier.pdf` [41, 440–446]; `Schrodinger...ECG...` | Diaps. 46, 48, 52, 80, 94; Ecs. (3)–(5) | `[A]` | Sin derivación de FFT Radix-4, Split-Radix ni Bluestein. |
| **Slepian / DPSS / Multitaper** | Karnik et al. (2021) [59–81, 499–504]; Marceca et al. (2024) [26–38] | `10.1016/j.acha.2021.04.002` Fig. 1, 4; `10.1007/s00205-024-01979-9` Ec. (1.1), (1.11) | `[A]` | — |
| **Potencia Naval / MAF** | Terriche et al. (2022) [113–151, 821–826] | `10.1016/j.apenergy.2021.118151` Ecs. (1), (8), (14–23); Figs. 3, 5–16 | `[A]` / `[B]` ($H_{\text{MAF}}(z)$) | Sin archivo binario bruto del analizador Fluke del buque. |
| **Tokamak DIII-D MSE** | Makowski & Victor (2021) [82–103] | `10.1063/5.0043325` Ecs. (2), (6–9), (18–25); Tabla I; Figs. 1–2 | `[A]` | Sin archivos PMT crudos de disparos 179591 / 179491. |
| **QFT Motores / Cojinetes** | Egole Rikam et al. (2022) [153–161, 350–383] | `10.1016/j.ymssp.2021.108656` Ecs. (5–32); Tablas 1, 4–6; Figs. 3–4 | `[A]` | Señal de prueba sintética (Ec. 32) sin registro crudo adjunto. |
| **FBG Generador 370 MVA** | Dureck et al. (2025) [292–310, 804–805] | `10.1109/LSENS.2025.3637206` Figs. 1–6 (`1000 Hz`, `21 h`) | `[A]` | Sin archivo binario del interrogador SM130. |
| **Accionamiento Directo** | Łuczak (2021) [110, 333–340, 819–820] | `10.3390/en14217190` Figs. 1–5 (`50–500 Hz`, `100 us`) | `[A]` | Sin archivo DFRD crudo adjunto. |
| **EEG-SSVEP** | Gao et al. (2022) [227–260, 419] | `10.3389/fnhum.2022.815163` Ecs. (4–13); Tablas 1–5; Figs. 1, 4–10 | `[A]` | Dataset BETA público externo al PDF. |
| **PSD 1-bit** | Yakimov (2021) [277–284, 800–801] | `10.21122/2220-9506-2021-12-3-220-229` Ecs. (1–5); Tabla tonos; Figs. 1–4 | `[A]` | — |
| **Carretera / Suspensión MR** | Qiu & Jettanasen (2026) [734–765]; Wang et al. (2026) [262–272, 772–795] | `10.3390/computation14020036` Ecs. (14–20); `10.1016/j.ymssp.2025.113600` Ecs. (B.1–B.2, 30–36) | `[A]` | Sin registros crudos de acelerómetros de campo. |
| **MIMO-SAR / FBP / CDI / BGRAPPA / RASM** | Gao et al. (2020) [311–325]; Ren et al. [1–4]; Barmherzig et al. (2020) [384–394]; Sakitis & Rowe (2024) [656–713]; Wu & Li (2026) [395–409] | MIMO-SAR Ecs. (6–33), Tablas 1–4; FBP Ecs. (6–13); CDI Ecs. (1–14), Figs. 2, 11; BGRAPPA Ecs. (2.1–3.10), Figs. 1–15; RASM Ecs. (1–8), Tabla 1, Figs. 1–6 | `[A]` | Sin archivos VNA crudos ni datos fMRI brutos adjuntos. |
| **NLSE / TDSE / Maxwell / von Neumann / Grafos** | Farag et al. (2021) [543–564]; Gao et al. (2023) [508–533]; Cassier et al. (2021) [181–212, 635–644]; Atanasova & Georgiev [12–13, 427–433]; Chan et al. [463–487] | NLSE Ecs. (1–23); TDSE Ecs. (1–44); Maxwell Ecs. (1–53); von Neumann Teor. 7, Ecs. (13–28); GHT Ecs. (1–3), Prop. 1 | `[A]` | — |

*(Aplicaciones complementarias del corpus integrables como anexos o cápsulas de referencia sin alterar la estructura de 49:00: radiometría NASR por gridding [415–417, 833], interferometría fotónica PIC [20–21, 274–276], espectroscopía THz por CS, cavidades RF [9–11, 273], comunicación en parques eólicos [414, 629–630], EEG en vacas lecheras [326, 812–813], holoscopía [22–25], propagación *off-axis* LS-ASM [104–109, 327–332] y onda fraccional/estelar [19, 631–634]).*

---

## 6. ASSETS, SOFTWARE, COMPLEJIDAD Y ALTERNATIVAS REPRODUCIBLES

* **Pipeline de Producción:** `Manim` (escenas geométricas 2D/3D, epiciclos, mariposas FFT, plano complejo $z$, superficies $|H(z)|$ y grafos dirigidos) + `NumPy`/`SciPy` (`scipy.fft`, `scipy.signal.windows.dpss`, `scipy.linalg.svd`, `scipy.optimize.least_squares`) para generar los datos numéricos exactos de cada figura rotulada + `PyTorch CUDA` para los volúmenes 3D MIMO-SAR y RASM.
* **Complejidad Computacional por Bloque:**
  * *Actos I–IV y Escena 5 (DPSS):* $\mathcal{O}(N\log N)$ para FFT/SSFT/Multitaper; $\mathcal{O}(N^2)$ únicamente para trazar la matriz $\mathbf{F}_N$ ($N\le 16$) y $\mathcal{O}(N^3)$ una sola vez para autodescomponer la matriz prolata ($N\le 1000$).
  * *Acto V (Imágenes 2D/3D y Grafos):* MIMO-SAR $0.3\times 10^{10}$ FLOPs; RASM $\mathcal{O}((\beta/\gamma)N\log((\beta/\gamma)N))$; CDI limitado a mallas $N\le 128$ por memoria $\mathcal{O}(|R||W|^2)$ en `svd`; GHT rosáceo ($400$ nodos) $\mathcal{O}(N^3)$ en preprocesamiento único.
* **Alternativas Reproducibles ante Datos Faltantes:** Donde los PDFs no adjuntan archivos binarios crudos (Fluke naval, PMT DIII-D, VNA MIMO-SAR, interrogador FBG, fMRI experimental), cada plano visualiza curvas generadas con los **modelos sintéticos exactos y parámetros publicados** en los artículos (p. ej., 5 tonos de Tabla I de Makowski & Victor, Ec. 32 de Egole Rikam, perfil $G_q(f)$ de Qiu & Jettanasen), manteniendo explícita la distinción entre simulación sintética y medición experimental.

---

🎬 ¿Deseas que procedamos ahora con la **arquitectura de producción de la película** (especificando la estructura de módulos y escenas Manim para el Acto I–III, incluida la secuencia de epiciclos complejos y Slepian/DPSS) o prefieres validar primero los **experimentos numéricos reproducibles** de las figuras `[3.b]`, `[4.b]` y `[5.b]`?