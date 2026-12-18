# -*- coding: utf-8 -*-
"""LinguaTurbo - Motores extra (lote 2): 10 motores mas, reutilizando las utilidades de motores_extra.py.

Uso:  python3 motores_extra.py <motor> [--seco]      (se registran solos en motores_extra.py)

Motores: boletin, enlazado, huecos, revision_tecnica, feed, pin_diario, og_idiomas, duplicados,
         claves_traduccion, tamano_repo.

Igual que el lote 1: cada motor guarda data/motores/<nombre>.json con fecha, metrica y detalle.
Todo sale de los archivos del repositorio (lang_*.json, paginas, git): no se inventa ningun dato.
No usan internet. Ninguno toca precios, pagos, textos legales ni datos de usuarios.
"""
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone
from html import escape as h
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xesc
import xml.etree.ElementTree as ET


def _modulo_base():
    """Devuelve el modulo motores_extra ya cargado (aunque se ejecute como script) para compartir ajustes y cache."""
    m = sys.modules.get("motores_extra")
    if m is not None and hasattr(m, "resultado"):
        return m
    principal = sys.modules.get("__main__")
    if principal is not None and hasattr(principal, "resultado") and hasattr(principal, "FUNCIONES"):
        return principal
    aqui = os.path.dirname(os.path.abspath(__file__))
    if aqui not in sys.path:
        sys.path.insert(0, aqui)
    import motores_extra
    return motores_extra


M = _modulo_base()
resultado, leer, escribir, guardar_json, hoy, ruta = M.resultado, M.leer, M.escribir, M.guardar_json, M.hoy, M.ruta
WEB, CODIGOS = M.WEB, M.CODIGOS
SLUG_ES = {"en": "ingles", "es": "espanol", "fr": "frances", "de": "aleman", "it": "italiano", "pt": "portugues",
           "zh": "chino", "ja": "japones", "ko": "coreano", "ar": "arabe", "ru": "ruso", "hi": "hindi",
           "tr": "turco", "nl": "neerlandes", "el": "griego"}
LEMA = {"en": "Learn fast, direct and simple", "es": "Aprende rápido, directo y sencillo"}


def _raiz():
    return M.RAIZ


def _existe(rel):
    return os.path.isfile(ruta(rel))


def _idiomas():
    out = {}
    for c in CODIGOS:
        d = leer("lang_%s.json" % c)
        if isinstance(d, dict):
            out[c] = d
    return out


def _norm(texto):
    # quita acentos latinos pero conserva las letras de otros alfabetos (是 y 有 no son lo mismo)
    s = "".join(ch for ch in unicodedata.normalize("NFKD", str(texto or "")) if not unicodedata.combining(ch)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[\W_]+", " ", s)).strip()


def _carpetas_html(*carpetas):
    out = []
    for rel in M.archivos_html():
        if any(rel.startswith(c + "/") for c in carpetas):
            out.append(rel)
    return out


def _mb(n):
    return round(n / 1048576.0, 2)


# ================================================================== 11. boletin
def _frases_semana(idiomas, semana):
    """5 frases reales, de 5 idiomas distintos, que cambian cada semana."""
    cods = [c for c in CODIGOS if c in idiomas and idiomas[c].get("phrases")]
    out = []
    for i in range(min(5, len(cods))):
        c = cods[(semana * 5 + i) % len(cods)]
        fr = idiomas[c]["phrases"]
        p = fr[(semana + i * 3) % len(fr)]
        if all(isinstance(p.get(k), str) and p.get(k).strip() for k in ("w", "es", "en")):
            out.append((c, idiomas[c], p))
    return out


def _guia_para(c, ui, idiomas):
    """Enlace a una guia real: la de un examen de ese idioma o la de aprender el idioma."""
    carpeta = "guides" if ui == "en" else "guias"
    for e in (leer("examenes_resumen.json", {}) or {}).get("examenes", []):
        if e.get("idioma") == c and _existe("%s/%s.html" % (carpeta, e.get("id"))):
            return WEB + "%s/%s.html" % (carpeta, e["id"]), e.get("nombre") or e["id"]
    if ui == "en":
        rel = "guides/%s.html" % M._gb().slug_en(idiomas[c])
        if _existe(rel):
            return WEB + rel, "Learn %s fast" % idiomas[c]["name"]["en"]
    else:
        rel = "%s.html" % SLUG_ES[c]
        if _existe(rel):
            return WEB + rel, "Aprender %s" % idiomas[c]["name"]["es"].lower()
    rel = "guides/index.html" if ui == "en" else "guias/index.html"
    return WEB + rel, "Guides" if ui == "en" else "Guías"


def _html_boletin(ui, anio, semana, frases, idiomas):
    en = ui == "en"
    T = {
        "asunto": ("5 phrases to learn this week · LinguaTurbo", "5 frases para aprender esta semana · LinguaTurbo"),
        "titulo": ("Your 5 phrases this week", "Tus 5 frases de esta semana"),
        "intro": ("Real phrases from our courses, with pronunciation. Say them out loud: it takes two minutes.",
                  "Frases reales de nuestros cursos, con pronunciación. Dilas en voz alta: son dos minutos."),
        "guia": ("Read this guide", "Lee esta guía"),
        "test": ("Take the timed test", "Haz el test con reloj"),
        "pie": ("You get this email because you subscribed to LinguaTurbo.", "Recibes este correo porque te suscribiste a LinguaTurbo."),
        "baja": ("Unsubscribe", "Darse de baja"),
    }
    k = 0 if en else 1
    filas = []
    for c, d, p in frases:
        nombre = d["name"]["en"] if en else d["name"]["es"]
        filas.append(
            '<tr><td style="padding:12px 0;border-bottom:1px solid #e5e7eb"><div style="font-size:13px;color:#6b7280">%s %s</div>'
            '<div style="font-size:22px;font-weight:bold;color:#1e1b4b" lang="%s">%s</div>'
            '<div style="font-size:14px;color:#4f46e5">%s</div><div style="font-size:16px;color:#111827">%s</div></td></tr>' % (
                h(d.get("flag", "")), h(nombre), c, h(p["w"]), h((p.get("pron") or "").strip()), h(p["en"] if en else p["es"])))
    c0 = frases[0][0] if frases else "en"
    guia_url, guia_txt = _guia_para(c0, ui, idiomas)
    test_url = WEB + ("?lang=en" if en else "?lang=es") + "#simulacro"
    return """<!DOCTYPE html>
<html lang="%(ui)s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(asunto)s</title></head>
<body style="margin:0;padding:0;background:#f3f4f6;font-family:Arial,Helvetica,sans-serif">
<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" style="background:#f3f4f6"><tr><td align="center" style="padding:16px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%%;background:#ffffff;border-radius:8px">
<tr><td style="background:#4f46e5;padding:18px 24px;color:#ffffff"><img src="https://linguaturbo.com/img/logo-512.png" alt="LinguaTurbo" width="56" height="56" style="vertical-align:middle;border:0"> <span style="font-size:22px;font-weight:bold;vertical-align:middle">LinguaTurbo</span><div style="font-size:13px;color:#c7d2fe">%(lema)s · %(anio)s-W%(semana)02d</div></td></tr>
<tr><td style="padding:24px"><h1 style="margin:0 0 8px;font-size:22px;color:#111827">%(titulo)s</h1><p style="margin:0 0 12px;color:#374151">%(intro)s</p>
<table role="presentation" width="100%%" cellpadding="0" cellspacing="0">%(filas)s</table>
<p style="margin:20px 0 8px"><a href="%(guia_url)s" style="display:inline-block;background:#4f46e5;color:#ffffff;text-decoration:none;padding:10px 16px;border-radius:6px">%(guia)s: %(guia_txt)s</a></p>
<p style="margin:8px 0 0"><a href="%(test_url)s" style="display:inline-block;background:#f59e0b;color:#111827;text-decoration:none;padding:10px 16px;border-radius:6px">%(test)s</a></p></td></tr>
<tr><td style="padding:16px 24px;background:#f9fafb;color:#6b7280;font-size:12px;border-radius:0 0 8px 8px">%(pie)s<br>Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA<br><a href="{{unsubscribe}}" style="color:#6b7280">%(baja)s</a> ({{unsubscribe}})</td></tr>
</table></td></tr></table></body></html>
""" % {"ui": ui, "asunto": h(T["asunto"][k]), "lema": h(LEMA[ui]), "anio": anio, "semana": semana, "titulo": h(T["titulo"][k]),
       "intro": h(T["intro"][k]), "filas": "".join(filas), "guia_url": h(guia_url), "guia": h(T["guia"][k]), "guia_txt": h(guia_txt),
       "test_url": h(test_url), "test": h(T["test"][k]), "pie": h(T["pie"][k]), "baja": h(T["baja"][k])}


def boletin():
    f = hoy()
    anio, semana, _ = f.isocalendar()
    idiomas = _idiomas()
    frases = _frases_semana(idiomas, semana)
    base = "data/boletin/%04d-W%02d" % (anio, semana)
    existentes = _existe(base + "-es.html") and _existe(base + "-en.html")
    es_lunes = f.weekday() == 0
    creado = False
    if frases and (es_lunes or not existentes):
        for ui in ("es", "en"):
            escribir("%s-%s.html" % (base, ui), _html_boletin(ui, anio, semana, frases, idiomas))
        creado = True
    listos = [ui for ui in ("es", "en") if _existe("%s-%s.html" % (base, ui))]
    todos = sorted(n for n in (os.listdir(ruta("data", "boletin")) if os.path.isdir(ruta("data", "boletin")) else [])
                   if re.fullmatch(r"\d{4}-W\d{2}-(es|en)\.html", n))
    resultado("boletin", "boletines_listos", len(listos),
              {"semana": "%04d-W%02d" % (anio, semana), "creado_hoy": creado, "es_lunes": es_lunes,
               "archivos": ["%s-%s.html" % (base, u) for u in listos],
               "frases": [{"idioma": c, "frase": p["w"], "es": p["es"], "en": p["en"]} for c, d, p in frases],
               "total_boletines_guardados": len(todos),
               "nota": "No se envía: el envío por Brevo lo autoriza el dueño."}, ok=len(listos) == 2)
    return 0


# ================================================================== 12. enlazado
# frases (lote 1) y, desde el lote 3, verbos y estructuras: cada pagina enlaza a otras 4 de su carpeta
CARPETAS_ENLAZADO = ("guides/say/", "guias/decir/", "guides/verbs/", "guias/verbos/", "guides/patterns/", "guias/estructuras/")
TITULO_ENLAZADO = {"say": ("Related phrases", "Frases relacionadas"), "decir": ("Related phrases", "Frases relacionadas"),
                   "verbs": ("Related verbs", "Verbos relacionados"), "verbos": ("Related verbs", "Verbos relacionados"),
                   "patterns": ("Related patterns", "Estructuras relacionadas"), "estructuras": ("Related patterns", "Estructuras relacionadas")}
BLOQUE = re.compile(r"\n?[ \t]*<!-- enlazado -->.*?<!-- /enlazado -->[ \t]*", re.S)


def _h1(rel):
    try:
        with open(ruta(rel), encoding="utf-8", errors="replace") as fh:
            m = re.search(r"<h1[^>]*>(.*?)</h1>", fh.read(), re.S)
        return re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else None
    except Exception:
        return None


def _entrantes(paginas_ambito, sin_bloque=False):
    """{pagina: n de paginas distintas que la enlazan (sin contarse a si misma)} mirando todas las paginas html.
    Con sin_bloque=True no cuenta los enlaces del propio bloque <!-- enlazado --> (base estable para repartirlos)."""
    cuenta = {p: set() for p in paginas_ambito}
    for rel in M.archivos_html():
        if sin_bloque:
            pg = M.Pagina()
            try:
                pg.feed(BLOQUE.sub("", open(ruta(rel), encoding="utf-8", errors="replace").read()))
                pg.close()
            except Exception:
                pass
        else:
            pg = M.pagina(rel)
        for et, atr, valor in pg.enlaces:
            if et != "a":
                continue
            r = M.destino_interno(rel, valor)
            if r and r[1] and r[0] != rel and r[0] in cuenta:
                cuenta[r[0]].add(rel)
    return {p: len(v) for p, v in cuenta.items()}


def _lenguaje_de(rel):
    try:
        with open(ruta(rel), encoding="utf-8", errors="replace") as fh:
            texto = fh.read()
        m = re.search(r'<!-- lt-lang:([a-z]{2}) -->', texto) or re.search(r'audios/([a-z]{2})/', texto)
        return m.group(1) if m else None
    except Exception:
        return None


def enlazado():
    ambito = [p for p in _carpetas_html("guides", "guias") if p.startswith(CARPETAS_ENLAZADO)
              and not p.endswith("/index.html")]
    todas_guias = _carpetas_html("guides", "guias")
    # antes/despues se miden sobre las paginas tal como estan; el reparto parte de la base sin el bloque
    antes = _entrantes(todas_guias)
    huerfanas_antes = sorted(p for p, n in antes.items() if n == 0)
    idiomas = _idiomas()
    carga = _entrantes(todas_guias, sin_bloque=True)     # base estable: asi el reparto es el mismo cada dia
    anadidos = 0
    tocadas = 0
    for rel in ambito:
        ui = "en" if rel.startswith("guides/") else "es"
        carpeta = rel.rsplit("/", 1)[0]
        otras = [p for p in ambito if p != rel and p.startswith(carpeta + "/")]
        otras.sort(key=lambda p: (carga.get(p, 0), hashlib.md5((rel + "|" + p).encode()).hexdigest()))
        elegidas = otras[:4]
        for p in elegidas:
            carga[p] = carga.get(p, 0) + 1
        enlaces = []
        for p in elegidas:
            enlaces.append(('%s' % p.rsplit("/", 1)[1], _h1(p) or p))
        c = _lenguaje_de(rel)
        if c and c in idiomas:
            if ui == "en":
                dest = "guides/%s.html" % M._gb().slug_en(idiomas[c])
                if _existe(dest):
                    enlaces.append(("../" + dest.split("/", 1)[1], "Learn %s" % idiomas[c]["name"]["en"]))
            else:
                dest = "%s.html" % SLUG_ES[c]
                if _existe(dest):
                    enlaces.append(("../../" + dest, "Aprender %s" % idiomas[c]["name"]["es"].lower()))
        if not enlaces:
            continue
        titulo = "🔗 " + TITULO_ENLAZADO.get(carpeta.rsplit("/", 1)[1], ("Related pages", "Páginas relacionadas"))[0 if ui == "en" else 1]
        cuerpo = "<!-- enlazado -->\n<div class=\"card\"><h3>%s</h3><p>%s</p></div>\n<!-- /enlazado -->" % (
            titulo, "<br>".join('<a href="%s">%s</a>' % (h(href), txt) for href, txt in enlaces))
        with open(ruta(rel), encoding="utf-8") as fh:
            html = fh.read()
        limpio = BLOQUE.sub("", html)
        if "</aside>" in limpio:
            nuevo = limpio.replace("</aside>", cuerpo + "</aside>", 1)
        elif "</main>" in limpio:
            nuevo = limpio.replace("</main>", cuerpo + "</main>", 1)
        else:
            continue          # sin lugar seguro donde ponerlo: no se toca
        if nuevo != html:
            escribir(rel, nuevo)
            tocadas += 1
        anadidos += len(enlaces)
    M.limpiar_cache()
    despues = _entrantes(todas_guias)
    huerfanas_despues = sorted(p for p, n in despues.items() if n == 0)
    resultado("enlazado", "enlaces_internos_anadidos", anadidos,
              {"paginas_con_bloque": len(ambito), "paginas_modificadas_hoy": tocadas,
               "ambito_huerfanas": "guides/ y guias/ (incluidas subcarpetas)",
               "huerfanas_antes": len(huerfanas_antes), "huerfanas_despues": len(huerfanas_despues),
               "lista_huerfanas_despues": huerfanas_despues[:60], "lista_huerfanas_antes": huerfanas_antes[:60]})
    return 0


# ================================================================== 13. huecos
def huecos():
    ids = _idiomas()
    filas = {}
    for c, d in ids.items():
        verbs, phrases = d.get("verbs") or [], d.get("phrases") or []
        pats = d.get("patterns") or []
        ej = sum(1 for x in verbs if str(x.get("ex") or "").strip()) + sum(1 for x in pats if str(x.get("ex") or "").strip())
        pron_vacia = sum(1 for x in verbs + phrases if not str(x.get("pron") or "").strip())
        filas[c] = {"verbs": len(verbs), "phrases": len(phrases), "patterns": len(pats), "ejemplos": ej, "pron_vacias": pron_vacia}
    n = max(len(filas), 1)
    media = {k: round(sum(v[k] for v in filas.values()) / n, 2) for k in ("verbs", "phrases", "patterns", "ejemplos", "pron_vacias")}
    por_debajo = {}
    for k in ("verbs", "phrases", "patterns", "ejemplos"):
        por_debajo[k] = sorted(c for c, v in filas.items() if v[k] < media[k])
    por_debajo["pron_vacias"] = sorted(c for c, v in filas.items() if v["pron_vacias"] > media["pron_vacias"])
    total = sum(len(v) for v in por_debajo.values())
    resultado("huecos", "huecos", total,
              {"idiomas": len(filas), "media": media, "por_apartado": por_debajo, "datos": filas,
               "nota": "Solo informa. En pron_vacias el hueco es estar POR ENCIMA de la media (más pronunciaciones vacías)."})
    return 0


# ================================================================== 14. revision_tecnica
PAGINA_404 = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>404 · Página no encontrada / Page not found · LinguaTurbo</title>
<meta name="robots" content="noindex">
<link rel="icon" type="image/svg+xml" href="/logo.svg"><link rel="stylesheet" href="/style.css?v=8"></head>
<body><header class="top"><div class="wrap top-in"><a class="brand" href="/"><img src="/logo.svg" alt="LinguaTurbo"><span>LinguaTurbo<small>Aprende rápido, directo y sencillo · Learn fast, direct and simple</small></span></a></div></header>
<main><div class="wrap"><div class="hero"><h1>404 · Esta página no existe</h1>
<p>No encontramos lo que buscas. Puede que el enlace haya cambiado. Vuelve al inicio y elige tu idioma: es gratis.</p>
<a class="btn acc" href="/?lang=es">Ir al inicio</a> <a class="btn" href="/guias/">Ver las guías</a></div>
<div class="hero"><h1>404 · This page does not exist</h1>
<p>We could not find what you are looking for. The link may have changed. Go back home and pick your language: it is free.</p>
<a class="btn acc" href="/?lang=en">Go to the home page</a> <a class="btn" href="/guides/">See the guides</a></div></div></main>
<footer><div class="wrap"><div class="copy">© 2026 Community16 LLC · <a href="/privacidad.html">Privacidad / Privacy</a> · <a href="/legal.html">Aviso legal / Legal notice</a></div></div></footer></body></html>
"""


def revision_tecnica():
    comp = []          # (nombre, ok, detalle)
    creados = []

    def anota(nombre, ok, det=""):
        comp.append({"comprobacion": nombre, "ok": bool(ok), "detalle": det})

    # CNAME
    try:
        cn = open(ruta("CNAME"), encoding="utf-8").read().strip()
        anota("CNAME existe y es linguaturbo.com", cn == "linguaturbo.com", cn)
    except Exception:
        anota("CNAME existe y es linguaturbo.com", False, "no existe")
    # robots.txt
    if not _existe("robots.txt"):
        escribir("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % WEB)
        creados.append("robots.txt")
    rb = open(ruta("robots.txt"), encoding="utf-8", errors="replace").read()
    anota("robots.txt existe", True, "creado ahora" if "robots.txt" in creados else "")
    anota("robots.txt permite el rastreo (User-agent: * sin Disallow: /)",
          bool(re.search(r"(?im)^user-agent:\s*\*", rb)) and not re.search(r"(?im)^disallow:\s*/\s*$", rb))
    anota("robots.txt apunta a sitemap.xml", bool(re.search(r"(?im)^sitemap:\s*https://linguaturbo\.com/sitemap\.xml\s*$", rb)))
    # sitemap
    urls, sitemap_ok, falta = [], False, []
    try:
        arbol = ET.parse(ruta("sitemap.xml"))
        sitemap_ok = True
        urls = [e.text.strip() for e in arbol.getroot().iter() if e.tag.endswith("}loc") or e.tag == "loc"]
    except Exception as e:
        anota("sitemap.xml bien formado", False, str(e)[:120])
    if sitemap_ok:
        anota("sitemap.xml bien formado", bool(urls), "%d URLs" % len(urls))
        for u in urls:
            r = M.destino_interno("sitemap.xml", u) if u.startswith(WEB.rstrip("/")) else ("", True)
            if r is not None and not r[1]:
                falta.append(u)
        anota("sitemap.xml sin URLs a archivos que no existen", not falta, ("faltan: %s" % ", ".join(falta[:5])) if falta else "")
    # manifest
    try:
        mf = json.load(open(ruta("manifest.json"), encoding="utf-8"))
        bien = bool(mf.get("name")) and bool(mf.get("start_url")) and isinstance(mf.get("icons"), list) and bool(mf["icons"])
        sin_icono = [i.get("src") for i in mf.get("icons", []) if not _existe(i.get("src", ""))]
        anota("manifest.json válido (name, start_url, icons)", bien, "")
        anota("manifest.json: los iconos existen", bien and not sin_icono, ", ".join(map(str, sin_icono)))
    except Exception as e:
        anota("manifest.json válido (name, start_url, icons)", False, str(e)[:120])
        anota("manifest.json: los iconos existen", False, "")
    # favicon
    fav = False
    for nombre in ("favicon.png", "favicon.ico", "logo.svg"):
        if _existe(nombre) and os.path.getsize(ruta(nombre)) > 0:
            fav = True
    anota("favicon existe", fav)
    ref_fav = False
    try:
        ref_fav = bool(re.search(r'rel="(shortcut )?icon"', open(ruta("index.html"), encoding="utf-8", errors="replace").read()))
    except Exception:
        pass
    anota("index.html enlaza el favicon", ref_fav)
    # 404
    if not _existe("404.html"):
        escribir("404.html", PAGINA_404)
        creados.append("404.html")
    t4 = open(ruta("404.html"), encoding="utf-8", errors="replace").read()
    anota("404.html existe y enlaza al inicio", 'href="/' in t4 or 'href="./' in t4 or 'href="index.html"' in t4,
          "creado ahora" if "404.html" in creados else "")
    ok = sum(1 for c in comp if c["ok"])
    resultado("revision_tecnica", "comprobaciones_ok", ok,
              {"total": len(comp), "texto": "%d/%d" % (ok, len(comp)), "creados": creados, "fallos": [c for c in comp if not c["ok"]],
               "comprobaciones": comp}, ok=ok == len(comp))
    return 0


# ================================================================== 15. feed
FEED_LINK = '<link rel="alternate" type="application/atom+xml" title="LinguaTurbo" href="%sfeed.xml">' % WEB


def _fechas_git(carpetas):
    """{archivo: fecha ISO del ultimo cambio} con un solo git log; vacio si no hay git."""
    if not os.path.isdir(ruta(".git")):
        return {}
    try:
        p = subprocess.run(["git", "-C", _raiz(), "log", "--name-only", "--format=%x00%cI", "--"] + carpetas,
                           capture_output=True, text=True, timeout=120)
    except Exception:
        return {}
    out, fecha = {}, None
    for linea in p.stdout.splitlines():
        if linea.startswith("\x00"):
            fecha = linea[1:].strip()
        elif linea.strip() and fecha and linea.strip() not in out:
            out[linea.strip()] = fecha
    return out


def _iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _info_pagina(rel):
    try:
        with open(ruta(rel), encoding="utf-8", errors="replace") as fh:
            t = fh.read()
    except Exception:
        return None
    tit = re.search(r"<title>(.*?)</title>", t, re.S)
    des = re.search(r'<meta name="description" content="(.*?)"', t, re.S)
    lang = re.search(r'<html[^>]*lang="([a-z]{2})"', t)
    from html import unescape
    return (unescape(tit.group(1)).strip() if tit else rel, unescape(des.group(1)).strip() if des else "",
            lang.group(1) if lang else ("en" if rel.startswith("guides/") else "es"))


def _insertar_feed_en_portadas():
    n = 0
    for rel in ("guides/index.html", "guias/index.html"):
        if not _existe(rel):
            continue
        t = open(ruta(rel), encoding="utf-8").read()
        if "application/atom+xml" in t:
            n += 1
            continue
        m = re.search(r'<link rel="canonical"[^>]*>', t)
        if m:
            escribir(rel, t[:m.end()] + "\n" + FEED_LINK + t[m.end():])
            n += 1
    return n


def feed():
    paginas = [p for p in _carpetas_html("guides", "guias") if not p.endswith("/index.html")]
    git = _fechas_git(["guides", "guias"])
    previo = {}
    try:
        for e in ET.parse(ruta("feed.xml")).getroot().findall("{http://www.w3.org/2005/Atom}entry"):
            i = e.find("{http://www.w3.org/2005/Atom}id").text
            previo[i] = e.find("{http://www.w3.org/2005/Atom}updated").text
    except Exception:
        pass
    items, fuentes = [], {"git": 0, "feed_anterior": 0, "archivo": 0}
    for rel in paginas:
        url = WEB + rel
        if rel in git:
            f, fu = git[rel], "git"
            try:
                f = _iso(datetime.fromisoformat(f))
            except Exception:
                pass
        elif url in previo:
            f, fu = previo[url], "feed_anterior"
        else:
            f, fu = _iso(datetime.fromtimestamp(os.path.getmtime(ruta(rel)), timezone.utc)), "archivo"
        fuentes[fu] += 1
        info = _info_pagina(rel)
        if info:
            items.append((f, rel, info))
    items.sort(key=lambda x: (x[0], x[1]), reverse=True)
    items = items[:30]
    actualizado = items[0][0] if items else _iso(datetime.now(timezone.utc))
    entradas = []
    for f, rel, (tit, des, lang) in items:
        url = WEB + rel
        entradas.append(' <entry xml:lang="%s">\n  <title>%s</title>\n  <link rel="alternate" type="text/html" href="%s"/>\n  <id>%s</id>\n'
                        '  <updated>%s</updated>\n  <summary>%s</summary>\n </entry>' % (lang, xesc(tit), xesc(url), xesc(url), f, xesc(des)))
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n <title>LinguaTurbo · Guides / Guías</title>\n'
           ' <subtitle>Free language and exam guides / Guías gratis de idiomas y exámenes</subtitle>\n'
           ' <link rel="self" type="application/atom+xml" href="%sfeed.xml"/>\n <link rel="alternate" type="text/html" href="%s"/>\n'
           ' <id>%sfeed.xml</id>\n <updated>%s</updated>\n <author><name>LinguaTurbo</name><uri>%s</uri></author>\n'
           ' <icon>%simg/logo-512.png</icon>\n%s\n</feed>\n') % (WEB, WEB, WEB, actualizado, WEB, WEB, "\n".join(entradas))
    ET.fromstring(xml.encode("utf-8"))       # debe estar bien formado
    escribir("feed.xml", xml)
    enlazadas = _insertar_feed_en_portadas()
    resultado("feed", "entradas", len(items),
              {"paginas_candidatas": len(paginas), "origen_de_las_fechas": fuentes, "portadas_con_enlace_al_feed": enlazadas,
               "mas_reciente": items[0][1] if items else None, "actualizado": actualizado}, ok=bool(items) and enlazadas == 2)
    return 0


# ================================================================== 16. pin_diario
def frase_del_dia(f):
    """(codigo, nombre_es, nombre_en, w, pron, es, en): la frase del dia (hoy.json si es de hoy, o calculada igual que motor.py)."""
    hj = leer("hoy.json", {}) or {}
    pil = hj.get("pildora") or {}
    fr = pil.get("frase") or {}
    if hj.get("fecha") == str(f) and fr.get("w") and pil.get("idioma"):
        nom = pil.get("nombre") or {}
        return pil["idioma"], nom.get("es", ""), nom.get("en", ""), fr["w"], fr.get("pron", ""), fr.get("es", ""), fr.get("en", "")
    n = (f - date(2026, 1, 1)).days
    cods = [c for c in CODIGOS if isinstance(leer("lang_%s.json" % c), dict)]
    for j in range(len(cods)):
        c = cods[(n + j) % len(cods)]
        d = leer("lang_%s.json" % c)
        p = M.elegir(d.get("phrases"), "f" + str(f))
        if p and p.get("w"):
            return c, d["name"]["es"], d["name"]["en"], p["w"], p.get("pron", ""), p.get("es", ""), p.get("en", "")
    return None


def _ajusta_lineas(px, texto, fuente_fn, ancho, tam_max, tam_min, max_lineas, paso=4):
    """Busca el tamano mayor en el que el texto cabe en 'max_lineas' lineas; devuelve (fuente, lineas)."""
    for tam in range(tam_max, tam_min - 1, -paso):
        fu = fuente_fn(texto, tam)
        palabras, lineas, actual = texto.split(), [], ""
        for pal in palabras:
            prueba = (actual + " " + pal).strip()
            if px.textlength(prueba, font=fu) <= ancho:
                actual = prueba
            else:
                if actual:
                    lineas.append(actual)
                actual = pal
        if actual:
            lineas.append(actual)
        if len(lineas) <= max_lineas and all(px.textlength(l, font=fu) <= ancho for l in lineas):
            return fu, lineas
    fu = fuente_fn(texto, tam_min)
    return fu, [texto]


def _degradado(Image, ImageDraw, ancho, alto, c1=(79, 70, 229), c2=(30, 27, 75)):
    img = Image.new("RGB", (ancho, alto))
    px = ImageDraw.Draw(img)
    for y in range(alto):
        t = y / (alto - 1)
        px.line([(0, y), (ancho, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(c1, c2)))
    return img, px


def _pegar_logo(Image, img, lado, pos):
    try:
        logo = Image.open(ruta("img", "logo-512.png")).convert("RGBA").resize((lado, lado), Image.LANCZOS)
        img.paste(logo, pos, logo)
        return True
    except Exception:
        return False


def dibujar_pin(destino, datos):
    from PIL import Image, ImageDraw, ImageFont
    c, n_es, n_en, w, pron, es, en = datos
    W, H = 1000, 1500
    img, px = _degradado(Image, ImageDraw, W, H)
    logo_ok = _pegar_logo(Image, img, 200, ((W - 200) // 2, 90))
    rapida = lambda t, s: M.fuente_para(ImageFont, "en", t, s)[0] or ImageFont.load_default()  # noqa: E731
    px.text((W // 2, 340), "LinguaTurbo", font=rapida("LinguaTurbo", 64), fill="white", anchor="mm")
    px.text((W // 2, 430), "PHRASE OF THE DAY · FRASE DEL DÍA", font=rapida("PHRASE OF THE DAY · FRASE DEL DÍA", 34), fill=(199, 210, 254), anchor="mm")
    nombre = n_en if n_en == n_es else "%s · %s" % (n_en, n_es)
    px.text((W // 2, 490), nombre, font=rapida(nombre, 40), fill=(224, 231, 255), anchor="mm")
    # la frase (se usa la pronunciacion si las fuentes instaladas no pueden dibujar ese idioma)
    glifos = True
    fu, nom_f = M.fuente_para(ImageFont, c, w, 120)
    if fu is None:
        glifos = False
    if glifos:
        fu, lineas = _ajusta_lineas(px, w, lambda t, s: M.fuente_para(ImageFont, c, t, s)[0] or ImageFont.load_default(), 860, 130, 44, 3, 6)
    else:
        mostrada = pron or w
        fu, lineas = _ajusta_lineas(px, mostrada, rapida, 860, 120, 40, 3, 6)
    alto_l = int(fu.size * 1.25)
    y0 = 760 - alto_l * (len(lineas) - 1) // 2
    for i, l in enumerate(lineas):
        px.text((W // 2, y0 + i * alto_l), l, font=fu, fill="white", anchor="mm")
    y = y0 + alto_l * (len(lineas) - 1) // 2 + int(fu.size * 0.9)
    if pron and glifos:
        px.text((W // 2, y), "[%s]" % pron, font=rapida(pron, 46), fill=(199, 210, 254), anchor="mm")
        y += 60
    y = max(y + 60, 980)
    for et, txt in (("EN", en), ("ES", es)):
        fu2, lineas2 = _ajusta_lineas(px, "%s  %s" % (et, txt), rapida, 860, 56, 28, 2, 2)
        a2 = int(fu2.size * 1.25)
        for i, l in enumerate(lineas2):
            px.text((W // 2, y + i * a2), l, font=fu2, fill="white", anchor="mm")
        y += a2 * len(lineas2) + 30
    px.text((W // 2, 1420), "linguaturbo.com", font=rapida("linguaturbo.com", 48), fill=(224, 231, 255), anchor="mm")
    img.save(destino, optimize=True)
    return {"motor_grafico": "Pillow", "fuente": nom_f, "frase_dibujada": glifos, "logo": logo_ok}


def pin_diario():
    f = hoy()
    datos = frase_del_dia(f)
    if not datos:
        resultado("pin_diario", "imagen_creada", 0, {"nota": "no hay frase del día en los datos"}, ok=False)
        return 0
    carpeta = ruta("img", "pin")
    os.makedirs(carpeta, exist_ok=True)
    destino = os.path.join(carpeta, "%s.png" % f)
    try:
        info = dibujar_pin(destino, datos)
    except ImportError:
        resultado("pin_diario", "imagen_creada", 0, {"error": "no está instalado Pillow (pip install pillow)"}, ok=False)
        return 0
    fotos = sorted(n for n in os.listdir(carpeta) if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.png", n))
    borradas = fotos[:-14]
    for n in borradas:
        os.remove(os.path.join(carpeta, n))
    from PIL import Image
    with Image.open(destino) as im:
        ancho, alto = im.size
    c, n_es, n_en, w, pron, es, en = datos
    resultado("pin_diario", "imagen_creada", 1,
              dict(info, imagen="img/pin/%s.png" % f, ancho=ancho, alto=alto, bytes=os.path.getsize(destino), idioma=c, frase=w,
                   pronunciacion=pron, es=es, en=en, conservadas=fotos[-14:], borradas=borradas), ok=(ancho, alto) == (1000, 1500))
    return 0


# ================================================================== 17. og_idiomas
def _fuente_emoji(ImageFont):
    p = M.buscar_fuente("NotoColorEmoji.ttf")
    if not p:
        return None
    try:
        return ImageFont.truetype(p, 109)
    except Exception:
        return None


def dibujar_og(destino, c, d):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1200, 630
    img, px = _degradado(Image, ImageDraw, W, H)
    _pegar_logo(Image, img, 130, (60, 50))
    rapida = lambda t, s: M.fuente_para(ImageFont, "en", t, s)[0] or ImageFont.load_default()  # noqa: E731
    px.text((215, 115), "LinguaTurbo", font=rapida("LinguaTurbo", 54), fill="white", anchor="lm")
    n_en, n_es = d["name"]["en"], d["name"]["es"]
    bandera = False
    emoji = _fuente_emoji(ImageFont)
    if emoji is not None and d.get("flag"):
        try:
            lienzo = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
            ImageDraw.Draw(lienzo).text((0, 0), d["flag"], font=emoji, embedded_color=True)
            lienzo = lienzo.crop(lienzo.getbbox() or (0, 0, 140, 140))
            img.paste(lienzo, (60, 255), lienzo)
            bandera = True
        except Exception:
            bandera = False
    if not bandera:       # sin tipografia de emojis: una insignia con el codigo del idioma
        px.rounded_rectangle((60, 255, 220, 375), radius=24, fill=(224, 231, 255))
        px.text((140, 315), c.upper(), font=rapida(c.upper(), 74), fill=(30, 27, 75), anchor="mm")
    x = 260
    px.text((x, 290), n_en if n_en == n_es else "%s · %s" % (n_en, n_es), font=rapida(n_en + n_es, 76), fill="white", anchor="lm")
    nat = d.get("native") or ""
    fu_nat, _ = M.fuente_para(ImageFont, c, nat, 52) if nat else (None, None)
    if fu_nat is not None and nat and nat.lower() not in (n_en.lower(), n_es.lower()):
        px.text((x, 360), nat, font=fu_nat, fill=(199, 210, 254), anchor="lm")
    px.text((60, 470), LEMA["en"], font=rapida(LEMA["en"], 44), fill="white", anchor="lm")
    px.text((60, 530), LEMA["es"], font=rapida(LEMA["es"], 44), fill=(199, 210, 254), anchor="lm")
    px.text((W - 60, H - 40), "linguaturbo.com", font=rapida("linguaturbo.com", 36), fill=(224, 231, 255), anchor="rm")
    img.save(destino, optimize=True)
    return bandera


def _og_en_pagina(c):
    rel = "%s.html" % SLUG_ES[c]
    try:
        t = open(ruta(rel), encoding="utf-8", errors="replace").read()
    except Exception:
        return False, rel
    return ('property="og:image" content="%simg/og/%s.png"' % (WEB, c)) in t, rel


def og_idiomas():
    ids = _idiomas()
    os.makedirs(ruta("img", "og"), exist_ok=True)
    creadas, ya, banderas, errores = [], [], 0, []
    for c, d in ids.items():
        destino = ruta("img", "og", "%s.png" % c)
        if os.path.isfile(destino) and os.path.getsize(destino) > 0:
            ya.append(c)
            continue
        try:
            if dibujar_og(destino, c, d):
                banderas += 1
            creadas.append(c)
        except ImportError:
            errores.append("no está instalado Pillow (pip install pillow)")
            break
        except Exception as e:
            errores.append("%s: %s" % (c, str(e)[:100]))
    # las paginas de idioma que ya existen usan su imagen (motor.py hace lo mismo cuando las regenera)
    parcheadas = 0
    for c in ids:
        if not os.path.isfile(ruta("img", "og", "%s.png" % c)):
            continue
        propia, rel = _og_en_pagina(c)
        if propia or not _existe(rel):
            continue
        t = open(ruta(rel), encoding="utf-8").read()
        nuevo, n = re.subn(r'(property="og:image" content=")[^"]*og\.png(")', r"\g<1>%simg/og/%s.png\g<2>" % (WEB, c), t, count=1)
        if n:
            escribir(rel, nuevo)
            parcheadas += 1
    M.limpiar_cache()
    imagenes = [c for c in ids if os.path.isfile(ruta("img", "og", "%s.png" % c))]
    con_og = [c for c in ids if _og_en_pagina(c)[0]]
    medidas = {}
    try:
        from PIL import Image
        for c in imagenes:
            with Image.open(ruta("img", "og", "%s.png" % c)) as im:
                medidas[c] = list(im.size)
    except ImportError:
        pass
    ok = len(imagenes) == len(ids) and len(con_og) == len(ids) and not errores and all(v == [1200, 630] for v in medidas.values())
    resultado("og_idiomas", "imagenes_og", len(imagenes),
              {"idiomas": len(ids), "creadas_hoy": creadas, "ya_existian": ya, "con_bandera_emoji": banderas,
               "paginas_con_og_propia": len(con_og), "paginas_parcheadas_hoy": parcheadas, "errores": errores,
               "sin_og_propia": sorted(set(ids) - set(con_og)), "tamano": "1200x630"}, ok=ok)
    return 0


def _misma_cosa(a, b):
    """Dos textos casi iguales tratan de lo mismo si solo cambian plurales o terminaciones
    (prueba/pruebas); si cambia una palabra entera, un número o un nombre (DELE/DELF, W50/W51,
    formal/informal, chino/japonés) son páginas distintas."""
    sa, sb = set(a.split()), set(b.split())
    da, db = sa - sb, sb - sa
    if not da and not db:
        return True
    if len(da) != len(db):
        return False
    for x in da:
        if not any((y.startswith(x) or x.startswith(y)) and min(len(x), len(y)) >= 5 and not any(c.isdigit() for c in x + y) for y in db):
            return False
    return True


# ================================================================== 18. duplicados
def duplicados():
    paginas = M.archivos_html()
    titulos, descr = {}, {}
    informacion = {}
    for rel in paginas:
        p = M.pagina(rel)
        t, d = (p.titulo or "").strip(), (p.descripcion or "").strip()
        informacion[rel] = (t, d)
        if t:
            titulos.setdefault(_norm(t), []).append(rel)
        if d:
            descr.setdefault(_norm(d), []).append(rel)
    grupos = []
    for tipo, mapa in (("titulo", titulos), ("descripcion", descr)):
        for clave, lista in mapa.items():
            if len(lista) > 1 and clave:
                grupos.append({"tipo": tipo, "texto": informacion[lista[0]][0 if tipo == "titulo" else 1][:160],
                               "clase": "igual", "paginas": lista})
    # casi iguales (>= 96 % parecido entre textos distintos): se agrupan en bloques, no en parejas
    for tipo, mapa, idx in (("titulo", titulos, 0), ("descripcion", descr, 1)):
        claves = sorted(k for k, v in mapa.items() if len(v) == 1 and len(k) >= 30)
        padre = {k: k for k in claves}

        def raiz_de(k):
            while padre[k] != k:
                padre[k] = padre[padre[k]]
                k = padre[k]
            return k
        mejor = {}
        for i, a in enumerate(claves):
            for b in claves[i + 1:i + 80]:
                if abs(len(a) - len(b)) > 4 or a[:6] != b[:6]:
                    continue
                s = difflib.SequenceMatcher(None, a, b, autojunk=False)
                if s.real_quick_ratio() < 0.96 or s.quick_ratio() < 0.96:
                    continue
                r = s.ratio()
                # si cambia alguna palabra (DELE/DELF, formal/informal, otra semana) es otra página, no un duplicado
                if r >= 0.96 and _misma_cosa(a, b):
                    padre[raiz_de(b)] = raiz_de(a)
                    mejor[raiz_de(a)] = max(mejor.get(raiz_de(a), 0), r)
        bloques = {}
        for k in claves:
            bloques.setdefault(raiz_de(k), []).append(k)
        for r, ks in sorted(bloques.items()):
            if len(ks) > 1:
                paginas_b = [p for k in ks for p in mapa[k]]
                grupos.append({"tipo": tipo, "clase": "casi igual", "texto": informacion[paginas_b[0]][idx][:160],
                               "paginas": paginas_b, "parecido_minimo": 0.96})
    # una pagina EN (guides/) y su traduccion ES (guias/) pueden compartir nombres de examen: no es duplicado
    grupos = [g for g in grupos if not (len(g["paginas"]) == 2 and {p.split("/")[0] for p in g["paginas"]} == {"guides", "guias"})]
    resultado("duplicados", "grupos_de_duplicados", len(grupos),
              {"paginas_revisadas": len(paginas), "grupos": grupos[:150], "grupos_totales": len(grupos),
               "iguales": sum(1 for g in grupos if g["clase"] == "igual"),
               "casi_iguales": sum(1 for g in grupos if g["clase"] != "igual"),
               "nota": "Solo informa: no cambia ninguna página. Los casi iguales se agrupan en bloques (varias páginas con la misma plantilla)."}, ok=not grupos)
    return 0


# ================================================================== 19. claves_traduccion
def _salta_cadena(s, i):
    """i apunta a una comilla de apertura; devuelve el indice justo despues del cierre (plantillas con ${ } anidadas incluidas)."""
    q = s[i]
    i += 1
    while i < len(s):
        ch = s[i]
        if ch == "\\":
            i += 2
            continue
        if q == "`" and ch == "$" and s[i + 1:i + 2] == "{":
            i = _salta_llaves(s, i + 1)
            continue
        if ch == q:
            return i + 1
        i += 1
    return i


def _salta_llaves(s, i):
    """i apunta a '{'; devuelve el indice despues de su '}' pareja."""
    prof = 0
    while i < len(s):
        ch = s[i]
        if ch in "'\"`":
            i = _salta_cadena(s, i)
            continue
        if ch == "/" and s[i + 1:i + 2] == "/":
            i = s.find("\n", i)
            i = len(s) if i < 0 else i
            continue
        if ch == "/" and s[i + 1:i + 2] == "*":
            i = s.find("*/", i)
            i = len(s) if i < 0 else i + 2
            continue
        if ch in "{[(":
            prof += 1
        elif ch in "}])":
            prof -= 1
            if prof == 0:
                return i + 1
        i += 1
    return i


def _claves_objeto(s, ini):
    """Claves de primer nivel del literal de objeto que empieza en s[ini]=='{' y el indice final."""
    fin = _salta_llaves(s, ini)
    i, claves = ini + 1, []
    while i < fin - 1:
        while i < fin - 1 and s[i] in " \t\r\n,":
            i += 1
        if s.startswith("//", i):
            i = s.find("\n", i)
            i = fin if i < 0 else i
            continue
        if s.startswith("/*", i):
            i = s.find("*/", i)
            i = fin if i < 0 else i + 2
            continue
        if i >= fin - 1:
            break
        if s.startswith("...", i):                       # {...otro}: no se puede saber, se salta el valor
            clave = None
            i += 3
        elif s[i] in "'\"":
            j = _salta_cadena(s, i)
            clave = s[i + 1:j - 1]
            i = j
        else:
            m = re.match(r"[A-Za-z_$][\w$]*|\d+", s[i:])
            if not m:
                i += 1
                continue
            clave = m.group(0)
            i += len(clave)
        # valor
        k = i
        while k < fin - 1 and s[k] in " \t\r\n":
            k += 1
        if k < fin - 1 and s[k] == ":":
            i = k + 1
        # salta el valor hasta la coma de primer nivel
        prof = 0
        while i < fin - 1:
            ch = s[i]
            if ch in "'\"`":
                i = _salta_cadena(s, i)
                continue
            if ch == "/" and s[i + 1:i + 2] == "/":
                i = s.find("\n", i)
                i = fin if i < 0 else i
                continue
            if ch == "/" and s[i + 1:i + 2] == "*":
                i = s.find("*/", i)
                i = fin if i < 0 else i + 2
                continue
            if ch in "{[(":
                prof += 1
            elif ch in "}])":
                prof -= 1
            elif ch == "," and prof == 0:
                break
            i += 1
        if clave:
            claves.append(clave)
    return claves, fin


def _trozos_textos(codigo):
    """[(idioma, texto_del_literal, claves_por_texto)] de T = {es:{..},en:{..}}, Object.assign(T.xx, {..}) y T.xx.clave = ..."""
    trozos, sueltas = [], []
    m = re.search(r"\bconst\s+T\s*=\s*\{", codigo)
    if m:
        ini = m.end() - 1
        fin = _salta_llaves(codigo, ini)
        for idi in ("es", "en"):
            mm = re.search(r"(?<![\w.])%s\s*:\s*\{" % idi, codigo[ini + 1:fin])
            if mm:
                a = ini + 1 + mm.end() - 1
                claves, b = _claves_objeto(codigo, a)
                trozos.append((idi, codigo[a:b], claves))
    for mm in re.finditer(r"Object\.assign\(\s*T\.(es|en)\s*,\s*\{", codigo):
        a = mm.end() - 1
        claves, b = _claves_objeto(codigo, a)
        trozos.append((mm.group(1), codigo[a:b], claves))
    for mm in re.finditer(r"(?<![\w.])T\.(es|en)\.([A-Za-z_$][\w$]*)\s*=(?!=)", codigo):
        sueltas.append((mm.group(1), mm.group(2)))
    return trozos, sueltas


SCRIPT_NODE = r"""
const vm = require('vm');
const trozos = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = [];
for (const t of trozos) {
  try {
    const ctx = vm.createContext({});
    const o = vm.runInContext('(' + t + ')', ctx, { timeout: 2000 });
    out.push({ ok: true, claves: Object.keys(o) });
  } catch (e) { out.push({ ok: false, error: String(e).slice(0, 120) }); }
}
process.stdout.write(JSON.stringify(out));
"""


def _verifica_con_node(trozos):
    node = shutil.which("node")
    if not node:
        return {"disponible": False, "nota": "node no está instalado: solo análisis de texto"}
    try:
        p = subprocess.run([node, "-e", SCRIPT_NODE], input=json.dumps([t[1] for t in trozos]), capture_output=True, text=True, timeout=60)
        res = json.loads(p.stdout)
    except Exception as e:
        return {"disponible": True, "error": str(e)[:150]}
    ok = [i for i, r in enumerate(res) if r.get("ok")]
    difieren = [{"trozo": i, "idioma": trozos[i][0], "solo_texto": sorted(set(trozos[i][2]) - set(res[i]["claves"]))[:10],
                 "solo_node": sorted(set(res[i]["claves"]) - set(trozos[i][2]))[:10]}
                for i in ok if set(trozos[i][2]) != set(res[i]["claves"])]
    return {"disponible": True, "trozos_evaluados": len(ok), "trozos_totales": len(res),
            "no_evaluables": [{"trozo": i, "error": r.get("error")} for i, r in enumerate(res) if not r.get("ok")][:5],
            "difieren_del_analisis_de_texto": difieren, "claves_node": {i: res[i]["claves"] for i in ok}}


def claves_traduccion():
    es, en, por_archivo, node_info = set(), set(), {}, {}
    trozos_todos = []
    for arch in ("app.js", "turbo.js"):
        try:
            codigo = open(ruta(arch), encoding="utf-8", errors="replace").read()
        except Exception:
            por_archivo[arch] = "no existe"
            continue
        trozos, sueltas = _trozos_textos(codigo)
        cuenta = {"es": 0, "en": 0}
        for idi, _, claves in trozos:
            (es if idi == "es" else en).update(claves)
            cuenta[idi] += len(claves)
        for idi, k in sueltas:
            (es if idi == "es" else en).add(k)
            cuenta[idi] += 1
        por_archivo[arch] = {"trozos": len(trozos), "asignaciones_sueltas": len(sueltas), "claves_es": cuenta["es"], "claves_en": cuenta["en"]}
        trozos_todos += trozos
    node_info = _verifica_con_node(trozos_todos) if trozos_todos else {}
    # si node pudo evaluar un trozo, sus claves reales completan las del analisis de texto (p. ej. {...otro})
    for i, claves in (node_info.get("claves_node") or {}).items():
        (es if trozos_todos[int(i)][0] == "es" else en).update(claves)
    node_info.pop("claves_node", None)
    solo_es, solo_en = sorted(es - en), sorted(en - es)
    resultado("claves_traduccion", "claves_que_faltan", len(solo_es) + len(solo_en),
              {"claves_es": len(es), "claves_en": len(en), "faltan_en_ingles": solo_es[:300], "faltan_en_espanol": solo_en[:300],
               "por_archivo": por_archivo, "node": node_info,
               "nota": "La web usa el español si falta una clave en inglés (t(k) cae a T.es), así que esas claves se ven en español."},
              ok=not (solo_es or solo_en))
    return 0


# ================================================================== 20. tamano_repo
CARPETAS_TAMANO = ["audios", "img", "guides", "guias", "data"]


def _tam(carpeta):
    tot = 0
    for base, dirs, files in os.walk(carpeta):
        dirs[:] = [d for d in dirs if d != ".git"]
        for n in files:
            try:
                tot += os.path.getsize(os.path.join(base, n))
            except OSError:
                pass
    return tot


def tamano_repo():
    presupuesto = float(os.environ.get("MOTORES_PRESUPUESTO_MB") or 800)
    limite_pages = 1024.0
    partes = {c: _mb(_tam(ruta(c))) for c in CARPETAS_TAMANO}
    total = 0
    for n in os.listdir(_raiz()):
        if n == ".git":
            continue
        p = ruta(n)
        total += _tam(p) if os.path.isdir(p) else os.path.getsize(p)
    total = _mb(total)
    previo = ((leer("data/motores/tamano_repo.json", {}) or {}).get("detalle") or {}).get("historial") or []
    hist = [x for x in previo if x.get("fecha") != str(hoy())] + [{"fecha": str(hoy()), "total_mb": total}]
    hist = sorted(hist, key=lambda x: x["fecha"])[-120:]
    crecimiento, dias = None, None
    if len(hist) >= 2:
        a, b = hist[max(0, len(hist) - 15)], hist[-1]            # ventana de las ultimas 14 jornadas
        d_dias = (date.fromisoformat(b["fecha"]) - date.fromisoformat(a["fecha"])).days
        if d_dias > 0:
            crecimiento = round((b["total_mb"] - a["total_mb"]) / d_dias, 4)
    if crecimiento is not None and crecimiento > 0:
        dias = int((presupuesto - total) / crecimiento) if total < presupuesto else 0
    aviso = None
    if total >= presupuesto:
        aviso = "El repositorio ya supera el presupuesto de %g MB." % presupuesto
    elif dias is not None and dias < 90:
        aviso = "Al ritmo actual (%.2f MB al día) se pasaría del presupuesto en %d días (menos de 90)." % (crecimiento, dias)
    resultado("tamano_repo", "mb_totales", total,
              {"carpetas_mb": partes, "presupuesto_mb": presupuesto, "limite_github_pages_mb": limite_pages,
               "uso_del_presupuesto_pct": round(100.0 * total / presupuesto, 1), "crecimiento_mb_por_dia": crecimiento,
               "dias_hasta_el_limite": dias if dias is not None else "sin crecimiento medido todavía" if crecimiento is None else "no crece",
               "aviso": aviso, "historial": hist}, ok=aviso is None)
    return 0


FUNCIONES_LOTE2 = {"boletin": boletin, "enlazado": enlazado, "huecos": huecos, "revision_tecnica": revision_tecnica, "feed": feed,
                   "pin_diario": pin_diario, "og_idiomas": og_idiomas, "duplicados": duplicados,
                   "claves_traduccion": claves_traduccion, "tamano_repo": tamano_repo}
