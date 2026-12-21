import base64, json, sys, subprocess as SP, urllib.request
KEY = open('/root/.secrets/gemini_key').read().strip()
SP.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-ac', '1', '-b:a', '48k', '/tmp/tr.mp3'], check=True)
b64 = base64.b64encode(open('/tmp/tr.mp3', 'rb').read()).decode()
body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/mp3", "data": b64}}, {"text": "Transcribí exactamente lo que se dice, con marcas de tiempo [mm:ss] cada frase."}]}]}
req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
print(json.load(urllib.request.urlopen(req, timeout=120))['candidates'][0]['content']['parts'][0]['text'])
