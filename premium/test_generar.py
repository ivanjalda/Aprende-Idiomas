#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueba sencilla del generador de guías (ejecutar con: python3 premium/test_generar.py)."""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SCRIPT = os.path.join(HERE, "generar_guias.py")


def check_pdf(path):
    assert os.path.exists(path), "No existe %s" % path
    size = os.path.getsize(path)
    assert size > 20 * 1024, "%s es demasiado pequeño (%d bytes)" % (path, size)
    with open(path, "rb") as f:
        assert f.read(4) == b"%PDF", "%s no empieza por %%PDF" % path
    return size


def run(args):
    r = subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True)
    assert r.returncode == 0, "El generador falló:\n%s\n%s" % (r.stdout, r.stderr)
    return r


def test_two_languages():
    tmp = tempfile.mkdtemp(prefix="lt_test_")
    try:
        run(["--langs", "en,ja", "--ui", "es,en", "--out", tmp])
        for code in ("en", "ja"):
            for ui in ("es", "en"):
                size = check_pdf(os.path.join(tmp, "%s-%s.pdf" % (code, ui)))
                print("ok  %s-%s.pdf  %.1f KB" % (code, ui, size / 1024.0))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_optional_exam_summary():
    """Con un examenes_resumen.json de prueba, la página de resumen no debe fallar."""
    tmp = tempfile.mkdtemp(prefix="lt_test_data_")
    try:
        for f in glob.glob(os.path.join(REPO, "lang_*.json")) + [
                os.path.join(REPO, "tecnicas.json"), os.path.join(REPO, "logo.png"),
                os.path.join(REPO, "metodo_cerebro.json")]:
            if os.path.exists(f):
                shutil.copy(f, tmp)
        demo = {"examenes": [{
            "id": "demo", "idioma": "ar", "nombre": "Demo test", "organismo": "Demo",
            "url": "https://example.org", "nivel": "B1", "duracion_min": 60,
            "puntuacion": {"es": "0-100", "en": "0-100"},
            "partes": [
                {"nombre": {"es": "Lectura", "en": "Reading"}, "peso": 50, "minutos": 30,
                 "tareas": {"es": "x", "en": "x"}},
                {"nombre": {"es": "Escucha", "en": "Listening"}, "peso": 50, "minutos": 30,
                 "tareas": {"es": "y", "en": "y"}},
                {"nombre": {"es": "Oral", "en": "Speaking"}, "peso": None, "minutos": None,
                 "tareas": {"es": "z", "en": "z"}}],
            "consejos": {"es": ["a"], "en": ["a"]}, "errores": {"es": ["b"], "en": ["b"]},
            "plan_4_semanas": {"es": ["c"], "en": ["c"]}}]}
        with open(os.path.join(tmp, "examenes_resumen.json"), "w", encoding="utf-8") as f:
            json.dump(demo, f)
        out = os.path.join(tmp, "out")
        run(["--langs", "ar", "--ui", "en", "--out", out, "--data", tmp])
        check_pdf(os.path.join(out, "ar-en.pdf"))
        print("ok  resumen de examen opcional")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_bad_language_fails():
    r = subprocess.run([sys.executable, SCRIPT, "--langs", "xx", "--out", tempfile.mkdtemp()],
                       capture_output=True, text=True)
    assert r.returncode != 0, "Un idioma inexistente debería dar error"
    print("ok  error con idioma inexistente")


if __name__ == "__main__":
    test_two_languages()
    test_optional_exam_summary()
    test_bad_language_fails()
    print("TODAS LAS PRUEBAS OK")
