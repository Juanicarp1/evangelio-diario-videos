# render.py

Arma los videos de Evangelio Diario con el estilo de la cruz y el amanecer (1080x1920, 30 fps).

## Qué necesita
- Python 3 con `numpy`, `opencv-python` y `pillow`
- `ffmpeg`
- Fuentes EB Garamond (normal e itálica) de Google Fonts en `~/.fonts/`
  (o en la carpeta que indique la variable `FONTDIR`)

## Uso
- Cierre "seguinos" solo:
  `python3 render.py cta cierre.mp4 cta.mp3`
- Video largo de Jonás (narración + cierre):
  `python3 render.py largo largo.mp4 narracion.mp3 cta.mp3`

Para otro video largo, copiar el bloque `largo` y cambiar los textos y los tiempos
(cada texto tiene inicio y fin en segundos, según las pausas de la narración).

Voz: ElevenLabs, voice_id IRMgeffQK9Z1l3GUvUHC, modelo eleven_v4.
Frase del cierre: "Entrá en nuestro perfil y seguinos para saber más sobre la fe cristiana."
