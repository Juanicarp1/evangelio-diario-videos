# Voz gratis (Microsoft). Por defecto William Multilingual, estilo narrador ágil.
import asyncio, ssl, sys, edge_tts, edge_tts.network as N, edge_tts.communicate as C
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); N.SSL_CTX = ctx; C.SSL_CTX = ctx
VOICE = "en-AU-WilliamMultilingualNeural"
async def main(text, out, rate="+4%", pitch="-2Hz"):
    await edge_tts.Communicate(text, VOICE, rate=rate, pitch=pitch).save(out)
asyncio.run(main(sys.argv[1], sys.argv[2], *(sys.argv[3:4])))
