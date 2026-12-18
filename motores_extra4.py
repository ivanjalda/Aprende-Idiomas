# -*- coding: utf-8 -*-
"""LinguaTurbo - Motores extra (lote 4): 14 motores mas, reutilizando las utilidades de motores_extra.py, motores_extra2.py y motores_extra3.py.

Uso:  python3 motores_extra.py <motor> [--seco]      (se registran solos en motores_extra.py)

Motores: pdf_gancho, quiz_semanal, palabra_dia_archivo, calendario_contenido, embudo_cta, botones_compartir, schema_completar,
         ortografia, enlaces_externos, cobertura_audio, precios_competencia, imagenes_optimizar, salud_motores, aviso_fallos.

Igual que los lotes anteriores: cada motor guarda data/motores/<nombre>.json con fecha, metrica y detalle.
Todo sale de los archivos del repositorio (lang_*.json, examenes_resumen.json, audios/, img/): no se inventa ningun dato.
Solo usan internet enlaces_externos, precios_competencia y aviso_fallos (y en --seco no usan nada).
Ninguno toca precios, pagos, textos legales ni datos de usuarios.
"""
import hashlib
import html as _html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import date, timedelta
from html import escape as h
from html.parser import HTMLParser
from urllib.parse import quote, urlparse

import motores_extra3 as M3

M, M2 = M3.M, M3.M2
resultado, leer, escribir, guardar_json, hoy, ruta = M.resultado, M.leer, M.escribir, M.guardar_json, M.hoy, M.ruta
WEB, CODIGOS, SLUG_ES = M.WEB, M.CODIGOS, M2.SLUG_ES
_txt, _existe, _nombre, _escribir_si_cambia = M3._txt, M3._existe, M3._nombre, M3._escribir_si_cambia
VERSION_PDF = 1
TITULO_ISSUE = "Motores en peligro (LinguaTurbo)"
REGISTRO_FECHAS = "data/fechas_paginas.json"
AUTOR = {"@type": "Organization", "name": "LinguaTurbo", "url": WEB}


# ------------------------------------------------------------------ utilidades comunes
def _idiomas():
    return M2._idiomas()


def _leer_texto(rel):
    try:
        with open(ruta(rel), encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception:
        return None


def _paginas_contenido():
    """Paginas de contenido: todo lo de guides/ y guias/ (con subcarpetas) y las 15 paginas de idioma de la raiz."""
    out = []
    for base in ("guides", "guias"):
        for r, dirs, files in os.walk(ruta(base)):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            for n in sorted(files):
                if n.endswith(".html"):
                    out.append(os.path.relpath(os.path.join(r, n), M.RAIZ).replace(os.sep, "/"))
    for c in CODIGOS:
        rel = "%s.html" % SLUG_ES.get(c, "")
        if SLUG_ES.get(c) and _existe(rel):
            out.append(rel)
    return out


def _ui_de(texto):
    m = re.search(r"<html[^>]*\blang=\"([a-z]{2})", texto[:600])
    return "en" if m and m.group(1) == "en" else "es"


def _raiz_de(rel):
    n = rel.count("/")
    return "../" * n if n else "./"


def _bloque(marca, contenido):
    return "<!-- %s -->%s<!-- /%s -->" % (marca, contenido, marca)


def _patron_bloque(marca):
    return re.compile(r"\n?<!-- %s -->.*?<!-- /%s -->" % (re.escape(marca), re.escape(marca)), re.S)


def _poner_bloque(texto, marca, contenido):
    """Pone (o sustituye) el bloque marcado justo antes del cierre del contenido. Devuelve el texto nuevo o None si la pagina no tiene <main>."""
    b = _bloque(marca, contenido)
    pat = _patron_bloque(marca)
    if pat.search(texto):
        return pat.sub(lambda m: ("\n" if m.group(0).startswith("\n") else "") + b, texto, count=1)
    for cierre in ("</div></main>", "</main>"):
        i = texto.rfind(cierre)
        if i >= 0:
            return texto[:i] + b + "\n" + texto[i:]
    return None


def _web_de(rel):
    return WEB + (rel[:-len("index.html")] if rel.endswith("/index.html") else rel)


def _lateral4(ui, href, texto):
    return '<div class="card"><h3>📑 %s</h3><p><a href="../../%s">%s</a></p></div>' % ("Guides" if ui == "en" else "Guías", href, h(texto))


# ================================================================== 57. embudo_cta
def _cta(ui, raiz):
    en = ui == "en"
    app = "%s?lang=%s" % (raiz, ui)
    return ('<div class="card" style="border-color:var(--pri)"><h3>%s</h3><p class="muted">%s</p>'
            '<p><a class="btn pri" href="%s#cuenta">%s</a> <a class="btn" href="%s#simulacro">%s</a></p></div>') % (
        "🚀 Start free today" if en else "🚀 Empieza gratis hoy",
        "Create your free account to save your progress and your streak, and measure your level with the free timed test." if en
        else "Crea tu cuenta gratis para guardar tu progreso y tu racha, y mide tu nivel con el test con reloj gratis.",
        app, "Create my free account" if en else "Crear mi cuenta gratis",
        app, "Take the free timed test" if en else "Hacer el test con reloj")


def embudo_cta():
    paginas = _paginas_contenido()
    pat = _patron_bloque("cta")
    antes_ok = despues_ok = 0
    anadidas, actualizadas, sin_estructura = [], [], []
    for rel in paginas:
        t = _leer_texto(rel)
        if t is None:
            continue
        nativo = "#cuenta" in pat.sub("", t) and "#simulacro" in pat.sub("", t)
        if nativo:
            antes_ok += 1
            despues_ok += 1
            continue
        nuevo = _poner_bloque(t, "cta", _cta(_ui_de(t), _raiz_de(rel)))
        if nuevo is None:
            sin_estructura.append(rel)
            continue
        despues_ok += 1
        if nuevo != t:
            (actualizadas if "<!-- cta -->" in t else anadidas).append(rel)
            escribir(rel, nuevo)
    total = len(paginas)

    def pct(n):
        return round(100.0 * n / total, 1) if total else 0.0
    resultado("embudo_cta", "pct_paginas_con_llamada", pct(despues_ok),
              {"paginas": total, "con_llamada_antes": antes_ok, "pct_antes": pct(antes_ok), "con_llamada_despues": despues_ok,
               "bloques_anadidos": len(anadidas), "bloques_actualizados": len(actualizadas), "sin_estructura": sin_estructura[:30], "anadidas_ejemplo": anadidas[:10],
               "regla": "Una página cuenta si enlaza a #cuenta (registro gratis) y a #simulacro (test con reloj). Si falta algo se añade <!-- cta --> ... <!-- /cta --> sin precios."},
              ok=not sin_estructura)
    return 0


# ================================================================== 68. botones_compartir
def _bloque_compartir(ui, url, titulo):
    en = ui == "en"
    u, t = quote(url, safe=""), quote(titulo, safe="")
    enlaces = [("WhatsApp", "https://wa.me/?text=%s%%20%s" % (t, u)),
               ("X", "https://twitter.com/intent/tweet?text=%s&amp;url=%s" % (t, u)),
               ("Facebook", "https://www.facebook.com/sharer/sharer.php?u=%s" % u),
               ("Telegram", "https://t.me/share/url?url=%s&amp;text=%s" % (u, t))]
    botones = " ".join('<a class="btn sm" href="%s" target="_blank" rel="noopener nofollow">%s</a>' % (hr, n) for n, hr in enlaces)
    u_js = url.replace("\\", "").replace("'", "").replace('"', "")
    copiar = ('<button type="button" class="btn sm" onclick="if(navigator.clipboard){navigator.clipboard.writeText(\'%s\');this.textContent=\'✓\'}'
              'else{window.prompt(\'URL\',\'%s\')}">%s</button>') % (u_js, u_js, "Copy link" if en else "Copiar enlace")
    return '<div class="card"><h3>%s</h3><p>%s %s</p></div>' % ("📣 Share this page" if en else "📣 Comparte esta página", botones, copiar)


def _titulo_url_de(rel, t):
    m = re.search(r"<title>(.*?)</title>", t, re.S)
    titulo = _html.unescape(m.group(1)).strip() if m else rel
    m = re.search(r'<link rel="canonical" href="([^"]+)"', t)
    return titulo, (_html.unescape(m.group(1)) if m else _web_de(rel))


def botones_compartir():
    paginas = _paginas_contenido()
    con, nuevas, cambiadas, sin_estructura = 0, 0, 0, []
    for rel in paginas:
        t = _leer_texto(rel)
        if t is None:
            continue
        titulo, url = _titulo_url_de(rel, t)
        nuevo = _poner_bloque(t, "compartir", _bloque_compartir(_ui_de(t), url, titulo))
        if nuevo is None:
            sin_estructura.append(rel)
            continue
        con += 1
        if nuevo != t:
            if "<!-- compartir -->" in t:
                cambiadas += 1
            else:
                nuevas += 1
            escribir(rel, nuevo)
    resultado("botones_compartir", "paginas_con_botones", con,
              {"paginas": len(paginas), "bloques_nuevos": nuevas, "bloques_actualizados": cambiadas, "sin_estructura": sin_estructura[:30],
               "redes": ["WhatsApp", "X", "Facebook", "Telegram", "copiar enlace"],
               "nota": "Solo enlaces de compartir, sin scripts de terceros. El botón de copiar usa una línea propia del navegador."},
              ok=not sin_estructura)
    return 0


# ================================================================== 58. pdf_gancho
_FUENTES_PDF = {}


def _registrar_fuentes_pdf():
    if _FUENTES_PDF:
        return _FUENTES_PDF
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    r, b = M.buscar_fuente("DejaVuSans.ttf"), M.buscar_fuente("DejaVuSans-Bold.ttf")
    if r and b:
        pdfmetrics.registerFont(TTFont("LTSans", r))
        pdfmetrics.registerFont(TTFont("LTSans-Bold", b))
        pdfmetrics.registerFontFamily("LTSans", normal="LTSans", bold="LTSans-Bold", italic="LTSans", boldItalic="LTSans-Bold")
        _FUENTES_PDF.update({"normal": "LTSans", "negrita": "LTSans-Bold", "nombre": "DejaVu Sans"})
    else:
        _FUENTES_PDF.update({"normal": "Helvetica", "negrita": "Helvetica-Bold", "nombre": "Helvetica (sin DejaVu: solo caracteres latinos básicos)"})
    return _FUENTES_PDF


def _glifos_en_fuente(fuente, texto):
    from reportlab.pdfbase import pdfmetrics
    face = getattr(pdfmetrics.getFont(fuente), "face", None)
    if face is not None and hasattr(face, "charToGlyph"):
        return all(ord(ch) in face.charToGlyph or ch in "\n\r\t" for ch in texto)
    return all(ord(ch) < 256 for ch in texto)


_EXTRA_FUENTES = {"hi": [("NotoSansDevanagari-Regular.ttf", 0), ("NotoSansDevanagari-Bold.ttf", 0), ("FreeSerif.ttf", 0), ("Lohit-Devanagari.ttf", 0)],
                  "ar": [("NotoSansArabic-Regular.ttf", 0), ("NotoSansArabic-Bold.ttf", 0), ("DejaVuSans.ttf", 0), ("FreeSerif.ttf", 0)]}


def _fuente_imagen(ImageFont, codigo, texto, tam):
    """Primera fuente instalada que dibuja todos los caracteres (las de imagen_diaria y, para hindi y arabe, alguna mas)."""
    orden = list(M.FUENTES.get(codigo, [])) + _EXTRA_FUENTES.get(codigo, []) + [("DejaVuSans.ttf", 0), ("LiberationSans-Regular.ttf", 0),
                                                                               ("FreeSans.ttf", 0), ("NotoSans-Regular.ttf", 0)]
    for nombre, idx in orden:
        p = M.buscar_fuente(nombre)
        if not p:
            continue
        try:
            f = ImageFont.truetype(p, tam, index=idx)
        except Exception:
            continue
        if not M._tofu(f, texto):
            return f
    return None


def _imagen_texto(tmp, codigo, texto, tam_pt, ancho_max_pt, color=(31, 41, 55)):
    """PNG transparente con el texto (para escrituras que reportlab no dibuja bien: chino, japones, coreano, arabe, hindi).
    Devuelve (ruta, ancho_pt, alto_pt) o None si no hay fuente que lo dibuje."""
    from PIL import Image, ImageDraw, ImageFont, features
    esc = 4
    raqm = features.check("raqm")
    for pt in range(int(tam_pt), 7, -1):
        f = _fuente_imagen(ImageFont, codigo, texto, pt * esc)
        if f is None:
            return None
        kw = {}
        if raqm and codigo == "ar":
            kw = {"direction": "rtl", "language": "ar"}
        elif raqm and codigo == "hi":
            kw = {"language": "hi"}
        try:
            izq, arr, der, aba = f.getbbox(texto, anchor="ls", **kw)
        except Exception:
            return None
        ancho = der - izq + 6
        if ancho / esc <= ancho_max_pt or pt <= 8:
            img = Image.new("RGBA", (max(ancho, 8), max(aba - arr + 8, 8)), (255, 255, 255, 0))
            ImageDraw.Draw(img).text((3 - izq, 4 - arr), texto, font=f, fill=color + (255,), anchor="ls", **kw)
            destino = os.path.join(tmp, "t_%s.png" % hashlib.md5(("%s|%s|%s" % (codigo, texto, pt)).encode("utf-8")).hexdigest()[:16])
            img.save(destino)
            return destino, img.width / esc, img.height / esc
    return None


def _imagen_parrafo(tmp, codigo, texto, tam_pt, ancho_pt, color=(31, 41, 55)):
    """Como _imagen_texto pero con saltos de linea (para significados que mezclan escrituras, p. ej. un parentesis en hindi)."""
    from PIL import Image, ImageDraw, ImageFont
    esc = 4
    f = _fuente_imagen(ImageFont, codigo, texto, int(tam_pt * esc))
    if f is None:
        return None
    lineas, actual = [], ""
    for pal in texto.split():
        prueba = (actual + " " + pal).strip()
        if actual and f.getlength(prueba) > ancho_pt * esc:
            lineas.append(actual)
            actual = pal
        else:
            actual = prueba
    lineas.append(actual)
    paso = int(tam_pt * esc * 1.3)
    img = Image.new("RGBA", (int(ancho_pt * esc), paso * len(lineas) + 8), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lineas):
        d.text((2, paso * (i + 1) - int(paso * 0.25)), l, font=f, fill=color + (255,), anchor="ls")
    destino = os.path.join(tmp, "p_%s.png" % hashlib.md5(("%s|%s" % (codigo, texto)).encode("utf-8")).hexdigest()[:16])
    img.save(destino)
    return destino, img.width / esc, img.height / esc


def _pdf_frases(destino, c, d, ui, frases, info):
    """PDF A4 con logo: 'Las 20 frases que mas se usan en <idioma>' / 'The 20 most used phrases in <Language>'."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    f = _registrar_fuentes_pdf()
    en = ui == "en"
    n = len(frases)
    nombre = d["name"]["en"] if en else d["name"]["es"].lower()
    titulo = ("The %d most used phrases in %s" % (n, nombre)) if en else ("Las %d frases que más se usan en %s" % (n, nombre))
    sub = ("Free guide · phrase, approximate pronunciation and meaning in English" if en
           else "Guía gratis · frase, pronunciación aproximada y significado en español")
    INDIGO, SOFT, INK, MUTED, LINEA = (colors.HexColor("#4f46e5"), colors.HexColor("#eef2ff"), colors.HexColor("#1f2937"),
                                       colors.HexColor("#6b7280"), colors.HexColor("#e5e7eb"))
    st = {"t": ParagraphStyle("t", fontName=f["negrita"], fontSize=19, leading=23, textColor=colors.white, alignment=TA_LEFT),
          "s": ParagraphStyle("s", fontName=f["normal"], fontSize=9.5, leading=13, textColor=colors.HexColor("#c7d2fe")),
          "c": ParagraphStyle("c", fontName=f["normal"], fontSize=10.5, leading=14, textColor=INK),
          "cp": ParagraphStyle("cp", fontName=f["normal"], fontSize=9.5, leading=12, textColor=INK),
          "cb": ParagraphStyle("cb", fontName=f["negrita"], fontSize=12.5, leading=16, textColor=INK),
          "m": ParagraphStyle("m", fontName=f["normal"], fontSize=8.5, leading=12, textColor=MUTED),
          "h": ParagraphStyle("h", fontName=f["negrita"], fontSize=9.5, leading=12, textColor=colors.white)}

    def esc(s):
        return _html.escape(str(s), quote=False)
    tmp = tempfile.mkdtemp(prefix="li-pdf-")
    try:
        def celda_texto(txt, estilo, codigo, ancho_pt, tam):
            """Texto real si la fuente lo dibuja; imagen si no; None si no se puede dibujar."""
            if codigo not in ("zh", "ja", "ko", "ar", "hi") and _glifos_en_fuente(f["normal"], txt):
                return Paragraph(esc(txt), estilo)
            im = _imagen_texto(tmp, codigo, txt, tam, ancho_pt)
            return Image(im[0], width=im[1], height=im[2], hAlign="LEFT") if im else None
        logo = ruta("img", "logo-512.png")
        cab_izq = Image(logo, width=19 * mm, height=19 * mm) if os.path.isfile(logo) else ""
        cab = Table([[cab_izq, [Paragraph(esc(titulo), st["t"]), Spacer(1, 2), Paragraph(esc(sub), st["s"]), Spacer(1, 2),
                                Paragraph("LinguaTurbo · linguaturbo.com", st["s"])]]], colWidths=[25 * mm, 149 * mm])
        cab.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), INDIGO), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
        cabeceras = ["#", "Phrase", "Say it", "Meaning"] if en else ["#", "Frase", "Pronunciación", "Significado"]
        filas = [[Paragraph(esc(x), st["h"]) for x in cabeceras]]
        sin_glifos = []
        for i, p in enumerate(frases, 1):
            w, pron, sig = p["w"], ((p.get("pron_en") if en else None) or p.get("pron") or "").strip(), p["en" if en else "es"]
            if en and p.get("pron_en"):
                pron = re.sub(r"\s*\([^)]*\)\s*$", "", pron)   # en el PDF (1 página) sin la nota larga entre paréntesis
            cw = celda_texto(w, st["cb"], c, (56 if en else 64) * 2.835, 13)
            if cw is None:
                sin_glifos.append(w)
                cw = Paragraph("<i>%s</i>" % esc(pron or "—"), st["m"])
            # en inglés la pronunciación para angloparlantes es más larga: letra algo menor y columna más ancha para que quepa en 1 página
            est_p = st["cp"] if en else st["c"]
            cp = (celda_texto(pron, est_p, "en", (48 if en else 38) * 2.835, 10) or Paragraph(esc(pron), est_p)) if pron else Paragraph("—", st["c"])
            if _glifos_en_fuente(f["normal"], sig):
                cs = Paragraph(esc(sig), st["c"])
            else:                       # el significado trae letras de otra escritura (p. ej. hindi entre parentesis)
                im = _imagen_parrafo(tmp, c, sig, 10, 52 * 2.835)
                cs = Image(im[0], width=im[1], height=im[2], hAlign="LEFT") if im else Paragraph(esc(sig.encode("ascii", "ignore").decode()), st["c"])
            filas.append([Paragraph(str(i), st["m"]), cw, cp, cs])
        anchos = [8 * mm, 60 * mm, 52 * mm, 54 * mm] if en else [8 * mm, 68 * mm, 42 * mm, 56 * mm]
        tabla = Table(filas, colWidths=anchos, repeatRows=1)
        estilos = [("BACKGROUND", (0, 0), (-1, 0), INDIGO), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINEA),
                   ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LEFTPADDING", (0, 0), (-1, -1), 5)]
        estilos += [("BACKGROUND", (0, r), (-1, r), SOFT) for r in range(2, len(filas), 2)]
        tabla.setStyle(TableStyle(estilos))
        url = "https://linguaturbo.com/?lang=%s#cuenta" % ui
        nota = (("Pronunciation is an approximate respelling. All phrases come from LinguaTurbo's free %s course." % nombre) if en
                else ("La pronunciación es una transcripción aproximada. Todas las frases salen del curso gratis de %s de LinguaTurbo." % nombre))
        txt_cta = (("A new phrase every day, the free timed test and 15 languages at <a href=\"%s\" color=\"#4f46e5\">linguaturbo.com</a>" % url) if en
                   else ("Una frase nueva cada día, el test con reloj gratis y 15 idiomas en <a href=\"%s\" color=\"#4f46e5\">linguaturbo.com</a>" % url))
        cta = Table([[[Paragraph("<b>%s</b>" % ("Want more? Create your free account" if en else "¿Quieres más? Crea tu cuenta gratis"), st["c"]),
                       Spacer(1, 2), Paragraph(txt_cta, st["c"])]]], colWidths=[174 * mm])
        cta.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), SOFT), ("BOX", (0, 0), (-1, -1), 0.8, INDIGO),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))

        def pie(canvas, doc):
            canvas.saveState()
            canvas.setFont(f["normal"], 8)
            canvas.setFillColor(MUTED)
            canvas.drawString(18 * mm, 10 * mm, "LinguaTurbo · linguaturbo.com · © Community16 LLC")
            canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
            canvas.linkURL("https://linguaturbo.com/?lang=%s" % ui, (18 * mm, 8 * mm, 90 * mm, 13 * mm), relative=0)
            canvas.restoreState()
        doc = SimpleDocTemplate(destino, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=10 * mm, bottomMargin=16 * mm,
                                title=titulo, author="LinguaTurbo", subject=("Free phrase guide" if en else "Guía gratis de frases"), creator="LinguaTurbo")
        doc.build([cab, Spacer(1, 6), tabla, Spacer(1, 5), Paragraph(esc(nota), st["m"]), Spacer(1, 5), cta], onFirstPage=pie, onLaterPages=pie)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    info["sin_glifos"] = sin_glifos
    return os.path.getsize(destino)


def _huella_pdf(d, ui):
    base = json.dumps([d.get("name"), [{k: p.get(k) for k in (("w", "pron", "pron_en", "en") if ui == "en" else ("w", "pron", "es"))} for p in (d.get("phrases") or [])[:20]], ui, VERSION_PDF],
                      ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(base.encode("utf-8")).hexdigest()[:16]


def _pagina_pdfs(gb, ui, idiomas, info):
    en = ui == "en"
    raiz = "../../"
    app = raiz + ("?lang=en" if en else "?lang=es")
    titulo = "Free PDF: the 20 most used phrases in 14 languages" if en else "PDF gratis: las 20 frases más usadas en 14 idiomas"
    desc = ("Download a free PDF per language with the 20 most used phrases, their approximate pronunciation and meaning. Free with LinguaTurbo." if en
            else "Descarga gratis un PDF por idioma con las 20 frases que más se usan, su pronunciación aproximada y su significado. Gratis con LinguaTurbo.")
    h1 = "Free PDFs: the 20 most used phrases" if en else "PDF gratis: las 20 frases más usadas"
    otro = "es" if en else "en"
    filas = []
    for c in CODIGOS:
        if c not in info:
            continue
        d = idiomas[c]
        celdas = []
        for u in (ui, otro):
            x = info[c].get(u)
            if x:
                etq = ("PDF · English meanings" if u == "en" else "PDF · Spanish meanings") if en else ("PDF · significados en inglés" if u == "en" else "PDF · significados en español")
                celdas.append('<a class="btn %s" href="%s%s" download>%s</a>' % ("sm pri" if u == ui else "sm", raiz, h(x["ruta"]), etq))
        filas.append(("%s %s" % (d.get("flag", ""), h(d["name"]["en"] if en else d["name"]["es"])), " ".join(celdas)))
    cuerpo = '<div class="card"><h2>%s</h2>%s</div>' % ("Download your PDF" if en else "Descarga tu PDF", M3._tabla(filas, ["Language", "PDF"] if en else ["Idioma", "PDF"]))
    cuerpo += '<div class="card" style="border-color:var(--pri)"><h3>%s</h3><p class="muted">%s</p><a class="btn pri" href="%s#cuenta">%s</a></div>' % (
        "Want a new phrase every day?" if en else "¿Quieres una frase nueva cada día?",
        "Create your free account to save your progress, keep your streak and get the daily pill." if en
        else "Crea tu cuenta gratis para guardar tu progreso, mantener tu racha y recibir la píldora diaria.", app, "Create my free account" if en else "Crear mi cuenta gratis")
    cuerpo += M3._botones(ui, None, None, raiz, "index.html", "All pages" if en else "Todas las páginas")
    faqs = [("What is inside each PDF?" if en else "¿Qué trae cada PDF?",
             "The 20 phrases of that language with approximate pronunciation and meaning, taken from the free LinguaTurbo course." if en
             else "Las 20 frases de ese idioma con pronunciación aproximada y significado, sacadas del curso gratis de LinguaTurbo."),
            ("Are the PDFs free?" if en else "¿Los PDF son gratis?", "Yes, they are free to download and share." if en else "Sí, son gratis para descargar y compartir.")]
    carpeta = "guides/free-pdfs" if en else "guias/pdf-gratis"
    rel = carpeta + "/index.html"
    alt = ("guias/pdf-gratis" if en else "guides/free-pdfs") + "/index.html"
    lat = _lateral4(ui, carpeta + "/", "Free PDFs: 20 phrases per language" if en else "PDF gratis: 20 frases por idioma")
    return rel, M3._con_lateral(gb, {ui: lat}, lambda: M3._pagina(gb, ui, rel, titulo, desc, h1, cuerpo, faqs, alt, tipo="CollectionPage"))


def pdf_gancho():
    try:
        import reportlab  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError as e:
        resultado("pdf_gancho", "pdfs", 0, {"error": "falta una librería (%s): pip install reportlab pillow" % e}, ok=False)
        return 0
    gb = M._gb()
    idiomas = {c: d for c, d in _idiomas().items() if d.get("phrases")}
    prev = (leer("data/motores/pdf_gancho.json", {}) or {}).get("detalle", {}) or {}
    huellas_prev = prev.get("huellas") or {}
    huellas, info, regenerados, iguales, errores, sin_glifos = {}, {}, [], 0, {}, {}
    for c, d in idiomas.items():
        info[c] = {}
        for ui in ("es", "en"):
            if c == ui:
                continue            # un PDF cuyo significado esta en el mismo idioma que la frase no aporta nada
            rel = "descargas/pdf/%s-%s.pdf" % (c, ui)
            clave = "%s-%s" % (c, ui)
            hu = _huella_pdf(d, ui)
            huellas[clave] = hu
            frases = [p for p in (d.get("phrases") or [])[:20] if _txt(p.get("w")) and _txt(p.get("en" if ui == "en" else "es"))]
            if not _existe(rel) or huellas_prev.get(clave) != hu:
                os.makedirs(os.path.dirname(ruta(rel)), exist_ok=True)
                extra = {}
                try:
                    _pdf_frases(ruta(rel), c, d, ui, frases, extra)
                    regenerados.append(rel)
                    if extra.get("sin_glifos"):
                        sin_glifos[clave] = extra["sin_glifos"]
                except Exception as e:
                    errores[clave] = str(e)[:200]
                    if os.path.exists(ruta(rel)):
                        os.remove(ruta(rel))
                    huellas[clave] = None
                    continue
            else:
                iguales += 1
            info[c][ui] = {"ruta": rel, "frases": len(frases), "bytes": os.path.getsize(ruta(rel))}
    indices = []
    for ui in ("en", "es"):
        rel, html_ = _pagina_pdfs(gb, ui, idiomas, info)
        if _escribir_si_cambia(rel, html_):
            indices.append(rel)
    en_mapa = M.actualizar_sitemap(["guides/free-pdfs/", "guias/pdf-gratis/"])
    total = sum(len(v) for v in info.values())
    resultado("pdf_gancho", "pdfs", total,
              {"semana": "%d-W%02d" % tuple(hoy().isocalendar()[:2]), "regenerados": regenerados, "sin_cambios": iguales, "huellas": huellas, "pdfs": info,
               "errores": errores, "frases_sin_dibujar_en_pdf": sin_glifos, "fuente_latina": _FUENTES_PDF.get("nombre"),
               "indices": ["guides/free-pdfs/index.html", "guias/pdf-gratis/index.html"], "indices_reescritos": indices, "anadidas_al_sitemap": en_mapa,
               "regla": "Se revisa cada semana (el flujo es diario) y un PDF solo se vuelve a crear si cambian los datos de lang_XX.json o falta el archivo."},
              ok=not errores and total > 0)
    return 0


# ================================================================== 59. quiz_semanal
def _hash(texto):
    return int(hashlib.sha256(texto.encode("utf-8")).hexdigest(), 16)


def _pool(d, ui):
    """Elementos reales de un idioma con su significado en el idioma de la pagina: [(tipo, item, significado)]."""
    clave = "en" if ui == "en" else "es"
    out = []
    for tipo, lista in (("verbo", d.get("verbs") or []), ("frase", d.get("phrases") or [])):
        for x in lista:
            if _txt(x.get("w")) and _txt(x.get(clave)):
                out.append((tipo, x, x[clave].strip()))
    return out


def _compatibles(a, b):
    """Dos significados que no se pueden confundir (ninguno contiene al otro)."""
    a, b = a.lower(), b.lower()
    return a != b and a not in b and b not in a


def _preguntas(semana, idiomas, ui, n=10):
    cods = [c for c in CODIGOS if c not in ("es", "en") and c in idiomas and len(_pool(idiomas[c], ui)) >= 4]
    cods = sorted(cods, key=lambda c: _hash("q" + semana + c))[:n]
    out = []
    for i, c in enumerate(cods):
        pool = _pool(idiomas[c], ui)
        tipo = "verbo" if i % 2 == 0 else "frase"
        propios = [p for p in pool if p[0] == tipo] or pool
        ok = sorted(propios, key=lambda p: _hash("c" + semana + c + p[1]["w"]))[0]
        malas = []
        mismos = [p for p in pool if p[0] == ok[0]]
        otros = [p for p in pool if p[0] != ok[0]]
        for p in sorted(mismos, key=lambda p: _hash("d" + semana + c + p[1]["w"])) + sorted(otros, key=lambda p: _hash("d" + semana + c + p[1]["w"])):
            if p[1]["w"] == ok[1]["w"] or not _compatibles(p[2], ok[2]) or any(not _compatibles(p[2], m[2]) for m in malas):
                continue
            malas.append(p)
            if len(malas) == 3:
                break
        if len(malas) < 3:
            continue
        opciones = sorted([ok] + malas, key=lambda p: _hash("o" + semana + c + p[1]["w"]))
        out.append({"c": c, "tipo": tipo, "w": ok[1]["w"], "pron": (ok[1].get("pron") or "").strip(), "correcta": ok[2],
                    "opciones": [p[2] for p in opciones], "indice": [p[2] for p in opciones].index(ok[2])})
    return out


def _pagina_quiz(gb, ui, semana, preguntas, idiomas, rel, rel_alt, url):
    en = ui == "en"
    raiz = "../../"
    n = len(preguntas)
    titulo = M.ajustar(["Weekly language quiz {s}: {n} questions, {n} languages", "Weekly language quiz {s}: {n} questions", "Language quiz {s}"] if en else
                       ["Test semanal de idiomas {s}: {n} preguntas en {n} idiomas", "Test semanal de idiomas {s}: {n} preguntas", "Test de idiomas {s}"],
                       30, 65, s=semana, n=str(n))
    desc = M.ajustar(["Quiz {s}: test yourself with {n} multiple-choice questions taken from real verbs and phrases of {n} languages. Answers show when you tap. Free with LinguaTurbo.",
                      "Quiz {s}: {n} multiple-choice questions from real verbs and phrases. Tap to see each answer. Free."] if en else
                     ["Test {s}: ponte a prueba con {n} preguntas de opción múltiple sacadas de verbos y frases reales de {n} idiomas. Las respuestas salen al pulsar. Gratis con LinguaTurbo.",
                      "Test {s}: {n} preguntas de opción múltiple con verbos y frases reales. Pulsa para ver cada respuesta. Gratis."], 70, 160, n=str(n), s=semana)
    h1 = ("Weekly quiz %s: %d questions in %d languages" if en else "Test semanal %s: %d preguntas en %d idiomas") % (semana, n, n)
    cuerpo = '<div class="card"><p>%s</p></div>' % (
        "Pick the right meaning for each word or phrase. Tap <b>Show answer</b> to check. The questions change every week." if en
        else "Elige el significado correcto de cada palabra o frase. Pulsa <b>Ver respuesta</b> para comprobarlo. Las preguntas cambian cada semana.")
    for i, q in enumerate(preguntas, 1):
        d = idiomas[q["c"]]
        what = ("What does «%s» mean in %s?" if en else "¿Qué significa «%s» en %s?") % (q["w"], _nombre(d, ui))
        ops = "".join("<li>%s</li>" % h(o) for o in q["opciones"])
        resp = "<p><b>%s) %s</b></p>" % ("ABCD"[q["indice"]], h(q["correcta"]))
        if q["pron"]:
            resp += '<p class="muted">%s: %s</p>' % ("Pronunciation (approximate)" if en else "Pronunciación (aproximada)", h(q["pron"]))
        cuerpo += ('<div class="card"><h3>%d. %s %s</h3><p style="font-size:1.4rem" lang="%s"><b>%s</b></p><ol type="A">%s</ol>'
                   '<details><summary>%s</summary>%s</details></div>') % (i, d.get("flag", ""), h(what), q["c"], h(q["w"]), ops, "Show answer" if en else "Ver respuesta", resp)
    cuerpo += M3._botones(ui, None, None, raiz, "index.html", "All quizzes" if en else "Todos los tests")
    cuerpo += _bloque("compartir", _bloque_compartir(ui, url, titulo))
    faqs = [("Where do the questions come from?" if en else "¿De dónde salen las preguntas?",
             "Every question uses a real verb or phrase from the free LinguaTurbo course; the wrong options are other real meanings from the same language." if en
             else "Cada pregunta usa un verbo o una frase real del curso gratis de LinguaTurbo; las opciones incorrectas son otros significados reales del mismo idioma."),
            ("How often is there a new quiz?" if en else "¿Cada cuánto hay un test nuevo?", "Once a week." if en else "Una vez por semana.")]
    lat = _lateral4(ui, "guides/quiz/" if en else "guias/test/", "Weekly quiz" if en else "Test semanal")
    return M3._con_lateral(gb, {ui: lat}, lambda: M3._pagina(gb, ui, rel, titulo, desc, h1, cuerpo, faqs, rel_alt))


def _lista_quizzes():
    out = []
    for carpeta in ("guides/quiz", "guias/test"):
        d = ruta(carpeta)
        if os.path.isdir(d):
            out += [(m.group(1), carpeta) for m in (re.fullmatch(r"(\d{4}-W\d{2})\.html", n) for n in os.listdir(d)) if m]
    return out


def quiz_semanal():
    gb = M._gb()
    idiomas = _idiomas()
    iso = hoy().isocalendar()
    semana = "%d-W%02d" % (iso[0], iso[1])
    creadas, sin_cambios, problemas = [], 0, []
    preg = {ui: _preguntas(semana, idiomas, ui) for ui in ("en", "es")}
    for ui in ("en", "es"):
        if len(preg[ui]) < 5:
            problemas.append("pocas preguntas en %s: %d" % (ui, len(preg[ui])))
    if not problemas:
        for ui in ("en", "es"):
            rel = ("guides/quiz/%s.html" if ui == "en" else "guias/test/%s.html") % semana
            alt = ("guias/test/%s.html" if ui == "en" else "guides/quiz/%s.html") % semana
            if _escribir_si_cambia(rel, _pagina_quiz(gb, ui, semana, preg[ui], idiomas, rel, alt, WEB + rel)):
                creadas.append(rel)
            else:
                sin_cambios += 1
    semanas = sorted({s for s, _ in _lista_quizzes()}, reverse=True)
    indices = []
    for ui in ("en", "es"):
        en = ui == "en"
        carpeta = "guides/quiz" if en else "guias/test"
        grupos = [(("Weekly quizzes %s" if en else "Tests semanales %s") % a, [("%s.html" % x, ("Quiz %s" if en else "Test %s") % x) for x in semanas if x[:4] == a])
                  for a in sorted({x[:4] for x in semanas}, reverse=True)]
        rel = carpeta + "/index.html"
        alt = ("guias/test" if en else "guides/quiz") + "/index.html"
        titulo = "Weekly language quiz: free multiple-choice tests" if en else "Test semanal de idiomas: preguntas de opción múltiple gratis"
        desc = ("A new free quiz every week with 10 multiple-choice questions from real verbs and phrases of 13 languages. Answers show when you tap." if en
                else "Un test gratis nuevo cada semana con 10 preguntas de opción múltiple sobre verbos y frases reales de 13 idiomas. Las respuestas salen al pulsar.")
        h1 = "Weekly language quiz" if en else "Test semanal de idiomas"
        html_ = M3._con_lateral(gb, {ui: ""}, lambda: M3._indice(gb, ui, rel, titulo, desc, h1, grupos, alt))
        if _escribir_si_cambia(rel, html_):
            indices.append(rel)
    mapa = M.actualizar_sitemap(["guides/quiz/", "guias/test/"] + [("guides/quiz/%s.html" if c == "guides/quiz" else "guias/test/%s.html") % s for s, c in _lista_quizzes()])
    paginas = len(_lista_quizzes())
    resultado("quiz_semanal", "quizzes_publicados", paginas,
              {"semana_de_hoy": semana, "semanas_publicadas": semanas, "creadas_hoy": creadas, "sin_cambios": sin_cambios, "indices_reescritos": indices,
               "preguntas": {ui: len(preg[ui]) for ui in preg}, "idiomas_de_la_semana": [q["c"] for q in preg["en"]], "anadidas_al_sitemap": mapa,
               "problemas": problemas, "regla": "10 preguntas de opción múltiple con verbos y frases reales de 13 idiomas (sin inglés ni español, que son los de la interfaz)."},
              ok=not problemas)
    return 0


# ================================================================== 60. palabra_dia_archivo
PAGINA_DIAS = 30


def _verbo_completo(idiomas, c, w):
    return next((v for v in (idiomas.get(c) or {}).get("verbs") or [] if v.get("w") == w), None)


def _rutas_dia(f, ui):
    return ("guides/word-of-the-day/%s.html" if ui == "en" else "guias/palabra-del-dia/%s.html") % f


def _pagina_palabra(gb, ui, f, c, d, v, frase, previo):
    en = ui == "en"
    raiz = "../../"
    nombre = _nombre(d, ui)
    w = v["w"]
    pron = ((v.get("pron_en") if en else None) or v.get("pron") or "").strip()
    m_en, m_es = v.get("en"), v.get("es")
    titulo = M.ajustar([("Word of the day {f}: {w} in {n}" if en else "Palabra del día {f}: {w} en {n}"),
                        ("Word of the day: {w} in {n}" if en else "Palabra del día: {w} en {n}")], 30, 65, f=str(f), w=w, n=nombre)
    desc = M.ajustar([('Word of the day {f}: "{w}" in {n}. Meaning "{m}", pronunciation ({p}), example and the phrase of the day. Free with LinguaTurbo.' if en
                       else 'Palabra del día {f}: «{w}» en {n}. Significado «{m}», pronunciación ({p}), ejemplo y la frase del día. Gratis con LinguaTurbo.'),
                      ('Word of the day: "{w}" in {n} means "{m}". Pronunciation, example and phrase of the day, free.' if en
                       else 'Palabra del día: «{w}» en {n} significa «{m}». Pronunciación, ejemplo y frase del día, gratis.')],
                     70, 160, f=str(f), w=w, n=nombre, m=(m_en if en else m_es) or "", p=pron or "-")
    h1 = ("Word of the day: %s in %s (%s)" if en else "Palabra del día: %s en %s (%s)") % (w, nombre, f)
    cuerpo = '<div class="card"><h2>%s</h2><p style="font-size:2.2rem;margin:.2em 0"><b lang="%s">%s</b></p>' % ("Word of the day" if en else "Palabra del día", c, h(w))
    if pron:
        cuerpo += '<p class="muted">%s: %s</p>' % ("Pronunciation (approximate)" if en else "Pronunciación (aproximada)", h(pron))
    significados = [("en", "In English" if en else "En inglés", m_en), ("es", "In Spanish" if en else "En español", m_es)]
    if not en:
        significados.reverse()
    for idioma, etiqueta, m in significados:
        if _txt(m) and m.strip() != w and idioma != c:
            cuerpo += "<p><b>%s:</b> %s</p>" % (etiqueta, h(m))
    audio = M.audio_de(c, w)
    if audio:
        cuerpo += '<p><audio controls preload="none" src="%s%s"></audio></p>' % (raiz, h(audio))
    cuerpo += "</div>"
    ej = v.get("ex")
    if _txt(ej):
        tr = v.get("ex_en" if en else "ex_es")
        cuerpo += '<div class="card"><h2>%s</h2><p style="font-size:1.2rem" lang="%s">%s</p>%s' % ("Example" if en else "Ejemplo", c, h(ej), ('<p class="muted">%s</p>' % h(tr)) if _txt(tr) else "")
        a2 = M.audio_de(c, ej)
        if a2:
            cuerpo += '<p><audio controls preload="none" src="%s%s"></audio></p>' % (raiz, h(a2))
        cuerpo += "</div>"
    if frase:
        c2, n_es, n_en, w2, p2, es2, en2 = frase
        cuerpo += '<div class="card"><h2>%s</h2><p style="font-size:1.4rem" lang="%s"><b>%s</b> <span class="muted">(%s)</span></p><p>%s%s</p></div>' % (
            "Phrase of the day" if en else "Frase del día", c2, h(w2), h(n_en if en else n_es.lower()), h(en2 if en else es2), (' <span class="muted">[%s]</span>' % h(p2)) if p2 else "")
    nav = []
    if previo:
        nav.append(("%s.html" % previo["fecha"], ("← Previous word: %s" if en else "← Palabra anterior: %s") % previo["w"]))
    nav.append(("index.html", "Archive of all words" if en else "Archivo de todas las palabras"))
    cuerpo += '<p>%s</p>' % " ".join('<a class="btn" href="%s">%s</a>' % (h(a), h(b)) for a, b in nav)
    cuerpo += M3._botones(ui, c, d, raiz, None)
    cuerpo += _bloque("compartir", _bloque_compartir(ui, WEB + _rutas_dia(f, ui), titulo))
    faqs = [(('What does "%s" mean in %s?' % (w, nombre)) if en else ("¿Qué significa «%s» en %s?" % (w, nombre)),
             ('"%s" is a %s verb that means "%s".' % (w, nombre, m_en)) if en else ("«%s» es un verbo de %s que significa «%s»." % (w, nombre, m_es))),
            ("How often does the word change?" if en else "¿Cada cuánto cambia la palabra?", "Every day." if en else "Cada día.")]
    extra = {"datePublished": str(f), "dateModified": str(f), "author": AUTOR}
    rel, alt = _rutas_dia(f, ui), _rutas_dia(f, "es" if en else "en")
    lat = _lateral4(ui, "guides/word-of-the-day/" if en else "guias/palabra-del-dia/", "Word of the day archive" if en else "Archivo de la palabra del día")
    cuerpo = "<!-- lt-lang:%s -->" % c + cuerpo
    return M3._con_lateral(gb, {ui: lat}, lambda: gb.pagina(ui, rel, titulo, desc, h1, cuerpo, faqs, alterna=alt, tipo="Article", raiz=raiz, extra=extra))


def _indices_palabra(gb, dias):
    """Indices paginados (30 dias por pagina). Devuelve (rutas reescritas, numero de paginas)."""
    escritas = []
    ordenados = sorted(dias, key=lambda x: x["fecha"], reverse=True)
    paginas = [ordenados[i:i + PAGINA_DIAS] for i in range(0, len(ordenados), PAGINA_DIAS)] or [[]]
    idiomas = _idiomas()
    for ui in ("en", "es"):
        en = ui == "en"
        carpeta, otra = ("guides/word-of-the-day", "guias/palabra-del-dia") if en else ("guias/palabra-del-dia", "guides/word-of-the-day")

        def nombre(n, en_=en):
            return "index.html" if n == 1 else (("page-%d.html" if en_ else "pagina-%d.html") % n)
        for k, grupo in enumerate(paginas, 1):
            rel = "%s/%s" % (carpeta, nombre(k))
            alt = "%s/%s" % (otra, nombre(k, not en))
            meses = {}
            for x in grupo:
                fl = (idiomas.get(x["idioma"]) or {}).get("flag", "")
                meses.setdefault(x["fecha"][:7], []).append(("%s.html" % x["fecha"], ("%s · %s %s: %s" % (x["fecha"], fl, x["w"], x.get("en" if en else "es") or "")).strip(" :")))
            grupos = [(("Words of %s" if en else "Palabras de %s") % m, items) for m, items in sorted(meses.items(), reverse=True)]
            nav = []
            if k > 1:
                nav.append((nombre(k - 1), "← Newer words" if en else "← Palabras más recientes"))
            if k < len(paginas):
                nav.append((nombre(k + 1), "Older words →" if en else "Palabras anteriores →"))
            if nav:
                grupos.append((("Pages (%d of %d)" if en else "Páginas (%d de %d)") % (k, len(paginas)), nav))
            titulo = ("Word of the day archive: every daily word" if en else "Archivo de la palabra del día: todas las palabras") + (
                "" if k == 1 else ((" (page %d)" if en else " (página %d)") % k))
            desc = ("Every LinguaTurbo word of the day with its meaning, pronunciation and example, newest first. Free." if en
                    else "Todas las palabras del día de LinguaTurbo con su significado, pronunciación y ejemplo, de la más reciente a la más antigua. Gratis.")
            h1 = "Word of the day archive" if en else "Archivo de la palabra del día"
            html_ = M3._con_lateral(gb, {ui: ""}, lambda: M3._indice(gb, ui, rel, titulo, desc, h1, grupos, alt))
            if _escribir_si_cambia(rel, html_):
                escritas.append(rel)
    return escritas, len(paginas)


def palabra_dia_archivo():
    gb = M._gb()
    idiomas = _idiomas()
    f = hoy()
    prev = (leer("data/motores/palabra_dia_archivo.json", {}) or {}).get("detalle", {}) or {}
    dias = [x for x in prev.get("dias", []) if _existe(_rutas_dia(x["fecha"], "en")) or _existe(_rutas_dia(x["fecha"], "es"))]
    dato = M.contenido_imagen(f)
    creadas, nota = [], None
    if dato:
        c, n_es, n_en, w, pron, es, en = dato
        d = idiomas.get(c)
        v = _verbo_completo(idiomas, c, w) if d else None
        if d and v:
            previo = next((x for x in sorted(dias, key=lambda x: x["fecha"], reverse=True) if x["fecha"] < str(f)), None)
            frase = M2.frase_del_dia(f)
            for ui in ("en", "es"):
                rel = _rutas_dia(f, ui)
                if _escribir_si_cambia(rel, _pagina_palabra(gb, ui, f, c, d, v, frase, previo)):
                    creadas.append(rel)
            dias = [x for x in dias if x["fecha"] != str(f)] + [{"fecha": str(f), "idioma": c, "w": w, "pron": pron, "es": es, "en": en}]
        else:
            nota = "la palabra del día no está en lang_%s.json" % c
    else:
        nota = "no hay palabra del día en los datos"
    dias = sorted(dias, key=lambda x: x["fecha"])
    indices, n_pag = _indices_palabra(gb, dias)
    urls = ["guides/word-of-the-day/", "guias/palabra-del-dia/"] + [_rutas_dia(x["fecha"], ui) for x in dias for ui in ("en", "es")]
    urls += ["guides/word-of-the-day/page-%d.html" % k for k in range(2, n_pag + 1)] + ["guias/palabra-del-dia/pagina-%d.html" % k for k in range(2, n_pag + 1)]
    mapa = M.actualizar_sitemap(urls)
    resultado("palabra_dia_archivo", "dias_archivados", len(dias),
              {"hoy": str(f), "creadas_hoy": creadas, "paginas_de_indice": n_pag, "indices_reescritos": indices, "anadidas_al_sitemap": mapa, "nota": nota,
               "fuente": "la misma que imagen_diaria (verbo del día de hoy.json) y frase_del_dia de pin_diario", "dias": dias}, ok=bool(dias) and nota is None)
    return 0


# ================================================================== 61. calendario_contenido
REDES_ROTACION = ["instagram", "tiktok", "pinterest", "facebook", "x", "instagram", "telegram"]    # lunes ... domingo
PIEZAS_FIJAS = {"instagram": "imagen cuadrada (imagen_diaria)", "tiktok": "vídeo vertical (video_diario) y guion (guion_video)", "pinterest": "pin vertical (pin_diario)",
                "facebook": "publicación del kit con veto de 2 horas (preparar y salir)", "x": "texto corto de publicaciones.json", "telegram": "píldora diaria"}


def calendario_contenido(dias_plan=30):
    for a in sys.argv:
        if a.startswith("--dias="):
            dias_plan = int(a.split("=", 1)[1])
    if M.AQUI not in sys.path:
        sys.path.insert(0, M.AQUI)
    try:
        import motor
    except Exception as e:
        resultado("calendario_contenido", "dias_planificados", 0, {"error": "no se pudo cargar motor.py: %s" % e}, ok=False)
        return 0
    aqui_antes = motor.AQUI
    motor.AQUI = M.RAIZ               # motor.py lee sus datos de su carpeta: aqui, de la misma raiz que los motores
    f0 = hoy()
    plan = []
    try:
        idiomas = _idiomas()
        tecnicas = leer("tecnicas.json", []) or []
        rec = (leer("data/viralidad.json", {}) or {}).get("recomendacion")
        red_fija = rec.get("red") if isinstance(rec, dict) and rec.get("red") in PIEZAS_FIJAS else None
        for i in range(dias_plan):
            f = f0 + timedelta(days=i)
            pildora, palabras = motor.contenido_del_dia(idiomas, tecnicas, f)
            tema = motor.tema_del_dia(f, pildora, palabras, idiomas)
            red = red_fija or REDES_ROTACION[f.weekday()]
            fr, vb = pildora.get("frase") or {}, pildora.get("verbo") or {}
            plan.append({"fecha": str(f), "dia_semana": f.strftime("%A"), "idioma": pildora.get("idioma"), "nombre": pildora.get("nombre"),
                         "frase": {k: fr.get(k) for k in ("w", "pron", "es", "en")}, "verbo": {k: vb.get(k) for k in ("w", "pron", "es", "en")},
                         "tema": tema["tema"], "tema_texto_es": tema["es"][:300], "tema_texto_en": tema["en"][:300],
                         "enlace_es": tema["enlace_es"], "enlace_en": tema["enlace_en"], "red_principal": red, "pieza_principal": PIEZAS_FIJAS.get(red, ""),
                         "tambien_sale": ["píldora (Telegram)", "imagen (imagen_diaria)", "pin (pin_diario)", "vídeo (video_diario)", "podcast (podcast)", "palabra del día (palabra_dia_archivo)"]})
        temas = list(motor.TEMAS)
    finally:
        motor.AQUI = aqui_antes
    guardar_json("data/calendario.json", {"generado": str(f0), "dias_planificados": len(plan), "temas_de_la_semana": temas,
                                          "fuente": "motor.py (contenido_del_dia y tema_del_dia): lo mismo que publicarán preparar, imagen_diaria y podcast",
                                          "red_principal": "la recomendación de data/viralidad.json si ya hay datos; si no, rotación por día de la semana", "dias": plan})
    resultado("calendario_contenido", "dias_planificados", len(plan),
              {"desde": plan[0]["fecha"] if plan else None, "hasta": plan[-1]["fecha"] if plan else None, "archivo": "data/calendario.json",
               "temas": sorted({p["tema"] for p in plan}), "redes": sorted({p["red_principal"] for p in plan}), "idiomas": sorted({p["idioma"] for p in plan if p["idioma"]}),
               "red_segun_viralidad": bool(red_fija)}, ok=bool(plan))
    return 0


# ================================================================== 69. schema_completar
def _huella_pagina(t):
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
    for marca in ("cta", "compartir", "enlazado"):
        t = _patron_bloque(marca).sub("", t)
    return hashlib.sha1(t.encode("utf-8")).hexdigest()[:16]


def _git_fecha(rel, primera):
    """Fecha (AAAA-MM-DD) del primer commit que creo la pagina o del ultimo que la toco; None si no hay git."""
    if not os.path.isdir(ruta(".git")):
        return None
    try:
        if primera:
            r = subprocess.run(["git", "-C", M.RAIZ, "log", "--follow", "--diff-filter=A", "--format=%cs", "--", rel], capture_output=True, text=True, timeout=30)
            lineas = r.stdout.split()
            return lineas[-1] if lineas else None
        r = subprocess.run(["git", "-C", M.RAIZ, "log", "-1", "--format=%cs", "--", rel], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() or None
    except Exception:
        return None


def _es_article(n):
    tipo = n.get("@type") if isinstance(n, dict) else None
    return tipo == "Article" or (isinstance(tipo, list) and "Article" in tipo)


def schema_completar():
    reg = leer(REGISTRO_FECHAS, {}) or {}
    reg_nuevo = dict(reg)
    por_campo = {"author": 0, "datePublished": 0, "dateModified": 0}
    tocadas, articulos, sin_fecha, actualizadas = [], 0, [], 0
    patron = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
    for rel in _paginas_contenido():
        t = _leer_texto(rel)
        if not t or '"Article"' not in t:
            continue
        huella = _huella_pagina(t)
        e = reg.get(rel) or {}
        publicada = e.get("publicada") or _git_fecha(rel, True)
        if e.get("modificada"):
            modificada = e["modificada"] if e.get("huella") == huella else str(hoy())
        else:
            modificada = _git_fecha(rel, False)
        nuevo, hubo_articulo = t, False
        for m in patron.finditer(t):
            try:
                obj = json.loads(m.group(2))
            except Exception:
                continue
            nodos = obj if isinstance(obj, list) else [obj]
            cambiado = False
            for n in nodos:
                if not _es_article(n):
                    continue
                hubo_articulo = True
                articulos += 1
                if "author" not in n:
                    n["author"] = dict(AUTOR)
                    por_campo["author"] += 1
                    cambiado = True
                if not n.get("datePublished") and publicada:
                    n["datePublished"] = publicada
                    por_campo["datePublished"] += 1
                    cambiado = True
                if not n.get("dateModified") and modificada:
                    n["dateModified"] = modificada
                    por_campo["dateModified"] += 1
                    cambiado = True
                elif e.get("modificada") and n.get("dateModified") == e["modificada"] and modificada and modificada != e["modificada"]:
                    n["dateModified"] = modificada            # la pagina cambio desde que pusimos la fecha: se actualiza la que pusimos nosotros
                    actualizadas += 1
                    cambiado = True
                if not (n.get("datePublished") and n.get("dateModified")):
                    sin_fecha.append(rel)
            if cambiado:
                nuevo = nuevo.replace(m.group(0), m.group(1) + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + m.group(3), 1)
        if nuevo != t:
            escribir(rel, nuevo)
            tocadas.append(rel)
        if hubo_articulo and (publicada or modificada):
            reg_nuevo[rel] = {"publicada": publicada, "modificada": modificada, "huella": huella}
    if reg_nuevo != reg:
        guardar_json(REGISTRO_FECHAS, dict(sorted(reg_nuevo.items())))
    total = sum(por_campo.values())
    resultado("schema_completar", "campos_completados", total,
              {"articulos_revisados": articulos, "paginas_modificadas": len(tocadas), "por_campo": por_campo, "fechas_actualizadas": actualizadas,
               "sin_fecha_por_falta_de_git": sorted(set(sin_fecha))[:30], "ejemplos": tocadas[:10], "registro": REGISTRO_FECHAS,
               "regla": "Solo se rellena lo que falta en los JSON-LD Article: author (Organization LinguaTurbo), datePublished (primer commit de la página en git) y dateModified (último commit; después, el día en que cambia el contenido). Course no recibe offers."},
              ok=not sin_fecha)
    return 0


# ================================================================== 62. salud_motores
MOTORES_COLA = ("salud_motores", "aviso_fallos", "resumen")


def _ok_kit(d):
    if "ok" in d:
        return bool(d["ok"])
    if "sin_reparar" in d or "urls_caidas" in d:
        return not (d.get("sin_reparar") or d.get("urls_caidas"))
    return True


def _ok_de(d, nombre):
    return bool(d.get("ok")) if (d.get("motor") or not nombre.startswith("kit:")) else _ok_kit(d)


def _leer_fuente(rel, nombre):
    """(fecha, ok) del resultado actual de un motor o archivo del kit, o None."""
    d = leer(rel)
    f = M._fecha_de(d) if isinstance(d, dict) else None
    return (f, _ok_de(d, nombre)) if f else None


def _historia_git(rel, nombre, limite=14):
    """{fecha: ok} de los ultimos cambios de ese archivo en git (si hay historial)."""
    out = {}
    if not os.path.isdir(ruta(".git")):
        return out
    try:
        r = subprocess.run(["git", "-C", M.RAIZ, "log", "-n", str(limite), "--format=%H", "--", rel], capture_output=True, text=True, timeout=30)
        for hsh in r.stdout.split():
            s = subprocess.run(["git", "-C", M.RAIZ, "show", "%s:%s" % (hsh, rel)], capture_output=True, text=True, timeout=30)
            try:
                d = json.loads(s.stdout)
            except Exception:
                continue
            f = M._fecha_de(d) if isinstance(d, dict) else None
            if f and f not in out:
                out[f] = _ok_de(d, nombre)
    except Exception:
        pass
    return out


def _rachas(hist):
    ok = fallo = 0
    for f in sorted(hist, reverse=True):
        if hist[f]:
            if fallo:
                break
            ok += 1
        else:
            if ok:
                break
            fallo += 1
    return ok, fallo


def salud_motores():
    f = hoy()
    prev = leer("data/motores/salud.json", {}) or {}
    previos = prev.get("motores") or {}
    fuentes = {n: "data/motores/%s.json" % n for n in M.MOTORES if n not in MOTORES_COLA}
    carpeta = ruta("data")
    for n in sorted(os.listdir(carpeta)) if os.path.isdir(carpeta) else []:
        if re.fullmatch(r"kit_[\w-]+\.json", n) and isinstance(leer("data/" + n), dict) and M._fecha_de(leer("data/" + n)):
            fuentes["kit:" + n[4:-5]] = "data/" + n
    motores, bootstrap = {}, 0
    for nombre, rel in fuentes.items():
        ant = previos.get(nombre) or {}
        hist = {k: bool(v) for k, v in (ant.get("historial") or {}).items()}
        if not ant and bootstrap < 80:
            hist.update(_historia_git(rel, nombre))
            bootstrap += 1
        act = _leer_fuente(rel, nombre)
        if act:
            hist[act[0]] = act[1]
        hist = dict(sorted(hist.items())[-30:])
        visto = ant.get("primera_vez_visto") or str(f)
        motivos = []
        if hist:
            ultima = max(hist)
            sin_ejecutar = (f - date.fromisoformat(ultima)).days
            r_ok, r_fallo = _rachas(hist)
            if r_fallo >= 2:
                motivos.append("%d fallos seguidos" % r_fallo)
            if sin_ejecutar >= 2:
                motivos.append("%d días sin ejecutarse (última: %s)" % (sin_ejecutar, ultima))
            estado = "en_peligro" if motivos else ("sano" if hist[ultima] else "con_aviso")
        else:
            ultima, sin_ejecutar, r_ok, r_fallo = None, None, 0, 0
            if (f - date.fromisoformat(visto)).days >= 2:
                motivos.append("sin ningún resultado desde que se vigila (%s)" % visto)
                estado = "en_peligro"
            else:
                estado = "sin_datos"
        motores[nombre] = {"estado": estado, "ultima_ejecucion": ultima, "ok_ultima": hist.get(ultima) if ultima else None, "dias_ok_seguidos": r_ok,
                           "dias_fallo_seguidos": r_fallo, "dias_sin_ejecutar": sin_ejecutar, "motivos": motivos, "primera_vez_visto": visto, "historial": hist}
    peligro = sorted(n for n, m in motores.items() if m["estado"] == "en_peligro")
    sanos = sum(1 for m in motores.values() if m["estado"] == "sano")
    total = len(motores)
    guardar_json("data/motores/salud.json", {"fecha": str(f), "motores_sanos": sanos, "motores_total": total, "en_peligro": peligro,
                                             "regla": "en peligro = 2 fallos seguidos o 2 días sin ejecutarse", "fuera_de_la_vigilancia": list(MOTORES_COLA), "motores": motores})
    resultado("salud_motores", "motores_sanos", sanos,
              {"motores_total": total, "pct_sanos": round(100.0 * sanos / total, 1) if total else 0.0, "en_peligro": peligro,
               "con_aviso": sorted(n for n, m in motores.items() if m["estado"] == "con_aviso"), "sin_datos": sorted(n for n, m in motores.items() if m["estado"] == "sin_datos"),
               "archivo": "data/motores/salud.json", "historial_leido_de_git": bootstrap}, ok=not peligro)
    return 0


# ================================================================== 63. aviso_fallos
def _http_json(metodo, url, token, datos=None):
    cuerpo = json.dumps(datos).encode("utf-8") if datos is not None else None
    req = urllib.request.Request(url, data=cuerpo, method=metodo, headers={
        "Authorization": "Bearer %s" % token, "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "LinguaTurbo-motores", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        txt = r.read().decode("utf-8")
    return json.loads(txt) if txt.strip() else {}


def _cuerpo_issue(motores, peligro, f):
    lineas = ["Estos motores de LinguaTurbo llevan 2 fallos seguidos o 2 días sin ejecutarse (revisado el %s):" % f, ""]
    for n in peligro:
        lineas.append("- `%s`: %s" % (n, "; ".join((motores.get(n) or {}).get("motivos") or ["sin detalle"])))
    lineas += ["", "Detalle por motor en `data/motores/salud.json`. Esta incidencia se actualiza sola y se cierra cuando todo vuelve a estar sano.",
               "<!-- lista:%s -->" % hashlib.sha1(",".join(peligro).encode("utf-8")).hexdigest()[:12]]
    return "\n".join(lineas)


def aviso_fallos():
    salud = leer("data/motores/salud.json", {}) or {}
    peligro = list(salud.get("en_peligro") or [])
    cuerpo = _cuerpo_issue(salud.get("motores") or {}, peligro, hoy()) if peligro else ""
    marca = re.search(r"<!-- lista:(\w+) -->", cuerpo)
    token, repo = os.environ.get("GITHUB_TOKEN") or "", os.environ.get("GITHUB_REPOSITORY") or ""
    real = bool(token and repo) and not M.SECO
    abierta, error = None, None
    if real:
        try:
            lista = _http_json("GET", "https://api.github.com/repos/%s/issues?state=open&per_page=100" % repo, token)
            abierta = next((i for i in lista if i.get("title") == TITULO_ISSUE and "pull_request" not in i), None)
        except Exception as e:
            error, real = "no se pudo leer las incidencias: %s" % str(e)[:150], False
    numero = abierta.get("number") if abierta else None
    if peligro:
        if abierta is None:
            accion = "crear"
        elif marca and ("lista:%s" % marca.group(1)) in (abierta.get("body") or ""):
            accion = "sin_cambios"
        else:
            accion = "actualizar"
    else:
        accion = "cerrar" if abierta else "nada_que_hacer"
    hecho = False
    if real and accion in ("crear", "actualizar", "cerrar"):
        base = "https://api.github.com/repos/%s/issues" % repo
        try:
            if accion == "crear":
                numero = _http_json("POST", base, token, {"title": TITULO_ISSUE, "body": cuerpo}).get("number")
            elif accion == "actualizar":
                _http_json("PATCH", "%s/%s" % (base, numero), token, {"body": cuerpo})
            else:
                _http_json("POST", "%s/%s/comments" % (base, numero), token, {"body": "Todos los motores vuelven a estar sanos (%s). Se cierra la incidencia." % hoy()})
                _http_json("PATCH", "%s/%s" % (base, numero), token, {"state": "closed", "state_reason": "completed"})
            hecho = True
        except Exception as e:
            error = "no se pudo %s la incidencia: %s" % (accion, str(e)[:150])
    if real:
        abiertas = 1 if (accion in ("crear", "actualizar", "sin_cambios") and (hecho or accion == "sin_cambios")) or (error and abierta) else 0
    else:
        abiertas = 1 if peligro else 0               # sin token solo se dice lo que pasaria
    diria = {"crear": "crearía la incidencia «%s» con %d motores en peligro" % (TITULO_ISSUE, len(peligro)),
             "actualizar": "actualizaría la incidencia «%s» (%d motores en peligro)" % (TITULO_ISSUE, len(peligro)),
             "cerrar": "cerraría la incidencia «%s»: todo vuelve a estar sano" % TITULO_ISSUE,
             "sin_cambios": "dejaría tal cual la incidencia «%s»" % TITULO_ISSUE,
             "nada_que_hacer": "no haría nada: no hay motores en peligro ni incidencia abierta"}[accion]
    resultado("aviso_fallos", "incidencias_abiertas", abiertas,
              {"titulo": TITULO_ISSUE, "en_peligro": peligro, "accion": accion, "ejecutada": hecho, "numero": numero, "error": error,
               "modo": "real" if real else ("en seco" if M.SECO else "sin token o sin repositorio: solo informa"),
               "diria": None if hecho else diria, "cuerpo": cuerpo[:1500]},
              ok=error is None)
    return 0


# ================================================================== 64. ortografia
ABREVIATURAS = {"etc", "ej", "vs", "sr", "sra", "dr", "dra", "uu", "ee", "pág", "págs", "núm", "aprox", "tel", "cap", "ud", "uds", "vd", "vds",
                "st", "mr", "mrs", "ms", "jr", "approx", "min", "máx", "mín", "pp", "fig", "cf", "eg", "ie"}


REPETIDAS_VALIDAS = {"no", "si", "sí", "ja", "ha", "bye", "very", "had", "that", "ya", "ay", "tan", "so", "bla", "ta"}


class _TextoVisible(HTMLParser):
    """Texto de p, li, h1-h3, summary y button sin lang propio (lo que escribimos nosotros, no los ejemplos en otros idiomas)."""
    ETIQ = {"p", "li", "h1", "h2", "h3", "summary", "button"}
    OMITIR = ("script", "style", "table", "audio", "code", "pre")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.partes, self._tag, self._saltar, self._buf = [], None, 0, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.OMITIR:
            self._saltar += 1
        if tag in self.ETIQ and self._saltar == 0 and self._buf is None and not a.get("lang"):
            self._buf, self._tag = [], tag
        elif self._buf is not None and a.get("lang"):
            self._buf.append(" ")           # un trozo en otro idioma: no se revisa

    def handle_endtag(self, tag):
        if tag in self.OMITIR and self._saltar:
            self._saltar -= 1
        if self._buf is not None and tag == self._tag:
            self.partes.append("".join(self._buf))
            self._buf, self._tag = None, None

    def handle_data(self, data):
        if self._buf is not None and not self._saltar:
            self._buf.append(data)


def _sin_citas(texto):
    """Quita lo que va entre comillas o « » (frases de otros idiomas) y los enlaces o rutas."""
    t = re.sub(r"«[^»]*»|“[^”]*”|\"[^\"]*\"", "§", texto)
    return re.sub(r"https?://\S+|\S+\.(?:com|html|js|json)\S*|\S*\?\w+=\S*", "§", t)


def _avisos_texto(texto, ui):
    t = _sin_citas(texto)
    out = []
    for m in re.finditer(r"\b([^\W\d_]{2,})\s+\1\b", t, re.I):
        if m.group(1).lower() not in REPETIDAS_VALIDAS:
            out.append(("palabra repetida", t[max(0, m.start() - 15):m.end() + 15].strip()))
            break
    m = re.search(r"\S  +\S", texto.strip())
    if m:
        out.append(("doble espacio", texto.strip()[max(0, m.start() - 20):m.end() + 20]))
    m = re.search(r"[^\s.]\s+[,;:!?](?=\s|$)|[^\s.]\s+\.(?=\s|$)", t)
    if m:
        out.append(("espacio antes de signo", t[max(0, m.start() - 12):m.end() + 6].strip()))
    if ui == "es":
        if t.count("¿") != t.count("?"):
            out.append(("signo ¿ ? sin cerrar", t.strip()[:70]))
        if t.count("¡") != t.count("!"):
            out.append(("signo ¡ ! sin cerrar", t.strip()[:70]))
    for m in re.finditer(r"([^\W\d_]+)\.\s+([a-záéíóúñü])", t):
        pal = m.group(1)
        if pal.lower() in ABREVIATURAS or len(pal) <= 1 or pal.isupper():
            continue
        if re.search(r"\b(?:p\.\s*ej|e\.\s*g|i\.\s*e|a\.\s*m|p\.\s*m)\.", t[max(0, m.start() - 6):m.end()], re.I):
            continue
        out.append(("minúscula tras punto", t[max(0, m.start() - 10):m.end() + 12].strip()))
        break
    return out


def _literales_js(s):
    """Cadenas '...', \"...\" y `...` de un trozo de JavaScript (sin comentarios ni ${...})."""
    out, i, n = [], 0, len(s)
    while i < n:
        ch = s[i]
        if s.startswith("//", i):
            j = s.find("\n", i)
            i = n if j < 0 else j
            continue
        if s.startswith("/*", i):
            j = s.find("*/", i)
            i = n if j < 0 else j + 2
            continue
        if ch in "'\"`":
            j, buf = i + 1, []
            while j < n and s[j] != ch:
                if s[j] == "\\" and j + 1 < n:
                    e = s[j + 1]
                    buf.append({"n": "\n", "t": " "}.get(e, e if e != "u" else "?"))
                    j += 2
                    continue
                if ch == "`" and s.startswith("${", j):
                    prof, j = 1, j + 2
                    while j < n and prof:
                        prof += (s[j] == "{") - (s[j] == "}")
                        j += 1
                    buf.append("{x}")
                    continue
                buf.append(s[j])
                j += 1
            out.append("".join(buf))
            i = j + 1
            continue
        i += 1
    return out


def ortografia():
    avisos, revisados = [], {"textos_js": 0, "paginas": 0, "textos_pagina": 0}
    for arch in ("app.js", "turbo.js"):
        codigo = _leer_texto(arch)
        if not codigo:
            continue
        trozos, _ = M2._trozos_textos(codigo)
        for idi, literal, _claves in trozos:
            for lit in _literales_js(literal):
                if len(lit) < 12 or " " not in lit.strip() or re.fullmatch(r"[\w./#:?=&%-]+", lit.strip()):
                    continue
                revisados["textos_js"] += 1
                for tipo, ej in _avisos_texto(re.sub(r"<[^>]+>", "", lit), idi):
                    avisos.append({"donde": "%s (T.%s)" % (arch, idi), "tipo": tipo, "texto": ej})
    for rel in _paginas_contenido():
        t = _leer_texto(rel)
        if t is None:
            continue
        revisados["paginas"] += 1
        ui = _ui_de(t)
        p = _TextoVisible()
        try:
            p.feed(re.sub(r"<!-- (?:compartir|cta) -->.*?<!-- /(?:compartir|cta) -->", "", t, flags=re.S))
        except Exception:
            continue
        for parte in p.partes:
            parte = re.sub(r"\s+", " ", parte).strip()
            if len(parte) < 12:
                continue
            revisados["textos_pagina"] += 1
            for tipo, ej in _avisos_texto(parte, ui):
                avisos.append({"donde": rel, "tipo": tipo, "texto": ej})
    por_tipo = {}
    for a in avisos:
        por_tipo[a["tipo"]] = por_tipo.get(a["tipo"], 0) + 1
    resultado("ortografia", "avisos", len(avisos),
              {"revisados": revisados, "por_tipo": por_tipo, "lista": avisos[:300], "lista_completa": len(avisos) <= 300,
               "nota": "Solo informa: no cambia ningún texto. Revisa palabras repetidas, dobles espacios, espacio antes de signo, ¿ ¡ sin cerrar (español) y minúscula tras punto."})
    return 0


# ================================================================== 65. enlaces_externos
LIMITE_EXTERNOS = 60


def _urls_externas():
    urls = {}
    for rel in _paginas_contenido() + ["index.html"]:
        t = _leer_texto(rel)
        if not t:
            continue
        t = re.sub(r"<!-- compartir -->.*?<!-- /compartir -->", "", t, flags=re.S)
        for u in re.findall(r"<a\b[^>]*?\shref=[\"'](https?://[^\"'#\s]+)", t):
            u = _html.unescape(u)
            if "linguaturbo.com" not in urlparse(u).netloc:
                urls.setdefault(u, rel)
    ex = leer("examenes_resumen.json", {}) or {}
    for e in ex.get("examenes", []) if isinstance(ex, dict) else []:
        for k in ("url", "fuente"):
            if isinstance(e.get(k), str) and e[k].startswith("http"):
                urls.setdefault(e[k], "examenes_resumen.json")
    for c, d in _idiomas().items():
        for e in d.get("exams") or []:
            if isinstance(e.get("url"), str) and e["url"].startswith("http"):
                urls.setdefault(e["url"], "lang_%s.json" % c)
    return urls


def _comprobar_url(url, timeout=12):
    """(codigo_http o None, error o None). HEAD y, si no lo admiten, GET."""
    ultimo = (None, "sin respuesta")
    for metodo in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=metodo, headers={"User-Agent": M.UA, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, None
        except urllib.error.HTTPError as e:
            ultimo = (e.code, None)
            if metodo == "HEAD" and e.code in (400, 403, 405, 501):
                continue
            return ultimo
        except Exception as e:
            return None, str(getattr(e, "reason", e))[:80]
    return ultimo


def _clase(codigo, error, hay_red):
    if codigo is None:
        return "roto" if (hay_red and error and re.search(r"Name or service|nodename|getaddrinfo|Errno -2|Errno -3|not known", error)) else "sin_red"
    if 200 <= codigo < 400:
        return "ok"
    if codigo in (404, 410) or (500 <= codigo <= 599 and codigo != 503):
        return "roto"
    return "no_comprobable"


def enlaces_externos():
    urls = _urls_externas()
    prev = (leer("data/motores/enlaces_externos.json", {}) or {}).get("detalle", {}) or {}
    estado = {u: e for u, e in (prev.get("estado") or {}).items() if u in urls}
    pendientes = sorted(urls, key=lambda u: (estado.get(u, {}).get("fecha") or "", u))      # primero los nunca revisados y los mas antiguos
    espera = float(os.environ.get("MOTORES_ESPERA", "1.5"))
    revisados, fallos_red, hay_red, nota = 0, 0, False, None
    if M.SECO:
        nota = "en seco: no se hacen peticiones"
    else:
        for u in pendientes[:LIMITE_EXTERNOS]:
            if revisados and espera:
                time.sleep(espera)
            codigo, error = _comprobar_url(u)
            revisados += 1
            if codigo is None and not hay_red:
                fallos_red += 1
                if fallos_red >= 3:
                    nota = "sin red: no se pudo conectar con ninguna de las 3 primeras webs; se conservan los resultados anteriores"
                    break
            else:
                hay_red = hay_red or codigo is not None
                c = _clase(codigo, error, hay_red)
                if c != "sin_red":
                    estado[u] = {"fecha": str(hoy()), "codigo": codigo, "error": error, "clase": c, "pagina": urls[u]}
    rotos = sorted(u for u, e in estado.items() if e.get("clase") == "roto")
    resultado("enlaces_externos", "rotos", len(rotos),
              {"enlaces_externos_totales": len(urls), "con_resultado": len(estado), "revisados_hoy": revisados if hay_red else 0, "limite_por_ejecucion": LIMITE_EXTERNOS,
               "rotos": [{"url": u, "codigo": estado[u].get("codigo"), "error": estado[u].get("error"), "pagina": estado[u].get("pagina")} for u in rotos],
               "no_comprobables": sorted(u for u, e in estado.items() if e.get("clase") == "no_comprobable")[:30], "nota": nota, "estado": estado,
               "regla": "404, 410 y errores 5xx (salvo 503) o un nombre que no existe cuentan como roto; 401, 403, 405, 429 y 503 suelen ser bloqueo a robots y no se cuentan."})
    return 0


# ================================================================== 66. cobertura_audio
def _textos_audio(c):
    d = leer("lang_%s.json" % c)
    if not isinstance(d, dict):
        return {}
    cats = {"verbos": [], "frases": [], "ejemplos": []}
    for x in d.get("verbs", []):
        for cat, clave in (("verbos", "w"), ("ejemplos", "ex")):
            t = str(x.get(clave, "")).strip()
            if t and len(t) <= 200:
                cats[cat].append(t)
    for x in d.get("phrases", []):
        t = str(x.get("w", "")).strip()
        if t and len(t) <= 200:
            cats["frases"].append(t)
        t = str(x.get("ex", "")).strip()
        if t and len(t) <= 200:
            cats["ejemplos"].append(t)
    return {k: list(dict.fromkeys(v)) for k, v in cats.items()}


def cobertura_audio():
    ind = leer("audios/indice.json", {}) or {}
    por_idioma, tot_t, tot_c = {}, 0, 0
    for c in CODIGOS:
        cats = _textos_audio(c)
        if not cats:
            continue
        idx = ind.get(c) or {}
        unicos, det = set(), {}
        for cat, lista in cats.items():
            con = [t for t in lista if t in idx and os.path.isfile(ruta(idx[t]))]
            det[cat] = {"total": len(lista), "con_audio": len(con), "pct": round(100.0 * len(con) / len(lista), 1) if lista else None}
            unicos.update(lista)
        con_u = [t for t in unicos if t in idx and os.path.isfile(ruta(idx[t]))]
        por_idioma[c] = {"total": len(unicos), "con_audio": len(con_u), "faltan": len(unicos) - len(con_u),
                         "pct": round(100.0 * len(con_u) / len(unicos), 1) if unicos else 0.0, "por_tipo": det}
        tot_t += len(unicos)
        tot_c += len(con_u)
    prioridad = sorted((c for c, x in por_idioma.items() if x["faltan"] > 0), key=lambda c: (por_idioma[c]["pct"], -por_idioma[c]["faltan"], c))
    pct = round(100.0 * tot_c / tot_t, 1) if tot_t else 0.0
    guardar_json("data/audio_prioridad.json", {"fecha": str(hoy()), "pct_total": pct, "idiomas": prioridad,
                                                "cobertura": {c: {"pct": x["pct"], "faltan": x["faltan"], "total": x["total"]} for c, x in por_idioma.items()},
                                                "uso": "audio.py crea primero los MP3 de los idiomas de esta lista, empezando por el primero"})
    resultado("cobertura_audio", "pct_total_con_audio", pct,
              {"textos_totales": tot_t, "con_audio": tot_c, "faltan": tot_t - tot_c, "por_idioma": por_idioma, "prioridad": prioridad,
               "archivo_de_prioridad": "data/audio_prioridad.json", "audio_py_la_lee": "orden_idiomas() en audio.py", "menos_cubiertos": prioridad[:3]})
    return 0


# ================================================================== 67. precios_competencia
PAGINAS_PRECIOS = {"Duolingo Super": "https://www.duolingo.com/super", "Babbel": "https://www.babbel.com/prices", "Busuu": "https://www.busuu.com/en/premium"}
PATRON_PRECIO = re.compile(r"(?:US\$|\$|€|£)\s?\d[\d.,]*|\d[\d.,]*\s?(?:€|USD|EUR)|\bper (?:month|year|week)\b|/\s?(?:mo|month|yr|year)\b|\bfree trial\b|\bprueba gratis\b", re.I)


class _TextoPlano(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.t, self._s = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"):
            self._s += 1
        elif tag in ("br", "p", "div", "li", "h1", "h2", "h3", "h4", "tr"):
            self.t.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg") and self._s:
            self._s -= 1

    def handle_data(self, d):
        if not self._s:
            self.t.append(d)


def _lineas_precio(html_):
    p = _TextoPlano()
    try:
        p.feed(html_)
    except Exception:
        pass
    lineas = []
    for linea in "".join(p.t).split("\n"):
        linea = re.sub(r"\s+", " ", linea).strip()
        if 2 < len(linea) < 220 and PATRON_PRECIO.search(linea) and linea not in lineas:
            lineas.append(linea)
    return lineas[:60]


def _descargar_texto(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": M.UA, "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(2_000_000).decode("utf-8", "replace")


def precios_competencia():
    prev = (leer("data/motores/precios_competencia.json", {}) or {}).get("detalle", {}) or {}
    guardado = prev.get("precios") or {}
    f = hoy()
    ultima = prev.get("ultima_lectura")
    toca = not ultima or (f - date.fromisoformat(ultima)).days >= 7
    nuevo, cambios, errores, nota, leyo = dict(guardado), [], {}, None, False
    if M.SECO:
        nota = "en seco: no se hacen peticiones"
    elif not toca:
        nota = "se lee una vez por semana: la última lectura fue el %s" % ultima
    else:
        for nombre, url in PAGINAS_PRECIOS.items():
            try:
                lineas = _lineas_precio(_descargar_texto(url))
            except Exception as e:
                errores[nombre] = str(getattr(e, "reason", e))[:100]
                continue
            leyo = True
            huella = hashlib.sha1("\n".join(lineas).encode("utf-8")).hexdigest()[:12]
            ant = guardado.get(nombre) or {}
            nuevo[nombre] = {"url": url, "fecha": str(f), "huella": huella, "lineas": lineas,
                             "nota": None if lineas else "la página no trae precios en el HTML sin JavaScript: no se puede vigilar su cambio"}
            if ant.get("huella") and lineas and ant.get("lineas") and ant["huella"] != huella:
                cambios.append({"competidor": nombre, "fecha": str(f), "nuevas": [x for x in lineas if x not in ant["lineas"]][:15],
                                "quitadas": [x for x in ant["lineas"] if x not in lineas][:15]})
        if leyo:
            ultima = str(f)
        else:
            nota = "sin red o sin respuesta de las 3 páginas: se conservan los precios guardados"
    historial = (prev.get("historial_de_cambios") or []) + cambios
    for c in cambios:
        print("::notice title=Precios de la competencia::%s ha cambiado su texto de precios (ver data/motores/precios_competencia.json)" % c["competidor"])
    resultado("precios_competencia", "cambios_detectados", len(cambios),
              {"ultima_lectura": ultima, "se_leyo_hoy": leyo, "precios": nuevo, "cambios_hoy": cambios, "historial_de_cambios": historial[-50:],
               "errores": errores, "nota": nota, "paginas": PAGINAS_PRECIOS,
               "aviso": "Es solo para el estudio de precios del dueño: no cambia nada de LinguaTurbo."})
    return 0


# ================================================================== 70. imagenes_optimizar
def _imagenes_propias():
    out = []
    for r, dirs, files in os.walk(M.RAIZ):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in ("__pycache__", "node_modules", "dist", "audios", "data", "descargas", "video"))
        for n in sorted(files):
            if n.lower().endswith((".png", ".jpg", ".jpeg")):
                out.append(os.path.relpath(os.path.join(r, n), M.RAIZ).replace(os.sep, "/"))
    return out


def _es_logo(rel):
    n = os.path.basename(rel).lower()
    return n.startswith(("logo", "favicon", "icon-", "apple-touch"))


def imagenes_optimizar():
    try:
        from PIL import Image
    except ImportError:
        resultado("imagenes_optimizar", "kb_ahorrados", 0, {"error": "falta Pillow (pip install pillow)"}, ok=False)
        return 0
    umbral_kb = 200
    for a in sys.argv:
        if a.startswith("--umbral-kb="):
            umbral_kb = int(a.split("=", 1)[1])
    prev = (leer("data/motores/imagenes_optimizar.json", {}) or {}).get("detalle", {}) or {}
    intentadas = dict(prev.get("intentadas") or {})
    optimizadas, sin_mejora, saltadas, errores = [], [], [], []
    ahorro = grandes = 0
    for rel in _imagenes_propias():
        p = ruta(rel)
        tam = os.path.getsize(p)
        if tam <= umbral_kb * 1024:
            continue
        grandes += 1
        if _es_logo(rel):
            saltadas.append({"imagen": rel, "motivo": "logo original: no se toca"})
            continue
        with open(p, "rb") as fh:
            sha = hashlib.sha1(fh.read()).hexdigest()[:16]
        if intentadas.get(rel) == sha:
            continue
        tmp = p + ".opt.tmp"
        try:
            with Image.open(p) as im:
                im.load()
                formato, dims = im.format, im.size
                kw = {"optimize": True}
                if formato == "PNG":
                    kw["compress_level"] = 9
                    if im.info.get("icc_profile"):
                        kw["icc_profile"] = im.info["icc_profile"]
                    im.save(tmp, "PNG", **kw)
                elif formato == "JPEG":
                    kw.update({"quality": 90, "progressive": True})
                    if im.info.get("exif"):
                        kw["exif"] = im.info["exif"]
                    im.save(tmp, "JPEG", **kw)
                else:
                    saltadas.append({"imagen": rel, "motivo": "formato %s" % formato})
                    continue
                antes = im.convert("RGBA").tobytes() if formato == "PNG" else None
            nuevo = os.path.getsize(tmp)
            with Image.open(tmp) as im2:
                igual = im2.size == dims and (formato != "PNG" or im2.convert("RGBA").tobytes() == antes)
            minimo = 0.03 if formato == "PNG" else 0.10
            if igual and nuevo < tam * (1 - minimo) and tam - nuevo >= 2048:
                os.replace(tmp, p)
                ahorro += tam - nuevo
                optimizadas.append({"imagen": rel, "antes_kb": round(tam / 1024, 1), "despues_kb": round(nuevo / 1024, 1), "formato": formato, "sin_perdida": formato == "PNG"})
                with open(p, "rb") as fh:
                    intentadas[rel] = hashlib.sha1(fh.read()).hexdigest()[:16]
            else:
                sin_mejora.append(rel)
                intentadas[rel] = sha
        except Exception as e:
            errores.append({"imagen": rel, "error": str(e)[:100]})
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    resultado("imagenes_optimizar", "kb_ahorrados", round(ahorro / 1024, 1),
              {"umbral_kb": umbral_kb, "imagenes_sobre_el_umbral": grandes, "optimizadas": optimizadas, "sin_mejora": sin_mejora, "saltadas": saltadas, "errores": errores,
               "intentadas": intentadas, "regla": "PNG sin pérdida (se comprueba que los píxeles son idénticos) y JPG con calidad 90; mismas dimensiones; los logos no se tocan."},
              ok=not errores)
    return 0


# ------------------------------------------------------------------ registro
FUNCIONES_LOTE4 = {"embudo_cta": embudo_cta, "pdf_gancho": pdf_gancho, "quiz_semanal": quiz_semanal, "palabra_dia_archivo": palabra_dia_archivo,
                   "calendario_contenido": calendario_contenido, "schema_completar": schema_completar, "ortografia": ortografia,
                   "enlaces_externos": enlaces_externos, "cobertura_audio": cobertura_audio, "precios_competencia": precios_competencia,
                   "botones_compartir": botones_compartir, "imagenes_optimizar": imagenes_optimizar, "salud_motores": salud_motores, "aviso_fallos": aviso_fallos}
