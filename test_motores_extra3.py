# -*- coding: utf-8 -*-
"""Pruebas en seco de los 10 motores del lote 3 (motores_extra3.py). Trabajan en una copia temporal
del repositorio: no ensucian nada. Fallan (codigo 1) si algo va mal.   Uso: python3 test_motores_extra3.py"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from test_motores_extra import AQUI, FECHA, SCRIPT, copia, correr, escribir, leer, res
from test_motores_extra2 import html_ok, res_f

CARPETAS_LOTE3 = ["guides/verbs", "guides/patterns", "guides/numbers", "guides/compare", "guides/flashcards",
                  "guias/verbos", "guias/estructuras", "guias/numeros", "guias/comparar", "guias/tarjetas",
                  "descargas", "video", "data/guiones"]


def copia3():
    """Copia limpia: sin nada de lo que crean los motores del lote 3 (ni sus lineas del sitemap)."""
    r = copia()
    for c in CARPETAS_LOTE3:
        shutil.rmtree(os.path.join(r, c), ignore_errors=True)
    for n in ("sitemap-imagenes.xml",):
        if os.path.exists(os.path.join(r, n)):
            os.remove(os.path.join(r, n))
    sm = leer(r, "sitemap.xml").splitlines()
    mios = ("/guides/verbs/", "/guides/patterns/", "/guides/numbers/", "/guides/compare/", "/guides/flashcards/",
            "/guias/verbos/", "/guias/estructuras/", "/guias/numeros/", "/guias/comparar/", "/guias/tarjetas/")
    escribir(r, "sitemap.xml", "\n".join(x for x in sm if not any(m in x for m in mios)) + "\n")
    rb = leer(r, "robots.txt").splitlines()
    escribir(r, "robots.txt", "\n".join(x for x in rb if "sitemap-imagenes" not in x) + "\n")
    return r


def ld_bloques(texto):
    return [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', texto, re.S)]


def alternas(texto):
    return dict(re.findall(r'<link rel="alternate" hreflang="([a-z-]+)" href="([^"]+)"', texto))


def comprobar_pagina(r, rel, ui, alterna_esperada=True):
    t = leer(r, rel)
    html_ok(t)
    assert 'lang="%s"' % ui in t[:200] and "<h1>" in t and t.count("<h1>") == 1, rel
    alt = alternas(t)
    if not alterna_esperada:
        assert not alt, (rel, alt)       # sin version en el otro idioma no se declara ningun hreflang
    if alterna_esperada:
        assert alt.get(ui) == "https://linguaturbo.com/" + rel, (rel, alt)
        otro = "es" if ui == "en" else "en"
        dest = alt[otro].replace("https://linguaturbo.com/", "")
        assert os.path.isfile(os.path.join(r, dest)), (rel, dest)
        assert alternas(leer(r, dest)).get(ui) == "https://linguaturbo.com/" + rel, "hreflang no recíproco: %s" % rel
    bl = ld_bloques(t)
    tipos = [b["@type"] for lista in bl for b in (lista if isinstance(lista, list) else [lista])]
    assert "FAQPage" in tipos and "BreadcrumbList" in tipos and ("Article" in tipos or "CollectionPage" in tipos), (rel, tipos)
    assert "#simulacro" in t or rel.endswith("index.html"), rel
    return t


# ------------------------------------------------------------------ pruebas
def prueba_verbos():
    r = copia3()
    correr(r, "paginas_verbos")
    d = res(r, "paginas_verbos")
    det = d["detalle"]
    assert d["metrica"]["nombre"] == "paginas_totales" and d["metrica"]["valor"] == 20 and det["nuevas_hoy"] == 20, d
    langs = {c: json.loads(leer(r, "lang_%s.json" % c)) for c in ("en", "es", "fr", "ja", "ar")}
    for rel in det["nuevas"]:
        ui = "en" if rel.startswith("guides/") else "es"
        assert rel.startswith(("guides/verbs/", "guias/verbos/")), rel
        t = comprobar_pagina(r, rel, ui, alterna_esperada=("hreflang=\"%s\"" % ("es" if ui == "en" else "en")) in leer(r, rel))
        assert "audios/" in t or "audio" not in t
    # son verbos reales de lang_*.json y los dos idiomas aparecen
    for reg in det["paginas"]:
        lang = json.loads(leer(r, "lang_%s.json" % reg["lang"]))
        v = next(x for x in lang["verbs"] if x["w"] == reg["w"])
        for ui in ("en", "es"):
            if reg[ui]:
                t = leer(r, reg[ui])
                assert reg["w"] in t and v["ex"] in t and (v["en"] if ui == "en" else v["es"]) in t.replace("&quot;", '"'), reg
                titulo = re.search(r"<title>(.*?)</title>", t).group(1)
                assert titulo.startswith(reg["w"] + (" in " if ui == "en" else " en ")), titulo
        assert (reg["en"] is None) == (reg["lang"] == "en") and (reg["es"] is None) == (reg["lang"] == "es"), reg
    for ui, carpeta in (("en", "guides/verbs"), ("es", "guias/verbos")):
        idx = leer(r, carpeta + "/index.html")
        html_ok(idx)
        assert all(os.path.basename(x) in idx for x in det["nuevas"] if x.startswith(carpeta))
    # audio solo si existe en el indice
    ind = json.loads(leer(r, "audios/indice.json"))
    fr = next(x for x in det["paginas"] if x["lang"] == "fr")
    assert ind["fr"][fr["w"]] in leer(r, fr["en"])
    # el tope es por dia: otra vez el mismo dia no crea mas; al dia siguiente crea otras 20 distintas
    correr(r, "paginas_verbos")
    d2 = res(r, "paginas_verbos")
    assert d2["metrica"]["valor"] == 20 and d2["detalle"]["nuevas_en_esta_ejecucion"] == 0, d2["detalle"]["nuevas_en_esta_ejecucion"]
    correr(r, "paginas_verbos", fecha="2026-12-09")
    d3 = res_f(r, "paginas_verbos")
    assert d3["metrica"]["valor"] > 30 and d3["detalle"]["nuevas_en_esta_ejecucion"] <= 20, d3["metrica"]
    sm = leer(r, "sitemap.xml")
    ET.fromstring(sm)
    for rel in d3["detalle"]["nuevas"][:5] + d3["detalle"]["nuevas"][-3:]:
        assert "<loc>https://linguaturbo.com/%s</loc>" % rel in sm, rel
    assert "<loc>https://linguaturbo.com/guides/verbs/</loc>" in sm


def prueba_estructuras():
    r = copia3()
    correr(r, "paginas_estructuras")
    d = res(r, "paginas_estructuras")
    det = d["detalle"]
    assert d["metrica"]["valor"] == 10 and det["maximo_por_dia"] == 10, d
    for reg in det["paginas"]:
        lang = json.loads(leer(r, "lang_%s.json" % reg["lang"]))
        p = next(x for x in lang["patterns"] if x["pattern"] == reg["w"])
        for ui in ("en", "es"):
            if reg[ui]:
                assert reg[ui].startswith("guides/patterns/" if ui == "en" else "guias/estructuras/")
                t = comprobar_pagina(r, reg[ui], ui, alterna_esperada=bool(reg["en"] and reg["es"]))
                assert p["ex"].replace("'", "&#x27;") in t or p["ex"] in t, reg
    correr(r, "paginas_estructuras", fecha="2026-12-09")
    assert res_f(r, "paginas_estructuras")["metrica"]["valor"] == 20


def prueba_numeros():
    r = copia3()
    correr(r, "paginas_numeros")
    d = res(r, "paginas_numeros")
    assert d["metrica"]["valor"] == 28 and d["ok"], d["metrica"]
    for c, reg in d["detalle"]["paginas"].items():
        lang = json.loads(leer(r, "lang_%s.json" % c))
        for ui in ("en", "es"):
            if reg[ui]:
                t = comprobar_pagina(r, reg[ui], ui, alterna_esperada=bool(reg["en"] and reg["es"]))
                titulo = re.search(r"<title>(.*?)</title>", t).group(1)
                assert titulo.startswith("Numbers in " if ui == "en" else "Los números en "), titulo
                for n in lang["numbers"]:
                    palabra = re.sub(r"\s*\([^()]*\)\s*$", "", n)
                    assert palabra in t, (reg[ui], palabra)
    t = leer(r, d["detalle"]["paginas"]["ja"]["en"])
    assert "ichi" in t and "<th>Say it</th>" in t                  # pronunciacion cuando la hay
    assert "<th>Say it</th>" not in leer(r, d["detalle"]["paginas"]["fr"]["en"])  # y nada inventado cuando no la hay
    # solo crea las que faltan
    os.remove(os.path.join(r, d["detalle"]["paginas"]["de"]["es"]))
    correr(r, "paginas_numeros")
    d2 = res(r, "paginas_numeros")["detalle"]
    assert d2["nuevas"] == [d["detalle"]["paginas"]["de"]["es"]] and d2["ya_existian"] == 27, d2["nuevas"]


def prueba_comparativas():
    r = copia3()
    correr(r, "comparativas_examenes")
    d = res(r, "comparativas_examenes")
    det = d["detalle"]
    ex = {e["id"]: e for e in json.loads(leer(r, "examenes_resumen.json"))["examenes"]}
    # 21 comparativas: las 13 de antes + AP Spanish frente a DELE B2, SIELE y EOI (mismo idioma)
    # + AP French frente a DELF B2, AP German frente a Goethe B1 y AP Italian frente a CILS (17/12/2026)
    # + AP Chinese frente a HSK 4 y AP Japanese frente a JLPT N3 (18/12/2026)
    # + B1 Preliminary frente a B2 First, C1 Advanced, IELTS, TOEFL y Duolingo (18/12/2026)
    assert d["metrica"]["valor"] == 30 and len(det["nuevas"]) == 58, (d["metrica"], len(det["nuevas"]))
    for c in det["comparativas"]:
        assert ex[c["a"]]["idioma"] == ex[c["b"]]["idioma"] == c["idioma"], c            # solo del mismo idioma
        if c["origen"] == "comparativas_examenes":
            for ui in ("en", "es"):
                t = comprobar_pagina(r, c[ui], ui)
                assert ex[c["a"]]["url"] in t and ex[c["b"]]["url"] in t, "faltan las fuentes oficiales"
                assert str(ex[c["a"]]["duracion_min"]) in t if ex[c["a"]].get("duracion_min") else True
                assert " vs " in re.search(r"<title>(.*?)</title>", t).group(1)
    assert {(c["a"], c["b"]) for c in det["comparativas"]} >= {("ielts-academic", "toefl-ibt")}
    assert not os.path.exists(os.path.join(r, "guides/compare/ielts-academic-vs-toefl-ibt.html")), "IELTS vs TOEFL ya existía"
    assert "ielts-vs-toefl.html" in leer(r, "guides/compare/index.html")
    # solo crea las que faltan
    os.remove(os.path.join(r, "guides/compare/dele-b2-vs-siele-global.html"))
    correr(r, "comparativas_examenes")
    assert res(r, "comparativas_examenes")["detalle"]["nuevas"] == ["guides/compare/dele-b2-vs-siele-global.html"]


def prueba_tarjetas():
    r = copia3()
    correr(r, "tarjetas_repaso")
    d = res(r, "tarjetas_repaso")
    assert d["metrica"]["valor"] == 28 and d["ok"], d["metrica"]
    for c in ("en", "es", "fr", "zh", "ar"):
        lang = json.loads(leer(r, "lang_%s.json" % c))
        esperadas = len(lang["verbs"]) + len(lang["phrases"]) + len(lang["patterns"])
        for u in ("es", "en"):
            rel = "descargas/tarjetas/%s-%s.csv" % (c, u)
            if c == u:
                assert not os.path.exists(os.path.join(r, rel)), rel
                continue
            crudo = open(os.path.join(r, rel), "rb").read()
            texto = crudo.decode("utf-8")                          # UTF-8 valido
            assert texto.startswith("#separator:semicolon")
            filas = list(csv.reader([l for l in texto.splitlines(keepends=True) if not l.startswith("#")], delimiter=";"))
            assert len(filas) == esperadas and all(len(f) == 3 and f[0] and f[1] and f[2] for f in filas), (rel, len(filas), esperadas)
            assert filas[0][0] == lang["verbs"][0]["w"]
    idx_en, idx_es = leer(r, "guides/flashcards/index.html"), leer(r, "guias/tarjetas/index.html")
    for t, ui in ((idx_en, "en"), (idx_es, "es")):
        html_ok(t)
        assert "#cuenta" in t and "descargas/tarjetas/fr-es.csv" in t and "descargas/tarjetas/fr-en.csv" in t
        assert alternas(t)["en" if ui == "es" else "es"]
    # solo regenera si cambian los datos
    antes = {n: os.path.getmtime(os.path.join(r, "descargas/tarjetas", n)) for n in os.listdir(os.path.join(r, "descargas/tarjetas"))}
    correr(r, "tarjetas_repaso")
    d2 = res(r, "tarjetas_repaso")["detalle"]
    assert d2["regeneradas"] == [] and d2["sin_cambios"] == 28
    assert antes == {n: os.path.getmtime(os.path.join(r, "descargas/tarjetas", n)) for n in os.listdir(os.path.join(r, "descargas/tarjetas"))}
    lj = json.loads(leer(r, "lang_fr.json"))
    lj["verbs"][0]["es"] = "ser (cambiado)"
    escribir(r, "lang_fr.json", json.dumps(lj, ensure_ascii=False))
    correr(r, "tarjetas_repaso")
    d3 = res(r, "tarjetas_repaso")["detalle"]
    assert sorted(d3["regeneradas"]) == ["descargas/tarjetas/fr-en.csv", "descargas/tarjetas/fr-es.csv"], d3["regeneradas"]
    assert "ser (cambiado)" in leer(r, "descargas/tarjetas/fr-es.csv")


def prueba_guion():
    r = copia3()
    correr(r, "guion_video")
    d = res(r, "guion_video")
    assert d["metrica"]["valor"] in (1, 2) and d["ok"], d
    g = json.loads(leer(r, "data/guiones/%s.json" % FECHA))
    lang = json.loads(leer(r, "lang_%s.json" % g["idioma"]))
    assert any(p["w"] == g["frase"]["w"] for p in lang["phrases"]), "la frase debe ser real"
    assert g["guiones"], g
    for ui, guion in g["guiones"].items():
        assert 15 <= guion["duracion_estimada_s"] <= 30, guion["duracion_estimada_s"]
        assert guion["publicado"] is False and guion["pasos"][0]["paso"] == "gancho" and guion["pasos"][-1]["paso"] == "llamada"
        assert "linguaturbo.com" in guion["pasos"][-1]["voz"] and g["frase"]["w"] in json.dumps(guion, ensure_ascii=False)
        assert sum(p["segundos"] for p in guion["pasos"]) == guion["duracion_estimada_s"]
        pasos = [p["paso"] for p in guion["pasos"]]
        assert "frase" in pasos and "ejemplo" in pasos
    assert g["guiones"].get("es") and g["guiones"].get("en"), "hoy debe haber guion en ES y EN"
    # sin duplicados ni red: no usa internet
    assert "publica" in g["nota"].lower() or "no se publica" in g["nota"].lower()


def duracion(ruta):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", ruta], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", r.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)), r.stderr


def prueba_video():
    # sin ffmpeg en el PATH el motor lo detecta y no falla
    r0 = copia3()
    e = dict(os.environ, MOTORES_RAIZ=r0, MOTORES_FECHA=FECHA, PATH=os.path.join(r0, "no-existe"))
    p = subprocess.run([sys.executable, SCRIPT, "video_diario", "--seco"], env=e, capture_output=True, text=True)
    assert p.returncode == 0, (p.stdout, p.stderr)
    d0 = res(r0, "video_diario")
    assert d0["ok"] is False and "ffmpeg" in d0["detalle"]["nota"] and d0["metrica"]["valor"] == 0, d0
    if not shutil.which("ffmpeg"):
        print("      (ffmpeg no está en este equipo: se prueba solo la detección)")
        return
    r = copia3()
    correr(r, "video_diario")                      # sin img/pin de hoy: el motor genera la imagen
    d = res(r, "video_diario")
    det = d["detalle"]
    assert d["ok"] and d["metrica"]["valor"] == 1, d
    mp4 = os.path.join(r, det["video"])
    assert os.path.isfile(mp4) and os.path.getsize(mp4) < 2 * 1024 * 1024
    seg, info = duracion(mp4)
    assert 6 <= seg <= 12.3, seg
    assert "h264" in info and "1080x1920" in info and "aac" in info, info
    assert det["repeticiones_del_audio"] == 2 and det["audio"].startswith("audios/") and os.path.isfile(os.path.join(r, det["audio"]))
    vol = subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    mx = float(re.search(r"max_volume:\s*(-?[\d.]+) dB", vol).group(1))
    assert mx > -40, "el video tiene que llevar el audio real: %s dB" % mx
    # el fotograma lleva el logo y la imagen del dia (se extrae uno y se comprueba que no es liso)
    png = os.path.join(r, "frame.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.0", "-i", mp4, "-frames:v", "1", png], check=True)
    from PIL import Image
    im = Image.open(png).convert("RGB")
    assert im.size == (1080, 1920) and len(set(im.resize((54, 96)).tobytes()[i:i + 3] for i in range(0, 54 * 96 * 3, 3))) > 200
    assert os.path.isfile(os.path.join(r, "img/pin/%s.png" % FECHA))
    # solo se conservan los 7 ultimos
    for dia in range(9, 17):
        correr(r, "video_diario", fecha="2026-12-%02d" % dia)
    carpeta = os.path.join(r, "video", "diario")
    quedan = sorted(os.listdir(carpeta))
    assert len(quedan) == 7 and quedan[-1] == "2026-12-16.mp4" and quedan[0] == "2026-12-10.mp4", quedan
    assert all(os.path.getsize(os.path.join(carpeta, n)) < 2 * 1024 * 1024 for n in quedan)
    assert res_f(r, "video_diario")["metrica"]["valor"] == 7


def prueba_sitemap_imagenes():
    r = copia3()
    correr(r, "pin_diario")
    correr(r, "og_idiomas")
    os.makedirs(os.path.join(r, "img", "diaria"), exist_ok=True)
    for dia in ("2026-12-07", "2026-12-08"):                   # imagenes del dia: deben aparecer asociadas a una pagina
        shutil.copy(os.path.join(r, "img/pin/2026-12-08.png"), os.path.join(r, "img/diaria/%s.png" % dia))
    correr(r, "sitemap_imagenes")
    d = res(r, "sitemap_imagenes")
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "i": "http://www.google.com/schemas/sitemap-image/1.1"}
    arbol = ET.parse(os.path.join(r, "sitemap-imagenes.xml")).getroot()
    locs = [x.text for x in arbol.findall(".//i:image/i:loc", ns)]
    propias = [f for c in ("img/og", "img/pin", "img/diaria") for f in sorted(os.listdir(os.path.join(r, c)))]
    assert d["metrica"]["valor"] == len(locs) == len(propias) and d["ok"], (d["metrica"], len(propias))
    for loc in locs:
        assert os.path.isfile(os.path.join(r, loc.replace("https://linguaturbo.com/", ""))), loc
    for u in arbol.findall("s:url", ns):
        pagina = u.find("s:loc", ns).text.replace("https://linguaturbo.com/", "")
        assert os.path.isfile(os.path.join(r, pagina)), pagina
    assert any(x.endswith("img/og/fr.png") for x in locs)
    assert "Sitemap: https://linguaturbo.com/sitemap-imagenes.xml" in leer(r, "robots.txt")
    assert leer(r, "robots.txt").count("sitemap-imagenes.xml") == 1
    correr(r, "sitemap_imagenes")                           # idempotente
    assert leer(r, "robots.txt").count("sitemap-imagenes.xml") == 1


def prueba_hreflang():
    r = copia3()
    correr(r, "paginas_verbos")
    reg = next(x for x in res(r, "paginas_verbos")["detalle"]["paginas"] if x["en"] and x["es"])
    # se rompe un lado: la pagina EN pierde su hreflang a la ES
    t = leer(r, reg["en"])
    roto = re.sub(r'<link rel="alternate" hreflang="[a-z]+" href="[^"]+">\n?', "", t)
    assert roto != t
    escribir(r, reg["en"], roto)
    # una pagina sin pareja posible
    escribir(r, "guides/solo-en-ingles.html", '<html lang="en"><head><link rel="canonical" href="https://linguaturbo.com/guides/solo-en-ingles.html"></head><body><h1>x</h1></body></html>')
    correr(r, "hreflang_pares")
    d = res(r, "hreflang_pares")
    det = d["detalle"]
    assert reg["en"] in det["paginas_modificadas"] and det["pares_arreglados"] >= 1, det
    assert d["metrica"]["valor"] == det["pares_en_total"] and d["ok"], d
    assert "guides/solo-en-ingles.html" in det["sin_pareja"]
    t2 = leer(r, reg["en"])
    html_ok(t2)
    alt = alternas(t2)
    assert alt["en"].endswith(reg["en"]) and alt["es"].endswith(reg["es"]) and t2.count('<link rel="alternate" hreflang="es"') == 1
    assert alternas(leer(r, reg["es"]))["en"].endswith(reg["en"])
    # otra vez: ya no hay nada que arreglar
    correr(r, "hreflang_pares")
    assert res(r, "hreflang_pares")["detalle"]["pares_arreglados"] == 0
    # una pareja declarada que no existe se anota
    escribir(r, "guides/rota.html", '<html lang="en"><head><link rel="canonical" href="https://linguaturbo.com/guides/rota.html">'
                                    '<link rel="alternate" hreflang="es" href="https://linguaturbo.com/guias/no-existe.html"></head><body><h1>x</h1></body></html>')
    correr(r, "hreflang_pares")
    d = res(r, "hreflang_pares")
    assert any(x["pagina"] == "guides/rota.html" for x in d["detalle"]["paginas_con_pareja_rota"]) and d["ok"] is False


def prueba_schema():
    r = copia3()
    correr(r, "tipos_schema")
    base = res(r, "tipos_schema")
    det = base["detalle"]
    for t in ("Article", "Course", "FAQPage", "BreadcrumbList"):
        assert det["tipos"].get(t, 0) > 0, t
    assert base["ok"] and base["metrica"]["valor"] == 0, base["detalle"]["campos_obligatorios_que_faltan"][:3]
    escribir(r, "guides/mal-ld.html", '<html lang="en"><head><script type="application/ld+json">{"@type": "Article", </script></head><body></body></html>')
    escribir(r, "guides/falta.html", '<html lang="en"><head><script type="application/ld+json">[{"@type":"Article","headline":"x"},'
             '{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":"q"}]},{"@type":"Course","name":"c"},'
             '{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1}]}]</script></head><body></body></html>')
    correr(r, "tipos_schema")
    d = res(r, "tipos_schema")
    det = d["detalle"]
    assert d["metrica"]["valor"] == 2 and d["ok"] is False, d["metrica"]
    assert any(x["pagina"] == "guides/mal-ld.html" for x in det["ilegibles"])
    faltan = {(x["tipo"]): x["faltan"] for x in det["campos_obligatorios_que_faltan"] if x["pagina"] == "guides/falta.html"}
    assert {"image", "publisher"} <= set(faltan["Article"]) and {"description", "provider"} <= set(faltan["Course"]), faltan
    assert faltan["FAQPage"] and faltan["BreadcrumbList"], faltan
    assert "guides/falta.html" not in det["sin_jsonld"]
    # solo informa: no toca las paginas
    assert leer(r, "guides/falta.html").startswith('<html lang="en">')


def prueba_enlazado_y_sitemap_motor():
    """El enlazado del lote 2 alcanza a verbos y estructuras, y motor.py (sitemap diario) lista las paginas y los indices nuevos."""
    r = copia3()
    for m in ("paginas_verbos", "paginas_estructuras", "paginas_numeros", "comparativas_examenes", "tarjetas_repaso"):
        correr(r, m)
    correr(r, "enlazado")
    d = res(r, "enlazado")["detalle"]
    assert d["huerfanas_despues"] == 0, d["lista_huerfanas_despues"]
    nuevas = res(r, "paginas_verbos")["detalle"]["nuevas"]
    for rel in nuevas:
        t = leer(r, rel)
        html_ok(t)
        assert t.count("<!-- enlazado -->") == 1
        assert "Related verbs" in t or "Verbos relacionados" in t
        hrefs = re.findall(r'href="([^"]+)"', t.split("<!-- enlazado -->")[1].split("<!-- /enlazado -->")[0])
        assert 4 <= len(hrefs) <= 5, (rel, hrefs)
        for hr in hrefs:
            assert os.path.isfile(os.path.normpath(os.path.join(r, os.path.dirname(rel), hr))), (rel, hr)
    e = dict(os.environ, SIN_RED="1")
    for k in ("TELEGRAM_TOKEN", "GEMINI_API_KEY", "MOTORES_RAIZ", "MOTORES_FECHA"):
        e.pop(k, None)
    p = subprocess.run([sys.executable, os.path.join(r, "motor.py")], cwd=r, env=e, capture_output=True, text=True, timeout=300)
    sm = leer(r, "sitemap.xml")
    ET.fromstring(sm)
    paginas = [x for m in ("paginas_verbos", "paginas_estructuras", "paginas_numeros", "comparativas_examenes")
               for x in res(r, m)["detalle"].get("nuevas", [])]
    assert paginas, (p.stdout[-500:], p.stderr[-500:])
    for rel in paginas:
        assert "<loc>https://linguaturbo.com/%s</loc>" % rel in sm, rel
    for carpeta in ("guides/verbs", "guias/verbos", "guides/patterns", "guias/estructuras", "guides/numbers", "guias/numeros",
                    "guides/compare", "guias/comparar", "guides/flashcards", "guias/tarjetas"):
        assert "<loc>https://linguaturbo.com/%s/</loc>" % carpeta in sm, carpeta
    # y las portadas de guias enlazan los indices nuevos
    assert "guides/flashcards/index.html" in leer(r, "guides/index.html") and "guias/tarjetas/index.html" in leer(r, "guias/index.html")
    assert "guides/verbs/index.html" in leer(r, "guides/index.html") and "guias/comparar/index.html" in leer(r, "guias/index.html")


def prueba_registro():
    """Los 10 estan en motores_extra.py, en el catalogo, en el resumen y en el bucle del workflow (antes de resumen)."""
    sys.path.insert(0, AQUI)
    os.environ.pop("MOTORES_RAIZ", None)
    import importlib
    for n in ("motores_extra", "motores_extra2", "motores_extra3"):
        sys.modules.pop(n, None)
    me = importlib.import_module("motores_extra")
    esperados = ["paginas_verbos", "paginas_estructuras", "paginas_numeros", "comparativas_examenes", "tarjetas_repaso", "guion_video",
                 "video_diario", "sitemap_imagenes", "hreflang_pares", "tipos_schema"]
    assert sorted(me.MOTORES_LOTE3) == sorted(esperados) and me.MOTORES[-1] == "resumen" and len(me.MOTORES) == 44
    assert set(esperados) <= set(me._todas_las_funciones())
    cat = open(os.path.join(AQUI, "MOTORES.md"), encoding="utf-8").read()
    wf = open(os.path.join(AQUI, ".github", "workflows", "motores-extra.yml"), encoding="utf-8").read()
    bucle = re.search(r"for m in ([^;]+); do", wf).group(1).split()
    for n in esperados:
        assert re.search(r"^\|\s*\d+\s*\|\s*`%s`" % n, cat, re.M), n
        assert n in bucle and bucle.index(n) < bucle.index("resumen"), n
    for i, n in enumerate(esperados):
        assert re.search(r"^\|\s*%d\s*\|\s*`%s`" % (47 + i, n), cat, re.M), (47 + i, n)
    assert "test_motores_extra3.py" in wf and "ffmpeg" in wf and "sitemap-imagenes.xml" in wf and "descargas" in wf and "video/diario" in wf
    total = re.search(r"Total de motores:\s*\*\*(\d+)\*\*", cat)
    assert total and int(total.group(1)) == 70


PRUEBAS = [prueba_verbos, prueba_estructuras, prueba_numeros, prueba_comparativas, prueba_tarjetas, prueba_guion, prueba_video,
           prueba_sitemap_imagenes, prueba_hreflang, prueba_schema, prueba_enlazado_y_sitemap_motor, prueba_registro]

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
    for d in [x for x in os.listdir(tempfile.gettempdir()) if x.startswith("li-test-")]:
        shutil.rmtree(os.path.join(tempfile.gettempdir(), d), ignore_errors=True)
    print("Pruebas lote 3: %d correctas, %d con fallo" % (len(PRUEBAS) - malas, malas))
    sys.exit(1 if malas else 0)
