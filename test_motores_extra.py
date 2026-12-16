# -*- coding: utf-8 -*-
"""Pruebas en seco de los 10 motores extra. Trabajan en una copia temporal del repositorio
(no ensucian nada). Fallan (codigo 1) si algo va mal.   Uso: python3 test_motores_extra.py"""
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

AQUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(AQUI, "motores_extra.py")
FECHA = "2026-12-08"


def copia():
    d = tempfile.mkdtemp(prefix="li-test-")
    destino = os.path.join(d, "repo")
    shutil.copytree(AQUI, destino, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
    for n in ("data", "podcast.xml"):                      # empezar siempre limpio
        p = os.path.join(destino, n)
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)
    shutil.rmtree(os.path.join(destino, "img", "diaria"), ignore_errors=True)
    shutil.rmtree(os.path.join(destino, "guides", "say"), ignore_errors=True)
    shutil.rmtree(os.path.join(destino, "guias", "decir"), ignore_errors=True)
    # el mapa del sitio de la web ya lista las paginas «how to say» publicadas: se quitan tambien,
    # para que el mapa de la copia cuadre con las carpetas que se acaban de vaciar
    sm = os.path.join(destino, "sitemap.xml")
    if os.path.isfile(sm):
        with open(sm, encoding="utf-8") as f:
            xml = f.read()
        xml = re.sub(r"\s*<url>(?:(?!</url>).)*?/(?:guides/say|guias/decir)/[^<]+\.html</loc>.*?</url>", "", xml, flags=re.S)
        with open(sm, "w", encoding="utf-8") as f:
            f.write(xml)
    # lote 2: lo que crean los motores nuevos tambien se parte de cero (404.html, feed.xml, img/pin, img/og)
    for n in ("404.html", "feed.xml"):
        if os.path.exists(os.path.join(destino, n)):
            os.remove(os.path.join(destino, n))
    shutil.rmtree(os.path.join(destino, "img", "pin"), ignore_errors=True)
    shutil.rmtree(os.path.join(destino, "img", "og"), ignore_errors=True)
    return destino


def correr(raiz, motor, *extra, fecha=FECHA):
    e = dict(os.environ, MOTORES_RAIZ=raiz, MOTORES_FECHA=fecha)
    r = subprocess.run([sys.executable, SCRIPT, motor, "--seco"] + [str(x) for x in extra], env=e, capture_output=True, text=True)
    assert r.returncode == 0, (motor, r.stdout, r.stderr)
    return r.stdout


def res(raiz, motor):
    with open(os.path.join(raiz, "data", "motores", motor + ".json"), encoding="utf-8") as f:
        d = json.load(f)
    for k in ("motor", "fecha", "generado", "ok", "metrica", "detalle"):
        assert k in d, (motor, k)
    assert d["motor"] == motor and "nombre" in d["metrica"] and "valor" in d["metrica"]
    assert d["fecha"] == FECHA or motor in ("podcast", "imagen_diaria", "como_se_dice")
    return d


def escribir(raiz, rel, texto):
    p = os.path.join(raiz, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(texto)


def leer(raiz, rel):
    with open(os.path.join(raiz, rel), encoding="utf-8") as f:
        return f.read()


def importar(raiz, fecha=FECHA):
    os.environ["MOTORES_RAIZ"] = raiz
    os.environ["MOTORES_FECHA"] = fecha
    sys.path.insert(0, AQUI)
    if "motores_extra" in sys.modules:
        del sys.modules["motores_extra"]
    return importlib.import_module("motores_extra")


# ------------------------------------------------------------------ pruebas
def prueba_enlaces():
    r = copia()
    correr(r, "enlaces")
    base = res(r, "enlaces")
    assert base["metrica"]["nombre"] == "enlaces_revisados" and base["metrica"]["valor"] > 100
    escribir(r, "guides/rota.html", '<html lang="en"><body><a href="no-existe.html">x</a><a href="https://linguaturbo.com/tampoco.html">y</a>'
                                    '<a href="../style.css">ok</a><a href="https://otra.web/x">ext</a><a href="mailto:a@b.c">m</a></body></html>')
    correr(r, "enlaces")
    d = res(r, "enlaces")
    rotos = {x["enlace"] for x in d["detalle"]["rotos"] if x["pagina"] == "guides/rota.html"}
    assert rotos == {"no-existe.html", "https://linguaturbo.com/tampoco.html"}, rotos
    assert d["metrica"]["valor"] == base["metrica"]["valor"] + 3
    assert d["ok"] is False


def prueba_seo():
    r = copia()
    correr(r, "seo")
    d = res(r, "seo")
    assert 0 <= d["metrica"]["valor"] <= 100 and len(d["detalle"]["peores_10"]) <= 10
    escribir(r, "guides/mala.html", "<html><head><title>x</title></head><body><h1>a</h1><h1>b</h1></body></html>")
    escribir(r, "guides/buena-a.html", '<html lang="en"><head><title>%s</title><meta name="description" content="%s">'
             '<link rel="canonical" href="https://linguaturbo.com/guides/buena-a.html">'
             '<link rel="alternate" hreflang="es" href="https://linguaturbo.com/guias/buena-b.html">'
             '<script type="application/ld+json">{"@type":"Article"}</script></head><body><h1>a</h1></body></html>' % ("t" * 40, "d" * 100))
    escribir(r, "guias/buena-b.html", '<html lang="es"><head><title>%s</title><meta name="description" content="%s">'
             '<link rel="canonical" href="https://linguaturbo.com/guias/buena-b.html">'
             '<script type="application/ld+json">{"@type":"Article"}</script></head><body><h1>b</h1></body></html>' % ("t" * 40, "d" * 100))
    correr(r, "seo")
    notas = res(r, "seo")["detalle"]["notas"]
    assert notas["guides/mala.html"] <= 30, notas["guides/mala.html"]
    assert notas["guias/buena-b.html"] == 100
    assert notas["guides/buena-a.html"] == 85, "hreflang sin vuelta debe restar 15: %s" % notas["guides/buena-a.html"]
    assert res(r, "seo")["detalle"]["peores_10"][0]["pagina"] in ("guides/mala.html", "legal.html", "privacidad.html")


def prueba_peso():
    r = copia()
    escribir(r, "guides/pesada.html", '<html lang="en"><head><link rel="stylesheet" href="../style.css"></head><body>%s</body></html>' % ("x" * 400000))
    correr(r, "peso")
    d = res(r, "peso")
    nombres = [x["pagina"] for x in d["detalle"]["sobre_presupuesto"]]
    assert nombres == ["guides/pesada.html"], nombres
    assert d["metrica"]["valor"] == 1
    correr(r, "peso", "--presupuesto-kb", 1000)
    assert res(r, "peso")["metrica"]["valor"] == 0


def prueba_datos():
    r = copia()
    correr(r, "datos")
    base = res(r, "datos")["metrica"]["valor"]
    d = json.load(open(os.path.join(r, "lang_fr.json"), encoding="utf-8"))
    d["verbs"][0]["es"] = ""
    d["verbs"][1]["ex"] = ""
    d["phrases"][2] = dict(d["phrases"][1])          # duplicado
    d["phrases"][3].pop("en")
    escribir(r, "lang_fr.json", json.dumps(d, ensure_ascii=False))
    correr(r, "datos")
    x = res(r, "datos")
    fr = x["detalle"]["por_idioma"]["fr"]["lista"]
    assert x["metrica"]["valor"] >= base + 4, x["metrica"]
    assert any("sin traducción es" in t for t in fr) and any("ejemplo vacío" in t for t in fr)
    assert any("duplicado" in t for t in fr) and any("sin traducción en" in t for t in fr)
    assert x["detalle"]["por_idioma"]["en"]["problemas"] == res(r, "datos")["detalle"]["por_idioma"]["en"]["problemas"]


def prueba_accesibilidad():
    r = copia()
    escribir(r, "guides/a11y.html", '<html><body><img src="a.png"><img src="b.png" alt=""><button></button><button aria-label="Cerrar"></button>'
                                    '<button>Texto</button><button><img src="c.png" alt="icono"></button></body></html>')
    correr(r, "accesibilidad")
    d = res(r, "accesibilidad")["detalle"]
    assert d["imagenes_sin_alt"] >= 1 and d["botones_sin_texto"] >= 1 and d["paginas_sin_lang"] >= 1, d
    f = [x for x in d["paginas_con_problemas"] if x["pagina"] == "guides/a11y.html"][0]
    assert f == {"pagina": "guides/a11y.html", "imagenes_sin_alt": 1, "botones_sin_texto": 1, "html_sin_lang": True}, f


def prueba_vigilancia():
    r = copia()
    out = correr(r, "vigilancia_examenes")             # en seco: no descarga nada
    d = res(r, "vigilancia_examenes")
    assert d["detalle"]["fuentes_totales"] >= 10 and d["detalle"]["fuentes_leidas_hoy"] == 0
    assert all(f["estado"] == "seco" for f in d["detalle"]["fuentes"].values())
    # con red simulada: primera vez, sin cambios; segunda con texto distinto; tercera sin red
    me = importar(r)
    me.SECO = False
    pagina = {"t": "<html><main>%s</main></html>" % ("Official exam rules version one. " * 20)}
    me.descargar = lambda url, timeout=20: (200, pagina["t"].encode(), "text/html")
    me.vigilancia_examenes()
    d1 = res(r, "vigilancia_examenes")["detalle"]
    assert d1["fuentes_leidas_hoy"] == d1["fuentes_totales"] and d1["cambios"] == []
    pagina["t"] = "<html><main>%s</main></html>" % ("Official exam rules version one. " * 20 + "NEW FEE ANNOUNCED 2026")
    me.vigilancia_examenes()
    d2 = res(r, "vigilancia_examenes")["detalle"]
    assert len(d2["cambios"]) == d2["fuentes_totales"] and "revisar" in d2["cambios"][0]["aviso"]
    pagina["t"] = pagina["t"].replace("ANNOUNCED 2026", "ANNOUNCED 2027")      # solo una cifra: no avisa
    me.vigilancia_examenes()
    assert res(r, "vigilancia_examenes")["detalle"]["cambios"] == []

    def sin_red(url, timeout=20):
        raise OSError("sin red")
    me.descargar = sin_red
    huellas = {k: v["hash"] for k, v in res(r, "vigilancia_examenes")["detalle"]["fuentes"].items()}
    assert me.vigilancia_examenes() == 0                     # no falla sin red
    d4 = res(r, "vigilancia_examenes")
    assert d4["ok"] and "sin red" in d4["detalle"]["nota"] and d4["detalle"]["errores"] == d4["detalle"]["fuentes_totales"]
    assert {k: v["hash"] for k, v in d4["detalle"]["fuentes"].items()} == huellas      # conserva las huellas
    assert len(d4["detalle"]["historial_cambios"]) == d2["fuentes_totales"]


class _Mini(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.ld = []
        self._ld = False
        self.titulo = ""
        self._t = False
        self.desc = ""
        self.canon = None
        self.audio = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        elif tag == "title":
            self._t = True
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._ld = True
            self.ld.append("")
        elif tag == "meta" and a.get("name") == "description":
            self.desc = a.get("content", "")
        elif tag == "link" and a.get("rel") == "canonical":
            self.canon = a.get("href")
        elif tag == "audio":
            self.audio = a.get("src")

    def handle_endtag(self, tag):
        self._t = self._t and tag != "title"
        self._ld = self._ld and tag != "script"

    def handle_data(self, d):
        if self._t:
            self.titulo += d
        if self._ld:
            self.ld[-1] += d


def prueba_como_se_dice():
    r = copia()
    # la hoja de frases real: cada respuesta debe existir en lang_*.json
    correr(r, "como_se_dice")
    d = res(r, "como_se_dice")
    det = d["detalle"]
    assert 0 < det["nuevas_hoy"] <= 20, det["nuevas_hoy"]
    assert d["metrica"]["valor"] == det["nuevas_hoy"]
    reales = {}
    for c in ("en", "es", "fr", "de", "it", "pt", "zh", "ja", "ko", "ar", "ru", "hi", "tr", "nl", "el"):
        reales[c] = {p["w"] for p in json.load(open(os.path.join(r, "lang_%s.json" % c), encoding="utf-8"))["phrases"]}
    for reg in det["paginas"]:
        assert reg["w"] in reales[reg["lang"]], reg
    for rel in det["nuevas"]:
        s = leer(r, rel)
        m = _Mini()
        m.feed(s)
        assert m.h1 == 1 and 30 <= len(m.titulo) <= 65 and 70 <= len(m.desc) <= 160, (rel, m.h1, len(m.titulo), len(m.desc))
        assert m.canon == "https://linguaturbo.com/" + rel
        bloques = [b for x in m.ld for b in (json.loads(x) if isinstance(json.loads(x), list) else [json.loads(x)])]
        tipos = [b["@type"] for b in bloques]
        assert "FAQPage" in tipos and "BreadcrumbList" in tipos, tipos
        faq = [b for b in bloques if b["@type"] == "FAQPage"][0]
        assert faq["mainEntity"] and all(q["acceptedAnswer"]["text"] for q in faq["mainEntity"])
        assert 'href="../../style.css' in s and 'href="../../legal.html"' in s and "../../?lang=" in s
        if m.audio:
            assert os.path.isfile(os.path.normpath(os.path.join(r, os.path.dirname(rel), m.audio))), m.audio
        assert rel.startswith(("guides/say/", "guias/decir/")) and " en " not in rel.split("/")[-1][:0]
    assert os.path.isfile(os.path.join(r, "guides/say/index.html")) and os.path.isfile(os.path.join(r, "guias/decir/index.html"))
    sm = leer(r, "sitemap.xml")
    assert all(("<loc>https://linguaturbo.com/%s</loc>" % rel) in sm for rel in det["nuevas"])
    assert "<loc>https://linguaturbo.com/guides/say/</loc>" in sm and "<loc>https://linguaturbo.com/privacidad.html</loc>" in sm
    ET.fromstring(sm)                                          # el mapa del sitio sigue siendo XML valido
    # hreflang reciproco y nota SEO 100 en las paginas nuevas
    correr(r, "seo")
    notas = res(r, "seo")["detalle"]["notas"]
    for rel in det["nuevas"] + ["guides/say/index.html", "guias/decir/index.html"]:
        assert notas[rel] == 100, (rel, notas[rel])
    # segunda ejecucion: crea otras 20 distintas sin tocar las anteriores
    antes = {rel: leer(r, rel) for rel in det["nuevas"]}
    correr(r, "como_se_dice")                                  # mismo dia: no pasa de 20 en total
    dd = res(r, "como_se_dice")["detalle"]
    assert dd["nuevas_hoy"] == det["nuevas_hoy"] and dd["nuevas_en_esta_ejecucion"] == 0 or dd["nuevas_hoy"] <= 20
    correr(r, "como_se_dice", fecha="2026-12-09")
    d2 = res(r, "como_se_dice")["detalle"]
    assert 0 < d2["nuevas_hoy"] <= 20 and not set(d2["nuevas"]) & set(det["nuevas"])
    assert d2["nuevas_hoy"] == d2["nuevas_en_esta_ejecucion"]
    assert all(leer(r, rel) == s for rel, s in antes.items())
    assert res(r, "como_se_dice")["metrica"]["valor"] == det["nuevas_hoy"] + d2["nuevas_hoy"]
    correr(r, "como_se_dice", "--max", 4, fecha="2026-12-10")
    assert res(r, "como_se_dice")["detalle"]["nuevas_hoy"] <= 4
    # el sitemap que reconstruye motor.py tambien incluye las subcarpetas
    sm0 = leer(r, "sitemap.xml")
    assert sm0.count("<loc>https://linguaturbo.com/guides/say/how-to-say") == len([x for x in res(r, "como_se_dice")["detalle"]["paginas"] if x["en"]])


def prueba_sitemap_motor():
    """motor.py (que reconstruye sitemap.xml cada dia) debe listar tambien guides/say y guias/decir.
    Se ejecuta de verdad dentro de la copia temporal, sin red."""
    r = copia()
    correr(r, "como_se_dice")
    nuevas = res(r, "como_se_dice")["detalle"]["nuevas"]
    e = dict(os.environ, SIN_RED="1")
    for k in ("TELEGRAM_TOKEN", "GEMINI_API_KEY", "MOTORES_RAIZ", "MOTORES_FECHA"):
        e.pop(k, None)
    p = subprocess.run([sys.executable, os.path.join(r, "motor.py")], cwd=r, env=e, capture_output=True, text=True, timeout=300)
    assert os.path.isfile(os.path.join(r, "sitemap.xml")), (p.stdout[-800:], p.stderr[-800:])
    sm = leer(r, "sitemap.xml")
    ET.fromstring(sm)
    for rel in nuevas:
        assert "<loc>https://linguaturbo.com/%s</loc>" % rel in sm, rel
    assert "<loc>https://linguaturbo.com/guides/say/</loc>" in sm and "<loc>https://linguaturbo.com/guias/decir/</loc>" in sm
    assert "<loc>https://linguaturbo.com/guides/toefl-ibt.html</loc>" in sm and "<loc>https://linguaturbo.com/privacidad.html</loc>" in sm
    # el menu de guias enlaza el indice nuevo y las paginas nuevas siguen intactas
    assert "guides/say/index.html" in leer(r, "guides/index.html") and "guias/decir/index.html" in leer(r, "guias/index.html")
    assert os.path.isfile(os.path.join(r, nuevas[0]))


def prueba_podcast():
    r = copia()
    correr(r, "podcast")
    d = res(r, "podcast")
    assert d["metrica"]["valor"] == 1
    arbol = ET.parse(os.path.join(r, "podcast.xml")).getroot()
    ns = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd"}
    assert arbol.tag == "rss" and arbol.get("version") == "2.0"
    ch = arbol.find("channel")
    for t in ("title", "link", "description", "language"):
        assert (ch.findtext(t) or "").strip(), t
    for t in ("itunes:author", "itunes:explicit", "itunes:owner/itunes:email"):
        assert ch.find(t, ns) is not None, t
    assert ch.find("itunes:image", ns).get("href").startswith("https://linguaturbo.com/img/")
    assert ch.find("itunes:category", ns).get("text") == "Education"
    items = ch.findall("item")
    assert len(items) == 1
    enc = items[0].find("enclosure")
    mp3 = os.path.join(r, enc.get("url").replace("https://linguaturbo.com/", ""))
    assert os.path.isfile(mp3) and int(enc.get("length")) == os.path.getsize(mp3) and enc.get("type") == "audio/mpeg"
    assert items[0].findtext("guid") and items[0].findtext("pubDate") and "/" in items[0].findtext("description")
    assert os.path.isfile(os.path.join(r, "img", "podcast-1400.png")) or "Pillow" in d["detalle"]["imagen_1400"]
    # mismo dia dos veces: no duplica; 70 dias: conserva 60
    correr(r, "podcast")
    assert res(r, "podcast")["metrica"]["valor"] == 1
    import datetime as dt
    ini = dt.date.fromisoformat(FECHA)
    for i in range(1, 70):
        correr(r, "podcast", fecha=str(ini + dt.timedelta(days=i)))
    d = res(r, "podcast")
    assert d["metrica"]["valor"] == 60, d["metrica"]
    assert len(ET.parse(os.path.join(r, "podcast.xml")).getroot().find("channel").findall("item")) == 60
    fechas = [e["fecha"] for e in d["detalle"]["episodios"]]
    assert fechas == sorted(fechas, reverse=True) and len(set(fechas)) == 60
    assert len({e["idioma"] for e in d["detalle"]["episodios"]}) >= 10          # rota por idiomas


def prueba_imagen():
    r = copia()
    correr(r, "imagen_diaria")
    d = res(r, "imagen_diaria")
    assert d["metrica"]["valor"] == 1 and d["ok"], d
    png = os.path.join(r, "img", "diaria", FECHA + ".png")
    from PIL import Image
    with Image.open(png) as im:
        assert im.size == (1080, 1080) and im.format == "PNG"
    import datetime as dt
    ini = dt.date.fromisoformat(FECHA)
    for i in range(1, 20):
        correr(r, "imagen_diaria", fecha=str(ini + dt.timedelta(days=i)))
    fotos = sorted(os.listdir(os.path.join(r, "img", "diaria")))
    assert len(fotos) == 14 and fotos[-1] == str(ini + dt.timedelta(days=19)) + ".png", fotos
    assert res(r, "imagen_diaria")["detalle"]["palabra_dibujada"] in (True, False)


def prueba_resumen_y_todos():
    r = copia()
    # lo del kit que ya existe en el repo se simula
    escribir(r, "data/kit_mantenimiento.json", json.dumps({"2026-12-08": {"ok": True}, "fecha": FECHA, "revisados": 12}))
    e = dict(os.environ, MOTORES_RAIZ=r, MOTORES_FECHA=FECHA)
    p = subprocess.run([sys.executable, SCRIPT, "todos", "--seco"], env=e, capture_output=True, text=True)
    assert p.returncode == 0, (p.stdout, p.stderr)
    d = res(r, "resumen")
    det = d["detalle"]
    assert det["motores_total"] and det["motores_total"] >= 10 + 10 + 10 + 10 + 20, det["motores_total"]
    esperados = {"enlaces", "seo", "peso", "datos", "accesibilidad", "vigilancia_examenes", "como_se_dice", "podcast", "imagen_diaria",
                 "boletin", "enlazado", "huecos", "revision_tecnica", "feed", "pin_diario", "og_idiomas", "duplicados",
                 "claves_traduccion", "tamano_repo",
                 "paginas_verbos", "paginas_estructuras", "paginas_numeros", "comparativas_examenes", "tarjetas_repaso", "guion_video",
                 "video_diario", "sitemap_imagenes", "hreflang_pares", "tipos_schema",
                 "embudo_cta", "pdf_gancho", "quiz_semanal", "palabra_dia_archivo", "calendario_contenido", "salud_motores", "aviso_fallos", "ortografia",
                 "enlaces_externos", "cobertura_audio", "precios_competencia", "botones_compartir", "schema_completar", "imagenes_optimizar"}
    assert det["motores_nuevos_lote_1"] == 10 and det["motores_nuevos_lote_2"] == 10 and det["motores_nuevos_lote_3"] == 10 and det["motores_nuevos_lote_4"] == 14, det
    assert set(det["metricas_nuevos"]) == esperados, det["metricas_nuevos"].keys()
    assert esperados - set(det["sin_ejecutar_hoy"]) == esperados or det["sin_ejecutar_hoy"] == []
    hoy_ok = set(det["funcionaron_hoy"]) | set(det["con_avisos_hoy"])
    assert esperados <= hoy_ok, esperados - hoy_ok
    assert "kit:kit_mantenimiento" in det["funcionaron_hoy"]
    assert det["motor_diario"]["motores"], "debe leer estado.json"
    # los 10 motores existen y estan en el catalogo
    cat = open(os.path.join(AQUI, "MOTORES.md"), encoding="utf-8").read()
    for n in esperados | {"resumen"}:
        assert "`%s`" % n in cat or n in cat, n


def prueba_catalogo():
    cat = open(os.path.join(AQUI, "MOTORES.md"), encoding="utf-8").read()
    filas = re.findall(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|", cat, re.M)
    nums = [int(a) for a, _ in filas]
    nombres = [b.lower() for _, b in filas]
    assert nums == list(range(1, len(nums) + 1)), "numeracion no consecutiva"
    assert len(set(nombres)) == len(nombres), "nombres repetidos"
    m = re.search(r"Total de motores:\s*\*\*(\d+)\*\*", cat)
    assert m and int(m.group(1)) == len(nums), (m and m.group(1), len(nums))


def prueba_gitignore_limpio():
    # la prueba trabaja en copias: el repositorio real no debe tener basura de pruebas
    assert not os.path.exists(os.path.join(AQUI, "data", "motores", "resumen.json.tmp"))


PRUEBAS = [prueba_enlaces, prueba_seo, prueba_peso, prueba_datos, prueba_accesibilidad, prueba_vigilancia,
           prueba_como_se_dice, prueba_sitemap_motor, prueba_podcast, prueba_imagen, prueba_resumen_y_todos,
           prueba_catalogo, prueba_gitignore_limpio]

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
    print("Pruebas: %d correctas, %d con fallo" % (len(PRUEBAS) - malas, malas))
    sys.exit(1 if malas else 0)
