# DFT-STUDIO V4.4 — renderizado temporizado de los 52 planos

Los primeros renders Manim eran prototipos cortos. El ensamblador anterior permitía extenderlos repitiendo el clip o congelando el último fotograma. Esa extensión queda prohibida.

El nuevo renderizador distribuye exactamente 45:36 entre los 52 planos (164 160 fotogramas a 60 fps), en proporción a las duraciones estimadas de locución del timeline CSV. Los fotogramas se reparten con el método de mayores restos. Cada escena conserva su animación original y continúa con énfasis animados sobre sus objetos matemáticos y un indicador temporal. Si la escena excede el presupuesto o no alcanza el número de fotogramas esperado, el proceso falla.

Estos tiempos son provisionales: se derivan del texto a 140 palabras/minuto, no de las tomas de voz grabadas. El manifiesto indica NOT_APPROVED_REQUIRES_RECORDED_AUDIO_AND_EDL. Hay 6414 palabras extraídas frente a 6384 declaradas por el PDF; se requiere medir las 52 locuciones y aprobar el EDL para el montaje final.

| Componente | Duración |
|---|---:|
| 52 planos | 45:36 |
| 5 demostraciones | 04:00 |
| 12 transiciones | 02:00 |
| Total del programa | 51:36 |

La secuencia picture-only contiene 45:36 de planos. El total de 51:36 requiere insertar las demostraciones y transiciones mediante el EDL aprobado. El ensamblador final no admite repetición ni congelación de clips.

Prueba piloto obligatoria, antes de renderizar el conjunto:

    .\production\scripts\render_and_assemble_v4_4.ps1 -OnlyShot M1.1

El archivo se guarda en outputs\v4_4_full_production\timed_shots y el inventario aislado en render_inventory_pilot_M1.1.csv. M1.1 debe durar alrededor de 73.37 s; el valor preciso está en shot_timing_manifest.json. Revisa el vídeo antes de lanzar la preparación completa con:

    .\production\scripts\build_v4_4_feature_film.ps1 -PrepareOnly

Los prototipos cortos anteriores se conservan fuera de timed_shots; no los reutilices como metraje final.