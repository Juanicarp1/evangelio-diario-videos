import asyncio, ssl, sys, edge_tts, edge_tts.network as N, edge_tts.communicate as C
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
N.SSL_CTX = ctx; C.SSL_CTX = ctx
async def main(text, out, rate="+0%"):
    await edge_tts.Communicate(text, "es-AR-TomasNeural", rate=rate).save(out)
asyncio.run(main(sys.argv[1], sys.argv[2], *(sys.argv[3:4])))
