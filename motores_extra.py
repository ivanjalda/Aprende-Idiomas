# -*- coding: utf-8 -*-
"""LinguaTurbo - Motores extra (lote 1): 10 motores en un solo archivo, solo libreria estandar
(Pillow o matplotlib solo para la imagen diaria, si estan instalados).

Uso:  python3 motores_extra.py <motor> [--seco] [--max N] [--presupuesto-kb N]
      python3 motores_extra.py todos [--seco]

Motores: enlaces, seo, peso, datos, accesibilidad, vigilancia_examenes, como_se_dice, podcast,
         imagen_diaria, resumen. Lote 2 (motores_extra2.py): boletin, enlazado, huecos, revision_tecnica, feed,
         pin_diario, og_idiomas, duplicados, claves_traduccion, tamano_repo.

Cada motor guarda su resultado en data/motores/<nombre>.json:
  {"motor", "fecha", "generado", "ok", "seco", "metrica": {"nombre", "valor"}, "detalle": {...}}
y devuelve 0 salvo error grave. Todo sale de los archivos del repositorio o de las paginas oficiales
de los examenes: no se inventa ningun dato. Lo que usa internet (vigilancia_examenes) tiene modo
--seco y, sin red, no falla: lo indica en el resultado.

Variables para pruebas: MOTORES_RAIZ (carpeta del repo), MOTORES_FECHA (AAAA-MM-DD).
"""
import hashlib
import json
import os
import posixpath
import re
import sys
import unicodedata
import urllib.request
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime
from html import escape as h
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse
from xml.sax.saxutils import escape as xesc

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.environ.get("MOTORES_RAIZ") or AQUI
WEB = "https://linguaturbo.com/"
CODIGOS = ["en", "es", "fr", "de", "it", "pt", "zh", "ja", "ko", "ar", "ru", "hi", "tr", "nl", "el"]
SECO = "--seco" in sys.argv or os.environ.get("MOTORES_SECO") == "1"
UA = "Mozilla/5.0 (compatible; LinguaTurbo-vigilancia/1.0; +https://linguaturbo.com/)"
# primero los que crean cosas, despues los que las auditan, al final el resumen
MOTORES_LOTE1 = ["como_se_dice", "podcast", "imagen_diaria", "enlaces", "seo", "peso", "datos", "accesibilidad",
                 "vigilancia_examenes"]
# lote 2 (motores_extra2.py): primero los que crean cosas, despues los que informan
MOTORES_LOTE2 = ["boletin", "pin_diario", "og_idiomas", "revision_tecnica", "enlazado", "feed", "huecos", "duplicados",
                 "claves_traduccion", "tamano_repo"]
# lote 3 (motores_extra3.py): primero los que crean paginas, archivos y videos, despues los que auditan
MOTORES_LOTE3 = ["paginas_verbos", "paginas_estructuras", "paginas_numeros", "comparativas_examenes", "tarjetas_repaso", "guion_video",
                 "video_diario", "sitemap_imagenes", "hreflang_pares", "tipos_schema"]
# lote 4 (motores_extra4.py): primero los que crean paginas y archivos, despues los que las completan y auditan; salud_motores y aviso_fallos al final
MOTORES_LOTE4 = ["pdf_gancho", "quiz_semanal", "palabra_dia_archivo", "calendario_contenido", "embudo_cta", "botones_compartir", "schema_completar", "ortografia",
                 "enlaces_externos", "cobertura_audio", "precios_competencia", "imagenes_optimizar", "salud_motores", "aviso_fallos"]
MOTORES = MOTORES_LOTE1 + MOTORES_LOTE2 + MOTORES_LOTE3 + MOTORES_LOTE4 + ["resumen"]


# ------------------------------------------------------------------ utilidades
def ruta(*p):
    return os.path.join(RAIZ, *p)


def hoy():
    f = os.environ.get("MOTORES_FECHA")
    if f:
        return date.fromisoformat(f)
    return datetime.now(timezone.utc).date()


def leer(rel, defecto=None):
    try:
        with open(ruta(rel), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def escribir(rel, texto):
    destino = ruta(rel)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tmp = destino + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(texto)
    os.replace(tmp, destino)


def guardar_json(rel, datos):
    escribir(rel, json.dumps(datos, ensure_ascii=False, indent=1) + "\n")


def resultado(motor, metrica, valor, detalle, ok=True):
    """Guarda data/motores/<motor>.json con fecha, metrica principal y detalle."""
    r = {"motor": motor, "fecha": str(hoy()), "generado": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
         "ok": bool(ok), "seco": SECO, "metrica": {"nombre": metrica, "valor": valor}, "detalle": detalle}
    guardar_json("data/motores/%s.json" % motor, r)
    print("[%s] %s = %s%s" % (motor, metrica, valor, "" if ok else "  (CON AVISOS)"))
    return r


NO_PUBLICAS = ("propuestas", "data")


def archivos_html():
    out = []
    for base, dirs, files in os.walk(RAIZ):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in ("__pycache__", "node_modules", "dist"))
        if base == RAIZ:
            # no son páginas públicas: borradores sin indexar (propuestas/) y correos y resultados de motores (data/)
            dirs[:] = [d for d in dirs if d not in NO_PUBLICAS]
        for n in sorted(files):
            if n.endswith(".html"):
                out.append(os.path.relpath(os.path.join(base, n), RAIZ).replace(os.sep, "/"))
    return out


# ------------------------------------------------------------------ lector de paginas
class Pagina(HTMLParser):
    """Recoge de una pagina todo lo que necesitan los motores de auditoria."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.titulo = None
        self._en_titulo = False
        self.descripcion = None
        self.h1 = 0
        self.canonical = None
        self.alternas = []        # (hreflang, href)
        self.ld = []              # textos JSON-LD
        self._en_ld = False
        self.enlaces = []         # (etiqueta, atributo, valor)
        self.hojas = []           # css locales
        self.scripts = []         # js locales
        self.img_sin_alt = 0
        self.botones_vacios = 0
        self._boton = None

    def handle_starttag(self, tag, attrs):
        a = {k: (v if v is not None else "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._en_titulo = True
            self.titulo = ""
        elif tag == "meta" and a.get("name", "").lower() == "description":
            self.descripcion = a.get("content", "")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonical = a.get("href", "")
            if "alternate" in rel and a.get("hreflang"):
                self.alternas.append((a["hreflang"], a.get("href", "")))
            if "stylesheet" in rel and a.get("href"):
                self.hojas.append(a["href"])
        elif tag == "script":
            if a.get("type", "").lower() == "application/ld+json":
                self._en_ld = True
                self.ld.append("")
            if a.get("src"):
                self.scripts.append(a["src"])
        elif tag == "img":
            if "alt" not in a:
                self.img_sin_alt += 1
            if self._boton is not None and a.get("alt", "").strip():
                self._boton["texto"] = True
        elif tag == "button":
            self._boton = {"aria": bool(a.get("aria-label", "").strip() or a.get("aria-labelledby", "").strip()
                                        or a.get("title", "").strip()), "texto": False}
        elif tag == "input" and a.get("type", "").lower() in ("button", "submit", "reset"):
            if not (a.get("value", "").strip() or a.get("aria-label", "").strip() or a.get("title", "").strip()):
                self.botones_vacios += 1
        for k in ("href", "src"):
            if a.get(k) and tag in ("a", "link", "script", "img", "source", "audio", "video", "iframe", "area"):
                self.enlaces.append((tag, k, a[k]))

    def handle_endtag(self, tag):
        if tag == "title":
            self._en_titulo = False
        elif tag == "script":
            self._en_ld = False
        elif tag == "button" and self._boton is not None:
            if not (self._boton["aria"] or self._boton["texto"]):
                self.botones_vacios += 1
            self._boton = None

    def handle_data(self, data):
        if self._en_titulo:
            self.titulo += data
        if self._en_ld and self.ld:
            self.ld[-1] += data
        if self._boton is not None and data.strip():
            self._boton["texto"] = True


_CACHE = {}


def pagina(rel):
    clave = (RAIZ, rel)
    if clave not in _CACHE:
        p = Pagina()
        try:
            with open(ruta(rel), encoding="utf-8", errors="replace") as f:
                p.feed(f.read())
            p.close()
        except Exception:
            pass
        _CACHE[clave] = p
    return _CACHE[clave]


def limpiar_cache():
    _CACHE.clear()


def destino_interno(base_rel, url):
    """Devuelve (ruta_relativa, existe) para un enlace interno; None si es externo o no comprobable."""
    u = url.strip()
    if not u or u[0] == "#" or "${" in u or "{{" in u:
        return None
    if u.startswith("//"):
        u = "https:" + u
    p = urlparse(u)
    if p.scheme in ("http", "https"):
        if p.netloc.lower() not in ("linguaturbo.com", "www.linguaturbo.com"):
            return None
        camino = p.path
    elif p.scheme:
        return None
    else:
        camino = p.path
    camino = unquote(camino)
    if p.scheme in ("http", "https") or camino.startswith("/"):
        rel = posixpath.normpath(camino.lstrip("/")) if camino.strip("/") else ""
    elif camino == "":
        return base_rel, True
    else:
        rel = posixpath.normpath(posixpath.join(posixpath.dirname(base_rel), camino))
    if rel == ".":
        rel = ""
    if rel.startswith(".."):
        return rel, False
    completo = ruta(rel) if rel else RAIZ
    if os.path.isdir(completo):
        rel = posixpath.join(rel, "index.html") if rel else "index.html"
        return rel, os.path.isfile(ruta(rel))
    return rel, os.path.isfile(completo)


# ================================================================== 1. enlaces
def enlaces():
    revisados, externos, rotos = 0, 0, []
    paginas = archivos_html()
    for rel in paginas:
        for etiqueta, atributo, valor in pagina(rel).enlaces:
            r = destino_interno(rel, valor)
            if r is None:
                if valor.strip().lower().startswith(("http://", "https://", "//")):
                    externos += 1
                continue
            revisados += 1
            if not r[1]:
                rotos.append({"pagina": rel, "enlace": valor, "busca": r[0]})
    resultado("enlaces", "enlaces_revisados", revisados,
              {"paginas": len(paginas), "enlaces_rotos": len(rotos), "rotos": rotos[:200],
               "externos_sin_comprobar": externos}, ok=not rotos)
    return 0


# ================================================================== 2. seo
def _alternas_resueltas(rel):
    out = []
    for lang, href in pagina(rel).alternas:
        r = destino_interno(rel, href)
        if r is not None and r[0] != rel:
            out.append((lang, r[0], r[1]))
    return out


def nota_seo(rel):
    p = pagina(rel)
    problemas, nota = [], 0
    t = (p.titulo or "").strip()
    if 30 <= len(t) <= 65:
        nota += 20
    else:
        problemas.append("título de %d caracteres (debe tener 30-65)" % len(t))
    d = (p.descripcion or "").strip()
    if 70 <= len(d) <= 160:
        nota += 20
    else:
        problemas.append("descripción de %d caracteres (debe tener 70-160)" % len(d))
    estatica = rel.startswith(("guides/", "guias/"))
    if (estatica and p.h1 == 1) or (not estatica and p.h1 >= 1):
        nota += 15
    else:
        problemas.append("%d h1 (%s)" % (p.h1, "debe haber exactamente 1" if estatica else "falta h1"))
    if p.canonical and p.canonical.startswith("https://"):
        nota += 15
    else:
        problemas.append("falta canonical https")
    alt = _alternas_resueltas(rel)
    fallos = []
    for lang, destino, existe in alt:
        if not existe:
            fallos.append("%s no existe (%s)" % (lang, destino))
            continue
        vuelta = [x for x in _alternas_resueltas(destino) if x[1] == rel]
        if not vuelta:
            fallos.append("%s no enlaza de vuelta (%s)" % (lang, destino))
    if not fallos:
        nota += 15
    else:
        problemas.append("hreflang no recíproco: " + "; ".join(fallos))
    bien = bool(p.ld)
    for txt in p.ld:
        try:
            json.loads(txt)
        except Exception:
            bien = False
    if bien:
        nota += 15
    else:
        problemas.append("JSON-LD ausente o ilegible")
    return nota, problemas


def seo():
    filas = []
    for rel in archivos_html():
        if re.match(r"google[0-9a-f]+\.html$", rel):
            continue          # archivo de verificacion de Google, no es una pagina
        n, pr = nota_seo(rel)
        filas.append({"pagina": rel, "nota": n, "problemas": pr})
    media = round(sum(f["nota"] for f in filas) / len(filas), 1) if filas else 0
    peores = sorted(filas, key=lambda f: (f["nota"], f["pagina"]))[:10]
    resultado("seo", "nota_media_0_100", media,
              {"paginas": len(filas), "peores_10": peores, "perfectas": sum(1 for f in filas if f["nota"] == 100),
               "notas": {f["pagina"]: f["nota"] for f in filas}}, ok=bool(filas))
    return 0


# ================================================================== 3. peso
def peso():
    presupuesto = 300
    if "--presupuesto-kb" in sys.argv:
        presupuesto = int(sys.argv[sys.argv.index("--presupuesto-kb") + 1])
    filas = []
    for rel in archivos_html():
        p = pagina(rel)
        total = os.path.getsize(ruta(rel))
        vistos = set()
        extra = []
        for url in p.hojas + p.scripts:
            r = destino_interno(rel, url)
            if r and r[1] and r[0] not in vistos and r[0] != rel:
                vistos.add(r[0])
                total += os.path.getsize(ruta(r[0]))
                extra.append(r[0])
        filas.append({"pagina": rel, "kb": round(total / 1024, 1), "recursos": extra})
    sobre = sorted([f for f in filas if f["kb"] > presupuesto], key=lambda f: -f["kb"])
    pesadas = sorted(filas, key=lambda f: -f["kb"])[:10]
    resultado("peso", "paginas_sobre_presupuesto", len(sobre),
              {"presupuesto_kb": presupuesto, "paginas": len(filas), "sobre_presupuesto": sobre,
               "mas_pesadas": pesadas,
               "media_kb": round(sum(f["kb"] for f in filas) / len(filas), 1) if filas else 0},
              ok=not sobre)
    return 0


# ================================================================== 4. datos
def _vacio(x):
    return not (isinstance(x, str) and x.strip())


def revisar_datos_idioma(d):
    pr = []
    vistos = {}
    for lista in ("verbs", "phrases"):
        for i, x in enumerate(d.get(lista) or []):
            w = x.get("w") if isinstance(x, dict) else None
            nombre = "%s[%d] %r" % (lista, i, w)
            if _vacio(w):
                pr.append("%s sin texto" % nombre)
                continue
            for k in ("es", "en"):
                if _vacio(x.get(k)):
                    pr.append("%s sin traducción %s" % (nombre, k))
            if lista == "verbs":
                if _vacio(x.get("ex")):
                    pr.append("%s con ejemplo vacío" % nombre)
                else:
                    for k in ("ex_es", "ex_en"):
                        if _vacio(x.get(k)):
                            pr.append("%s con ejemplo sin traducción (%s)" % (nombre, k))
            clave = w.strip().lower()
            if clave in vistos:
                pr.append("%s duplicado (ya está en %s)" % (nombre, vistos[clave]))
            else:
                vistos[clave] = "%s[%d]" % (lista, i)
    pats = set()
    for i, x in enumerate(d.get("patterns") or []):
        nombre = "patterns[%d]" % i
        for k in ("pattern", "es", "en", "ex"):
            if _vacio(x.get(k)):
                pr.append("%s sin '%s'" % (nombre, k))
        c = str(x.get("pattern", "")).strip().lower()
        if c in pats:
            pr.append("%s duplicado" % nombre)
        pats.add(c)
    for i, x in enumerate(d.get("tips") or []):
        for k in ("es", "en"):
            if _vacio(x.get(k)):
                pr.append("tips[%d] sin traducción %s" % (i, k))
    for i, x in enumerate(d.get("false_friends") or []):
        for k in ("w", "real_es", "real_en"):
            if _vacio(x.get(k)):
                pr.append("false_friends[%d] sin '%s'" % (i, k))
    return pr


def datos():
    por_idioma, total = {}, 0
    for c in CODIGOS:
        d = leer("lang_%s.json" % c)
        if not isinstance(d, dict):
            por_idioma[c] = {"problemas": 1, "lista": ["no se puede leer lang_%s.json" % c]}
            total += 1
            continue
        pr = revisar_datos_idioma(d)
        por_idioma[c] = {"problemas": len(pr), "lista": pr[:60],
                         "verbos": len(d.get("verbs") or []), "frases": len(d.get("phrases") or [])}
        total += len(pr)
    resultado("datos", "problemas_en_datos", total, {"por_idioma": por_idioma,
                                                     "idiomas_sin_problemas": sum(1 for v in por_idioma.values() if not v["problemas"])},
              ok=total == 0)
    return 0


# ================================================================== 5. accesibilidad
def accesibilidad():
    sin_alt, botones, sin_lang, detalle = 0, 0, 0, []
    paginas = archivos_html()
    for rel in paginas:
        if re.match(r"google[0-9a-f]+\.html$", rel):
            continue
        p = pagina(rel)
        f = {"pagina": rel}
        if p.img_sin_alt:
            sin_alt += p.img_sin_alt
            f["imagenes_sin_alt"] = p.img_sin_alt
        if p.botones_vacios:
            botones += p.botones_vacios
            f["botones_sin_texto"] = p.botones_vacios
        if not (p.lang or "").strip():
            sin_lang += 1
            f["html_sin_lang"] = True
        if len(f) > 1:
            detalle.append(f)
    total = sin_alt + botones + sin_lang
    resultado("accesibilidad", "problemas_de_accesibilidad", total,
              {"imagenes_sin_alt": sin_alt, "botones_sin_texto": botones, "paginas_sin_lang": sin_lang,
               "paginas": len(paginas), "paginas_con_problemas": detalle[:100]}, ok=total == 0)
    return 0


# ================================================================== 6. vigilancia_examenes
class _Texto(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.todo, self.main = [], []
        self._salta = 0
        self._main = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg", "nav", "header", "footer", "template"):
            self._salta += 1
        elif tag == "main":
            self._main += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg", "nav", "header", "footer", "template") and self._salta:
            self._salta -= 1
        elif tag == "main" and self._main:
            self._main -= 1

    def handle_data(self, data):
        if self._salta:
            return
        t = data.strip()
        if t:
            self.todo.append(t)
            if self._main:
                self.main.append(t)


def texto_principal(contenido):
    t = _Texto()
    t.feed(contenido)
    bruto = " ".join(t.main if len(" ".join(t.main)) > 200 else t.todo)
    return re.sub(r"\s+", " ", bruto).strip()


def descargar(url, timeout=20):
    """Devuelve (estado_http, bytes, tipo). Lanza excepcion si no hay red."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/pdf,*/*;q=0.5",
                                               "Accept-Language": "en,es;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read(3_000_000), r.headers.get("Content-Type", "")


def huella(cuerpo, tipo):
    """(hash exacto, hash estable sin cifras, longitud). El estable ignora numeros que cambian solos (fechas, contadores)."""
    if "html" in tipo.lower() or cuerpo[:200].lstrip().lower().startswith((b"<!doctype", b"<html")):
        texto = texto_principal(cuerpo.decode("utf-8", errors="replace"))
        base = texto.encode("utf-8")
        estable = re.sub(r"\d+", "#", texto.lower()).encode("utf-8")
        return hashlib.sha256(base).hexdigest(), hashlib.sha256(estable).hexdigest(), len(texto)
    return hashlib.sha256(cuerpo).hexdigest(), hashlib.sha256(cuerpo).hexdigest(), len(cuerpo)


def vigilancia_examenes():
    ex = (leer("examenes_resumen.json", {}) or {}).get("examenes", [])
    previo = ((leer("data/motores/vigilancia_examenes.json", {}) or {}).get("detalle") or {})
    antes = previo.get("fuentes", {}) or {}
    historial = list(previo.get("historial_cambios", []))
    fuentes, cambios, con_red, errores = {}, [], 0, 0
    for e in ex:
        url, ide = e.get("url"), e.get("id")
        if not url or not str(url).startswith("https://"):
            continue
        ant = antes.get(ide, {})
        f = {"id": ide, "nombre": e.get("nombre"), "url": url}
        f.update({k: ant[k] for k in ("hash", "hash_estable", "longitud", "visto") if k in ant})
        if SECO:
            f["estado"] = "seco"
        else:
            try:
                st, cuerpo, tipo = descargar(url)
                if st != 200 or not cuerpo:
                    raise ValueError("respuesta %s" % st)
                hx, he, ln = huella(cuerpo, tipo)
                con_red += 1
                f.update({"estado": "ok", "hash": hx, "hash_estable": he, "longitud": ln, "visto": str(hoy())})
                if ant.get("hash_estable") and ant["hash_estable"] != he:
                    c = {"fecha": str(hoy()), "id": ide, "url": url, "visto_antes": ant.get("visto"),
                         "aviso": "El texto de la fuente oficial ha cambiado: revisar el resumen del examen."}
                    cambios.append(c)
                    historial.append(c)
                    f["cambio"] = True
                elif ant.get("hash") and ant["hash"] != hx:
                    f["solo_cifras"] = True        # cambian solo numeros (fechas, contadores): no se avisa
            except Exception as ex_:
                errores += 1
                f["estado"] = "sin_red" if isinstance(ex_, OSError) else "error"
                f["error"] = str(ex_)[:120]
        fuentes[ide] = f
    nota = None
    if SECO:
        nota = "modo seco: no se descarga nada"
    elif not con_red:
        nota = "sin red o sin respuesta de las fuentes hoy: se conservan las huellas anteriores"
    resultado("vigilancia_examenes", "cambios_detectados", len(cambios),
              {"fuentes": fuentes, "fuentes_totales": len(fuentes), "fuentes_leidas_hoy": con_red,
               "errores": errores, "cambios": cambios, "historial_cambios": historial[-50:], "nota": nota})
    return 0


# ================================================================== 7. como_se_dice
def _gb():
    if AQUI not in sys.path:
        sys.path.insert(0, AQUI)
    import guias_busqueda
    return guias_busqueda


def slug(texto, maximo=48):
    s = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    if len(s) > maximo:
        s = s[:maximo].rsplit("-", 1)[0] or s[:maximo]
    return s


def ajustar(plantillas, lo, hi, **campos):
    """Primera plantilla cuyo texto mide entre lo y hi; si no, acorta los campos largos."""
    ult = ""
    for tope in (None, 60, 40, 28):
        c = {k: (v if tope is None or len(v) <= tope else v[:tope - 1].rstrip() + "…") for k, v in campos.items()}
        for p in plantillas:
            ult = p.format(**c)
            if lo <= len(ult) <= hi:
                return ult
    if len(ult) > hi:
        ult = ult[:hi - 1].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
    return ult


NOMBRE_ES_MIN = lambda d: d["name"]["es"].lower()  # noqa: E731


def cargar_idiomas():
    out = {}
    for c in CODIGOS:
        d = leer("lang_%s.json" % c)
        if isinstance(d, dict) and d.get("phrases"):
            out[c] = d
    return out


def candidatos(idiomas):
    """Pares (idioma, frase) en orden rotatorio: una frase de cada idioma, luego la siguiente."""
    mx = max((len(d["phrases"]) for d in idiomas.values()), default=0)
    for i in range(mx):
        for c in CODIGOS:
            d = idiomas.get(c)
            if d and i < len(d["phrases"]):
                p = d["phrases"][i]
                if all(isinstance(p.get(k), str) and p.get(k).strip() for k in ("w", "es", "en")):
                    yield c, p


def rutas_frase(c, d, p):
    """(ruta_en, ruta_es) de las paginas de una frase; None si esa version no tiene sentido."""
    en = es = None
    if c != "en":
        en = "guides/say/how-to-say-%s-in-%s.html" % (slug(p["en"]) or "phrase", slug(d["name"]["en"]))
    if c != "es":
        es = "guias/decir/como-se-dice-%s-en-%s.html" % (slug(p["es"]) or "frase", slug(d["name"]["es"]))
    return en, es


def audio_de(c, texto):
    ind = leer("audios/indice.json", {}) or {}
    rel = (ind.get(c) or {}).get(texto)
    return rel if rel and os.path.isfile(ruta(rel)) else None


def pagina_frase(gb, ui, c, d, p, otras, ruta_pag, ruta_alt):
    en_ui = ui == "en"
    raiz = "../../"
    nombre_t = d["name"]["en"] if en_ui else d["name"]["es"].lower()
    q = p["en"] if en_ui else p["es"]            # lo que la persona quiere decir
    # en inglés, la pronunciación escrita para angloparlantes (pron_en); en español, la de siempre
    w, pron = p["w"], ((p.get("pron_en") if en_ui else None) or p.get("pron") or "").strip()
    otro_sig = p["es"] if en_ui else p["en"]
    if en_ui:
        titulo = ajustar(['How to Say "{q}" in {n} (with Pronunciation)', 'How to Say "{q}" in {n}', '"{q}" in {n}: How to Say It',
                          '{q} in {n}: How to Say It'], 30, 65, q=q, n=nombre_t, w=w, pron=pron)
        desc = ajustar(['"{q}" in {n} is "{w}" ({pron}). Hear how to say it, what it means and more everyday {n} phrases. Free with LinguaTurbo.',
                        '"{q}" in {n} is "{w}". Learn how to say it, what it means and more everyday {n} phrases. Free with LinguaTurbo.',
                        'How to say "{q}" in {n}: "{w}". Meaning, tips and more everyday {n} phrases, free with LinguaTurbo.',
                        'How to say "{q}" in {n}: "{w}". More everyday {n} phrases, free with LinguaTurbo.'],
                       70, 160, q=q, n=nombre_t, w=w, pron=pron or "-")
        h1 = 'How to say "%s" in %s' % (q, nombre_t)
    else:
        titulo = ajustar(['Cómo se dice «{q}» en {n} (con pronunciación)', 'Cómo se dice «{q}» en {n}', '«{q}» en {n}: cómo se dice',
                          '{q} en {n}: cómo se dice'], 30, 65, q=q, n=nombre_t, w=w, pron=pron)
        desc = ajustar(['«{q}» en {n} se dice «{w}» ({pron}). Escúchalo, mira qué significa y aprende más frases de {n} de cada día. Gratis con LinguaTurbo.',
                        '«{q}» en {n} se dice «{w}». Mira qué significa y aprende más frases de {n} de cada día. Gratis con LinguaTurbo.',
                        'Cómo se dice «{q}» en {n}: «{w}». Significado y más frases de {n} de cada día, gratis con LinguaTurbo.',
                        'Cómo se dice «{q}» en {n}: «{w}». Más frases de {n}, gratis con LinguaTurbo.'],
                       70, 160, q=q, n=nombre_t, w=w, pron=pron or "-")
        h1 = "Cómo se dice «%s» en %s" % (q, nombre_t)
    audio = audio_de(c, w)
    etq = {"resp": "The answer" if en_ui else "La respuesta", "pron": "Pronunciation (approximate)" if en_ui else "Pronunciación (aproximada)",
           "sig": "Meaning" if en_ui else "Significado", "mas": ("More everyday %s phrases" % nombre_t) if en_ui else ("Más frases de %s de cada día" % nombre_t),
           "frase": "Phrase" if en_ui else "Frase", "say": "Say it" if en_ui else "Pronunciación", "sigt": "Meaning" if en_ui else "Significado"}
    cuerpo = '<div class="card"><h2>%s</h2><p style="font-size:2rem;margin:.2em 0"><b lang="%s">%s</b></p>' % (etq["resp"], c, h(w))
    if pron:
        cuerpo += '<p class="muted">%s: %s</p>' % (etq["pron"], h(pron))
    if audio:
        cuerpo += '<p><audio controls preload="none" src="%s%s"></audio></p>' % (raiz, h(audio))
    cuerpo += '<p><b>%s:</b> %s</p>' % (etq["sig"], h(q))
    if otro_sig and otro_sig not in (q, w):
        cuerpo += '<p class="muted">%s: %s</p>' % ("In Spanish" if en_ui else "En inglés", h(otro_sig))
    cuerpo += "</div>"
    filas = [(o["w"], (o.get("pron_en") if en_ui else None) or o.get("pron") or "", o["en"] if en_ui else o["es"]) for o in otras]
    cuerpo += '<div class="card"><h2>%s</h2>%s</div>' % (etq["mas"], gb.tabla(filas, [etq["frase"], etq["say"], etq["sigt"]]))
    # enlaces a la guia del idioma (solo si la pagina existe)
    enl = []
    guia = "guides/%s.html" % gb.slug_en(d)
    if en_ui and os.path.isfile(ruta(guia)):
        enl.append('<a class="btn" href="%s%s">Learn %s fast</a>' % (raiz, guia, h(nombre_t)))
    pagina_es = "%s.html" % gb.SLUG_ES.get(c, "")
    if not en_ui and os.path.isfile(ruta(pagina_es)):
        enl.append('<a class="btn" href="%s%s">Aprender %s</a>' % (raiz, pagina_es, h(nombre_t)))
    enl.append('<a class="btn" href="index.html">%s</a>' % ("All phrases" if en_ui else "Todas las frases"))
    cuerpo += '<p>%s</p>' % " ".join(enl)
    if en_ui:
        faqs = [('How do you say "%s" in %s?' % (q, nombre_t), '"%s" in %s is "%s"%s.' % (q, nombre_t, w, (" (pronounced %s)" % pron) if pron else ""))]
        if pron:
            faqs.append(('How do you pronounce "%s" in %s?' % (w, nombre_t), "An approximate pronunciation is: %s." % pron))
        faqs.append(('What does "%s" mean?' % w, 'It means "%s"%s.' % (q, (' (in Spanish: "%s")' % otro_sig) if otro_sig and otro_sig not in (q, w) else "")))
    else:
        faqs = [("¿Cómo se dice «%s» en %s?" % (q, nombre_t), "«%s» en %s se dice «%s»%s." % (q, nombre_t, w, (" (se pronuncia %s)" % pron) if pron else ""))]
        if pron:
            faqs.append(("¿Cómo se pronuncia «%s» en %s?" % (w, nombre_t), "Una pronunciación aproximada es: %s." % pron))
        faqs.append(("¿Qué significa «%s»?" % w, "Significa «%s»%s." % (q, (" (en inglés: «%s»)" % otro_sig) if otro_sig and otro_sig not in (q, w) else "")))
    lat = ('<div class="card"><h3>📑 %s</h3><p><a href="%s%s">%s</a></p></div>' % (
        "Phrases" if en_ui else "Frases", raiz, "guides/say/" if en_ui else "guias/decir/", "How to say it in 14 languages" if en_ui else "Cómo se dice en 14 idiomas"))
    gb.LATERAL[ui] = lat
    return gb.pagina(ui, ruta_pag, titulo, desc, h1, cuerpo, faqs, alterna=ruta_alt, raiz=raiz)


def indice_say(gb, registro, idiomas):
    for ui, carpeta in (("en", "guides/say"), ("es", "guias/decir")):
        en_ui = ui == "en"
        grupos = {}
        for r in registro:
            rp = r.get(ui)
            if rp and os.path.isfile(ruta(rp)):
                grupos.setdefault(r["lang"], []).append((rp, r["en"] if en_ui else r["es"]))
        cuerpo = ""
        for c in CODIGOS:
            if c in grupos:
                d = idiomas[c]
                titulo_g = ("How to say it in %s" % d["name"]["en"]) if en_ui else ("Cómo se dice en %s" % d["name"]["es"].lower())
                cuerpo += '<h2 class="sec">%s %s</h2><div class="items">%s</div>' % (d.get("flag", ""), h(titulo_g), "".join(
                    '<a class="item" style="color:inherit;display:block" href="../../%s">%s</a>' % (rp, h(q)) for rp, q in grupos[c]))
        alt = "guias/decir/index.html" if en_ui else "guides/say/index.html"
        titulo = "How to Say It in 14 Languages: Everyday Phrases (Free)" if en_ui else "Cómo se dice en 14 idiomas: frases de cada día (gratis)"
        desc = ("Everyday phrases and how to say them in French, German, Italian, Japanese, Chinese and more, with pronunciation and audio. Free with LinguaTurbo."
                if en_ui else "Frases de cada día y cómo se dicen en inglés, francés, alemán, italiano, japonés, chino y más, con pronunciación y audio. Gratis con LinguaTurbo.")
        h1 = "How to say it in 14 languages" if en_ui else "Cómo se dice en 14 idiomas"
        gb.LATERAL[ui] = ""
        escribir(carpeta + "/index.html", gb.pagina(ui, carpeta + "/index.html", titulo, desc, h1, cuerpo or "<p>…</p>", [],
                                                     alterna=alt, tipo="CollectionPage", raiz="../../"))


def actualizar_sitemap(urls):
    """Anade al sitemap.xml las URLs que falten, sin tocar las que ya hay."""
    rel = "sitemap.xml"
    try:
        with open(ruta(rel), encoding="utf-8") as f:
            xml = f.read()
    except Exception:
        xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n</urlset>\n'
    nuevas = 0
    add = []
    for u in urls:
        loc = WEB + u
        if ("<loc>%s</loc>" % loc) not in xml:
            add.append("<url><loc>%s</loc><lastmod>%s</lastmod></url>" % (loc, hoy()))
            nuevas += 1
    if add and "</urlset>" in xml:
        xml = xml.replace("</urlset>", "\n".join(add) + "\n</urlset>")
        escribir(rel, xml)
    return nuevas


def como_se_dice():
    maximo = 20
    if "--max" in sys.argv:
        maximo = int(sys.argv[sys.argv.index("--max") + 1])
    gb = _gb()
    idiomas = cargar_idiomas()
    prev = (leer("data/motores/como_se_dice.json", {}) or {}).get("detalle", {}) or {}
    registro = [r for r in prev.get("paginas", []) if any(r.get(u) and os.path.isfile(ruta(r[u])) for u in ("en", "es"))]
    previo_dia = prev.get("creadas_en_el_dia") or {}
    ya_hoy = previo_dia.get("n", 0) if previo_dia.get("fecha") == str(hoy()) else 0
    prev_nuevas = prev.get("nuevas", []) if previo_dia.get("fecha") == str(hoy()) else []
    cupo = max(0, maximo - ya_hoy)          # el tope de 20 es por dia, aunque el motor se ejecute dos veces
    hechas = {r["k"] for r in registro}
    usadas = {r[u] for r in registro for u in ("en", "es") if r.get(u)}
    nuevas, pendientes = [], 0
    guardado = dict(gb.LATERAL)
    try:
        # las páginas en inglés ya creadas se rehacen con los datos de hoy (p. ej. la pronunciación para angloparlantes)
        for r in registro:
            d = idiomas.get(r.get("lang"))
            p = next((x for x in (d or {}).get("phrases", []) if x.get("w") == r.get("w")), None)
            pe = (p or {}).get("pron_en") or ""
            if p and pe and r.get("en") and os.path.isfile(ruta(r["en"])) and h(pe.strip()) not in open(ruta(r["en"]), encoding="utf-8").read():
                ini = d["phrases"].index(p)
                otras = [o for o in (d["phrases"][ini + 1:] + d["phrases"][:ini]) if o.get("w") and o.get("es") and o.get("en")][:8]
                escribir(r["en"], pagina_frase(gb, "en", r["lang"], d, p, otras, r["en"], r.get("es") if r.get("es") else None))
        for c, p in candidatos(idiomas):
            k = "%s:%s" % (c, p["w"])
            if k in hechas:
                continue
            d = idiomas[c]
            r_en, r_es = rutas_frase(c, d, p)
            sufijo = hashlib.sha1(k.encode("utf-8")).hexdigest()[:4]
            if r_en in usadas:
                r_en = r_en[:-5] + "-" + sufijo + ".html"
            if r_es in usadas:
                r_es = r_es[:-5] + "-" + sufijo + ".html"
            n = (1 if r_en else 0) + (1 if r_es else 0)
            if len(nuevas) + n > cupo:
                pendientes += 1
                continue
            ini = d["phrases"].index(p)
            otras = (d["phrases"][ini + 1:] + d["phrases"][:ini])
            otras = [o for o in otras if o.get("w") and o.get("es") and o.get("en")][:8]
            alt = r_es if (r_en and r_es) else None
            alt_es = r_en if (r_en and r_es) else None
            if r_en:
                escribir(r_en, pagina_frase(gb, "en", c, d, p, otras, r_en, alt))
                nuevas.append(r_en)
                usadas.add(r_en)
            if r_es:
                escribir(r_es, pagina_frase(gb, "es", c, d, p, otras, r_es, alt_es))
                nuevas.append(r_es)
                usadas.add(r_es)
            registro.append({"k": k, "lang": c, "w": p["w"], "en": r_en, "es": r_es})
            hechas.add(k)
        indice_say(gb, registro, idiomas)
    finally:
        gb.LATERAL.clear()
        gb.LATERAL.update(guardado)
    todas = sorted({r[u] for r in registro for u in ("en", "es") if r.get(u)})
    en_mapa = actualizar_sitemap(todas + ["guides/say/", "guias/decir/"])
    total = len(todas)
    resultado("como_se_dice", "paginas_totales", total,
              {"nuevas_hoy": len(nuevas) + ya_hoy, "nuevas_en_esta_ejecucion": len(nuevas), "maximo_por_dia": maximo,
               "creadas_en_el_dia": {"fecha": str(hoy()), "n": len(nuevas) + ya_hoy},
               "pendientes_por_crear": pendientes, "anadidas_al_sitemap": en_mapa, "nuevas": prev_nuevas + nuevas,
               "paginas": registro,
               "indices": ["guides/say/index.html", "guias/decir/index.html"]})
    return 0


# ================================================================== 8. podcast
def elegir(lista, semilla):
    if not lista:
        return None
    return lista[int(hashlib.sha256(semilla.encode("utf-8")).hexdigest(), 16) % len(lista)]


def episodio_del_dia(f):
    """(idioma, tipo, elemento, ruta_audio) con un MP3 que ya existe, o None."""
    n = (f - date(2026, 1, 1)).days
    for j in range(len(CODIGOS)):
        c = CODIGOS[(n + j) % len(CODIGOS)]
        d = leer("lang_%s.json" % c)
        if not isinstance(d, dict):
            continue
        intentos = [("verbo", elegir(d.get("verbs"), "v" + str(f))), ("frase", elegir(d.get("phrases"), "f" + str(f)))]
        intentos += [("verbo", x) for x in d.get("verbs", [])] + [("frase", x) for x in d.get("phrases", [])]
        for tipo, x in intentos:
            if x and x.get("w"):
                a = audio_de(c, x["w"])
                if a:
                    return c, d, tipo, x, a
    return None


def crear_imagen_podcast():
    """img/podcast-1400.png (iTunes pide 1400-3000 px) desde img/logo-512.png. Devuelve texto de estado."""
    destino = ruta("img", "podcast-1400.png")
    if os.path.isfile(destino):
        return "ya existe"
    try:
        from PIL import Image
    except Exception:
        return "falta Pillow: no se pudo crear img/podcast-1400.png (iTunes pide 1400 px; se usa logo-512.png)"
    try:
        logo = Image.open(ruta("img", "logo-512.png")).convert("RGBA")
        lienzo = Image.new("RGBA", (1400, 1400), (79, 70, 229, 255))
        g = 900
        logo = logo.resize((g, g), Image.LANCZOS)
        lienzo.alpha_composite(logo, ((1400 - g) // 2, (1400 - g) // 2))
        lienzo.convert("RGB").save(destino, optimize=True)
        return "creada"
    except Exception as e:
        return "no se pudo crear (%s)" % e


def rss(episodios, imagen_url):
    f = datetime.now(timezone.utc)
    items = []
    for e in episodios:
        dt = datetime.combine(date.fromisoformat(e["fecha"]), datetime.min.time(), tzinfo=timezone.utc).replace(hour=6)
        items.append("""  <item>
   <title>%(t)s</title>
   <link>%(l)s</link>
   <guid isPermaLink="false">%(g)s</guid>
   <pubDate>%(p)s</pubDate>
   <description>%(d)s</description>
   <enclosure url="%(u)s" length="%(b)d" type="audio/mpeg"/>
   <itunes:title>%(t)s</itunes:title>
   <itunes:summary>%(d)s</itunes:summary>
   <itunes:episodeType>full</itunes:episodeType>
   <itunes:explicit>false</itunes:explicit>
  </item>""" % {"t": xesc(e["titulo"]), "l": xesc(e["enlace"]), "g": xesc(e["guid"]), "p": format_datetime(dt),
               "d": xesc(e["descripcion_en"] + "\n\n" + e["descripcion_es"]), "u": xesc(WEB + e["audio"]), "b": e["bytes"]})
    desc = ("A tiny daily language pill: one real verb or phrase from LinguaTurbo's 15 languages, spoken by a native-quality neural voice. "
            "Una píldora diaria de idiomas: un verbo o frase real de los 15 idiomas de LinguaTurbo, con voz neuronal.")
    return """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:content="http://purl.org/rss/1.0/modules/content/">
 <channel>
  <title>LinguaTurbo Daily Pill</title>
  <link>%(web)s</link>
  <atom:link href="%(web)spodcast.xml" rel="self" type="application/rss+xml"/>
  <language>en-us</language>
  <copyright>© %(y)s Community16 LLC</copyright>
  <description>%(desc)s</description>
  <lastBuildDate>%(lb)s</lastBuildDate>
  <itunes:author>LinguaTurbo</itunes:author>
  <itunes:summary>%(desc)s</itunes:summary>
  <itunes:subtitle>One verb or phrase a day / Un verbo o frase al día</itunes:subtitle>
  <itunes:type>episodic</itunes:type>
  <itunes:explicit>false</itunes:explicit>
  <itunes:owner><itunes:name>LinguaTurbo</itunes:name><itunes:email>info@linguaturbo.com</itunes:email></itunes:owner>
  <itunes:image href="%(img)s"/>
  <itunes:category text="Education"><itunes:category text="Language Learning"/></itunes:category>
  <image><url>%(img)s</url><title>LinguaTurbo Daily Pill</title><link>%(web)s</link></image>
%(items)s
 </channel>
</rss>
""" % {"web": WEB, "y": f.year, "desc": xesc(desc), "lb": format_datetime(f), "img": xesc(imagen_url), "items": "\n".join(items)}


def podcast():
    f = hoy()
    estado_img = crear_imagen_podcast()
    imagen = WEB + ("img/podcast-1400.png" if os.path.isfile(ruta("img", "podcast-1400.png")) else "img/logo-512.png")
    prev = (leer("data/motores/podcast.json", {}) or {}).get("detalle", {}) or {}
    eps = [e for e in prev.get("episodios", []) if e.get("fecha") != str(f) and os.path.isfile(ruta(e["audio"]))]
    ep = episodio_del_dia(f)
    nota = None
    if ep:
        c, d, tipo, x, audio = ep
        n_en, n_es = d["name"]["en"], d["name"]["es"]
        tipo_en, tipo_es = ("verb", "verbo") if tipo == "verbo" else ("phrase", "frase")
        titulo = "Daily Pill %s · %s %s: %s = %s / %s" % (f, n_en, tipo_en, x["w"], x["en"], x["es"])
        d_en = "%s %s of the day: %s (%s) means \"%s\"." % (n_en, tipo_en, x["w"], x.get("pron", ""), x["en"])
        d_es = "%s del día en %s: %s (%s) significa \"%s\"." % (tipo_es.capitalize(), n_es.lower(), x["w"], x.get("pron", ""), x["es"])
        if x.get("ex"):
            d_en += " Example: %s%s" % (x["ex"], (" (%s)" % x["ex_en"]) if x.get("ex_en") else "")
            d_es += " Ejemplo: %s%s" % (x["ex"], (" (%s)" % x["ex_es"]) if x.get("ex_es") else "")
        guia = "guides/%s.html" % _gb().slug_en(d)
        eps.append({"fecha": str(f), "guid": "linguaturbo-daily-pill-%s" % f, "idioma": c, "tipo": tipo, "w": x["w"],
                    "titulo": titulo, "descripcion_en": d_en.replace("()", "").replace("  ", " "),
                    "descripcion_es": d_es.replace("()", "").replace("  ", " "), "audio": audio,
                    "bytes": os.path.getsize(ruta(audio)), "enlace": WEB + (guia if os.path.isfile(ruta(guia)) else "")})
    else:
        nota = "no hay ningún MP3 en audios/ para elegir hoy (se conservan los episodios anteriores)"
    eps = sorted(eps, key=lambda e: e["fecha"], reverse=True)[:60]
    escribir("podcast.xml", rss(eps, imagen))
    resultado("podcast", "episodios_en_el_feed", len(eps),
              {"episodio_de_hoy": next((e for e in eps if e["fecha"] == str(f)), None), "imagen": imagen,
               "imagen_1400": estado_img, "nota": nota, "episodios": eps}, ok=bool(eps))
    return 0


# ================================================================== 9. imagen_diaria
RUTAS_FUENTES = ["/usr/share/fonts", "/usr/local/share/fonts", os.path.expanduser("~/.fonts")]


def buscar_fuente(nombre):
    for base in RUTAS_FUENTES:
        for r, _, fs in os.walk(base):
            if nombre in fs:
                return os.path.join(r, nombre)
    return None


# (archivo, indice dentro de .ttc)
FUENTES = {
    "ja": [("NotoSansCJK-Bold.ttc", 0), ("NotoSansCJK-Regular.ttc", 0), ("NotoSerifCJK-Bold.ttc", 0)],
    "ko": [("NotoSansCJK-Bold.ttc", 1), ("NotoSansCJK-Regular.ttc", 1), ("NotoSerifCJK-Bold.ttc", 1)],
    "zh": [("NotoSansCJK-Bold.ttc", 2), ("NotoSansCJK-Regular.ttc", 2), ("NotoSerifCJK-Bold.ttc", 2)],
    "ar": [("NotoSansArabic-Bold.ttf", 0), ("DejaVuSans-Bold.ttf", 0)],
    "hi": [("NotoSansDevanagari-Bold.ttf", 0), ("NotoSansDevanagari-Regular.ttf", 0), ("Lohit-Devanagari.ttf", 0)],
}
GENERAL = [("DejaVuSans-Bold.ttf", 0), ("LiberationSans-Bold.ttf", 0), ("FreeSansBold.ttf", 0), ("NotoSans-Bold.ttf", 0)]


def _tofu(fuente, texto):
    nada = bytes(fuente.getmask("￿"))
    for ch in texto:
        if ch.isspace() or ch in "‌‍":
            continue
        m = fuente.getmask(ch)
        if m.getbbox() is None or bytes(m) == nada:
            return True
    return False


def fuente_para(ImageFont, codigo, texto, tam):
    for nombre, idx in FUENTES.get(codigo, []) + GENERAL:
        p = buscar_fuente(nombre)
        if not p:
            continue
        try:
            f = ImageFont.truetype(p, tam, index=idx)
        except Exception:
            continue
        if not _tofu(f, texto):
            return f, nombre
    return None, None


def contenido_imagen(f):
    """(codigo, nombre_es, nombre_en, w, pron, es, en) del dia: el de hoy.json si es de hoy, o el calculado igual que motor.py."""
    hj = leer("hoy.json", {}) or {}
    pil = hj.get("pildora") or {}
    if hj.get("fecha") == str(f) and pil.get("verbo") and pil.get("idioma"):
        v, nom = pil["verbo"], pil.get("nombre") or {}
        return pil["idioma"], nom.get("es", ""), nom.get("en", ""), v.get("w", ""), v.get("pron", ""), v.get("es", ""), v.get("en", "")
    n = (f - date(2026, 1, 1)).days
    for j in range(len(CODIGOS)):
        c = CODIGOS[(n + j) % len(CODIGOS)]
        d = leer("lang_%s.json" % c)
        if isinstance(d, dict):
            v = elegir(d.get("verbs"), "v" + str(f))
            if v and v.get("w"):
                return c, d["name"]["es"], d["name"]["en"], v["w"], v.get("pron", ""), v.get("es", ""), v.get("en", "")
    return None


def dibujar_pillow(destino, datos, f):
    from PIL import Image, ImageDraw, ImageFont
    c, n_es, n_en, w, pron, es, en = datos
    W = 1080
    img = Image.new("RGB", (W, W))
    px = ImageDraw.Draw(img)
    for y in range(W):
        t = y / (W - 1)
        px.line([(0, y), (W, y)], fill=(int(79 + (30 - 79) * t), int(70 + (27 - 70) * t), int(229 + (75 - 229) * t)))
    try:
        logo = Image.open(ruta("img", "logo-512.png")).convert("RGBA").resize((150, 150), Image.LANCZOS)
        img.paste(logo, (60, 55), logo)
    except Exception:
        pass
    base, _ = fuente_para(ImageFont, "en", "LinguaTurbo", 56)
    pequena = lambda t, s: fuente_para(ImageFont, "en", t, s)[0] or ImageFont.load_default()  # noqa: E731
    px.text((235, 105), "LinguaTurbo", font=base or ImageFont.load_default(), fill="white", anchor="lm")
    px.text((W // 2, 300), "WORD OF THE DAY · PALABRA DEL DÍA", font=pequena("WORD OF THE DAY · PALABRA DEL DÍA", 36), fill=(199, 210, 254), anchor="mm")
    px.text((W // 2, 356), "%s · %s" % (n_en if n_en == n_es else "%s · %s" % (n_en, n_es), f), font=pequena(n_en + n_es, 34), fill=(224, 231, 255), anchor="mm")
    # palabra: se reduce hasta que cabe; si el idioma no se puede dibujar con las fuentes instaladas, se usa la pronunciacion
    mostrada, fuente_usada, glifos = w, None, True
    for tam in range(200, 40, -8):
        fu, nombre = fuente_para(ImageFont, c, w, tam)
        if fu is None:
            glifos = False
            break
        if px.textlength(w, font=fu) <= 900:
            fuente_usada = nombre
            px.text((W // 2, 520), w, font=fu, fill="white", anchor="mm")
            break
    if not glifos:
        mostrada = pron or w
        for tam in range(150, 40, -8):
            fu = pequena(mostrada, tam)
            if px.textlength(mostrada, font=fu) <= 900:
                px.text((W // 2, 520), mostrada, font=fu, fill="white", anchor="mm")
                break
    if pron and glifos:
        px.text((W // 2, 665), "[%s]" % pron, font=pequena(pron, 52), fill=(199, 210, 254), anchor="mm")
    for i, (et, txt) in enumerate((("EN", en), ("ES", es))):
        linea = "%s  %s" % (et, txt)
        for tam in range(54, 24, -2):
            fu = pequena(linea, tam)
            if px.textlength(linea, font=fu) <= 940:
                break
        px.text((W // 2, 790 + i * 80), linea, font=fu, fill="white", anchor="mm")
    px.text((W // 2, 985), "linguaturbo.com", font=pequena("linguaturbo.com", 44), fill=(224, 231, 255), anchor="mm")
    img.save(destino, optimize=True)
    return {"motor_grafico": "Pillow", "fuente": fuente_usada, "palabra_dibujada": glifos}


def dibujar_matplotlib(destino, datos, f):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c, n_es, n_en, w, pron, es, en = datos
    fig = plt.figure(figsize=(10.8, 10.8), dpi=100, facecolor="#4f46e5")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    try:
        ax.imshow(plt.imread(ruta("img", "logo-512.png")), extent=(0.05, 0.19, 0.84, 0.98), aspect="auto")
    except Exception:
        pass
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ascii_ok = all(ord(ch) < 0x250 for ch in w)
    ax.text(0.22, 0.91, "LinguaTurbo", color="white", fontsize=34, fontweight="bold", va="center")
    ax.text(0.5, 0.72, "WORD OF THE DAY", color="#c7d2fe", fontsize=22, ha="center")
    ax.text(0.5, 0.66, "%s · %s · %s" % (n_en, n_es, f), color="#e0e7ff", fontsize=20, ha="center")
    ax.text(0.5, 0.5, w if ascii_ok else (pron or w), color="white", fontsize=70, ha="center", va="center", fontweight="bold")
    ax.text(0.5, 0.36, "EN  %s" % en, color="white", fontsize=28, ha="center")
    ax.text(0.5, 0.29, "ES  %s" % es, color="white", fontsize=28, ha="center")
    ax.text(0.5, 0.06, "linguaturbo.com", color="#e0e7ff", fontsize=26, ha="center")
    fig.savefig(destino, dpi=100, facecolor=fig.get_facecolor())
    plt.close(fig)
    return {"motor_grafico": "matplotlib", "palabra_dibujada": ascii_ok}


def imagen_diaria():
    f = hoy()
    datos_dia = contenido_imagen(f)
    if not datos_dia:
        resultado("imagen_diaria", "imagenes_guardadas", 0, {"nota": "no hay palabra del día en los datos"}, ok=False)
        return 0
    carpeta = ruta("img", "diaria")
    os.makedirs(carpeta, exist_ok=True)
    destino = os.path.join(carpeta, "%s.png" % f)
    info = None
    try:
        info = dibujar_pillow(destino, datos_dia, f)
    except ImportError:
        try:
            info = dibujar_matplotlib(destino, datos_dia, f)
        except ImportError:
            info = {"error": "no hay Pillow ni matplotlib instalados (pip install pillow)"}
    if info is None or "error" in (info or {}):
        resultado("imagen_diaria", "imagenes_guardadas", 0, info or {}, ok=False)
        return 0
    # conserva solo las ultimas 14
    fotos = sorted(n for n in os.listdir(carpeta) if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.png", n))
    borradas = fotos[:-14]
    for n in borradas:
        os.remove(os.path.join(carpeta, n))
    guardadas = fotos[-14:]
    ancho = alto = None
    try:
        from PIL import Image
        with Image.open(destino) as im:
            ancho, alto = im.size
    except Exception:
        pass
    c, n_es, n_en, w, pron, es, en = datos_dia
    resultado("imagen_diaria", "imagenes_guardadas", len(guardadas),
              dict(info, imagen="img/diaria/%s.png" % f, ancho=ancho, alto=alto, bytes=os.path.getsize(destino),
                   idioma=c, palabra=w, pronunciacion=pron, es=es, en=en, borradas=borradas, conservadas=guardadas))
    return 0


# ================================================================== 10. resumen
def _fecha_de(d):
    if isinstance(d, dict):
        for k in ("fecha", "actualizado", "ultima_ejecucion", "generado", "ultima", "date"):
            v = d.get(k)
            if isinstance(v, str) and re.match(r"\d{4}-\d{2}-\d{2}", v):
                return v[:10]
    return None


def _escalares(d, n=6):
    if isinstance(d, list):
        return {"elementos": len(d)}
    if not isinstance(d, dict):
        return {}
    out = {}
    for k, v in d.items():
        if isinstance(v, (int, float, str, bool)) and len(str(v)) < 80 and k not in ("fecha", "generado"):
            out[k] = v
        if len(out) >= n:
            break
    return out


def contar_motores():
    try:
        with open(ruta("MOTORES.md"), encoding="utf-8") as f:
            return sum(1 for linea in f if re.match(r"\|\s*\d+\s*\|", linea))
    except Exception:
        return None


def resumen():
    f = str(hoy())
    nuevos, kit = {}, {}
    carpeta = ruta("data", "motores")
    for n in sorted(os.listdir(carpeta)) if os.path.isdir(carpeta) else []:
        if n.endswith(".json") and n != "resumen.json":
            d = leer("data/motores/" + n, {}) or {}
            if isinstance(d, dict) and d.get("motor"):
                nuevos[d["motor"]] = {"fecha": d.get("fecha"), "ok": d.get("ok"), "metrica": d.get("metrica"),
                                      "hoy": d.get("fecha") == f}
    for n in ("data/kit_mantenimiento.json", "data/competencia.json", "data/mejoras_competencia.json", "data/viralidad.json",
              "data/analitica.json", "data/suscriptores.json", "data/predicciones.json", "data/cola_redes.json", "data/kit_vetos.json"):
        d = leer(n)
        if d is not None:
            fe = _fecha_de(d)
            kit[os.path.basename(n)[:-5]] = {"fecha": fe, "hoy": fe == f, "datos": _escalares(d)}
    est = leer("estado.json", {}) or {}
    diario = [{"id": m.get("id"), "ok": m.get("ok"), "dato": m.get("dato")} for m in est.get("motores", [])]
    hoy_ok = sorted([k for k, v in nuevos.items() if v["hoy"] and v["ok"]] + ["kit:" + k for k, v in kit.items() if v["hoy"]])
    hoy_aviso = sorted(k for k, v in nuevos.items() if v["hoy"] and not v["ok"])
    sin_hoy = sorted([k for k in MOTORES if k != "resumen" and not nuevos.get(k, {}).get("hoy")])
    total = contar_motores()
    resultado("resumen", "motores_que_funcionaron_hoy", len(hoy_ok),
              {"motores_total": total, "motores_nuevos_lote_1": len(MOTORES_LOTE1) + 1, "motores_nuevos_lote_2": len(MOTORES_LOTE2),
               "motores_nuevos_lote_3": len(MOTORES_LOTE3), "motores_nuevos_lote_4": len(MOTORES_LOTE4), "funcionaron_hoy": hoy_ok,
               "con_avisos_hoy": hoy_aviso, "sin_ejecutar_hoy": sin_hoy,
               "metricas_nuevos": {k: v["metrica"] for k, v in nuevos.items()}, "kit": kit,
               "motor_diario": {"ultima_ejecucion": est.get("ultima_ejecucion"), "motores": diario}})
    return 0


FUNCIONES = {"enlaces": enlaces, "seo": seo, "peso": peso, "datos": datos, "accesibilidad": accesibilidad,
             "vigilancia_examenes": vigilancia_examenes, "como_se_dice": como_se_dice, "podcast": podcast,
             "imagen_diaria": imagen_diaria, "resumen": resumen}


def _todas_las_funciones():
    f = dict(FUNCIONES)
    try:
        import motores_extra2
        f.update(motores_extra2.FUNCIONES_LOTE2)
    except ImportError:
        pass
    try:
        import motores_extra3
        f.update(motores_extra3.FUNCIONES_LOTE3)
    except ImportError:
        pass
    try:
        import motores_extra4
        f.update(motores_extra4.FUNCIONES_LOTE4)
    except ImportError:
        pass
    return f


def ejecutar(nombre):
    try:
        limpiar_cache()
        FUNCIONES.update(_todas_las_funciones())
        return FUNCIONES[nombre]()
    except Exception as e:      # error grave: se anota y se devuelve 1
        import traceback
        traceback.print_exc()
        try:
            resultado(nombre, "error", str(e)[:200], {"error": str(e)[:500]}, ok=False)
        except Exception:
            pass
        return 1


def main(argv=None):
    a = [x for x in (argv if argv is not None else sys.argv[1:]) if not x.startswith("--")]
    # los valores de --max y --presupuesto-kb no son nombres de motor
    a = [x for x in a if not x.isdigit()]
    if not a or (a[0] != "todos" and a[0] not in _todas_las_funciones()):
        print("Motores:", ", ".join(MOTORES), "| todos")
        return 2
    if a[0] == "todos":
        malos = [m for m in MOTORES if ejecutar(m) != 0]
        return 1 if malos else 0
    return ejecutar(a[0])


if __name__ == "__main__":
    sys.exit(main())
