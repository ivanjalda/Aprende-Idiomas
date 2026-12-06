#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LinguaTurbo Premium - generador de guias PDF descargables.

Lee los JSON del repositorio (lang_XX.json, tecnicas.json y, si existen,
examenes_resumen.json y metodo_cerebro.json) y crea una guia A4 por idioma
y por idioma de interfaz (es / en).  No inventa datos: solo imprime lo que
hay en los JSON.

Uso:
    python3 premium/generar_guias.py [--langs en,fr] [--ui es,en]
                                     [--out premium/dist] [--sample]
                                     [--data <carpeta con los JSON>]
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import traceback
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

from PIL import Image as PILImage, ImageDraw, ImageFont, features  # noqa: E402

from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_CENTER, TA_LEFT  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.lib.fonts import addMapping  # noqa: E402
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate,  # noqa: E402
                                Paragraph, Spacer, Table, TableStyle, Image,
                                PageBreak, NextPageTemplate, KeepTogether,
                                CondPageBreak)
from reportlab.platypus.flowables import HRFlowable  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

LANG_CODES = ["en", "es", "fr", "de", "it", "pt", "zh", "ja", "ko", "ar",
              "ru", "hi", "tr", "nl", "el"]

# ---------------------------------------------------------------- colours
INDIGO = colors.HexColor("#4f46e5")
INDIGO_DARK = colors.HexColor("#3730a3")
INDIGO_SOFT = colors.HexColor("#eef2ff")
TEAL = colors.HexColor("#0ea5a4")
TEAL_SOFT = colors.HexColor("#e6f7f7")
AMBER = colors.HexColor("#f59e0b")
AMBER_SOFT = colors.HexColor("#fff7e6")
INK = colors.HexColor("#1f2937")
MUTED = colors.HexColor("#6b7280")
LINE = colors.HexColor("#e5e7eb")
WHITE = colors.white

FOOTER = "LinguaTurbo · linguaturbo.com · © Community16 LLC"

# ---------------------------------------------------------------- fonts
FONT_DIRS = {
    "fira": "/usr/share/fonts/truetype/google-fonts/ofl/firasans",
    "dejavu": "/usr/share/fonts/truetype/dejavu",
}
FONT_FILES = {
    "Fira": os.path.join(FONT_DIRS["fira"], "FiraSans-Regular.ttf"),
    "Fira-Light": os.path.join(FONT_DIRS["fira"], "FiraSans-Light.ttf"),
    "Fira-SemiBold": os.path.join(FONT_DIRS["fira"], "FiraSans-SemiBold.ttf"),
    "Fira-Bold": os.path.join(FONT_DIRS["fira"], "FiraSans-Bold.ttf"),
    "Fira-Italic": os.path.join(FONT_DIRS["fira"], "FiraSans-Italic.ttf"),
    "Fira-ExtraBold": os.path.join(FONT_DIRS["fira"], "FiraSans-ExtraBold.ttf"),
    "DejaVu": os.path.join(FONT_DIRS["dejavu"], "DejaVuSans.ttf"),
    "DejaVu-Bold": os.path.join(FONT_DIRS["dejavu"], "DejaVuSans-Bold.ttf"),
}
CJK_FILES = {
    # Chino y coreano: WenQuanYi Zen Hei (TrueType, cubre Han + kana + Hangul)
    "CJK": ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 0),
    # Japones: IPAGothic (formas japonesas de los kanji)
    "CJK-JA": ("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf", None),
}
# Escrituras con forma compleja (se dibujan con Pillow + raqm como imagen)
COMPLEX_FONTS = {
    "ar": ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    "hi": ("/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf",
           "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"),
}
FONT_REPORT = {}
WARNINGS = set()
_FONTS_OK = False
_CMAPS = {}


def _cmap(path, idx=0):
    key = (path, idx)
    if key not in _CMAPS:
        try:
            from fontTools.ttLib import TTFont as FT
            _CMAPS[key] = set(FT(path, fontNumber=idx or 0).getBestCmap().keys())
        except Exception:
            _CMAPS[key] = None
    return _CMAPS[key]


def setup_fonts():
    global _FONTS_OK
    if _FONTS_OK:
        return
    for name, path in FONT_FILES.items():
        if not os.path.exists(path):
            raise RuntimeError("Falta la fuente %s (%s)" % (name, path))
        pdfmetrics.registerFont(TTFont(name, path))
    addMapping("Fira", 0, 0, "Fira")
    addMapping("Fira", 1, 0, "Fira-Bold")
    addMapping("Fira", 0, 1, "Fira-Italic")
    addMapping("Fira", 1, 1, "Fira-Bold")
    addMapping("Fira-SemiBold", 0, 0, "Fira-SemiBold")
    addMapping("Fira-SemiBold", 1, 0, "Fira-Bold")
    addMapping("Fira-SemiBold", 0, 1, "Fira-SemiBold")
    addMapping("Fira-SemiBold", 1, 1, "Fira-Bold")
    addMapping("DejaVu", 1, 0, "DejaVu-Bold")
    for name, (path, idx) in CJK_FILES.items():
        if os.path.exists(path):
            if idx is None:
                pdfmetrics.registerFont(TTFont(name, path))
            else:
                pdfmetrics.registerFont(TTFont(name, path, subfontIndex=idx))
            addMapping(name, 1, 0, name)
            addMapping(name, 0, 1, name)
            addMapping(name, 1, 1, name)
    # matplotlib
    for p in (FONT_FILES["Fira"], FONT_FILES["Fira-SemiBold"], FONT_FILES["Fira-Bold"]):
        font_manager.fontManager.addfont(p)
    plt.rcParams["font.family"] = "Fira Sans"
    _FONTS_OK = True


# ---------------------------------------------------------------- scripts
def char_type(ch):
    o = ord(ch)
    if (0x0600 <= o <= 0x06FF or 0x0750 <= o <= 0x077F or 0x08A0 <= o <= 0x08FF
            or 0xFB50 <= o <= 0xFDFF or 0xFE70 <= o <= 0xFEFF):
        return "ar"
    if 0x0900 <= o <= 0x097F or 0xA8E0 <= o <= 0xA8FF or 0x1CD0 <= o <= 0x1CFF:
        return "hi"
    if (0x3000 <= o <= 0x303F or 0x3040 <= o <= 0x30FF or 0x3400 <= o <= 0x4DBF
            or 0x4E00 <= o <= 0x9FFF or 0xAC00 <= o <= 0xD7AF or 0x1100 <= o <= 0x11FF
            or 0x3130 <= o <= 0x318F or 0xFF00 <= o <= 0xFFEF or 0xF900 <= o <= 0xFAFF):
        return "cjk"
    if ch.isspace() or not ch.isalpha():
        return None  # neutro: espacios, signos, cifras
    return "lat"


def split_runs(text):
    types = [char_type(c) for c in text]
    n = len(text)
    out = list(types)
    for i, t in enumerate(types):
        if t is not None:
            continue
        prev = next((types[j] for j in range(i - 1, -1, -1) if types[j] is not None), None)
        nxt = next((types[j] for j in range(i + 1, n) if types[j] is not None), None)
        if prev == nxt and prev in ("ar", "hi", "cjk"):
            out[i] = prev
        elif text[i] in "。、「」『』（）！？：；，．・〜ー" :
            out[i] = "cjk"
        else:
            out[i] = "lat"
    runs = []
    for c, t in zip(text, out):
        if runs and runs[-1][0] == t:
            runs[-1][1] += c
        else:
            runs.append([t, c])
    return runs


def has_cjk(text):
    return any(char_type(c) == "cjk" for c in text)


# ------------------------------------------------- complex scripts as images
class Ctx:
    tmpdir = None
    cjk_font = "CJK"
    toc = []


SCALE = 5  # px por punto -> 360 ppp


def _pil_font(kind, size_pt, bold):
    path = COMPLEX_FONTS[kind][1 if bold else 0]
    if not os.path.exists(path):
        path = COMPLEX_FONTS[kind][0]
    factor = 0.92 if kind == "hi" else 1.0  # el devanagari de Poppins es algo mayor
    return ImageFont.truetype(path, int(round(size_pt * SCALE * factor)),
                              layout_engine=ImageFont.Layout.RAQM)


def complex_image(text, kind, size_pt, color, bold):
    """Dibuja un trozo de texto arabe/devanagari con forma correcta (raqm).
    Devuelve (ruta, ancho_pt, alto_pt, descenso_pt)."""
    font = _pil_font(kind, size_pt, bold)
    direction = "rtl" if kind == "ar" else "ltr"
    lang = "ar" if kind == "ar" else "hi"
    asc, desc = font.getmetrics()
    x0, y0, x1, y1 = font.getbbox(text, anchor="ls", direction=direction, language=lang)
    above = max(asc, -y0) + 2
    below = max(desc, y1) + 2
    left = min(0, x0)
    w = int(max(x1, font.getlength(text, direction=direction, language=lang)) - left) + 4
    h = int(above + below)
    key = hashlib.md5(("%s|%s|%s|%s|%s" % (text, kind, size_pt, color, bold)).encode()).hexdigest()
    path = os.path.join(Ctx.tmpdir, "t_%s.png" % key)
    if not os.path.exists(path):
        img = PILImage.new("RGBA", (w, h), (255, 255, 255, 0))
        d = ImageDraw.Draw(img)
        d.text((2 - left, above), text, font=font, fill=color, anchor="ls",
               direction=direction, language=lang)
        img.save(path)
    return path, w / SCALE, h / SCALE, below / SCALE


def _complex_markup(text, kind, size, color, bold, maxw):
    path, w, h, below = complex_image(text, kind, size, color, bold)
    if maxw and w > maxw:
        words = text.split(" ")
        if len(words) > 1:
            parts, cur = [], ""
            for wd in words:
                cand = (cur + " " + wd).strip()
                if cur and complex_image(cand, kind, size, color, bold)[1] > maxw:
                    parts.append(cur)
                    cur = wd
                else:
                    cur = cand
            if cur:
                parts.append(cur)
            if len(parts) > 1:
                return "<br/>".join(_complex_markup(p, kind, size, color, bold, None)
                                    for p in parts)
        # una sola palabra demasiado larga: se reduce
        f = maxw / w
        return '<img src="%s" width="%.2f" height="%.2f" valign="%.2f"/>' % (
            path, w * f, h * f, -below * f)
    return '<img src="%s" width="%.2f" height="%.2f" valign="%.2f"/>' % (
        path, w, h, -below)


FIRA_CMAP = None
DEJAVU_CMAP = None


def _lat_markup(text):
    """Texto latino/griego/cirilico en Fira Sans; lo que falte, en DejaVu;
    lo que no exista en ninguna (emojis), se omite."""
    global FIRA_CMAP, DEJAVU_CMAP
    if FIRA_CMAP is None:
        FIRA_CMAP = _cmap(FONT_FILES["Fira"]) or set()
        DEJAVU_CMAP = _cmap(FONT_FILES["DejaVu"]) or set()
    out = []
    buf, mode = "", "fira"
    for ch in text:
        o = ord(ch)
        if o in FIRA_CMAP or ch in "\n\t":
            m = "fira"
        elif o in DEJAVU_CMAP:
            m = "dejavu"
        else:
            if o not in (0xFE0F, 0x200D) and not (0x1F1E6 <= o <= 0x1F1FF):
                WARNINGS.add("Carácter omitido (sin fuente): U+%04X" % o)
            continue
        if m != mode and buf:
            out.append(escape(buf) if mode == "fira" else '<font name="DejaVu">%s</font>' % escape(buf))
            buf = ""
        mode = m
        buf += ch
    if buf:
        out.append(escape(buf) if mode == "fira" else '<font name="DejaVu">%s</font>' % escape(buf))
    return "".join(out)


def rich(text, style, maxw=None, bold=None):
    """Convierte un texto (de cualquier escritura) en marcado de Paragraph."""
    if text is None:
        return ""
    text = str(text)
    if bold is None:
        bold = any(k in style.fontName for k in ("Bold", "Semi"))
    color = "#%s" % style.textColor.hexval()[2:]
    parts = []
    for kind, chunk in split_runs(text):
        if kind in ("ar", "hi"):
            parts.append(_complex_markup(chunk, kind, style.fontSize, color, bold, maxw))
        elif kind == "cjk":
            parts.append('<font name="%s">%s</font>' % (Ctx.cjk_font, escape(chunk)))
        else:
            parts.append(_lat_markup(chunk))
    return "".join(parts)


_STYLE_CACHE = {}


def P(text, style, maxw=None, bold=None, raw=False):
    s = style
    if not raw and text is not None and has_cjk(str(text)):
        key = style.name + "_cjk"
        if key not in _STYLE_CACHE:
            _STYLE_CACHE[key] = ParagraphStyle(key, parent=style, wordWrap="CJK")
        s = _STYLE_CACHE[key]
    return Paragraph(text if raw else rich(text, style, maxw, bold), s)


# ---------------------------------------------------------------- styles
def make_styles():
    st = {}
    st["body"] = ParagraphStyle("body", fontName="Fira", fontSize=9.6, leading=13.6,
                                textColor=INK, autoLeading="max")
    st["small"] = ParagraphStyle("small", parent=st["body"], fontSize=8.4, leading=11.4)
    st["muted"] = ParagraphStyle("muted", parent=st["small"], textColor=MUTED)
    st["cell"] = ParagraphStyle("cell", parent=st["body"], fontSize=8.6, leading=11.6)
    st["cellb"] = ParagraphStyle("cellb", parent=st["cell"], fontName="Fira-SemiBold",
                                 textColor=INDIGO_DARK, fontSize=9.6, leading=12.6)
    st["cellm"] = ParagraphStyle("cellm", parent=st["cell"], textColor=TEAL,
                                 fontName="Fira-Italic")
    st["th"] = ParagraphStyle("th", parent=st["cell"], fontName="Fira-SemiBold",
                              textColor=WHITE, fontSize=8.4)
    st["h1"] = ParagraphStyle("h1", fontName="Fira-Bold", fontSize=20, leading=25,
                              textColor=INDIGO, spaceAfter=2, autoLeading="max")
    st["eyebrow"] = ParagraphStyle("eyebrow", fontName="Fira-SemiBold", fontSize=8,
                                   leading=10, textColor=TEAL)
    st["h2"] = ParagraphStyle("h2", fontName="Fira-SemiBold", fontSize=12.5, leading=16,
                              textColor=INDIGO_DARK, spaceBefore=6, spaceAfter=3,
                              autoLeading="max")
    st["h3"] = ParagraphStyle("h3", fontName="Fira-SemiBold", fontSize=10.5, leading=14,
                              textColor=INK, autoLeading="max")
    st["big"] = ParagraphStyle("big", fontName="Fira-Bold", fontSize=19, leading=23,
                               textColor=INDIGO, alignment=TA_LEFT, autoLeading="max")
    st["biglabel"] = ParagraphStyle("biglabel", fontName="Fira", fontSize=8,
                                    leading=10, textColor=MUTED)
    st["num"] = ParagraphStyle("num", fontName="Fira-SemiBold", fontSize=12, leading=16,
                               textColor=INDIGO_DARK, alignment=TA_CENTER, autoLeading="max")
    st["numi"] = ParagraphStyle("numi", fontName="Fira-Bold", fontSize=8, leading=10,
                                textColor=AMBER, alignment=TA_CENTER)
    return st


# ---------------------------------------------------------------- texts
T = {
    "es": {
        "guide": "Guía de {n}", "premium": "Guía Premium descargable",
        "profile": "Tu perfil del idioma", "sec_profile": "Perfil",
        "speakers": "Hablantes (millones, aprox.)", "script": "Escritura",
        "difficulty": "Dificultad", "fsi": "Horas FSI",
        "fsi_note": "Horas de estudio estimadas por el FSI (Foreign Service Institute, EE. UU.).",
        "fsi_none": "Sin dato FSI", "countries": "Dónde se habla",
        "chart": "Dificultad comparada con los otros 14 idiomas (1 = más fácil · 5 = más difícil)",
        "verbs": "Verbos clave", "verb": "Verbo", "pron": "Pronunciación",
        "meaning": "Significado", "example": "Ejemplo",
        "phrases": "Frases esenciales", "phrase": "Frase",
        "patterns": "Estructuras útiles", "numbers": "Números del 1 al 10",
        "ff": "Falsos amigos", "ff_word": "Palabra", "ff_looks": "Parece (en español)",
        "ff_real": "Significa de verdad", "tips": "Consejos",
        "plans": "Tu plan: 30, 90 o 180 días",
        "plan_r": "Rápido · 30 días", "plan_m": "Medio · 90 días",
        "plan_l": "Tranquilo · 180 días (6 meses)",
        "exams": "Exámenes oficiales", "exam": "Examen", "body": "Organismo",
        "levels": "Niveles", "region": "Zona", "desc": "Para qué sirve",
        "exsum": "Resumen del examen", "weights": "Peso oficial de cada parte",
        "part": "Parte", "weight": "Peso", "minutes": "Min.", "tasks": "Tareas",
        "duration": "Duración", "score": "Puntuación", "advice": "Consejos",
        "errors": "Errores frecuentes", "plan4": "Plan de 4 semanas",
        "think": "Piensa en {n}", "per_day": "min/día", "why": "Por qué funciona",
        "plan30brain": "Plan de 30 días para pensar en el idioma",
        "tech": "Técnicas de estudio", "science": "La ciencia",
        "tracker": "Registro de estudio de 30 días",
        "tracker_sub": "Imprime esta página y marca cada día. La constancia gana a la intensidad.",
        "day": "Día", "date": "Fecha", "task": "Reto del día", "min": "Minutos",
        "words": "Palabras", "listen": "Escucha", "speak": "Habla", "done": "Hecho",
        "sample": "Muestra gratuita / Free sample",
        "regions": {"INT": "Internacional", "ES": "España", "US": "EE. UU."},
        "level": "Nivel", "contents": "Contenido",
    },
    "en": {
        "guide": "{n} guide", "premium": "Premium downloadable guide",
        "profile": "Your profile of the language", "sec_profile": "Profile",
        "speakers": "Speakers (millions, approx.)", "script": "Script",
        "difficulty": "Difficulty", "fsi": "FSI hours",
        "fsi_note": "Study hours estimated by the FSI (Foreign Service Institute, USA).",
        "fsi_none": "No FSI figure", "countries": "Where it is spoken",
        "chart": "Difficulty compared with the other 14 languages (1 = easiest · 5 = hardest)",
        "verbs": "Key verbs", "verb": "Verb", "pron": "Pronunciation",
        "meaning": "Meaning", "example": "Example",
        "phrases": "Essential phrases", "phrase": "Phrase",
        "patterns": "Useful patterns", "numbers": "Numbers 1 to 10",
        "ff": "False friends", "ff_word": "Word", "ff_looks": "Looks like (in Spanish)",
        "ff_real": "Actually means", "tips": "Tips",
        "plans": "Your plan: 30, 90 or 180 days",
        "plan_r": "Fast · 30 days", "plan_m": "Medium · 90 days",
        "plan_l": "Relaxed · 180 days (6 months)",
        "exams": "Official exams", "exam": "Exam", "body": "Awarding body",
        "levels": "Levels", "region": "Region", "desc": "What it is for",
        "exsum": "Exam summary", "weights": "Official weight of each part",
        "part": "Part", "weight": "Weight", "minutes": "Min.", "tasks": "Tasks",
        "duration": "Duration", "score": "Scoring", "advice": "Tips",
        "errors": "Common mistakes", "plan4": "4-week plan",
        "think": "Think in {n}", "per_day": "min/day", "why": "Why it works",
        "plan30brain": "30-day plan to think in the language",
        "tech": "Study techniques", "science": "The science",
        "tracker": "30-day study tracker",
        "tracker_sub": "Print this page and tick every day. Consistency beats intensity.",
        "day": "Day", "date": "Date", "task": "Challenge of the day", "min": "Minutes",
        "words": "Words", "listen": "Listening", "speak": "Speaking", "done": "Done",
        "sample": "Muestra gratuita / Free sample",
        "regions": {"INT": "International", "ES": "Spain", "US": "USA"},
        "level": "Level", "contents": "Contents",
    },
}


def fmt_num(v, ui):
    s = "{:,}".format(v)
    return s.replace(",", ".") if ui == "es" else s


def lname(lang, ui):
    n = lang["name"][ui]
    return n.lower() if ui == "es" else n


# ---------------------------------------------------------------- data
def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_all(data_dir):
    langs = {}
    for c in LANG_CODES:
        p = os.path.join(data_dir, "lang_%s.json" % c)
        if os.path.exists(p):
            langs[c] = load_json(p)
    extra = {}
    for name in ("tecnicas", "examenes_resumen", "metodo_cerebro"):
        p = os.path.join(data_dir, name + ".json")
        extra[name] = load_json(p) if os.path.exists(p) else None
    return langs, extra


# ---------------------------------------------------------------- chart
def difficulty_chart(langs, code, ui, path):
    items = [(l["name"][ui], l.get("difficulty"), c) for c, l in langs.items()
             if isinstance(l.get("difficulty"), (int, float))]
    items.sort(key=lambda x: (x[1], x[0]))
    names = [i[0] for i in items]
    vals = [i[1] for i in items]
    cols = ["#4f46e5" if i[2] == code else "#b9e6e5" for i in items]
    fig, ax = plt.subplots(figsize=(6.8, 4.3), dpi=220)
    bars = ax.barh(names, vals, color=cols, height=0.66, zorder=3)
    for b, i in zip(bars, items):
        ax.text(b.get_width() + 0.06, b.get_y() + b.get_height() / 2, "%g" % i[1],
                va="center", fontsize=8.5,
                color="#4f46e5" if i[2] == code else "#6b7280",
                fontweight="bold" if i[2] == code else "normal")
    for lbl, i in zip(ax.get_yticklabels(), items):
        if i[2] == code:
            lbl.set_color("#4f46e5")
            lbl.set_fontweight("bold")
    ax.set_xlim(0, 5.5)
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.tick_params(axis="y", labelsize=9, length=0, colors="#374151")
    ax.tick_params(axis="x", labelsize=8, colors="#6b7280")
    ax.grid(axis="x", color="#e5e7eb", zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#d1d5db")
    fig.tight_layout()
    fig.savefig(path, transparent=False, facecolor="white")
    plt.close(fig)


def weights_chart(parts, ui, path):
    labels = [p["nombre"][ui] if isinstance(p.get("nombre"), dict) else str(p.get("nombre"))
              for p in parts]
    vals = [float(p["peso"]) for p in parts]
    palette = ["#4f46e5", "#0ea5a4", "#f59e0b", "#818cf8", "#5eead4", "#fcd34d", "#6366f1"]
    fig, ax = plt.subplots(figsize=(4.2, 3.2), dpi=220)
    wedges, _t, autot = ax.pie(vals, colors=palette[:len(vals)], startangle=90,
                               counterclock=False, autopct="%1.0f%%", pctdistance=0.78,
                               wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2),
                               textprops=dict(fontsize=8.5, color="white", fontweight="bold"))
    ax.legend(wedges, labels, loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False,
              fontsize=8.5)
    ax.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- helpers
PAGE_W, PAGE_H = A4
MARGIN_X = 18 * mm
CONTENT_W = PAGE_W - 2 * MARGIN_X


def section_title(st, eyebrow, title, toc=None):
    Ctx.toc.append(toc or title)
    return [P(eyebrow.upper(), st["eyebrow"]), P(title, st["h1"]),
            HRFlowable(width=38, thickness=3, color=AMBER, spaceBefore=1, spaceAfter=9,
                       hAlign="LEFT")]


def data_table(rows, widths, st, header=True, zebra=True):
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
    ]
    if header:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), INDIGO),
                 ("TOPPADDING", (0, 0), (-1, 0), 6), ("BOTTOMPADDING", (0, 0), (-1, 0), 6)]
    if zebra:
        start = 1 if header else 0
        for r in range(start, len(rows)):
            if (r - start) % 2 == 1:
                cmds.append(("BACKGROUND", (0, r), (-1, r), INDIGO_SOFT))
    t.setStyle(TableStyle(cmds))
    return t


def card(flowables, width, bg=INDIGO_SOFT, accent=INDIGO, pad=9):
    t = Table([[flowables]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.2, accent),
        ("LEFTPADDING", (0, 0), (-1, -1), pad + 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), pad),
        ("TOPPADDING", (0, 0), (-1, -1), pad - 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def bullets(items, st, style="body", color=TEAL, maxw=None):
    out = []
    bstyle = ParagraphStyle("bul_" + style, parent=st[style], leftIndent=11, firstLineIndent=-11, bulletIndent=0,
                            spaceAfter=2.5)
    for it in items:
        p = P(it, bstyle, maxw)
        p.bulletText = None
        out.append(Paragraph('<font color="#%s">•</font>&nbsp;&nbsp;%s' %
                             (color.hexval()[2:], p.text), p.style))
    return out


# ---------------------------------------------------------------- pages
def build_story(code, ui, langs, extra, st, tmp):
    lang = langs[code]
    t = T[ui]
    name = lname(lang, ui)
    story = [NextPageTemplate("content"), PageBreak()]

    # ---- Perfil
    story += section_title(st, t["sec_profile"], t["profile"])
    fsi = lang.get("fsi_hours")
    diff = lang.get("difficulty")
    sp = lang.get("speakers_millions")
    kw = (CONTENT_W - 3 * 6) / 4.0

    def stat(value, label, accent):
        return card([P(value, st["big"], kw - 22), Spacer(1, 2), P(label, st["biglabel"], kw - 22)],
                    kw - 0.1,
                    bg=colors.HexColor("#f9fafb"), accent=accent, pad=8)

    sp_txt = fmt_num(sp, ui) if isinstance(sp, (int, float)) else "—"
    stats = [stat(sp_txt, t["speakers"], INDIGO),
             stat("%s / 5" % diff if diff is not None else "—", t["difficulty"], AMBER),
             stat(fmt_num(fsi, ui) if fsi else "—",
                  t["fsi"] if fsi else t["fsi_none"], TEAL),
             stat(lang.get("native", ""), lang["name"][ui], INDIGO_DARK)]
    row = Table([stats], colWidths=[kw + 6] * 3 + [kw])
    row.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                             ("RIGHTPADDING", (-1, 0), (-1, 0), 0),
                             ("TOPPADDING", (0, 0), (-1, -1), 0),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                             ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story += [row, Spacer(1, 10)]
    if lang.get("intro", {}).get(ui):
        story += [P(lang["intro"][ui], st["body"], CONTENT_W), Spacer(1, 8)]
    info = []
    if lang.get("script", {}).get(ui):
        info.append([P(t["script"], st["cellb"]), P(lang["script"][ui], st["cell"], CONTENT_W - 130)])
    if lang.get("countries", {}).get(ui):
        info.append([P(t["countries"], st["cellb"]),
                     P(", ".join(lang["countries"][ui]), st["cell"], CONTENT_W - 130)])
    if fsi:
        info.append([P(t["fsi"], st["cellb"]), P(t["fsi_note"], st["cell"])])
    if info:
        story += [data_table(info, [118, CONTENT_W - 118], st, header=False, zebra=True),
                  Spacer(1, 10)]
    chart = os.path.join(tmp, "diff_%s_%s.png" % (code, ui))
    difficulty_chart(langs, code, ui, chart)
    story += [P(t["chart"], st["h3"]), Spacer(1, 4),
              Image(chart, width=CONTENT_W * 0.92, height=CONTENT_W * 0.92 * 4.3 / 6.8)]

    # ---- Verbos
    if lang.get("verbs"):
        story += [PageBreak()] + section_title(st, name, t["verbs"])
        w = [78, 70, 112, CONTENT_W - 260]
        rows = [[P(t["verb"], st["th"]), P(t["pron"], st["th"]), P(t["meaning"], st["th"]),
                 P(t["example"], st["th"])]]
        for v in lang["verbs"]:
            ex = [P(v.get("ex", ""), st["cell"], w[3] - 12)]
            tr = v.get("ex_" + ui)
            if tr:
                ex.append(P(tr, st["muted"], w[3] - 12))
            rows.append([P(v.get("w", ""), st["cellb"], w[0] - 12), P(v.get("pron", ""), st["cellm"]),
                         P(v.get(ui, ""), st["cell"]), ex])
        story.append(data_table(rows, w, st))

    # ---- Frases
    if lang.get("phrases"):
        story += [PageBreak()] + section_title(st, name, t["phrases"])
        w = [CONTENT_W * 0.36, CONTENT_W * 0.28, CONTENT_W * 0.36]
        rows = [[P(t["phrase"], st["th"]), P(t["pron"], st["th"]), P(t["meaning"], st["th"])]]
        for ph in lang["phrases"]:
            rows.append([P(ph.get("w", ""), st["cellb"], w[0] - 12), P(ph.get("pron", ""), st["cellm"]),
                         P(ph.get(ui, ""), st["cell"])])
        story.append(data_table(rows, w, st))

    # ---- Estructuras + números
    if lang.get("patterns"):
        story += [PageBreak()] + section_title(st, name, t["patterns"])
        for pt in lang["patterns"]:
            inner = [P(pt.get("pattern", ""), st["h3"], CONTENT_W - 30)]
            if pt.get(ui):
                inner.append(P(pt[ui], st["body"], CONTENT_W - 30))
            if pt.get("ex"):
                inner += [Spacer(1, 2), P(pt["ex"], ParagraphStyle(
                    "ex", parent=st["body"], textColor=TEAL, fontName="Fira-Italic"), CONTENT_W - 30)]
            story += [KeepTogether(card(inner, CONTENT_W)), Spacer(1, 6)]
    if lang.get("numbers"):
        block = [Spacer(1, 6), P(t["numbers"], st["h2"]), Spacer(1, 4)]
        nums = lang["numbers"]
        cw = CONTENT_W / 5.0
        cells = []
        for i, n in enumerate(nums):
            n = str(n)
            cell = [P(str(i + 1), st["numi"])]
            m = re.match(r"^(.*?)\s*(\(.*\))\s*$", n)
            if m and m.group(1):
                cell += [P(m.group(1), st["num"], cw - 14),
                         P(m.group(2), ParagraphStyle("numr", parent=st["num"], fontSize=8.5,
                                                      leading=11, textColor=TEAL,
                                                      fontName="Fira"), cw - 14)]
            else:
                cell.append(P(n, st["num"], cw - 14))
            cells.append(cell)
        rows = [cells[i:i + 5] for i in range(0, len(cells), 5)]
        if rows and len(rows[-1]) < 5:
            rows[-1] += [""] * (5 - len(rows[-1]))
        nt = Table(rows, colWidths=[cw] * 5)
        nt.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("INNERGRID", (0, 0), (-1, -1), 0.6, LINE),
            ("BACKGROUND", (0, 0), (-1, -1), TEAL_SOFT), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
        block.append(nt)
        story.append(KeepTogether(block))

    # ---- Falsos amigos + consejos
    if lang.get("false_friends"):
        story += [PageBreak()] + section_title(st, name, t["ff"])
        w = [CONTENT_W * 0.28, CONTENT_W * 0.3, CONTENT_W * 0.42]
        rows = [[P(t["ff_word"], st["th"]), P(t["ff_looks"], st["th"]), P(t["ff_real"], st["th"])]]
        for f in lang["false_friends"]:
            rows.append([P(f.get("w", ""), st["cellb"], w[0] - 12),
                         P(f.get("looks_like_es", ""), st["cell"], w[1] - 12),
                         P(f.get("real_" + ui, ""), st["cell"], w[2] - 12)])
        story.append(data_table(rows, w, st))
    if lang.get("tips"):
        story += [Spacer(1, 12), P(t["tips"], st["h2"]), Spacer(1, 2)]
        tips = [x.get(ui, "") for x in lang["tips"] if x.get(ui)]
        story.append(card(bullets(tips, st, maxw=CONTENT_W - 40), CONTENT_W,
                          bg=AMBER_SOFT, accent=AMBER))

    # ---- Planes
    plans = lang.get("plans") or {}
    if plans:
        story += [PageBreak()] + section_title(st, name, t["plans"])
        for key, lab, acc in (("rapido", t["plan_r"], AMBER), ("medio", t["plan_m"], TEAL),
                              ("lento", t["plan_l"], INDIGO)):
            txt = (plans.get(key) or {}).get(ui)
            if not txt:
                continue
            title = ParagraphStyle("pt_" + key, parent=st["h2"], textColor=acc, spaceBefore=0)
            story += [KeepTogether(card([P(lab, title), P(txt, st["body"], CONTENT_W - 30)],
                                        CONTENT_W, bg=colors.HexColor("#f9fafb"), accent=acc,
                                        pad=12)), Spacer(1, 9)]

    # ---- Exámenes oficiales
    if lang.get("exams"):
        story += [PageBreak()] + section_title(st, name, t["exams"])
        w = [CONTENT_W * 0.25, CONTENT_W * 0.2, CONTENT_W * 0.14, CONTENT_W * 0.41]
        rows = [[P(t["exam"], st["th"]), P(t["body"], st["th"]), P(t["levels"], st["th"]),
                 P(t["desc"], st["th"])]]
        for e in lang["exams"]:
            reg = e.get("region")
            reg_txt = t["regions"].get(reg, reg) if reg else ""
            name_cell = [P(e.get("name", ""), st["cellb"], w[0] - 12)]
            if reg_txt:
                name_cell.append(P(reg_txt, ParagraphStyle("rg", parent=st["small"],
                                                           textColor=AMBER, fontName="Fira-SemiBold")))
            desc = [P(e.get(ui, ""), st["cell"], w[3] - 12)]
            if e.get("url"):
                u = escape(e["url"])
                desc.append(Paragraph('<a href="%s" color="#0ea5a4">%s</a>' %
                                      (u, u.replace("https://", "").replace("http://", "")),
                                      st["small"]))
            rows.append([name_cell, P(e.get("body", ""), st["small"], w[1] - 12),
                         P(e.get("levels", ""), st["small"], w[2] - 12), desc])
        story.append(data_table(rows, w, st))

    # ---- Resumen de examen (opcional)
    exr = (extra.get("examenes_resumen") or {}).get("examenes") or []
    for ex in [e for e in exr if e.get("idioma") == code]:
        story += [PageBreak()] + section_title(st, t["exsum"], ex.get("nombre", ""),
                                                  toc="%s: %s" % (t["exsum"], ex.get("nombre") or ex.get("id") or ""))
        meta = []
        if ex.get("organismo"):
            meta.append(ex["organismo"])
        if ex.get("nivel"):
            meta.append("%s: %s" % (t["level"], ex["nivel"]))
        if ex.get("duracion_min"):
            meta.append("%s: %s min" % (t["duration"], ex["duracion_min"]))
        if meta:
            story.append(P(" · ".join(str(m) for m in meta), st["muted"]))
        punt = ex.get("puntuacion")
        if isinstance(punt, dict) and punt.get(ui):
            story.append(P("%s: %s" % (t["score"], punt[ui]), st["body"], CONTENT_W))
        story.append(Spacer(1, 6))
        parts = ex.get("partes") or []
        weighted = [p for p in parts if p.get("peso") is not None]
        if weighted:
            wp = os.path.join(tmp, "w_%s_%s_%s.png" % (code, ui,
                                                       hashlib.md5(str(ex.get("id")).encode()).hexdigest()[:8]))
            weights_chart(weighted, ui, wp)
            iw = PILImage.open(wp).size
            h = min(170, CONTENT_W * 0.62 * iw[1] / iw[0])
            story += [P(t["weights"], st["h3"]), Image(wp, width=h * iw[0] / iw[1], height=h)]
        if parts:
            w = [CONTENT_W * 0.26, 46, 40, CONTENT_W - CONTENT_W * 0.26 - 86]
            rows = [[P(t["part"], st["th"]), P(t["weight"], st["th"]), P(t["minutes"], st["th"]),
                     P(t["tasks"], st["th"])]]
            for p in parts:
                nm = p["nombre"][ui] if isinstance(p.get("nombre"), dict) else p.get("nombre", "")
                tk = p["tareas"].get(ui, "") if isinstance(p.get("tareas"), dict) else p.get("tareas", "")
                if isinstance(tk, list):
                    tk = " · ".join(tk)
                rows.append([P(nm, st["cellb"]),
                             P("%g%%" % p["peso"] if p.get("peso") is not None else "—", st["cell"]),
                             P(str(p["minutos"]) if p.get("minutos") is not None else "—", st["cell"]),
                             P(tk, st["cell"], w[3] - 12)])
            story += [Spacer(1, 4), data_table(rows, w, st), Spacer(1, 8)]
        for key, lab, acc, bg in (("consejos", t["advice"], TEAL, TEAL_SOFT),
                                  ("errores", t["errors"], AMBER, AMBER_SOFT),
                                  ("plan_4_semanas", t["plan4"], INDIGO, INDIGO_SOFT)):
            items = (ex.get(key) or {}).get(ui) or []
            if items:
                story += [KeepTogether(card([P(lab, ParagraphStyle("x", parent=st["h3"], textColor=acc))]
                                            + bullets(items, st, color=acc, maxw=CONTENT_W - 40),
                                            CONTENT_W, bg=bg, accent=acc)), Spacer(1, 6)]

    # ---- Piensa en el idioma (opcional)
    mc = extra.get("metodo_cerebro")
    if mc and mc.get("pensar"):
        story += [PageBreak()] + section_title(st, name, t["think"].format(n=name))
        colw = (CONTENT_W - 8) / 2.0
        cards = []
        for it in mc["pensar"]:
            head = (it.get("titulo") or {}).get(ui, "")
            inner = [P(head, st["h3"], colw - 24)]
            sub = []
            if it.get("minutos_dia"):
                sub.append("%s %s" % (it["minutos_dia"], t["per_day"]))
            if it.get("nivel"):
                sub.append("%s %s" % (t["level"], it["nivel"]))
            if sub:
                inner.append(P(" · ".join(sub), ParagraphStyle("mm", parent=st["small"],
                                                                textColor=AMBER,
                                                                fontName="Fira-SemiBold")))
            if (it.get("resumen") or {}).get(ui):
                inner += [Spacer(1, 2), P(it["resumen"][ui], st["small"], colw - 24)]
            pasos = (it.get("pasos") or {}).get(ui) or []
            if pasos:
                inner += [Spacer(1, 3)] + bullets(pasos, st, style="small", maxw=colw - 34)
            cards.append(card(inner, colw, bg=INDIGO_SOFT, accent=TEAL, pad=8))
        rows = [cards[i:i + 2] for i in range(0, len(cards), 2)]
        if rows and len(rows[-1]) == 1:
            rows[-1].append("")
        for r in rows:
            tt = Table([r], colWidths=[colw + 8, colw])
            tt.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                                    ("RIGHTPADDING", (0, 0), (0, -1), 8),
                                    ("RIGHTPADDING", (1, 0), (1, -1), 0),
                                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                                    ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            story.append(tt)

    # ---- Técnicas
    tec = extra.get("tecnicas")
    if tec:
        story += [PageBreak()] + section_title(st, name, t["tech"])
        colw = (CONTENT_W - 8) / 2.0
        cards = []
        for it in tec:
            inner = [P((it.get("titulo") or {}).get(ui, ""), st["h3"])]
            if (it.get("resumen") or {}).get(ui):
                inner += [Spacer(1, 2), P(it["resumen"][ui], st["small"], colw - 24)]
            cards.append(card(inner, colw, bg=TEAL_SOFT, accent=TEAL, pad=8))
        rows = [cards[i:i + 2] for i in range(0, len(cards), 2)]
        if rows and len(rows[-1]) == 1:
            rows[-1].append("")
        for r in rows:
            tt = Table([r], colWidths=[colw + 8, colw])
            tt.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                                    ("RIGHTPADDING", (0, 0), (0, -1), 8),
                                    ("RIGHTPADDING", (1, 0), (1, -1), 0),
                                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                                    ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            story.append(tt)

    # ---- Registro de 30 días
    story += [PageBreak()] + section_title(st, name, t["tracker"])
    story += [P(t["tracker_sub"], st["muted"]), Spacer(1, 6)]
    tasks = []
    if mc and isinstance(mc.get("plan_cerebro_30"), dict):
        tasks = mc["plan_cerebro_30"].get(ui) or []
    th = ParagraphStyle("thc", parent=st["th"], alignment=TA_CENTER, fontSize=7.6)
    tiny = ParagraphStyle("tiny", parent=st["cell"], fontSize=7, leading=8.4)
    if tasks:
        w = [26, 44, CONTENT_W - 26 - 44 - 5 * 40, 40, 40, 40, 40, 40]
        head = [t["day"], t["date"], t["task"], t["min"], t["words"], t["listen"], t["speak"], t["done"]]
    else:
        w = [30, 70] + [(CONTENT_W - 100) / 5.0] * 5
        head = [t["day"], t["date"], t["min"], t["words"], t["listen"], t["speak"], t["done"]]
    rows = [[P(h, th) for h in head]]
    for d in range(1, 31):
        r = [P(str(d), ParagraphStyle("dn", parent=st["cellb"], alignment=TA_CENTER,
                                      fontSize=8.5, leading=10)), ""]
        if tasks:
            r.append(P(tasks[d - 1] if d - 1 < len(tasks) else "", tiny, w[2] - 8))
        r += [""] * (len(head) - len(r))
        rows.append(r)
    tt = Table(rows, colWidths=w, repeatRows=1, rowHeights=[None] + [20.2] * 30)
    cmds = [("BACKGROUND", (0, 0), (-1, 0), INDIGO), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
            ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, 0), 5), ("BOTTOMPADDING", (0, 0), (-1, 0), 5)]
    for wk in range(4):
        r0 = 1 + wk * 7
        if wk % 2 == 1:
            cmds.append(("BACKGROUND", (0, r0), (-1, min(r0 + 6, 30)), INDIGO_SOFT))
        cmds.append(("LINEBELOW", (0, min(r0 + 6, 30)), (-1, min(r0 + 6, 30)), 1.2, TEAL))
    cmds.append(("BACKGROUND", (-1, 1), (-1, -1), AMBER_SOFT))
    tt.setStyle(TableStyle(cmds))
    story.append(tt)
    return story


# ---------------------------------------------------------------- canvas
class GuideDoc(BaseDocTemplate):
    def __init__(self, path, lang, ui, st, logo, sample=False, **kw):
        BaseDocTemplate.__init__(self, path, pagesize=A4, leftMargin=MARGIN_X,
                                 rightMargin=MARGIN_X, topMargin=26 * mm,
                                 bottomMargin=20 * mm, **kw)
        self.L, self.ui, self.st, self.logo, self.sample = lang, ui, st, logo, sample
        cover = Frame(0, 0, PAGE_W, PAGE_H, id="cover")
        content = Frame(MARGIN_X, 20 * mm, CONTENT_W, PAGE_H - 46 * mm, id="content",
                        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("cover", [cover], onPage=self.draw_cover),
                               PageTemplate("content", [content], onPage=self.draw_page)])

    def _footer(self, c, color, line):
        c.setStrokeColor(line)
        c.setLineWidth(0.6)
        c.line(MARGIN_X, 13 * mm, PAGE_W - MARGIN_X, 13 * mm)
        c.setFillColor(color)
        c.setFont("Fira", 7.8)
        c.drawString(MARGIN_X, 8.5 * mm, FOOTER)
        c.setFont("Fira-SemiBold", 8)
        c.drawRightString(PAGE_W - MARGIN_X, 8.5 * mm, str(c.getPageNumber()))

    def _banner(self, c):
        if not self.sample:
            return
        c.saveState()
        c.setFillColor(AMBER)
        c.rect(0, PAGE_H - 7 * mm, PAGE_W, 7 * mm, stroke=0, fill=1)
        c.setFillColor(WHITE)
        c.setFont("Fira-Bold", 9)
        c.drawCentredString(PAGE_W / 2, PAGE_H - 4.8 * mm, T["es"]["sample"].upper())
        c.restoreState()

    def draw_cover(self, c, doc):
        lang, ui, st = self.L, self.ui, self.st
        t = T[ui]
        c.saveState()
        c.linearGradient(0, PAGE_H, PAGE_W, 0, (INDIGO_DARK, INDIGO, TEAL), (0, 0.45, 1),
                         extend=True)
        # formas decorativas
        c.setFillColor(colors.Color(1, 1, 1, alpha=0.06))
        c.circle(PAGE_W - 30 * mm, PAGE_H - 50 * mm, 80 * mm, stroke=0, fill=1)
        c.circle(25 * mm, 70 * mm, 55 * mm, stroke=0, fill=1)
        c.setFillColor(AMBER)
        c.rect(0, 0, PAGE_W, 4 * mm, stroke=0, fill=1)
        # logo
        lw = 30 * mm
        lx, ly = MARGIN_X, PAGE_H - 30 * mm - lw
        c.setFillColor(WHITE)
        c.roundRect(lx - 3 * mm, ly - 3 * mm, lw + 6 * mm, lw + 6 * mm, 6 * mm, stroke=0, fill=1)
        c.drawImage(self.logo, lx, ly, lw, lw, mask="auto", preserveAspectRatio=True)
        c.setFillColor(WHITE)
        c.setFont("Fira-Bold", 26)
        c.drawString(lx + lw + 9 * mm, ly + lw - 13 * mm, "LinguaTurbo")
        c.setFont("Fira-SemiBold", 11)
        c.setFillColor(colors.HexColor("#fde68a"))
        c.drawString(lx + lw + 9 * mm, ly + lw - 21 * mm, "PREMIUM")
        # pill
        y = PAGE_H * 0.47
        c.setFillColor(AMBER)
        label = t["premium"].upper()
        pw = pdfmetrics.stringWidth(label, "Fira-Bold", 9) + 10 * mm
        c.roundRect(MARGIN_X, y + 52 * mm, pw, 8 * mm, 4 * mm, stroke=0, fill=1)
        c.setFillColor(WHITE)
        c.setFont("Fira-Bold", 9)
        c.drawString(MARGIN_X + 5 * mm, y + 54.8 * mm, label)
        # título
        ts = ParagraphStyle("ct", fontName="Fira-ExtraBold", fontSize=40, leading=46,
                            textColor=WHITE, autoLeading="max")
        title = t["guide"].format(n=lname(lang, ui))
        title = title[0].upper() + title[1:]
        p = P(title, ts, CONTENT_W)
        _w, h = p.wrap(CONTENT_W, 200)
        p.drawOn(c, MARGIN_X, y + 44 * mm - h)
        ns = ParagraphStyle("cn", fontName="Fira-Light", fontSize=30, leading=40,
                            textColor=colors.HexColor("#fde68a"), autoLeading="max")
        if has_cjk(lang.get("native", "")):
            ns = ParagraphStyle("cn2", parent=ns, wordWrap="CJK")
        p2 = Paragraph(rich(lang.get("native", ""), ns, CONTENT_W, bold=False), ns)
        _w, h2 = p2.wrap(CONTENT_W, 200)
        p2.drawOn(c, MARGIN_X, y + 40 * mm - h - 6 * mm - h2)
        c.setStrokeColor(AMBER)
        c.setLineWidth(4)
        yl = y + 40 * mm - h - 14 * mm - h2
        c.line(MARGIN_X, yl, MARGIN_X + 28 * mm, yl)
        # datos rápidos
        facts = []
        if lang.get("speakers_millions"):
            facts.append((fmt_num(lang["speakers_millions"], ui), t["speakers"]))
        if lang.get("difficulty") is not None:
            facts.append(("%s / 5" % lang["difficulty"], t["difficulty"]))
        if lang.get("fsi_hours"):
            facts.append((fmt_num(lang["fsi_hours"], ui), t["fsi"]))
        x = MARGIN_X
        for val, lab in facts:
            c.setFillColor(WHITE)
            c.setFont("Fira-Bold", 20)
            c.drawString(x, yl - 20 * mm, val)
            c.setFillColor(colors.Color(1, 1, 1, alpha=0.8))
            c.setFont("Fira", 8.5)
            c.drawString(x, yl - 26 * mm, lab)
            x += 55 * mm
        # contenido de la guía
        toc = getattr(self, "toc", None)
        if toc:
            ty = yl - 44 * mm
            c.setFillColor(colors.HexColor("#fde68a"))
            c.setFont("Fira-SemiBold", 8.5)
            c.drawString(MARGIN_X, ty, t["contents"].upper())
            c.setFillColor(colors.Color(1, 1, 1, alpha=0.18))
            c.rect(MARGIN_X, ty - 4 * mm, CONTENT_W, 0.5, stroke=0, fill=1)
            half = (len(toc) + 1) // 2
            for i, item in enumerate(toc):
                col, rowi = divmod(i, half)
                xx = MARGIN_X + col * (CONTENT_W / 2.0)
                yy = ty - 11 * mm - rowi * 7 * mm
                c.setFillColor(AMBER)
                c.setFont("Fira-Bold", 9)
                c.drawString(xx, yy, "%02d" % (i + 1))
                c.setFillColor(WHITE)
                c.setFont("Fira", 10)
                c.drawString(xx + 8 * mm, yy, item)
        c.restoreState()
        self._footer(c, WHITE, colors.Color(1, 1, 1, alpha=0.4))
        self._banner(c)

    def draw_page(self, c, doc):
        c.saveState()
        name = self.L["name"][self.ui]
        top = PAGE_H - 15 * mm
        c.drawImage(self.logo, MARGIN_X, top - 3.2 * mm, 8 * mm, 8 * mm, mask="auto")
        c.setFillColor(INDIGO)
        c.setFont("Fira-Bold", 10.5)
        c.drawString(MARGIN_X + 10.5 * mm, top, "LinguaTurbo")
        tw = pdfmetrics.stringWidth("LinguaTurbo", "Fira-Bold", 10.5)
        c.setFillColor(AMBER)
        c.setFont("Fira-SemiBold", 8)
        c.drawString(MARGIN_X + 10.5 * mm + tw + 4, top + 0.5, "PREMIUM")
        c.setFillColor(MUTED)
        c.setFont("Fira", 8.5)
        c.drawRightString(PAGE_W - MARGIN_X, top, T[self.ui]["guide"].format(n=lname(self.L, self.ui))
                          if self.ui == "en" else "Guía de " + name.lower())
        c.setStrokeColor(INDIGO)
        c.setLineWidth(1.4)
        c.line(MARGIN_X, top - 5 * mm, MARGIN_X + 22 * mm, top - 5 * mm)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        c.line(MARGIN_X + 22 * mm, top - 5 * mm, PAGE_W - MARGIN_X, top - 5 * mm)
        c.restoreState()
        self._footer(c, MUTED, colors.HexColor("#c7d2fe"))
        self._banner(c)


# ---------------------------------------------------------------- build
def build_pdf(code, ui, langs, extra, out_path, logo, sample=False, max_pages=None):
    setup_fonts()
    st = make_styles()
    Ctx.cjk_font = "CJK-JA" if code == "ja" else "CJK"
    lang = langs[code]
    title = "LinguaTurbo Premium — " + (T[ui]["guide"].format(n=lname(lang, ui)))
    with tempfile.TemporaryDirectory() as tmp:
        Ctx.tmpdir = tmp
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        target = out_path if not max_pages else os.path.join(tmp, "full.pdf")
        doc = GuideDoc(target, lang, ui, st, logo, sample=sample, title=title,
                       author="Community16 LLC", subject="LinguaTurbo Premium",
                       creator="linguaturbo.com")
        Ctx.toc = []
        story = [Spacer(1, 1)] + build_story(code, ui, langs, extra, st, tmp)
        toc, seen = [], set()
        for x in Ctx.toc:
            if x not in seen:
                seen.add(x)
                toc.append(x)
        doc.toc = toc
        doc.build(story)
        if max_pages:
            from pypdf import PdfReader, PdfWriter
            r = PdfReader(target)
            w = PdfWriter()
            for i in range(min(max_pages, len(r.pages))):
                w.add_page(r.pages[i])
            w.add_metadata({"/Title": title + " — " + T[ui]["sample"],
                            "/Author": "Community16 LLC"})
            with open(out_path, "wb") as f:
                w.write(f)
    return out_path


def main(argv=None):
    ap = argparse.ArgumentParser(description="LinguaTurbo Premium: genera las guías PDF")
    ap.add_argument("--langs", default=",".join(LANG_CODES))
    ap.add_argument("--ui", default="es,en")
    ap.add_argument("--out", default=os.path.join(HERE, "dist"))
    ap.add_argument("--data", default=REPO, help="carpeta con los JSON (por defecto, la raíz del repo)")
    ap.add_argument("--sample", action="store_true",
                    help="solo la muestra gratuita de inglés (6 páginas) en muestras/")
    a = ap.parse_args(argv)
    try:
        if not features.check("raqm"):
            WARNINGS.add("Pillow sin raqm: el árabe y el hindi pueden verse sin unir")
        langs, extra = load_all(a.data)
        logo = os.path.join(a.data, "logo.png")
        if not os.path.exists(logo):
            logo = os.path.join(REPO, "logo.png")
        uis = [u.strip() for u in a.ui.split(",") if u.strip()]
        for u in uis:
            if u not in T:
                raise ValueError("Idioma de interfaz no válido: %s" % u)
        made = []
        if a.sample:
            if "en" not in langs:
                raise FileNotFoundError("Falta lang_en.json")
            outdir = os.path.join(REPO, "muestras")
            for u in ("es", "en"):
                p = os.path.join(outdir, "linguaturbo-guia-ingles-muestra-%s.pdf" % u)
                build_pdf("en", u, langs, extra, p, logo, sample=True, max_pages=6)
                made.append(p)
        else:
            codes = [c.strip() for c in a.langs.split(",") if c.strip()]
            for c in codes:
                if c not in langs:
                    raise FileNotFoundError("No existe lang_%s.json en %s" % (c, a.data))
            for c in codes:
                for u in uis:
                    p = os.path.join(a.out, "%s-%s.pdf" % (c, u))
                    build_pdf(c, u, langs, extra, p, logo)
                    made.append(p)
        for p in made:
            print("OK  %-60s %7.1f KB" % (os.path.relpath(p, REPO), os.path.getsize(p) / 1024.0))
        for w in sorted(WARNINGS):
            print("AVISO:", w)
        return 0
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        print("ERROR:", e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
