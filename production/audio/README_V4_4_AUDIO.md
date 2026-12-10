# DFT-STUDIO V4.4 — Audio, sonificación y grabación

Fuente canónica: `docs/source/DFT-STUDIO_Guion_Definitivo_v4_4.pdf`.

## Principio de diseño sonoro

El sonido se obtiene de los datos de la animación: funciones, curvas, coeficientes, frecuencias, fases, polos, ceros, respuestas de filtros, curvatura, energía y envolventes. No se utiliza una colección de efectos genéricos como adorno.

La capa principal representa un exponencial complejo continuo:

    z(t) = A(t) exp(j phi(t))
    f_hz(t) = 20 * (20000/20) ^ u(t)
    omega_rad_s(t) = 2*pi*f_hz(t)
    phi(t) = phi_0 + 2*pi*integral_0^t f_hz(tau) d tau

El barrido logarítmico recorre una sola vez 20 Hz–20 kHz desde S01 hasta S12. Cada escena modifica la amplitud, fase, componentes secundarias o respuesta en frecuencia a partir de las variables matemáticas de su visualización. La fase se mantiene global y continua en las fronteras de escena; la modulación de cada perfil retorna suavemente al portador común durante 50 ms, sin insertar una caída a silencio entre escenas.

## Perfiles por escena

Los 12 perfiles y sus fórmulas están en `sonification_profiles_v4_4.json`. La correspondencia por plano se enlaza con la página fuente, la dirección visual/cámara y las ecuaciones/datos extraídos del PDF. Los valores numéricos provisionales están marcados como tales; no se deben presentar como mediciones del documento hasta verificar cada gráfica y ecuación. Cuando una magnitud fuente no está en Hz, la sonificación la transpone monotónicamente al rango audible y lo declara como transposición perceptual, no como frecuencia física.

## Generar una vista previa de audio S01-S12

```powershell
uv run python -m dft_studio.production.sonification_v4_4 --mode preview --out-dir outputs/v4_4_sonification_preview
```

Produce 12 stems de 10 segundos y un master continuo de 120 segundos para comprobar la evolución de 20 Hz a 20 kHz.

## Generar la capa sonora de duración completa

```powershell
uv run python -m dft_studio.production.sonification_v4_4 --mode full --out-dir outputs/v4_4_sonification_full
```

Usa la línea de tiempo provisional y distribuye temporalmente 20 s de demostración y 10 s de transición por escena. La asignación es provisional; debe reconciliarse con el EDL final. El resultado es una capa sonora matemática, todavía sin voz humana ni música.

## Formato

- WAV PCM, 48 kHz, 24 bits, estéreo.
- `f_hz` se expresa en Hz y `omega_rad_s = 2*pi*f_hz` en rad/s.
- La fase se integra a partir de la frecuencia instantánea, no se calcula como `2*pi*f(t)*t` para chirps variables.
- El estéreo representa `Re(z)` como señal central y `Im(z)` como señal lateral a bajo nivel; la suma mono conserva la parte real.
- El límite superior es 20 kHz, con frecuencia de muestreo de 48 kHz y Nyquist de 24 kHz.

## Locución

La locución se mantiene independiente. Este pipeline no graba, reescribe ni sintetiza la voz. Se recomienda entregar 52 archivos WAV mono, 48 kHz/24-bit, nombrados `M1_1.wav` ... `M12_3.wav`, de acuerdo con la hoja de grabación.

## Advertencia de duración

El PDF define 6,384 palabras, 2,736 s de locución a 140 ppm, 240 s de demostraciones, 120 s de transiciones y 3,096 s (51:36) de duración total. El conteo extraído del texto de los planos no coincide todavía con el total declarado. El modo full utiliza el borrador temporal y no debe confundirse con un máster bloqueado.

## Entregable

`V4_4_PARAMETRIC_SONIFICATION_MASTER.wav` es una pista de sonificación matemática. No es música, locución ni mezcla final. Sustituye el enfoque anterior de doce efectos genéricos de transición; no superponer aquellos efectos antiguos por defecto.
