# -*- coding: utf-8 -*-
"""LinguaTurbo · Audios propios de verbos y frases (gratis).

Genera un MP3 por cada verbo y frase de los 15 idiomas con voces neuronales (edge-tts) y los
guarda en audios/<idioma>/. Solo crea los que faltan (como mucho LIMITE por ejecucion), asi que
en pocos dias estan todos. La web los usa al pulsar 🔊; si falta alguno, usa la voz del navegador.
Indice: audios/indice.json  ->  {"fr": {"<texto>": "audios/fr/ab12cd34.mp3", ...}, ...}
"""
import hashlib
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
LIMITE = int(os.environ.get("AUDIO_LIMITE", "120"))
VOCES = {"en": "en-US-AriaNeural", "es": "es-ES-ElviraNeural", "fr": "fr-FR-DeniseNeural", "de": "de-DE-KatjaNeural",
         "it": "it-IT-ElsaNeural", "pt": "pt-BR-FranciscaNeural", "zh": "zh-CN-XiaoxiaoNeural", "ja": "ja-JP-NanamiNeural",
         "ko": "ko-KR-SunHiNeural", "ar": "ar-SA-ZariyahNeural", "ru": "ru-RU-SvetlanaNeural", "hi": "hi-IN-SwaraNeural",
         "tr": "tr-TR-EmelNeural", "nl": "nl-NL-ColetteNeural", "el": "el-GR-AthinaNeural"}


def textos(code):
    try:
        d = json.load(open(os.path.join(AQUI, "lang_%s.json" % code), encoding="utf-8"))
    except Exception:
        return []
    out = []
    for x in d.get("verbs", []) + d.get("phrases", []):
        w = str(x.get("w", "")).strip()
        if w and len(w) <= 200:
            out.append(w)
        ex = str(x.get("ex", "")).strip()
        if ex and len(ex) <= 200:
            out.append(ex)
    return list(dict.fromkeys(out))


def orden_idiomas():
    """Primero los idiomas con menos cobertura (los apunta el motor cobertura_audio en data/audio_prioridad.json).
    Sin esa lista, o si no se puede leer, queda el orden de siempre."""
    try:
        prio = json.load(open(os.path.join(AQUI, "data", "audio_prioridad.json"), encoding="utf-8")).get("idiomas", [])
    except Exception:
        prio = []
    prio = [c for c in prio if c in VOCES] if isinstance(prio, list) else []
    return prio + [c for c in VOCES if c not in prio]


def generar(texto, voz, destino, ejecutar=subprocess.run):
    r = ejecutar(["edge-tts", "--voice", voz, "--text", texto, "--write-media", destino],
                 capture_output=True, text=True, timeout=60)
    return r.returncode == 0 and os.path.exists(destino) and os.path.getsize(destino) > 1000


def main(ejecutar=subprocess.run):
    ruta_indice = os.path.join(AQUI, "audios", "indice.json")
    try:
        indice = json.load(open(ruta_indice, encoding="utf-8"))
    except Exception:
        indice = {}
    hechos = fallos = 0
    for code in orden_idiomas():
        voz = VOCES[code]
        os.makedirs(os.path.join(AQUI, "audios", code), exist_ok=True)
        idx = indice.setdefault(code, {})
        for t in textos(code):
            if hechos >= LIMITE:
                break
            nombre = "audios/%s/%s.mp3" % (code, hashlib.sha1(t.encode("utf-8")).hexdigest()[:10])
            if t in idx and os.path.exists(os.path.join(AQUI, idx[t])):
                continue
            if generar(t, voz, os.path.join(AQUI, nombre), ejecutar):
                idx[t] = nombre
                hechos += 1
            else:
                fallos += 1
                if fallos >= 5:      # el servicio de voz no responde hoy: se reintenta en la siguiente ejecucion
                    break
    with open(ruta_indice, "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, indent=0)
    total = sum(len(v) for v in indice.values())
    print("Audios nuevos: %d · fallos: %d · total: %d" % (hechos, fallos, total))
    return 0


if __name__ == "__main__":
    sys.exit(main())
