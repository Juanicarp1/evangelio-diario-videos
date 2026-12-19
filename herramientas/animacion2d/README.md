# Plantilla de animación 2D — Evangelio Diario

Código con el que se hicieron los shorts animados (diciembre 2026). Python + cairo + Pillow + numpy + OpenCV + ffmpeg.

## Instalación
```
pip install cairocffi pillow numpy opencv-python-headless
apt install ffmpeg fonts-dejavu   # y la fuente Anton (Google Fonts) para títulos
```
Las rutas están fijas a `/home/claude/jose` y `/home/claude/w2`. En una máquina nueva:
`mkdir -p /home/claude/jose /home/claude/w2 && cp *.py *.json /home/claude/jose/ && cp recursos/* /home/claude/w2/`
(o reemplazar esas rutas en los archivos). La fuente Anton se busca en
`/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf`.

## Archivos
- `lib.py` — dibujo base: cielos, suelos, pirámides, personas (`person`), José, hermanos, camellos, ovejas, vacas, estrellas, rayos de luz, cruz.
- `scenes.py` + `render.py` — video largo de José (4 capítulos, horizontal y vertical a la vez). `render.py N` renderiza el capítulo N.
- `engine.py` — **motor de los shorts nuevos**: banda violeta con línea blanca + palabra roja gigante, cartel amarillo, subtítulos palabra por palabra, zoom vertical, cierre "Entrá en nuestro perfil…".
- `videos8.py` — los 8 shorts de mitos (config + escenas). Uso:
  - `python3 videos8.py v1 prep` (alinea la voz `v1.mp3` con el guion; recorta pausas y acelera 6%)
  - `python3 videos8.py v1 test` (cuadros de muestra en `chk_v1.png`)
  - `python3 videos8.py v1 render` (video final en `out8/`)
- `prep_short.py` — alineación voz↔guion por silencios (ffmpeg silencedetect) + recorte de pausas + atempo.
- `zaqueo.py`, `magos.py`, `fariseo.py`, `talentos.py`, `oveja.py`, `casa.py`, `abraham.py` — shorts sueltos (versiones anteriores del motor).
- `thumb.py` / `thumb_v.py` — miniatura de YouTube y portada de TikTok de José. `shorts.py` — corta el largo en 4 shorts con banner.
- `recursos/` — EB Garamond (subtítulos), `cta.mp3` (voz del cierre).

## Para hacer un short nuevo
1. Escribir el guion separado por `[pause]` (una frase = una escena) y generar la voz en ElevenLabs
   (voice_id `IRMgeffQK9Z1l3GUvUHC`, modelo `eleven_v4`, 1 toma).
2. Agregar en `videos8.py` un dict con: `title` (línea blanca, PALABRA ROJA), `stickers` (texto, segmento desde, hasta),
   `segs` (texto, escena), `scenes`, `verse_scene`, `verse_label`, `out`.
3. `prep` → `test` (mirar los cuadros) → `render`.

## Reglas de estilo aprendidas
- Gancho en el primer segundo; palabra roja gigante; cartel amarillo con segundo gancho.
- Zona segura: título en y=300 (no más arriba, Instagram recorta a 4:5), textos de 880 px de ancho máximo, subtítulos hasta y≈1550.
- Pendiente: primer cuadro = portada limpia (sin subtítulo a medias).
- Sin chicos en peligro ni violencia (YouTube lo frena). No afirmar lo que la Biblia no dice.
- Máx. 5 hashtags. 1–2 videos por día por red.
