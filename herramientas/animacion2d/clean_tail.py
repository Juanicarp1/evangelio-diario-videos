# Quita el "chasquido/estática" que Gemini TTS deja al final de cada audio.
import subprocess as SP, numpy as np, sys, wave
def clean(src, dst, sr=24000):
    raw = SP.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 's16le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(float) / 32768
    fr = int(0.01 * sr); cut = len(a) - int(0.2 * sr)
    k = len(a) - fr
    seen = False
    while k > len(a) - int(0.5 * sr):
        db = 20 * np.log10(np.sqrt((a[k:k + fr] ** 2).mean()) + 1e-12)
        if db > -20: seen = True
        elif seen and -75 < db < -30: cut = k + fr; break
        k -= fr
    a = a[:max(0, cut)]
    n = int(0.06 * sr); a[-n:] *= np.linspace(1, 0, n)
    with wave.open(dst, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())
    return (len(np.frombuffer(raw, np.int16)) - cut) / sr
if __name__ == '__main__': print(round(clean(sys.argv[1], sys.argv[2]), 3), 's cortados')
