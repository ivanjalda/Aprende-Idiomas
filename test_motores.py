# -*- coding: utf-8 -*-
"""Pruebas en seco de los motores nuevos de LinguaTurbo (sin red: todo simulado)."""
import json
import os
import shutil
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))


def copia():
    d = tempfile.mkdtemp()
    for n in os.listdir(AQUI):
        if n.startswith("lang_") or n in ("audio.py", "motor.py", "tecnicas.json", "biblioteca.json", "index.html"):
            shutil.copy(os.path.join(AQUI, n), d)
    return d


def prueba_audio():
    d = copia()
    sys.path.insert(0, d)
    import audio
    audio.AQUI = d
    audio.LIMITE = 7

    class R:
        returncode = 0

    def falso(cmd, **k):
        open(cmd[cmd.index("--write-media") + 1], "wb").write(b"ID3" + b"0" * 2000)
        return R()
    audio.main(falso)
    idx = json.load(open(os.path.join(d, "audios", "indice.json"), encoding="utf-8"))
    total = sum(len(v) for v in idx.values())
    assert total == 7, total
    audio.main(falso)          # la segunda vez solo crea los que faltan
    idx2 = json.load(open(os.path.join(d, "audios", "indice.json"), encoding="utf-8"))
    assert sum(len(v) for v in idx2.values()) == 14
    for code, m in idx2.items():
        for t, f in m.items():
            assert os.path.exists(os.path.join(d, f))

    def roto(cmd, **k):
        class E:
            returncode = 1
        return E()
    audio.main(roto)           # si el servicio falla, no rompe nada
    print("OK · audios: crea, no repite y aguanta fallos")


def prueba_indexnow():
    d = copia()
    sys.path.insert(0, d)
    import importlib
    import motor
    importlib.reload(motor)
    motor.AQUI = d
    enviado = {}

    class Resp:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b""

    def falso_urlopen(req, timeout=0):
        enviado["url"] = req.full_url
        enviado["datos"] = json.loads(req.data.decode())
        return Resp()
    motor.urllib.request.urlopen = falso_urlopen
    ok = motor.avisar_indexnow(["https://linguaturbo.com/", "https://linguaturbo.com/ingles.html"])
    assert ok and enviado["url"] == "https://api.indexnow.org/indexnow", enviado
    assert enviado["datos"]["host"] == "linguaturbo.com" and len(enviado["datos"]["urlList"]) == 2
    assert os.path.exists(os.path.join(d, enviado["datos"]["key"] + ".txt"))
    print("OK · IndexNow: avisa a Bing con la llave publicada")


if __name__ == "__main__":
    prueba_audio()
    prueba_indexnow()
    print("Todas las pruebas de motores OK")
