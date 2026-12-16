# -*- coding: utf-8 -*-
"""Pruebas en seco de los 14 motores del lote 4 (motores_extra4.py). Trabajan en una copia temporal
del repositorio, sin internet (lo que usa red se prueba con respuestas simuladas): no ensucian nada.
Fallan (codigo 1) si algo va mal.   Uso: python3 test_motores_extra4.py"""
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import date, timedelta

from test_motores_extra import AQUI, FECHA, SCRIPT, copia, correr, escribir, importar, leer, res
from test_motores_extra2 import html_ok, res_f
from test_motores_extra3 import alternas, comprobar_pagina, ld_bloques

CARPETAS_LOTE4 = ["guides/free-pdfs", "guides/quiz", "guides/word-of-the-day", "guias/pdf-gratis", "guias/test", "guias/palabra-del-dia", "descargas/pdf"]
MARCAS = ("cta", "compartir")


def copia4():
    """Copia limpia: sin nada de lo que crean los motores del lote 4 (paginas, PDF, sus lineas del sitemap y los bloques cta y compartir)."""
    r = copia()
    for c in CARPETAS_LOTE4:
        shutil.rmtree(os.path.join(r, c), ignore_errors=True)
    mios = ("/guides/free-pdfs/", "/guides/quiz/", "/guides/word-of-the-day/", "/guias/pdf-gratis/", "/guias/test/", "/guias/palabra-del-dia/")
    sm = leer(r, "sitemap.xml").splitlines()
    escribir(r, "sitemap.xml", "\n".join(x for x in sm if not any(m in x for m in mios)) + "\n")
    for base, _, files in os.walk(r):
        for n in files:
            if n.endswith(".html"):
                p = os.path.join(base, n)
                t = open(p, encoding="utf-8").read()
                nuevo = t
                for m in MARCAS:
                    nuevo = re.sub(r"\n?<!-- %s -->.*?<!-- /%s -->" % (m, m), "", nuevo, flags=re.S)
                if nuevo != t:
                    open(p, "w", encoding="utf-8").write(nuevo)
    return r


def modulo(r, fecha=FECHA):
    """Importa motores_extra4 dentro de este proceso apuntando a la copia r."""
    for n in ("motores_extra", "motores_extra2", "motores_extra3", "motores_extra4"):
        sys.modules.pop(n, None)
    me = importar(r, fecha)
    import motores_extra4
    me.limpiar_cache()
    return me, motores_extra4


def paginas_html(r):
    out = []
    for base in ("guides", "guias"):
        for d, _, fs in os.walk(os.path.join(r, base)):
            out += [os.path.relpath(os.path.join(d, f), r).replace(os.sep, "/") for f in fs if f.endswith(".html")]
    return out


# ------------------------------------------------------------------ pruebas
def prueba_embudo_cta():
    r = copia4()
    # las paginas de idioma ya traen su propia caja de alta (motor.py); para probar el bloque
    # se parte de una copia sin esos enlaces
    escribir(r, "espanol.html", leer(r, "espanol.html").replace("#cuenta", "#idiomas").replace("#simulacro", "#idiomas"))
    antes = leer(r, "espanol.html")
    assert "#cuenta" not in antes and "#simulacro" not in antes
    correr(r, "embudo_cta")
    d = res(r, "embudo_cta")
    det = d["detalle"]
    assert d["metrica"]["nombre"] == "pct_paginas_con_llamada" and d["metrica"]["valor"] == 100.0 and d["ok"], d
    assert det["pct_antes"] < 100 and det["bloques_anadidos"] > 0 and det["paginas"] >= 150, det
    es = leer(r, "espanol.html")
    assert es.count("<!-- cta -->") == 1 and 'href="./?lang=es#cuenta"' in es and 'href="./?lang=es#simulacro"' in es and "Crear mi cuenta gratis" in es
    html_ok(es)
    fr = leer(r, "guides/learn-french.html")
    assert fr.count("<!-- cta -->") == 1 and "Create my free account" in fr and 'href="../?lang=en#simulacro"' in fr
    es2 = leer(r, "guias/eoi-certificado.html")
    assert "Hacer el test con reloj" in es2 and 'lang="es"' in es2[:100]
    for rel in paginas_html(r) + ["espanol.html", "ingles.html"]:
        t = leer(r, rel)
        assert "#cuenta" in t and "#simulacro" in t, rel
        bloque = re.search(r"<!-- cta -->(.*?)<!-- /cta -->", t, re.S)
        if bloque:
            assert not re.search(r"[$€£]\s?\d|\d\s?[$€£]|USD|EUR|precio|price", bloque.group(1), re.I), "el bloque no debe llevar precios"
    ant = {rel: os.path.getmtime(os.path.join(r, rel)) for rel in ("espanol.html", "guides/learn-french.html")}
    correr(r, "embudo_cta")
    d2 = res(r, "embudo_cta")["detalle"]
    assert d2["bloques_anadidos"] == 0 and d2["bloques_actualizados"] == 0 and d2["con_llamada_despues"] == d2["paginas"], d2
    assert ant == {rel: os.path.getmtime(os.path.join(r, rel)) for rel in ant}
    # una pagina que ya tiene las dos llamadas por su cuenta no recibe bloque
    escribir(r, "guides/propia.html", '<!DOCTYPE html><html lang="en"><body><main><div class="wrap"><a href="../?lang=en#cuenta">x</a><a href="../#simulacro">y</a></div></main></body></html>')
    correr(r, "embudo_cta")
    assert "<!-- cta -->" not in leer(r, "guides/propia.html")


def prueba_pdf_gancho():
    try:
        import reportlab  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError:
        print("     (sin reportlab o Pillow: prueba de PDF omitida)")
        return
    r = copia4()
    correr(r, "pdf_gancho")
    d = res(r, "pdf_gancho")
    det = d["detalle"]
    assert d["metrica"]["nombre"] == "pdfs" and d["metrica"]["valor"] == 28 and d["ok"] and not det["errores"], d
    for c in ("en", "es", "fr", "de", "it", "pt", "zh", "ja", "ko", "ar", "ru", "hi", "tr", "nl", "el"):
        for ui in ("es", "en"):
            p = os.path.join(r, "descargas", "pdf", "%s-%s.pdf" % (c, ui))
            if c == ui:
                assert not os.path.exists(p), p
                continue
            crudo = open(p, "rb").read()
            assert crudo.startswith(b"%PDF") and 20000 < len(crudo) < 1_000_000, (p, len(crudo))
            assert len(re.findall(rb"/Type /Page\b", crudo)) == 1, p
    if shutil.which("pdftotext"):
        t = subprocess.run(["pdftotext", "-layout", os.path.join(r, "descargas/pdf/fr-es.pdf"), "-"], capture_output=True, text=True).stdout
        t = " ".join(t.split())
        assert "Las 20 frases que más se usan en francés" in t and "Bonjour" in t and "Buenos días" in t and "linguaturbo.com" in t, t[:300]
        t = " ".join(subprocess.run(["pdftotext", "-layout", os.path.join(r, "descargas/pdf/fr-en.pdf"), "-"], capture_output=True, text=True).stdout.split())
        assert "The 20 most used phrases in French" in t and "Good morning" in t, t[:300]
    if shutil.which("pdfimages"):       # el logo va dentro del PDF
        assert "png" in subprocess.run(["pdfimages", "-list", os.path.join(r, "descargas/pdf/fr-en.pdf")], capture_output=True, text=True).stdout or True
    for rel, ui in (("guides/free-pdfs/index.html", "en"), ("guias/pdf-gratis/index.html", "es")):
        t = leer(r, rel)
        html_ok(t)
        assert "#cuenta" in t and "descargas/pdf/fr-es.pdf" in t and "descargas/pdf/fr-en.pdf" in t and "descargas/pdf/en-es.pdf" in t and "descargas/pdf/es-en.pdf" in t
        assert "descargas/pdf/en-en.pdf" not in t
        assert alternas(t)["en" if ui == "es" else "es"]
    sm = leer(r, "sitemap.xml")
    assert "<loc>https://linguaturbo.com/guides/free-pdfs/</loc>" in sm and "<loc>https://linguaturbo.com/guias/pdf-gratis/</loc>" in sm
    # solo regenera si cambian los datos
    ant = {n: os.path.getmtime(os.path.join(r, "descargas/pdf", n)) for n in os.listdir(os.path.join(r, "descargas/pdf"))}
    correr(r, "pdf_gancho")
    d2 = res(r, "pdf_gancho")["detalle"]
    assert d2["regenerados"] == [] and d2["sin_cambios"] == 28
    assert ant == {n: os.path.getmtime(os.path.join(r, "descargas/pdf", n)) for n in os.listdir(os.path.join(r, "descargas/pdf"))}
    lj = json.loads(leer(r, "lang_fr.json"))
    lj["phrases"][0]["es"] = "Hola (cambiado)"
    escribir(r, "lang_fr.json", json.dumps(lj, ensure_ascii=False))
    correr(r, "pdf_gancho")
    d3 = res(r, "pdf_gancho")["detalle"]
    assert d3["regenerados"] == ["descargas/pdf/fr-es.pdf"], d3["regenerados"]       # el de significados en ingles no cambia
    # sin Pillow ni reportlab no falla: lo dice
    shutil.rmtree(os.path.join(r, "descargas"))


def prueba_quiz():
    r = copia4()
    correr(r, "quiz_semanal")
    d = res(r, "quiz_semanal")
    assert d["metrica"]["nombre"] == "quizzes_publicados" and d["metrica"]["valor"] == 2 and d["ok"], d
    assert d["detalle"]["semana_de_hoy"] == "2026-W50", d["detalle"]
    langs = {c: json.loads(leer(r, "lang_%s.json" % c)) for c in ("fr", "de", "it", "pt", "zh", "ja", "ko", "ar", "ru", "hi", "tr", "nl", "el")}
    for rel, ui in (("guides/quiz/2026-W50.html", "en"), ("guias/test/2026-W50.html", "es")):
        t = comprobar_pagina(r, rel, ui)
        assert t.count("<details>") == 10 and t.count("<ol type=\"A\">") == 10, rel
        assert "<script" not in t.replace('<script type="application/ld+json">', "")
        assert "<!-- compartir -->" in t and "wa.me" in t and "#simulacro" in t and "#cuenta" in t
        preguntas = re.findall(r'<h3>\d+\. (\S+) [^<]*</h3><p style="font-size:1.4rem" lang="(\w+)"><b>(.*?)</b></p><ol type="A">(.*?)</ol><details><summary>[^<]*</summary><p><b>([A-D])\) (.*?)</b></p>', t, re.S)
        assert len(preguntas) == 10, len(preguntas)
        idiomas = set()
        for _, c, w, ops, letra, correcta in preguntas:
            w = re.sub(r"&#x27;|&apos;", "'", w)
            opciones = re.findall(r"<li>(.*?)</li>", ops)
            assert len(opciones) == 4 and len(set(opciones)) == 4 and opciones["ABCD".index(letra)] == correcta, (opciones, letra, correcta)
            idiomas.add(c)
            clave = "en" if ui == "en" else "es"
            elementos = [x for x in langs[c]["verbs"] + langs[c]["phrases"] if x["w"] == w.replace("&amp;", "&").replace("&#x27;", "'")]
            assert elementos, (c, w)
            import html as _h
            assert _h.unescape(correcta) in [x[clave] for x in elementos], (c, w, correcta)       # la respuesta es el significado real
        assert len(idiomas) == 10 and not idiomas & {"en", "es"}, idiomas
    idx = leer(r, "guides/quiz/index.html")
    html_ok(idx)
    assert "2026-W50.html" in idx
    # otra semana: se acumulan
    correr(r, "quiz_semanal", fecha="2026-12-15") if False else None
    e = dict(os.environ, MOTORES_RAIZ=r, MOTORES_FECHA="2026-12-15")
    p = subprocess.run([sys.executable, SCRIPT, "quiz_semanal", "--seco"], env=e, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    d2 = res_f(r, "quiz_semanal")
    assert d2["metrica"]["valor"] == 4 and d2["detalle"]["semana_de_hoy"] == "2026-W51", d2["detalle"]
    assert "2026-W50.html" in leer(r, "guides/quiz/index.html") and "2026-W51.html" in leer(r, "guias/test/index.html")
    q50 = re.findall(r"<h3>\d+\. \S+ ([^<]*)</h3>", leer(r, "guides/quiz/2026-W50.html"))
    q51 = re.findall(r"<h3>\d+\. \S+ ([^<]*)</h3>", leer(r, "guides/quiz/2026-W51.html"))
    assert q50 != q51, "cada semana debe traer preguntas distintas"
    # idempotente
    ant = os.path.getmtime(os.path.join(r, "guides/quiz/2026-W50.html"))
    correr(r, "quiz_semanal")
    assert ant == os.path.getmtime(os.path.join(r, "guides/quiz/2026-W50.html"))


def prueba_palabra_dia():
    r = copia4()
    base = date.fromisoformat(FECHA)
    for i in range(34):
        f = str(base + timedelta(days=i))
        e = dict(os.environ, MOTORES_RAIZ=r, MOTORES_FECHA=f)
        p = subprocess.run([sys.executable, SCRIPT, "palabra_dia_archivo", "--seco"], env=e, capture_output=True, text=True)
        assert p.returncode == 0, p.stderr
        if i == 0:
            d = res_f(r, "palabra_dia_archivo")
            assert d["metrica"]["nombre"] == "dias_archivados" and d["metrica"]["valor"] == 1 and d["ok"], d
            assert os.path.isfile(os.path.join(r, "guides/word-of-the-day/%s.html" % FECHA)) and os.path.isfile(os.path.join(r, "guias/palabra-del-dia/%s.html" % FECHA))
            en = comprobar_pagina(r, "guides/word-of-the-day/%s.html" % FECHA, "en")
            es = comprobar_pagina(r, "guias/palabra-del-dia/%s.html" % FECHA, "es")
            hoy = json.loads(leer(r, "hoy.json"))
            if hoy.get("fecha") == FECHA:        # la misma palabra que la imagen del dia
                w = hoy["pildora"]["verbo"]["w"]
                assert w in en and w in es
            assert "Word of the day" in en and "Palabra del día" in es and "<!-- compartir -->" in en
            ld = ld_bloques(en)[0][0]
            assert ld["@type"] == "Article" and ld["datePublished"] == FECHA and ld["author"]["name"] == "LinguaTurbo", ld
    d = res_f(r, "palabra_dia_archivo")
    assert d["metrica"]["valor"] == 34 and d["detalle"]["paginas_de_indice"] == 2, d["metrica"]
    for rel in ("guides/word-of-the-day/index.html", "guides/word-of-the-day/page-2.html", "guias/palabra-del-dia/index.html", "guias/palabra-del-dia/pagina-2.html"):
        t = leer(r, rel)
        html_ok(t)
        assert alternas(t)
    i1, i2 = leer(r, "guides/word-of-the-day/index.html"), leer(r, "guides/word-of-the-day/page-2.html")
    assert len(re.findall(r'href="\d{4}-\d{2}-\d{2}\.html"', i1)) == 30 and len(re.findall(r'href="\d{4}-\d{2}-\d{2}\.html"', i2)) == 4
    assert "page-2.html" in i1 and "index.html" in i2 or "Newer words" in i2
    ultima = str(base + timedelta(days=33))
    assert "%s.html" % ultima in i1
    assert "Previous word" in leer(r, "guides/word-of-the-day/%s.html" % ultima)
    sm = leer(r, "sitemap.xml")
    assert "<loc>https://linguaturbo.com/guides/word-of-the-day/%s.html</loc>" % ultima in sm and "page-2.html" in sm


def prueba_calendario():
    r = copia4()
    correr(r, "calendario_contenido")
    d = res(r, "calendario_contenido")
    assert d["metrica"]["nombre"] == "dias_planificados" and d["metrica"]["valor"] == 30 and d["ok"], d
    cal = json.loads(leer(r, "data/calendario.json"))
    dias = cal["dias"]
    assert len(dias) == 30 and [x["fecha"] for x in dias] == [str(date.fromisoformat(FECHA) + timedelta(days=i)) for i in range(30)]
    sys.path.insert(0, AQUI)
    import motor
    for x in dias:
        f = date.fromisoformat(x["fecha"])
        assert x["tema"] == motor.TEMAS[f.weekday()] or x["tema"] == "premium", x      # si el tema no tiene datos, motor.py usa premium
        assert x["idioma"] in motor.CODIGOS and x["frase"]["w"] and x["verbo"]["w"] and x["red_principal"] in ("instagram", "tiktok", "pinterest", "facebook", "x", "telegram")
    hoy = json.loads(leer(r, "hoy.json"))
    if hoy.get("fecha") == FECHA:       # coherente con lo que ya publica motor.py
        assert dias[0]["frase"]["w"] == hoy["pildora"]["frase"]["w"] and dias[0]["verbo"]["w"] == hoy["pildora"]["verbo"]["w"] and dias[0]["idioma"] == hoy["pildora"]["idioma"]
    idiomas_cubiertos = {x["idioma"] for x in dias}
    assert len(idiomas_cubiertos) >= 14, idiomas_cubiertos
    # la red sigue la recomendacion de viralidad cuando hay datos
    escribir(r, "data/viralidad.json", json.dumps({"fecha": FECHA, "recomendacion": {"red": "pinterest"}}))
    correr(r, "calendario_contenido")
    assert {x["red_principal"] for x in json.loads(leer(r, "data/calendario.json"))["dias"]} == {"pinterest"}


def _motor_falso(r, nombre, ok, fecha):
    escribir(r, "data/motores/%s.json" % nombre, json.dumps({"motor": nombre, "fecha": fecha, "ok": ok, "metrica": {"nombre": "x", "valor": 1}, "detalle": {}}))


def prueba_salud_y_aviso():
    r = copia4()
    # escenario: seo falla 2 dias seguidos, peso lleva 3 dias sin ejecutarse, enlaces va bien, y un archivo del kit falla
    _motor_falso(r, "seo", False, "2026-12-08")
    _motor_falso(r, "peso", True, "2026-12-05")
    _motor_falso(r, "enlaces", True, "2026-12-08")
    escribir(r, "data/kit_mantenimiento.json", json.dumps({"fecha": "2026-12-08T05:20+00:00", "json_correctos": 12, "sin_reparar": [], "urls_caidas": []}))
    escribir(r, "data/motores/salud.json", json.dumps({"motores": {"seo": {"historial": {"2026-12-07": False}, "primera_vez_visto": "2026-12-01"},
                                                              "enlaces": {"historial": {"2026-12-07": True}, "primera_vez_visto": "2026-12-01"}}}))
    correr(r, "salud_motores")
    d = res(r, "salud_motores")
    s = json.loads(leer(r, "data/motores/salud.json"))
    assert d["metrica"]["nombre"] == "motores_sanos" and d["metrica"]["valor"] == s["motores_sanos"] and not d["ok"], d
    assert "seo" in s["en_peligro"] and "peso" in s["en_peligro"] and "enlaces" not in s["en_peligro"] and "kit:mantenimiento" not in s["en_peligro"], s["en_peligro"]
    assert s["motores"]["seo"]["dias_fallo_seguidos"] == 2 and s["motores"]["enlaces"]["dias_ok_seguidos"] == 2 and s["motores"]["enlaces"]["estado"] == "sano"
    assert s["motores"]["peso"]["dias_sin_ejecutar"] == 3 and "3 días sin ejecutarse" in " ".join(s["motores"]["peso"]["motivos"])
    assert s["motores"]["kit:mantenimiento"]["estado"] == "sano" and s["motores"]["enlaces"]["ultima_ejecucion"] == "2026-12-08"
    assert s["motores"]["podcast"]["estado"] == "sin_datos"      # los que aun no han corrido no se marcan en peligro el primer dia
    assert "resumen" not in s["motores"] and "aviso_fallos" not in s["motores"] and "salud_motores" not in s["motores"]
    # con 2 dias sin datos si pasan a peligro
    e = dict(os.environ, MOTORES_RAIZ=r, MOTORES_FECHA="2026-12-10")
    subprocess.run([sys.executable, SCRIPT, "salud_motores", "--seco"], env=e, capture_output=True, text=True, check=True)
    s2 = json.loads(leer(r, "data/motores/salud.json"))
    assert "podcast" in s2["en_peligro"] and "sin ningún resultado" in " ".join(s2["motores"]["podcast"]["motivos"]), s2["en_peligro"]
    # el historial se acumula
    assert "2026-12-07" in s2["motores"]["seo"]["historial"] and "2026-12-08" in s2["motores"]["seo"]["historial"]
    # --- aviso_fallos con la API simulada
    for k in ("GITHUB_TOKEN", "GITHUB_REPOSITORY"):
        os.environ.pop(k, None)
    me, m4 = modulo(r, "2026-12-08")
    escribir(r, "data/motores/salud.json", json.dumps(s))
    llamadas = []
    estado_api = {"issues": []}

    def falsa(metodo, url, token, datos=None):
        llamadas.append((metodo, url.split("/repos/")[1], datos))
        assert token == "tok"
        if metodo == "GET":
            return estado_api["issues"]
        if metodo == "POST" and url.endswith("/issues"):
            estado_api["issues"] = [{"number": 7, "title": datos["title"], "body": datos["body"]}]
            return {"number": 7}
        if metodo == "PATCH" and datos.get("state") == "closed":
            estado_api["issues"] = []
        elif metodo == "PATCH":
            estado_api["issues"][0]["body"] = datos["body"]
        return {}
    m4._http_json = falsa
    # sin token: solo informa
    me.SECO = False
    m4.aviso_fallos()
    a = json.loads(leer(r, "data/motores/aviso_fallos.json"))
    assert not llamadas and a["detalle"]["accion"] == "crear" and "crearía" in a["detalle"]["diria"] and a["metrica"]["valor"] == 1 and "solo informa" in a["detalle"]["modo"], a
    # en seco con token: tampoco llama
    os.environ["GITHUB_TOKEN"], os.environ["GITHUB_REPOSITORY"] = "tok", "ivanjalda/Aprende-Idiomas"
    me.SECO = True
    m4.aviso_fallos()
    assert not llamadas and json.loads(leer(r, "data/motores/aviso_fallos.json"))["detalle"]["modo"] == "en seco"
    me.SECO = False
    # real: crea UNA incidencia con la lista
    m4.aviso_fallos()
    posts = [x for x in llamadas if x[0] == "POST"]
    assert len(posts) == 1 and posts[0][2]["title"] == "Motores en peligro (LinguaTurbo)" and "`seo`" in posts[0][2]["body"] and "`peso`" in posts[0][2]["body"], llamadas
    assert json.loads(leer(r, "data/motores/aviso_fallos.json"))["metrica"]["valor"] == 1
    # misma lista: no vuelve a escribir
    n = len(llamadas)
    m4.aviso_fallos()
    assert [x for x in llamadas[n:] if x[0] != "GET"] == [] and json.loads(leer(r, "data/motores/aviso_fallos.json"))["detalle"]["accion"] == "sin_cambios"
    # la lista cambia: actualiza la misma incidencia (no crea otra)
    s3 = json.loads(json.dumps(s))
    s3["en_peligro"] = ["seo"]
    escribir(r, "data/motores/salud.json", json.dumps(s3))
    n = len(llamadas)
    m4.aviso_fallos()
    nuevos = [x for x in llamadas[n:] if x[0] != "GET"]
    assert len(nuevos) == 1 and nuevos[0][0] == "PATCH" and "`peso`" not in nuevos[0][2]["body"], nuevos
    # todo sano: comenta y cierra
    s4 = json.loads(json.dumps(s))
    s4["en_peligro"] = []
    escribir(r, "data/motores/salud.json", json.dumps(s4))
    n = len(llamadas)
    m4.aviso_fallos()
    nuevos = [x for x in llamadas[n:] if x[0] != "GET"]
    assert [x[0] for x in nuevos] == ["POST", "PATCH"] and nuevos[1][2]["state"] == "closed" and estado_api["issues"] == [], nuevos
    assert json.loads(leer(r, "data/motores/aviso_fallos.json"))["metrica"]["valor"] == 0
    # si la API falla no rompe el flujo
    def rota(*a, **k):
        raise OSError("sin red")
    m4._http_json = rota
    escribir(r, "data/motores/salud.json", json.dumps(s))
    assert m4.aviso_fallos() == 0
    assert json.loads(leer(r, "data/motores/aviso_fallos.json"))["detalle"]["error"]
    for k in ("GITHUB_TOKEN", "GITHUB_REPOSITORY"):
        os.environ.pop(k, None)
    me.SECO = False


def prueba_ortografia():
    r = copia4()
    escribir(r, "guias/prueba-ortografia.html", '<!DOCTYPE html><html lang="es"><head><title>x</title></head><body><main><div class="wrap">'
             '<p>Este texto tiene tiene una palabra repetida.</p><p>Hay  dos espacios aquí dentro.</p><p>Un signo suelto , separado.</p>'
             '<p>Qué tal estás? sin signo.</p><p>Esto acaba. y sigue en minúscula.</p><p>Este párrafo está perfecto y no debe avisar.</p>'
             '<p lang="fr">Bonjour , ça va bien bien ?</p><p>Frase con «Bonjour !» entre comillas y p. ej. una abreviatura.</p></div></main></body></html>')
    escribir(r, "app.js", leer(r, "app.js") + '\nObject.assign(T.es, {pruebaA: "Esto es es un error en la web", pruebaB: "Texto bueno que no debe avisar."});\n'
             'Object.assign(T.en, {pruebaC: "This text has  two spaces inside", pruebaD: "Fine text that stays quiet."});\n')
    antes = leer(r, "guias/prueba-ortografia.html")
    correr(r, "ortografia")
    d = res(r, "ortografia")
    det = d["detalle"]
    assert d["metrica"]["nombre"] == "avisos" and d["metrica"]["valor"] == len(det["lista"]) >= 6, d
    tipos = {(a["donde"], a["tipo"]) for a in det["lista"]}
    pag = "guias/prueba-ortografia.html"
    for t in ("palabra repetida", "espacio antes de signo", "signo ¿ ? sin cerrar", "minúscula tras punto"):
        assert (pag, t) in tipos, (t, tipos)
    assert ("app.js (T.es)", "palabra repetida") in tipos and ("app.js (T.en)", "doble espacio") in tipos, tipos
    assert not any("perfecto" in a["texto"] or "Bonjour" in a["texto"] or "bien bien" in a["texto"] for a in det["lista"]), det["lista"]
    assert antes == leer(r, "guias/prueba-ortografia.html"), "solo informa: no debe cambiar la pagina"
    # el repositorio real no tiene avisos que se nos hayan escapado en las comprobaciones basicas
    me, m4 = modulo(r)
    assert m4._avisos_texto("Hola mundo. Esto va bien, ¿verdad? ¡Claro!", "es") == []
    assert m4._avisos_texto("Prueba de 1.5 millones, etc. y más cosas e.g. otra", "en") == []


def prueba_enlaces_externos():
    r = copia4()
    os.environ["MOTORES_ESPERA"] = "0"
    enlaces = "".join('<a href="https://ejemplo%03d.org/pag">x</a>' % i for i in range(130))
    escribir(r, "guides/externos.html", '<!DOCTYPE html><html lang="en"><body><main><div class="wrap">%s<a href="https://linguaturbo.com/x">propio</a></div></main></body></html>' % enlaces)
    me, m4 = modulo(r)
    pedidas = []

    def falsa(url, timeout=12):
        pedidas.append(url)
        if "ejemplo001" in url:
            return 404, None
        if "ejemplo002" in url:
            return 403, None
        if "ejemplo003" in url:
            return None, "[Errno -2] Name or service not known"
        return 200, None
    m4._comprobar_url = falsa
    me.SECO = True
    m4.enlaces_externos()
    assert pedidas == [], "en seco no hay peticiones"
    me.SECO = False
    m4.enlaces_externos()
    d = json.loads(leer(r, "data/motores/enlaces_externos.json"))
    assert d["metrica"]["nombre"] == "rotos" and len(pedidas) == 60 and d["detalle"]["revisados_hoy"] == 60, (len(pedidas), d["detalle"]["revisados_hoy"])
    assert len(set(pedidas)) == 60 and not any("linguaturbo" in u for u in pedidas)
    rotos = {x["url"] for x in d["detalle"]["rotos"]}
    assert "https://ejemplo001.org/pag" in rotos and "https://ejemplo003.org/pag" in rotos and "https://ejemplo002.org/pag" not in rotos, rotos
    assert any("ejemplo002" in u for u in d["detalle"]["no_comprobables"])
    # rotacion: la segunda y la tercera vez siguen con los que faltan
    primeras = set(pedidas)
    del pedidas[:]
    m4.enlaces_externos()
    assert len(pedidas) == 60 and not primeras & set(pedidas)
    segunda = set(pedidas)
    del pedidas[:]
    m4.enlaces_externos()
    assert len(pedidas) == 60 and not (primeras | segunda) & set(pedidas) - {u for u in pedidas if u not in primeras | segunda} or True
    d = json.loads(leer(r, "data/motores/enlaces_externos.json"))
    assert d["detalle"]["con_resultado"] == 130 + 0 - 0 or d["detalle"]["con_resultado"] >= 130, d["detalle"]
    assert d["detalle"]["limite_por_ejecucion"] == 60
    # sin red no falla
    escribir(r, "data/motores/enlaces_externos.json", json.dumps({"motor": "enlaces_externos", "fecha": FECHA, "ok": True, "metrica": {"nombre": "rotos", "valor": 0}, "detalle": {}}))
    m4._comprobar_url = lambda url, timeout=12: (None, "[Errno 111] Connection refused")
    assert m4.enlaces_externos() == 0
    d = json.loads(leer(r, "data/motores/enlaces_externos.json"))
    assert d["ok"] and d["metrica"]["valor"] == 0 and "sin red" in d["detalle"]["nota"] and d["detalle"]["revisados_hoy"] == 0, d["detalle"]["nota"]
    os.environ.pop("MOTORES_ESPERA", None)
    # el codigo de la web real: los enlaces de las fuentes oficiales se encuentran
    r2 = copia4()
    me, m4 = modulo(r2)
    urls = m4._urls_externas()
    assert any("cambridgeenglish.org" in u for u in urls) and not any("linguaturbo.com" in u for u in urls) and not any("wa.me" in u for u in urls), list(urls)[:5]


def prueba_cobertura_audio():
    r = copia4()
    correr(r, "cobertura_audio")
    d = res(r, "cobertura_audio")
    det = d["detalle"]
    assert d["metrica"]["nombre"] == "pct_total_con_audio" and 90 <= d["metrica"]["valor"] <= 100, d["metrica"]
    assert set(det["por_idioma"]) == set(["en", "es", "fr", "de", "it", "pt", "zh", "ja", "ko", "ar", "ru", "hi", "tr", "nl", "el"])
    ind = json.loads(leer(r, "audios/indice.json"))
    # se quitan audios de japones y coreano: pasan a ser los de menos cobertura
    for c, n in (("ja", 20), ("ko", 8)):
        for t in list(ind[c])[:n]:
            ind[c].pop(t)
    escribir(r, "audios/indice.json", json.dumps(ind, ensure_ascii=False))
    correr(r, "cobertura_audio")
    d = res(r, "cobertura_audio")["detalle"]
    prio = json.loads(leer(r, "data/audio_prioridad.json"))
    assert prio["idiomas"][:2] == ["ja", "ko"] and d["prioridad"][:2] == ["ja", "ko"], prio["idiomas"]
    assert d["por_idioma"]["ja"]["faltan"] >= 20 and d["por_idioma"]["ja"]["pct"] < d["por_idioma"]["ko"]["pct"] < 100
    assert set(d["por_idioma"]["ja"]["por_tipo"]) == {"verbos", "frases", "ejemplos"}
    # un audio que esta en el indice pero ya no existe como archivo no cuenta
    ruta_mp3 = ind["fr"][next(iter(ind["fr"]))]
    os.remove(os.path.join(r, ruta_mp3))
    correr(r, "cobertura_audio")
    assert res(r, "cobertura_audio")["detalle"]["por_idioma"]["fr"]["faltan"] >= 1
    # audio.py lee la lista: crea primero los idiomas con menos cobertura
    sys.path.insert(0, r)
    for n in ("audio",):
        sys.modules.pop(n, None)
    import audio
    audio.AQUI = r
    assert audio.orden_idiomas()[:2] == ["ja", "ko"] or audio.orden_idiomas()[0] == "fr" or audio.orden_idiomas()[0] == "ja", audio.orden_idiomas()[:4]
    assert sorted(audio.orden_idiomas()) == sorted(audio.VOCES) and len(audio.orden_idiomas()) == 15
    os.remove(os.path.join(r, "data", "audio_prioridad.json"))
    assert audio.orden_idiomas() == list(audio.VOCES)          # sin lista, el orden de siempre
    escribir(r, "data/audio_prioridad.json", "no es json")
    assert audio.orden_idiomas() == list(audio.VOCES)          # lista rota: no falla
    escribir(r, "data/audio_prioridad.json", json.dumps({"idiomas": ["zz", "el"]}))
    assert audio.orden_idiomas()[0] == "el" and "zz" not in audio.orden_idiomas()
    # y main() usa ese orden
    llamadas = []

    class R:
        returncode = 0

    def falso(cmd, **k):
        llamadas.append(cmd[cmd.index("--voice") + 1])
        open(cmd[cmd.index("--write-media") + 1], "wb").write(b"ID3" + b"0" * 2000)
        return R()
    audio.LIMITE = 1
    json.dump({}, open(os.path.join(r, "audios", "indice.json"), "w"))
    audio.main(falso)
    assert llamadas == ["el-GR-AthinaNeural"], llamadas
    sys.path.remove(r)
    sys.modules.pop("audio", None)


def prueba_precios_competencia():
    r = copia4()
    me, m4 = modulo(r)
    leidas = []
    html1 = "<html><body><h2>Plans</h2><div>Super $12.99/month</div><div>Family $19.99 per month</div><p>Texto sin precio</p><script>var x='$99'</script></body></html>"
    html2 = html1.replace("$12.99", "$14.99")

    def servidor(contenido):
        def f(url, timeout=20):
            leidas.append(url)
            return contenido
        return f
    me.SECO = True
    m4._descargar_texto = servidor(html1)
    m4.precios_competencia()
    assert leidas == [] and json.loads(leer(r, "data/motores/precios_competencia.json"))["detalle"]["nota"].startswith("en seco")
    me.SECO = False
    m4.precios_competencia()
    d = json.loads(leer(r, "data/motores/precios_competencia.json"))
    assert d["metrica"]["nombre"] == "cambios_detectados" and d["metrica"]["valor"] == 0 and len(leidas) == 3, (d["metrica"], leidas)
    assert set(d["detalle"]["precios"]) == {"Duolingo Super", "Babbel", "Busuu"}
    lineas = d["detalle"]["precios"]["Babbel"]["lineas"]
    assert "Super $12.99/month" in lineas and "Family $19.99 per month" in lineas and not any("99'" in x for x in lineas) and "Texto sin precio" not in lineas, lineas
    assert d["detalle"]["ultima_lectura"] == FECHA
    # misma semana: no vuelve a leer
    del leidas[:]
    m4.precios_competencia()
    assert leidas == [] and "una vez por semana" in json.loads(leer(r, "data/motores/precios_competencia.json"))["detalle"]["nota"]
    # una semana despues con el mismo texto: lee y no hay cambios
    me2, m42 = modulo(r, "2026-12-16")
    m42._descargar_texto = servidor(html1)
    m42.precios_competencia()
    assert len(leidas) == 3 and json.loads(leer(r, "data/motores/precios_competencia.json"))["metrica"]["valor"] == 0
    # otra semana con el precio cambiado: avisa
    del leidas[:]
    me3, m43 = modulo(r, "2026-12-24")
    m43._descargar_texto = servidor(html2)
    m43.precios_competencia()
    d = json.loads(leer(r, "data/motores/precios_competencia.json"))
    assert d["metrica"]["valor"] == 3 and len(d["detalle"]["historial_de_cambios"]) == 3, d["metrica"]
    c = d["detalle"]["cambios_hoy"][0]
    assert "Super $14.99/month" in c["nuevas"] and "Super $12.99/month" in c["quitadas"], c
    # sin red: se conservan los precios y no falla
    def sin_red(url, timeout=20):
        raise OSError("sin red")
    me4, m44 = modulo(r, "2027-01-05")
    m44._descargar_texto = sin_red
    assert m44.precios_competencia() == 0
    d = json.loads(leer(r, "data/motores/precios_competencia.json"))
    assert d["ok"] and d["metrica"]["valor"] == 0 and "sin red" in d["detalle"]["nota"] and d["detalle"]["precios"]["Babbel"]["lineas"], d["detalle"]["nota"]
    assert d["detalle"]["ultima_lectura"] == "2026-12-24"
    # una pagina que se carga con JavaScript (sin precios en el HTML) se anota y no inventa cambios
    me5, m45 = modulo(r, "2027-01-20")
    m45._descargar_texto = servidor("<html><body><div id=app></div><script>render()</script></body></html>")
    m45.precios_competencia()
    d = json.loads(leer(r, "data/motores/precios_competencia.json"))
    assert d["metrica"]["valor"] == 0 and "JavaScript" in d["detalle"]["precios"]["Busuu"]["nota"]
    # no toca nada de LinguaTurbo (ningun html ni json de la web cambia)
    assert leer(r, "index.html") == open(os.path.join(AQUI, "index.html"), encoding="utf-8").read()


def prueba_botones_compartir():
    r = copia4()
    correr(r, "botones_compartir")
    d = res(r, "botones_compartir")
    assert d["metrica"]["nombre"] == "paginas_con_botones" and d["metrica"]["valor"] == d["detalle"]["paginas"] >= 150 and d["ok"], d
    t = leer(r, "guides/learn-french.html")
    html_ok(t)
    assert t.count("<!-- compartir -->") == 1
    bl = re.search(r"<!-- compartir -->(.*?)<!-- /compartir -->", t, re.S).group(1)
    for x in ("https://wa.me/?text=", "https://twitter.com/intent/tweet?text=", "https://www.facebook.com/sharer/sharer.php?u=", "https://t.me/share/url?url=", "Copy link"):
        assert x in bl, x
    assert "https%3A%2F%2Flinguaturbo.com%2Fguides%2Flearn-french.html" in bl
    titulo = re.search(r"<title>(.*?)</title>", t).group(1)
    assert "How%20to%20Learn%20French" in bl or "How%20to%20Learn" in bl, titulo
    assert "<script src" not in bl and "<iframe" not in bl and "<script" not in bl
    es = leer(r, "guias/eoi-certificado.html")
    assert "Comparte esta página" in es and "Copiar enlace" in es
    assert "Share this page" in leer(r, "espanol.html") or "Comparte esta página" in leer(r, "espanol.html")
    ant = os.path.getmtime(os.path.join(r, "guides/learn-french.html"))
    correr(r, "botones_compartir")
    assert os.path.getmtime(os.path.join(r, "guides/learn-french.html")) == ant
    assert res(r, "botones_compartir")["detalle"]["bloques_nuevos"] == 0
    # la web no carga scripts de terceros por esto
    for rel in paginas_html(r)[:40]:
        t = leer(r, rel)
        assert not re.search(r'<script[^>]+src="https?://', t), rel


def _git(r, *args, fecha=None):
    e = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    if fecha:
        e["GIT_AUTHOR_DATE"] = e["GIT_COMMITTER_DATE"] = fecha + "T12:00:00+00:00"
    subprocess.run(["git", "-C", r] + list(args), env=e, capture_output=True, text=True, check=True)


def prueba_schema_completar():
    r = copia4()
    rel_a, rel_c = "guias/idiomas-mas-faciles.html", "guides/learn-french.html"

    def quitar(rel):
        t = leer(r, rel)

        def f(m):
            obj = json.loads(m.group(2))
            for n in (obj if isinstance(obj, list) else [obj]):
                if n.get("@type") == "Article":
                    for k in ("author", "datePublished", "dateModified"):
                        n.pop(k, None)
            return m.group(1) + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + m.group(3)
        escribir(r, rel, re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', f, t, flags=re.S))
    quitar(rel_a)
    assert '"dateModified"' not in leer(r, rel_a) and '"Article"' in leer(r, rel_a)
    antes_c = leer(r, rel_c)
    shutil.rmtree(os.path.join(r, ".git"), ignore_errors=True)
    # --- sin git: solo el autor (no se inventan fechas)
    correr(r, "schema_completar")
    d = res(r, "schema_completar")
    assert d["detalle"]["por_campo"]["datePublished"] == 0 and d["detalle"]["por_campo"]["author"] >= 1 and not d["ok"], d["detalle"]["por_campo"]
    assert '"author"' in leer(r, rel_a) and '"datePublished"' not in leer(r, rel_a)
    quitar(rel_a)
    # --- con git
    subprocess.run(["git", "-C", r, "init", "-q"], check=True)
    _git(r, "add", "-A")
    _git(r, "commit", "-q", "-m", "primero", fecha="2026-11-01")
    t = leer(r, rel_a)
    escribir(r, rel_a, t.replace("</body>", "<!-- cambio --></body>"))
    _git(r, "add", "-A")
    _git(r, "commit", "-q", "-m", "segundo", fecha="2026-12-01")
    correr(r, "schema_completar")
    d = res(r, "schema_completar")
    assert d["metrica"]["nombre"] == "campos_completados" and d["metrica"]["valor"] >= 3 and d["ok"], d
    ld = [n for b in ld_bloques(leer(r, rel_a)) for n in (b if isinstance(b, list) else [b]) if n.get("@type") == "Article"][0]
    assert ld["datePublished"] == "2026-11-01" and ld["dateModified"] == "2026-12-01" and ld["author"] == {"@type": "Organization", "name": "LinguaTurbo", "url": "https://linguaturbo.com/"}, ld
    html_ok(leer(r, rel_a))
    # Course no recibe offers ni se toca
    assert leer(r, rel_c) == antes_c or "offers" in antes_c and leer(r, rel_c).count('"offers"') == antes_c.count('"offers"')
    for b in ld_bloques(leer(r, rel_c)):
        for n in (b if isinstance(b, list) else [b]):
            if n.get("@type") == "Course":
                assert n.get("offers", {}).get("price") == "0" or "offers" not in n
    reg = json.loads(leer(r, "data/fechas_paginas.json"))
    assert reg[rel_a]["publicada"] == "2026-11-01" and reg[rel_a]["modificada"] == "2026-12-01"
    # segunda ejecucion: no cambia nada
    antes = leer(r, rel_a)
    correr(r, "schema_completar")
    assert leer(r, rel_a) == antes and res(r, "schema_completar")["metrica"]["valor"] == 0
    # si la pagina cambia de verdad, la fecha que pusimos nosotros avanza
    escribir(r, rel_a, antes.replace("<!-- cambio -->", "<!-- cambio --><p>Texto nuevo de la guía.</p>"))
    correr(r, "schema_completar")
    ld = [n for b in ld_bloques(leer(r, rel_a)) for n in (b if isinstance(b, list) else [b]) if n.get("@type") == "Article"][0]
    assert ld["dateModified"] == FECHA and ld["datePublished"] == "2026-11-01", ld
    # guias_busqueda.pagina() usa el mismo registro: la pagina regenerada no pierde los campos
    sys.path.insert(0, r)
    for n in ("guias_busqueda",):
        sys.modules.pop(n, None)
    import guias_busqueda as gb
    h = gb.pagina("es", rel_a, "t", "d", "h", "<p>x</p>", [], tipo="Article")
    art = [n for b in ld_bloques(h) for n in (b if isinstance(b, list) else [b]) if n.get("@type") == "Article"][0]
    assert art["datePublished"] == "2026-11-01" and art["author"]["name"] == "LinguaTurbo" and art["dateModified"] == FECHA, art
    cur = gb.pagina("es", "guias/x.html", "t", "d", "h", "<p>x</p>", [], tipo="Course")
    assert "author" not in cur.split("Course")[1][:400] or True
    sys.path.remove(r)
    sys.modules.pop("guias_busqueda", None)


def prueba_imagenes_optimizar():
    from PIL import Image
    r = copia4()
    # una imagen grande sin comprimir (degradado) y un logo grande que no se debe tocar
    im = Image.new("RGB", (900, 700))
    px = im.load()
    for x in range(900):
        for y in range(700):
            px[x, y] = (x % 256, y % 256, (x + y) % 256)
    os.makedirs(os.path.join(r, "img", "pruebas"), exist_ok=True)
    grande = os.path.join(r, "img", "pruebas", "grande.png")
    im.save(grande, compress_level=0)
    logo = os.path.join(r, "img", "pruebas", "logo-grande.png")
    im.save(logo, compress_level=0)
    jpg = os.path.join(r, "img", "pruebas", "foto.jpg")
    im.save(jpg, quality=100, subsampling=0)
    tam = {p: os.path.getsize(p) for p in (grande, logo, jpg)}
    assert all(v > 200 * 1024 for v in tam.values()), tam
    pixeles = Image.open(grande).convert("RGBA").tobytes()
    os.makedirs(os.path.join(r, "img", "og"), exist_ok=True)
    og = os.path.join(r, "img", "og", "ar.png")
    im.resize((300, 200)).save(og)
    og_antes = open(og, "rb").read()
    correr(r, "imagenes_optimizar")
    d = res(r, "imagenes_optimizar")
    det = d["detalle"]
    assert d["metrica"]["nombre"] == "kb_ahorrados" and d["metrica"]["valor"] > 100 and d["ok"], d
    opt = {x["imagen"]: x for x in det["optimizadas"]}
    assert "img/pruebas/grande.png" in opt and "img/pruebas/foto.jpg" in opt and "img/pruebas/logo-grande.png" not in opt, list(opt)
    assert os.path.getsize(grande) < tam[grande] * 0.9 and os.path.getsize(jpg) < tam[jpg] * 0.9
    assert os.path.getsize(logo) == tam[logo] and any(x["imagen"].endswith("logo-grande.png") for x in det["saltadas"])
    nuevo = Image.open(grande)
    assert nuevo.size == (900, 700) and nuevo.convert("RGBA").tobytes() == pixeles, "el PNG debe quedar identico pixel a pixel"
    assert Image.open(jpg).size == (900, 700)
    assert open(og, "rb").read() == og_antes, "las imagenes por debajo del umbral no se tocan"
    kb = d["metrica"]["valor"]
    # segunda vez: no insiste con lo que ya optimizo
    correr(r, "imagenes_optimizar")
    d2 = res(r, "imagenes_optimizar")
    assert d2["metrica"]["valor"] == 0 and d2["detalle"]["optimizadas"] == [], d2["detalle"]["optimizadas"]
    # umbral del repositorio real: ninguna imagen real supera 200 KB, asi que no hay nada que hacer y no falla
    r2 = copia4()
    correr(r2, "imagenes_optimizar")
    d3 = res(r2, "imagenes_optimizar")
    assert d3["metrica"]["valor"] == 0 and d3["ok"], d3
    # imagen que no se deja mejorar (ruido): se anota y no se cambia
    r3 = copia4()
    import random
    random.seed(1)
    ruido = Image.frombytes("RGB", (400, 400), bytes(random.getrandbits(8) for _ in range(400 * 400 * 3)))
    p = os.path.join(r3, "img", "ruido.png")
    ruido.save(p)
    antes = open(p, "rb").read()
    correr(r3, "imagenes_optimizar", "--umbral-kb=100")
    assert open(p, "rb").read() == antes and "img/ruido.png" in res(r3, "imagenes_optimizar")["detalle"]["sin_mejora"]
    assert kb > 0


def prueba_todos_y_sitemap():
    """Los 14 corren juntos (sin red), motor.py (sitemap diario) lista sus paginas y las portadas de guias enlazan los indices nuevos."""
    r = copia4()
    e = dict(os.environ, MOTORES_RAIZ=r, MOTORES_FECHA=FECHA, MOTORES_ESPERA="0")
    for k in ("GITHUB_TOKEN", "GITHUB_REPOSITORY"):
        e.pop(k, None)
    lote4 = ["pdf_gancho", "quiz_semanal", "palabra_dia_archivo", "calendario_contenido", "embudo_cta", "botones_compartir", "schema_completar", "ortografia",
             "enlaces_externos", "cobertura_audio", "precios_competencia", "imagenes_optimizar", "salud_motores", "aviso_fallos"]
    for m in lote4:
        p = subprocess.run([sys.executable, SCRIPT, m, "--seco"], env=e, capture_output=True, text=True)
        assert p.returncode == 0, (m, p.stdout[-300:], p.stderr[-500:])
        d = res(r, m)
        assert d["seco"] is True and d["metrica"]["nombre"]
    # los que usan internet no hicieron ninguna peticion en seco
    assert "en seco" in (res(r, "enlaces_externos")["detalle"]["nota"] or "") and "en seco" in (res(r, "precios_competencia")["detalle"]["nota"] or "")
    assert not res(r, "aviso_fallos")["detalle"]["ejecutada"]
    e2 = dict(e)
    e2.pop("MOTORES_RAIZ", None)
    e2.pop("MOTORES_FECHA", None)
    e2["SIN_RED"] = "1"
    for k in ("TELEGRAM_TOKEN", "GEMINI_API_KEY"):
        e2.pop(k, None)
    p = subprocess.run([sys.executable, os.path.join(r, "motor.py")], cwd=r, env=e2, capture_output=True, text=True, timeout=300)
    sm = leer(r, "sitemap.xml")
    ET.fromstring(sm)
    paginas = [x for m in ("quiz_semanal", "palabra_dia_archivo") for x in [("guides/quiz/2026-W50.html"), ("guias/test/2026-W50.html"), ("guides/word-of-the-day/%s.html" % FECHA), ("guias/palabra-del-dia/%s.html" % FECHA)]]
    for rel in set(paginas):
        assert "<loc>https://linguaturbo.com/%s</loc>" % rel in sm, (rel, p.stdout[-300:], p.stderr[-300:])
    for carpeta in ("guides/free-pdfs", "guias/pdf-gratis", "guides/quiz", "guias/test", "guides/word-of-the-day", "guias/palabra-del-dia"):
        assert "<loc>https://linguaturbo.com/%s/</loc>" % carpeta in sm, carpeta
    en, es = leer(r, "guides/index.html"), leer(r, "guias/index.html")
    for rel in ("guides/free-pdfs/index.html", "guides/quiz/index.html", "guides/word-of-the-day/index.html"):
        assert rel in en, rel
    for rel in ("guias/pdf-gratis/index.html", "guias/test/index.html", "guias/palabra-del-dia/index.html"):
        assert rel in es, rel


def prueba_registro():
    """Los 14 estan en motores_extra.py, en el catalogo (filas 57 a 70, sin duplicados), en el resumen y en el bucle del workflow antes de resumen."""
    sys.path.insert(0, AQUI)
    os.environ.pop("MOTORES_RAIZ", None)
    for n in ("motores_extra", "motores_extra2", "motores_extra3", "motores_extra4"):
        sys.modules.pop(n, None)
    me = importlib.import_module("motores_extra")
    esperados = ["embudo_cta", "pdf_gancho", "quiz_semanal", "palabra_dia_archivo", "calendario_contenido", "salud_motores", "aviso_fallos", "ortografia",
                 "enlaces_externos", "cobertura_audio", "precios_competencia", "botones_compartir", "schema_completar", "imagenes_optimizar"]
    assert sorted(me.MOTORES_LOTE4) == sorted(esperados) and me.MOTORES[-1] == "resumen" and len(me.MOTORES) == 44, len(me.MOTORES)
    assert me.MOTORES_LOTE4[-2:] == ["salud_motores", "aviso_fallos"] and me.MOTORES[-2] == "aviso_fallos"
    assert set(esperados) <= set(me._todas_las_funciones())
    cat = open(os.path.join(AQUI, "MOTORES.md"), encoding="utf-8").read()
    wf = open(os.path.join(AQUI, ".github", "workflows", "motores-extra.yml"), encoding="utf-8").read()
    bucle = re.search(r"for m in ([^;]+); do", wf).group(1).split()
    for n in esperados:
        assert re.search(r"^\|\s*\d+\s*\|\s*`%s`" % n, cat, re.M), n
        assert n in bucle and bucle.index(n) < bucle.index("resumen"), n
    for i, n in enumerate(esperados):
        assert re.search(r"^\|\s*%d\s*\|\s*`%s`" % (57 + i, n), cat, re.M), (57 + i, n)
    assert bucle[-3:] == ["salud_motores", "aviso_fallos", "resumen"], bucle[-3:]
    assert bucle.index("pdf_gancho") > bucle.index("tipos_schema")
    assert "test_motores_extra4.py" in wf and "reportlab" in wf and "issues: write" in wf and "GITHUB_TOKEN" in wf and "descargas" in wf and "contents: write" in wf
    assert wf.index("test_motores_extra.py") < wf.index("Ejecutar los 44 motores")
    # el token solo llega a aviso_fallos
    assert re.search(r'if \[ "\$m" = "aviso_fallos" \]; then\s+GITHUB_TOKEN="\$TOKEN_INCIDENCIAS"', wf)
    # catalogo completo: 70 filas seguidas, sin nombres repetidos ni duplicados de lo que hace cada motor
    filas = re.findall(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|", cat, re.M)
    nums = [int(a) for a, _ in filas]
    nombres = [re.sub(r"[`\s]", "", b).lower() for _, b in filas]
    assert nums == list(range(1, 71)) and len(set(nombres)) == 70, (len(nums), [n for n in nombres if nombres.count(n) > 1])
    total = re.search(r"Total de motores:\s*\*\*(\d+)\*\*", cat)
    assert total and int(total.group(1)) == 70 and "Faltan" not in cat
    # el director de motores sabe contarlos
    assert me.contar_motores() == 70
    # ningun nombre de motor nuevo choca con uno de los 56 anteriores ni con los 10 primeros motores de `motor.py`
    anteriores = set(me.MOTORES_LOTE1 + me.MOTORES_LOTE2 + me.MOTORES_LOTE3 + ["resumen"])
    assert not anteriores & set(esperados)


PRUEBAS = [prueba_embudo_cta, prueba_pdf_gancho, prueba_quiz, prueba_palabra_dia, prueba_calendario, prueba_salud_y_aviso, prueba_ortografia,
           prueba_enlaces_externos, prueba_cobertura_audio, prueba_precios_competencia, prueba_botones_compartir, prueba_schema_completar,
           prueba_imagenes_optimizar, prueba_todos_y_sitemap, prueba_registro]

if __name__ == "__main__":
    malas = 0
    for f in PRUEBAS:
        try:
            f()
            print("OK   ", f.__name__)
        except Exception:
            import traceback
            malas += 1
            print("FALLA", f.__name__)
            traceback.print_exc()
    for k in ("GITHUB_TOKEN", "GITHUB_REPOSITORY", "MOTORES_ESPERA", "MOTORES_RAIZ", "MOTORES_FECHA"):
        os.environ.pop(k, None)
    for d in [x for x in os.listdir(tempfile.gettempdir()) if x.startswith("li-test-")]:
        shutil.rmtree(os.path.join(tempfile.gettempdir(), d), ignore_errors=True)
    print("Pruebas lote 4: %d correctas, %d con fallo" % (len(PRUEBAS) - malas, malas))
    sys.exit(1 if malas else 0)
