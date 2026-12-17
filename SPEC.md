# SPEC — Apunta directo y acierta siempre (lata-que-cae) v1.0.0

Agendado: jue 27 may 2027, 19:00 CST, 5 redes (FB Página «Reox Lab», IG, Threads, YouTube @reoxlab, X) + TikTok en tanda posterior. Estado: agendado-con-SPEC, sin construir. Slug distinto de tiro-parabolico (otro vídeo ya existente): no confundir ni duplicar.

## Referencia interna (no citar en vídeo ni textos)
Reel compartido por Francisco 2026-12-15: https://www.instagram.com/reel/Dg_DYsUEW-F/ — la lata se suelta al disparar; demasiado lento y pega en el suelo primero, luego todo tiro acierta (monkey-and-hunter). Solo referencia interna; sin leyenda de crédito pública. Simulación, geometría y cifras propias: no copiar las del autor.

## Concepto
Simulación propia en Python: lanzador en (0; 1,5 m), lata colgada en (12 m; 4,5 m) que se suelta en el instante del disparo. Se apunta DIRECTO a la lata, sin corregir la caída, y el proyectil acierta igual: ambos caen con la misma g, así que la diferencia de altura se cancela. Gancho 0-3 s: el tiro lento que pega en el suelo con la pregunta «¿y si apuntas directo, sin corregir?» y promesa de la velocidad mínima. Bucle abierto al entrar al contraste (lento contra rápido) que la cifra final cumple. Flujo/objetos en movimiento siempre, nunca campos estáticos; trayectorias dibujándose en vivo y línea de mira punteada visible.

## Casos y cifra medida (verificar por código, no de memoria)
Velocidades de salida apuntando directo a la lata: 8, 15, 25 y 40 m/s.
- 8 m/s: la lata llega al suelo antes del encuentro (falla por lento).
- 15, 25 y 40 m/s: acierto en los tres, a distinta altura.
Cifras a medir en la simulación y mostrar en pantalla:
- Tiempo de encuentro de cada caso que acierta.
- Altura del encuentro de cada caso.
- Velocidad mínima antes de suelo: umbral teórico v_min = distancia / sqrt(2·h_lata/g) con h_lata = 4,5 m y distancia lanzador-lata = sqrt(12² + 3²) m, verificado por barrido numérico de velocidades (bisección) hasta 0,01 m/s; el barrido debe coincidir con el teórico.
- Distancia proyectil-lata en el encuentro: 0,00 m en los casos que aciertan (tolerancia numérica declarada).
La promesa del gancho se cumple con la velocidad mínima medida.

## Producción
- Python en Magi, integración propia (RK4 o analítica verificada contra RK4); citar la herramienta en pantalla y en docs. Audio obligatorio, tema musical CC0 propio (variante por hash del slug).
- 1080x1920, 30 fps, 45-48 s, español, sistema métrico, logo v2 circuito dorado en cabecera, geometrías un poco más grandes, simulación llenando el cuadro, tarjeta de suscripción solo al final con palabra clave opcional.
- Fragmento de código breve a mitad (1-6 líneas clave: la cancelación de g), archivo completo en repo y enlazado en descripción.
- Repos: Gitea privado fpena/lata-que-cae + GitHub público reoxlab/lata-que-cae, rama dev, nunca push a main.
- Textos de publicación por red al construir, aprobación de Francisco antes de programar; X <= 280 caracteres.
