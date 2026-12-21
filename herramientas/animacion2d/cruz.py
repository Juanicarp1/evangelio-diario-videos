# Voz Cruz (Gemini TTS, plan gratis). Uso: python3 cruz.py "texto" salida.wav [estilo]
import base64, json, sys, wave, urllib.request
KEY = open('/root/.secrets/gemini_key').read().strip()
MODELS = ['gemini-3.8-flash-tts', 'gemini-2.5-flash-preview-tts']
def tts(text, out, style='Friendly: cálido y cercano, como un narrador amigable de historias bíblicas, en español latinoamericano', voice='Cruz'):
    body = {"contents": [{"parts": [{"text": f"{style}. Decí lo siguiente:\n{text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    last = None
    for m in MODELS:
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', data=json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=180))
        except urllib.error.HTTPError as e:
            last = f'{m}: {e.code} {e.read()[:300]}'; print(last, file=sys.stderr); continue
        pcm = base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data'])
        with wave.open(out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
        print('ok', m, out); return
    raise SystemExit(last)
if __name__ == '__main__': tts(sys.argv[1], sys.argv[2], *sys.argv[3:4])
