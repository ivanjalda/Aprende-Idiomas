# Motores de LinguaTurbo

Catálogo de todos los motores automáticos de linguaturbo.com (repositorio `Aprende-Idiomas`). Cada motor tiene un número, hace una sola cosa y deja su resultado en un archivo que se puede medir. Los motores 27 a 36 son el lote 1 de `motores_extra.py`, los 37 a 46 el lote 2 de `motores_extra2.py`, los 47 a 56 el lote 3 de `motores_extra3.py` y los 57 a 70 el lote 4 de `motores_extra4.py`; sus resultados están en `data/motores/<nombre>.json` y el resumen para el director en `data/motores/resumen.json`.

Horarios en UTC. Se comprueba este catálogo con `python3 test_motores_extra.py`, `python3 test_motores_extra2.py`, `python3 test_motores_extra3.py` y `python3 test_motores_extra4.py`.

## Motores que ya existían

| Nº | Motor | Qué hace | Cada cuánto | Archivo | Métrica |
|---|---|---|---|---|---|
| 1 | Contenido de 15 idiomas | Lee los `lang_XX.json` y los deja listos para la web | 2 veces al día (06:10 y 18:40) | `motor.py` | idiomas cargados (de 15) en `estado.json` |
| 2 | Revisor y autocorrección | Comprueba cada idioma y, si falla, usa la última versión buena | 2 veces al día | `motor.py` | avisos y errores en `estado.json` |
| 3 | Píldora y artículo del día | Elige verbo, frase, truco, técnica y artículo del día | 2 veces al día | `motor.py` | `hoy.json`, `articulos.json` |
| 4 | Publicaciones para redes | Escribe los textos del día para Instagram, Facebook, TikTok, Pinterest y X | 2 veces al día | `motor.py` | `publicaciones.json` |
| 5 | Envío a Telegram | Manda la píldora del día a los canales en español e inglés | 1 vez al día | `motor.py` | estado `telegram` en `estado.json` |
| 6 | Mantenimiento y autorreparación | Revisa los JSON de la web, recupera del historial el que falle y comprueba que la web responde (el kit repite la parte de los JSON con su propia lista) | 2 veces al día y a diario en el kit (05:20) | `motor.py` y `kit/motores.py mantenimiento` | `mantenimiento.json` y `data/kit_mantenimiento.json` |
| 7 | Reto del día | Crea 5 preguntas nuevas cada día | 2 veces al día | `motor.py` | `reto.json` |
| 8 | Crecimiento de frases con Gemini | Añade frases nuevas a los idiomas (necesita la llave de Gemini) | 2 veces al día | `motor.py` | frases nuevas en `mejoras.json` |
| 9 | Artículo extra con IA | Escribe un artículo nuevo con Gemini (necesita la llave) | 2 veces al día | `motor.py` | artículos en `articulos.json` |
| 10 | Ideas de mejora | Apunta qué mejorar para el panel del administrador | 2 veces al día | `motor.py` | `mejoras.json` |
| 11 | Páginas de idioma | Genera las 15 páginas de idioma de la web | 2 veces al día | `motor.py` (`generar_paginas`) | 15 archivos `.html` en la raíz |
| 12 | Mapa del sitio | Reconstruye `sitemap.xml` con todas las páginas, incluidas las de `guides/say` y `guias/decir` | 2 veces al día | `motor.py` | URLs en `sitemap.xml` |
| 13 | Aviso a Bing (IndexNow) | Avisa a Bing y otros buscadores de todas las páginas | 1 vez al día | `motor.py` | resultado en el registro del motor |
| 14 | Audios propios | Crea MP3 de verbos y frases con voz neuronal | 2 veces al día | `audio.py` | total en `audios/indice.json` |
| 15 | Guías de búsqueda | Genera las guías SEO de idiomas y exámenes (inglés y español) | 2 veces al día | `guias_busqueda.py` | páginas creadas (impresas en el registro) |
| 16 | Competencia | Lee las páginas públicas de Duolingo, Babbel y Busuu y apunta cambios | 1 vez al día (05:20) | `kit/motores.py competencia` | `data/competencia.json` |
| 17 | Mejora con la competencia | Aplica una mejora comprobada a la portada a partir de lo que ya hace la competencia | 1 vez al día (05:20) | `mejora_competencia.py` | `data/mejoras_competencia.json` |
| 18 | Preparar publicación | Prepara la publicación del día con aviso a Telegram y botón «No publicar» | 1 vez al día (08:05) | `kit/motores.py preparar` | `data/cola_redes.json` |
| 19 | Salir (publicación con veto) | Publica en Facebook pasadas 2 horas si nadie pulsa «No publicar» | cada hora (:35) | `kit/motores.py salir` | `data/cola_redes.json` |
| 20 | Viralidad | Puntúa ganchos, horarios y redes con alcance real | 1 vez al día (05:20) | `kit/motores.py viralidad` | `data/viralidad.json` |
| 21 | Analítica | Lee el resumen anónimo de visitas | 1 vez al día (05:20) | `kit/motores.py analitica` | `data/analitica.json` |
| 22 | Suscriptores | Guarda el recuento de suscriptores gratis y Premium | 1 vez al día (05:20) | `kit/motores.py suscriptores` | `data/suscriptores.json` |
| 23 | Predicciones | Resumen y previsión de la semana siguiente | lunes 08:00 | `kit/motores.py predicciones` | `data/predicciones.json` |
| 24 | Director para YARVIS | Lee las ejecuciones y el estado de la web y se lo cuenta a YARVIS | cada 3 horas | `yarvis/director.py` | `yarvis/estado.json` |
| 25 | Guías PDF Premium | Crea una guía PDF por idioma y por idioma de la web | bajo demanda | `premium/generar_guias.py` | PDF en `premium/dist` |
| 26 | Servicio de suscriptores y Telegram personal | Guarda suscriptores, envía la píldora privada y avisa de nuevas suscripciones (Cloudflare) | continuo | `cloudflare/worker.js` | suscripciones y avisos del Worker |

## Motores nuevos (lote 1, `motores_extra.py`)

Se ejecutan cada día con `.github/workflows/motores-extra.yml` (07:25 y recuperación a las 19:55, solo si hoy no se hizo) o a mano con `python3 motores_extra.py <motor> [--seco]`.

| Nº | Motor | Qué hace | Cada cuánto | Archivo | Métrica |
|---|---|---|---|---|---|
| 27 | `enlaces` | Revisa los enlaces internos de todas las páginas y lista los rotos | diario | `motores_extra.py enlaces` | `enlaces_revisados` (y rotos en el detalle) |
| 28 | `seo` | Puntúa de 0 a 100 el título, descripción, h1, canonical, hreflang y JSON-LD de cada página | diario | `motores_extra.py seo` | `nota_media_0_100` (y las 10 peores) |
| 29 | `peso` | Mide lo que pesa cada página con su CSS y JS contra un presupuesto de 300 KB | diario | `motores_extra.py peso` | `paginas_sobre_presupuesto` |
| 30 | `datos` | Busca traducciones que faltan, ejemplos vacíos y duplicados en los 15 idiomas | diario | `motores_extra.py datos` | `problemas_en_datos` (por idioma) |
| 31 | `accesibilidad` | Cuenta imágenes sin `alt`, botones sin texto y páginas sin `lang` | diario | `motores_extra.py accesibilidad` | `problemas_de_accesibilidad` |
| 32 | `vigilancia_examenes` | Descarga las fuentes oficiales de los exámenes y avisa si el texto cambió para revisar el resumen | diario | `motores_extra.py vigilancia_examenes` | `cambios_detectados` |
| 33 | `como_se_dice` | Crea hasta 20 páginas nuevas al día «How to say X in <idioma>» / «Cómo se dice X en <idioma>» con frases reales, más un índice | diario | `motores_extra.py como_se_dice` | `paginas_totales` |
| 34 | `podcast` | Mantiene `podcast.xml` (LinguaTurbo Daily Pill) con un episodio al día y los últimos 60 | diario | `motores_extra.py podcast` | `episodios_en_el_feed` |
| 35 | `imagen_diaria` | Crea la imagen cuadrada (1080 x 1080) de la publicación del día con logo, palabra y traducción; guarda las últimas 14 | diario | `motores_extra.py imagen_diaria` | `imagenes_guardadas` |
| 36 | `resumen` | Junta todos los resultados (nuevos, kit y `estado.json`) en `data/motores/resumen.json` para el director | diario | `motores_extra.py resumen` | `motores_que_funcionaron_hoy` |

## Motores nuevos (lote 2, `motores_extra2.py`)

Se ejecutan en el mismo flujo que el lote 1 (`.github/workflows/motores-extra.yml`) o a mano con `python3 motores_extra.py <motor> [--seco]`. No usan internet. El motor `resumen` (36) los incluye.

| Nº | Motor | Qué hace | Cada cuánto | Archivo | Métrica |
|---|---|---|---|---|---|
| 37 | `boletin` | Prepara el boletín semanal en español e inglés (HTML de correo con logo, 5 frases reales con traducción, una guía, el test con reloj y el enlace de baja). No lo envía: el envío por Brevo lo autoriza el dueño | cada lunes (y si falta el de la semana) | `motores_extra2.py boletin` | `boletines_listos` (en `data/boletin/AAAA-Www-es.html` y `-en.html`) |
| 38 | `enlazado` | Añade a cada página de `guides/say` y `guias/decir` un bloque `<!-- enlazado -->` con 4 enlaces a otras frases del mismo idioma y uno a la página del idioma; reparte los enlaces para que no queden páginas huérfanas | diario | `motores_extra2.py enlazado` | `enlaces_internos_anadidos` (y huérfanas antes y después) |
| 39 | `huecos` | Compara los 15 idiomas (verbos, frases, estructuras, ejemplos y pronunciaciones vacías) y lista los que están por debajo de la media. Solo informa | diario | `motores_extra2.py huecos` | `huecos` |
| 40 | `revision_tecnica` | Comprueba CNAME, robots.txt (con su línea Sitemap), sitemap.xml sin URLs rotas, manifest.json, favicon y 404.html; crea robots.txt y 404.html si faltan | diario | `motores_extra2.py revision_tecnica` | `comprobaciones_ok` (de `total`) |
| 41 | `feed` | Mantiene `feed.xml` (Atom) con las 30 páginas más recientes de `guides/` y `guias/` y lo enlaza desde las dos portadas de guías | diario | `motores_extra2.py feed` | `entradas` |
| 42 | `pin_diario` | Crea la imagen vertical 1000 x 1500 para Pinterest con logo, frase del día y linguaturbo.com; guarda las últimas 14 | diario | `motores_extra2.py pin_diario` | `imagen_creada` (`img/pin/AAAA-MM-DD.png`) |
| 43 | `og_idiomas` | Crea una imagen 1200 x 630 por idioma (`img/og/<code>.png`, con logo, bandera o código, nombre en inglés y español, y lema) y la usa como `og:image` de las páginas de idioma. Solo crea las que faltan | diario | `motores_extra2.py og_idiomas` y `motor.py` (`pagina_idioma`) | `imagenes_og` (y páginas con og propia) |
| 44 | `duplicados` | Busca títulos y descripciones repetidos o casi iguales entre todas las páginas. Solo informa | diario | `motores_extra2.py duplicados` | `grupos_de_duplicados` |
| 45 | `claves_traduccion` | Compara las claves de `T.es` y `T.en` de `app.js` y `turbo.js` (con análisis de texto y, si hay node, comprobación de los textos) | diario | `motores_extra2.py claves_traduccion` | `claves_que_faltan` |
| 46 | `tamano_repo` | Mide `audios/`, `img/`, `guides/`, `guias/`, `data/` y el total frente a un presupuesto de 800 MB (GitHub Pages admite 1 GB) y avisa si al ritmo actual se pasaría en menos de 90 días | diario | `motores_extra2.py tamano_repo` | `mb_totales` (y `dias_hasta_el_limite`) |

## Motores nuevos (lote 3, `motores_extra3.py`)

Se ejecutan en el mismo flujo diario (`.github/workflows/motores-extra.yml`, antes de `resumen`) o a mano con `python3 motores_extra.py <motor> [--seco]`. No usan internet, no publican nada y todo sale de los datos del repositorio. El motor `resumen` (36) los incluye. El vídeo necesita `ffmpeg` (el flujo lo instala; si falta, el motor lo detecta y sigue sin fallar).

| Nº | Motor | Qué hace | Cada cuánto | Archivo | Métrica |
|---|---|---|---|---|---|
| 47 | `paginas_verbos` | Crea hasta 20 páginas nuevas al día «<verbo> in <Language>: meaning, examples and pronunciation» (`guides/verbs/`) y «<verbo> en <idioma>: significado, ejemplos y pronunciación» (`guias/verbos/`) solo con los verbos reales de `lang_*.json` (ejemplo con traducción, pronunciación, audio si existe, hreflang EN/ES, FAQ y JSON-LD), más un índice por carpeta | diario | `motores_extra3.py paginas_verbos` | `paginas_totales` (y nuevas hoy) |
| 48 | `paginas_estructuras` | Igual con las estructuras gramaticales (`patterns`): `guides/patterns/` y `guias/estructuras/`, hasta 10 páginas nuevas al día | diario | `motores_extra3.py paginas_estructuras` | `paginas_totales` |
| 49 | `paginas_numeros` | Una página por idioma «Numbers in <Language>» / «Los números en <idioma>» con el campo `numbers` y su pronunciación (`guides/numbers/`, `guias/numeros/`); solo crea las que faltan | diario | `motores_extra3.py paginas_numeros` | `paginas_totales` |
| 50 | `comparativas_examenes` | Páginas «<Examen A> vs <Examen B>» solo entre exámenes del mismo idioma de `examenes_resumen.json` (formato, duración, nivel, organismo y fuente oficial tal cual vienen; `guides/compare/`, `guias/comparar/`); no duplica IELTS vs TOEFL, que ya existía | diario | `motores_extra3.py comparativas_examenes` | `comparativas_totales` |
| 51 | `tarjetas_repaso` | Mazo CSV de tarjetas para Anki (frente;reverso;etiquetas, UTF-8) por idioma con verbos, frases y estructuras reales en `descargas/tarjetas/<code>-es.csv` y `-en.csv`, y página índice ES/EN con botón al registro gratis. Solo regenera si cambian los datos (huella) | diario | `motores_extra3.py tarjetas_repaso` | `mazos_disponibles` |
| 52 | `guion_video` | Guion diario de vídeo corto (15–30 s) para TikTok, Reels y Shorts en español e inglés con la frase del día (gancho, frase, pronunciación, verbo de apoyo con ejemplo y llamada a linguaturbo.com) en `data/guiones/AAAA-MM-DD.json`. No publica nada | diario | `motores_extra3.py guion_video` | `guiones_creados` |
| 53 | `video_diario` | Con ffmpeg crea un vídeo vertical 1080x1920 de 6–12 s (`video/diario/AAAA-MM-DD.mp4`) con la imagen del día (`img/pin/`) y el audio MP3 real de la frase repetido 2 veces con pausa (H.264 `-preset veryfast` + AAC). Conserva los 7 últimos y vigila que cada uno pese menos de 2 MB. No publica nada | diario | `motores_extra3.py video_diario` | `videos_guardados` |
| 54 | `sitemap_imagenes` | Crea `sitemap-imagenes.xml` (espacio de nombres image de Google) con las imágenes propias de `img/og/`, `img/pin/` e `img/diaria/` asociadas a sus páginas, y lo enlaza en `robots.txt` | diario | `motores_extra3.py sitemap_imagenes` | `imagenes_listadas` |
| 55 | `hreflang_pares` | Comprueba que cada página EN de `guides/` tenga su pareja ES con hreflang recíproco (y al revés), arregla los que faltan cuando la pareja existe y lista las que no tienen pareja | diario | `motores_extra3.py hreflang_pares` | `pares_correctos` (de `pares_en_total`, y arreglados) |
| 56 | `tipos_schema` | Inventario de todos los JSON-LD (tipos, campos obligatorios de Article, Course, FAQPage, BreadcrumbList, ItemList, Organization, HowTo) y lista de los que no se leen o les faltan campos. Solo informa | diario | `motores_extra3.py tipos_schema` | `paginas_con_problemas` |

## Motores nuevos (lote 4, `motores_extra4.py`)

Se ejecutan en el mismo flujo diario (`.github/workflows/motores-extra.yml`, antes de `resumen`; `salud_motores` y `aviso_fallos` van al final) o a mano con `python3 motores_extra.py <motor> [--seco]`. Solo `enlaces_externos`, `precios_competencia` y `aviso_fallos` usan internet (en `--seco` no usan nada); `pdf_gancho` necesita `reportlab` y `imagenes_optimizar` necesita `Pillow` (el flujo los instala; si faltan, el motor lo detecta y no falla). No tocan precios, pagos, textos legales ni datos de usuarios. El motor `resumen` (36) los incluye.

| Nº | Motor | Qué hace | Cada cuánto | Archivo | Métrica |
|---|---|---|---|---|---|
| 57 | `embudo_cta` | Revisa que cada página de contenido (`guides/`, `guias/` con subcarpetas y las 15 páginas de idioma de la raíz) enlace al registro gratis (`#cuenta`) y al test con reloj (`#simulacro`); si falta algo añade un bloque `<!-- cta -->` en español o inglés según la página, sin precios | diario | `motores_extra4.py embudo_cta` | `pct_paginas_con_llamada` |
| 58 | `pdf_gancho` | Crea un PDF gratis por idioma con el logo: «Las 20 frases que más se usan en <idioma>» (ES) y «The 20 most used phrases in <Language>» (EN) en `descargas/pdf/` con `reportlab`, más una página índice ES/EN con botón al registro gratis (`guides/free-pdfs/`, `guias/pdf-gratis/`). Se revisa cada semana y solo regenera un PDF si cambian los datos | diario (revisión semanal) | `motores_extra4.py pdf_gancho` | `pdfs` |
| 59 | `quiz_semanal` | Una página nueva cada semana (`guides/quiz/AAAA-Www.html` y `guias/test/AAAA-Www.html`) con 10 preguntas de opción múltiple con verbos y frases reales de 10 idiomas distintos; la respuesta se ve al pulsar (`<details>`, sin JavaScript), con botones de compartir y enlace al test con reloj; más índice por carpeta | semanal (se comprueba a diario) | `motores_extra4.py quiz_semanal` | `quizzes_publicados` |
| 60 | `palabra_dia_archivo` | Una página por día «Word of the day» / «Palabra del día» (`guides/word-of-the-day/`, `guias/palabra-del-dia/`) con el verbo del día (el mismo de `imagen_diaria`), su ejemplo, audio si existe y la frase del día, más un archivo con índice paginado (30 días por página) | diario | `motores_extra4.py palabra_dia_archivo` | `dias_archivados` |
| 61 | `calendario_contenido` | Plan editorial de los próximos 30 días en `data/calendario.json`: idioma, frase, verbo, tema de la semana de `motor.py` y red principal de cada día; sale de las mismas funciones de `motor.py` que usan preparar, imagen_diaria y podcast | diario | `motores_extra4.py calendario_contenido` | `dias_planificados` |
| 62 | `salud_motores` | Lee los resultados de `data/motores/*.json` y `data/kit_*.json`, guarda en `data/motores/salud.json` por motor los días seguidos OK o con fallo y la última ejecución (con el historial de git la primera vez) y marca «en peligro» a los que llevan 2 fallos seguidos o 2 días sin ejecutarse | diario (casi al final) | `motores_extra4.py salud_motores` | `motores_sanos` (de `motores_total`) |
| 63 | `aviso_fallos` | Si `salud_motores` marca algún motor «en peligro», crea o actualiza UNA incidencia de GitHub «Motores en peligro (LinguaTurbo)» con la lista (necesita `GITHUB_TOKEN` con permiso `issues: write`) y la cierra cuando todo vuelve a estar sano. En seco o sin token solo dice lo que haría | diario (justo antes de resumen) | `motores_extra4.py aviso_fallos` | `incidencias_abiertas` |
| 64 | `ortografia` | Revisa los textos de `T.es` y `T.en` (`app.js`, `turbo.js`) y de las páginas generadas: palabras repetidas seguidas, dobles espacios, espacio antes de signo, `¿ ¡` sin cerrar en español y minúscula tras punto. Solo informa con la lista | diario | `motores_extra4.py ortografia` | `avisos` |
| 65 | `enlaces_externos` | Comprueba con internet el código HTTP de los enlaces externos (fuentes oficiales de exámenes y demás), 60 por ejecución en rotación y con espera entre peticiones; sin red no falla y 401, 403, 405, 429 y 503 no cuentan como roto | diario | `motores_extra4.py enlaces_externos` | `rotos` |
| 66 | `cobertura_audio` | Calcula el porcentaje de verbos, frases y ejemplos con audio propio por idioma (`audios/indice.json`) y deja en `data/audio_prioridad.json` los idiomas con menos cobertura; `audio.py` los hace antes (`orden_idiomas()`) | diario | `motores_extra4.py cobertura_audio` | `pct_total_con_audio` |
| 67 | `precios_competencia` | Cada semana guarda el texto de precios público de Duolingo Super, Babbel y Busuu (sus páginas oficiales de precios) y avisa si cambia, solo para el estudio de precios del dueño. No cambia nada de LinguaTurbo; sin red no falla | semanal (el flujo es diario) | `motores_extra4.py precios_competencia` | `cambios_detectados` |
| 68 | `botones_compartir` | Añade a cada página de contenido un bloque `<!-- compartir -->` con enlaces para compartir (WhatsApp, X, Facebook, Telegram y copiar enlace) con la URL y el título de la página, sin scripts de terceros | diario | `motores_extra4.py botones_compartir` | `paginas_con_botones` |
| 69 | `schema_completar` | Completa en los JSON-LD `Article` lo que falta: `datePublished` (primer commit de la página en git), `dateModified` y `author` (Organization LinguaTurbo). No añade `offers` a `Course`. Guarda las fechas en `data/fechas_paginas.json`, que también lee `guias_busqueda.py` | diario | `motores_extra4.py schema_completar` | `campos_completados` |
| 70 | `imagenes_optimizar` | Optimiza los PNG y JPG propios de más de 200 KB (Pillow, PNG sin pérdida comprobando los píxeles, JPG con calidad 90, mismas dimensiones) y guarda los KB ahorrados; nunca toca los logos | diario | `motores_extra4.py imagenes_optimizar` | `kb_ahorrados` |

Total de motores: **70**

Objetivo cumplido: 70 motores.

<!-- motores80:inicio -->
## Camino a 80 motores: catálogo del Equipo Babel (LinguaTurbo)

Informa a ALTAIR con `INFORME_AL_DIRECTOR.md` cada día. Todo se ejecuta en `motores80/ejecutar.py` (un solo flujo diario, hilos en paralelo).

- Motores reales ya existentes: **70**
- Motores nuevos (`motores80/`): **64** (de ellos de ventas/captación: **34**)
- **Total: 134**

### Motores que ya existían (se mantienen)

| Motor | Qué hace | Archivo | Cuándo | Estado |
|---|---|---|---|---|
| Motor 1 (Contenido de 15 idiomas) | Contenido de 15 idiomas | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 2 (Revisor y autocorrección) | Revisor y autocorrección | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 3 (Píldora y artículo del día) | Píldora y artículo del día | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 4 (Publicaciones para redes) | Publicaciones para redes | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 5 (Envío a Telegram) | Envío a Telegram | `motor.py` | diario | existente, en servicio |
| Motor 6 (Mantenimiento y autorreparación) | Mantenimiento y autorreparación | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 7 (Reto del día) | Reto del día | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 8 (Crecimiento de frases con Gemini) | Crecimiento de frases con Gemini | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 9 (Artículo extra con IA) | Artículo extra con IA | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 10 (Ideas de mejora) | Ideas de mejora | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 11 (Páginas de idioma) | Páginas de idioma | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 12 (Mapa del sitio) | Mapa del sitio | `motor.py` | 2 veces al día | existente, en servicio |
| Motor 13 (Aviso a Bing (IndexNow)) | Aviso a Bing (IndexNow) | `motor.py` | diario | existente, en servicio |
| Motor 14 (Audios propios) | Audios propios | `audio.py` | 2 veces al día | existente, en servicio |
| Motor 15 (Guías de búsqueda) | Guías de búsqueda | `guias_busqueda.py` | 2 veces al día | existente, en servicio |
| Motor 16 (Competencia) | Competencia | `kit/motores.py` | diario | existente, en servicio |
| Motor 17 (Mejora con la competencia) | Mejora con la competencia | `mejora_competencia.py` | diario | existente, en servicio |
| Motor 18 (Preparar publicación) | Preparar publicación | `kit/motores.py` | diario | existente, en servicio |
| Motor 19 (Salir (publicación con veto)) | Salir (publicación con veto) | `kit/motores.py` | cada hora | existente, en servicio |
| Motor 20 (Viralidad) | Viralidad | `kit/motores.py` | diario | existente, en servicio |
| Motor 21 (Analítica) | Analítica | `kit/motores.py` | diario | existente, en servicio |
| Motor 22 (Suscriptores) | Suscriptores | `kit/motores.py` | diario | existente, en servicio |
| Motor 23 (Predicciones) | Predicciones | `kit/motores.py` | lunes | existente, en servicio |
| Motor 24 (Director para YARVIS) | Director para YARVIS | `yarvis/director.py` | cada 3 h | existente, en servicio |
| Motor 25 (Guías PDF Premium) | Guías PDF Premium | `premium/generar_guias.py` | bajo demanda | existente, en servicio |
| Motor 26 (Suscriptores y Telegram personal) | Suscriptores y Telegram personal | `cloudflare/worker.js` | continuo | existente, en servicio |
| Motores 27 a 70 (lotes 1-4) | Catálogo completo de 44 motores en el MOTORES.md original (enlaces, SEO, peso, datos, accesibilidad, vigilancia de exámenes, páginas «cómo se dice», podcast, imagen y vídeo diarios, hreflang, schema, embudo, PDF gancho, quiz semanal, palabra del día, calendario, salud, ortografía, enlaces externos, audio, precios de la competencia, compartir, imágenes) | `motores_extra*.py` | diario | existente, en servicio |

### Motores nuevos

| Id | Motor | Área | Ventas | Qué hace | Fuente | Frecuencia | Último estado |
|---|---|---|---|---|---|---|---|
| `q08_sitemap_cobertura` | Cobertura del mapa del sitio | seo |  | Compara las páginas indexables con las del sitemap.xml y lista las que faltan (propuesta; el sitemap lo regenera su motor). | archivos del repositorio | diaria | ok |
| `q09_robots_noindex` | Robots y noindex | seo |  | Revisa robots.txt (sitemap declarado, nada bloqueado por error) y páginas con noindex. | archivos del repositorio | diaria | ok |
| `q12_bloqueo_render` | Scripts que frenan la carga | rendimiento |  | Cuenta scripts externos sin defer/async dentro del head. | archivos del repositorio | diaria | ok |
| `q13_ancho_completo` | Regla de ancho completo | diseno |  | Busca en los CSS y estilos incrustados límites de ancho (max-width fijo) en contenedores principales; la regla del dueño es ocupar toda la pantalla. | archivos del repositorio | diaria | ok |
| `q15_legibilidad` | Legibilidad | contenido |  | Longitud media de frase por página; marca las de más de 28 palabras. | archivos del repositorio | diaria | ok |
| `q16_contenido_fresco` | Contenido que envejece | contenido |  | Lista las páginas de contenido sin cambios en más de 180 días para refrescarlas. | archivos del repositorio | diaria | ok |
| `q17_contenido_delgado` | Contenido escaso | contenido |  | Páginas indexables con menos de 250 palabras de texto. | archivos del repositorio | diaria | ok |
| `q18_contenido_duplicado` | Contenido duplicado | contenido |  | Detecta pares de páginas con más del 85 % de frases iguales (huellas de 5 palabras). | archivos del repositorio | diaria | ok |
| `q19_canibalizacion` | Canibalización de palabras clave | seo |  | Páginas distintas que compiten por el mismo h1. | archivos del repositorio | diaria | ok |
| `q20_paridad_bilingue` | Paridad español-inglés | contenido |  | Comprueba que cada página tenga su pareja en el otro idioma (hreflang o carpeta en/). | archivos del repositorio | diaria | ok |
| `q21_correo_marca` | Correo de contacto de la marca | legal |  | Verifica que la web solo muestre el correo propio de la marca y no el personal del dueño. | archivos del repositorio | diaria | ok |
| `q22_legal_avisos` | Páginas legales y avisos | legal |  | Comprueba privacidad, términos/aviso legal, cookies y los avisos propios del sector (no es asesoramiento, no sustituye al médico...). | archivos del repositorio | diaria | ok |
| `q23_secretos_escaneo` | Búsqueda de claves filtradas | seguridad |  | Escanea todo el repositorio público buscando llaves, tokens y claves privadas (nunca imprime el valor). | archivos del repositorio | diaria | ok |
| `q24_workflows_salud` | Salud de las automatizaciones | fiabilidad |  | Mira las últimas ejecuciones de GitHub Actions y cuenta los fallos por automatización. | API de GitHub Actions | diaria | ok |
| `q25_cron_deriva` | Horarios que no se cumplen | fiabilidad |  | Compara las automatizaciones programadas con su última ejecución para ver cuáles no arrancan a su hora. | API de GitHub Actions | diaria | ok |
| `q26_minutos_actions` | Minutos de ejecución al día | coste |  | Suma la duración de las ejecuciones de las últimas 24 h (repositorio público: gratis, pero se vigila). | API de GitHub Actions | diaria | ok |
| `q27_tamano_repo` | Tamaño del repositorio | coste |  | Detecta los archivos más grandes y el tamaño total para no acercarse a los límites de GitHub Pages (1 GB). | archivos del repositorio | diaria | ok |
| `q28_terceros` | Scripts y recursos de terceros | seguridad |  | Lista los dominios externos que cargan scripts o estilos (privacidad y velocidad). | archivos del repositorio | diaria | ok |
| `q29_contenido_mixto` | Recursos http inseguros | seguridad |  | Busca src/href con http:// (contenido mixto) en las páginas. | archivos del repositorio | diaria | ok |
| `q30_sitio_vivo` | Sitio en vivo y certificado | fiabilidad |  | Comprueba que la portada responda, el tiempo de carga y los días que quedan del certificado HTTPS. | web pública | diaria | ok |
| `q31_json_validez` | Archivos de datos válidos | fiabilidad |  | Abre todos los JSON de data/ y lista los que no se pueden leer. | archivos del repositorio | diaria | ok |
| `q32_pwa_manifest` | App instalable (manifest) | tecnica |  | Comprueba que el manifest y los iconos existan y estén enlazados. | archivos del repositorio | diaria | ok |
| `q33_widgets_presentes` | Asistente y analítica en cada página | comunidad |  | Comprueba que las páginas principales carguen el asistente virtual y la analítica propia. | archivos del repositorio | diaria | ok |
| `q35_velocidad_pagespeed` | Velocidad medida por Google | rendimiento |  | Pide a PageSpeed Insights la nota móvil de la portada y de una página rotativa. | API gratuita PageSpeed | semanal | sin ejecutar |
| `q36_cadena_ia` | Cadena de IA gratuita | ia |  | Comprueba qué llaves de IA gratuitas existen (sin mostrarlas) para que los borradores no se queden sin respaldo. | archivos del repositorio | diaria | aviso |
| `q38_actividad_git` | Actividad del repositorio | fiabilidad |  | Resume los commits de las últimas 24 h por autor/automatización. | archivos del repositorio | diaria | ok |
| `q39_integridad_indexnow` | Clave de búsqueda IndexNow | seo |  | Comprueba que la clave de IndexNow esté publicada en la raíz para que Bing acepte los avisos. | archivos del repositorio | diaria | ok |
| `v01_brecha_palabras` | Brecha de palabras clave | seo | sí | Cruza las palabras clave de la marca con títulos, h1, h2 y URLs de la web y lista las que no tienen página propia. | archivos del repositorio | diaria | ok |
| `v02_landings_borrador` | Borradores de páginas de búsqueda | seo | sí | Escribe, listo para subir, el borrador HTML de las 3 páginas nuevas más rentables de la brecha de palabras (rotando cada día). | archivos del repositorio | diaria | ok |
| `v03_faq_schema` | FAQ con datos estructurados | seo | sí | Añade JSON-LD FAQPage a las páginas que ya muestran preguntas (details/summary) y aún no lo tienen. Cambio en vivo y seguro. | archivos del repositorio | diaria | ok |
| `v04_titulos_ctr` | Títulos que atraen clics | seo | sí | Detecta títulos largos, cortos o sin marca y propone una reescritura con h1 + marca. | archivos del repositorio | diaria | ok |
| `v06_pinterest_pines` | Calendario de Pinterest | social | sí | Plan de 14 días de pines (título, descripción, tablero, enlace con UTM) con la imagen real de la página. | archivos del repositorio | diaria | ok |
| `v07_tiktok_guiones` | Guiones de TikTok/Shorts | social | sí | 7 guiones de 20-30 s con gancho de 3 segundos, 3 puntos de la propia página y llamada a la acción. | archivos del repositorio | diaria | ok |
| `v08_instagram_calendario` | Calendario de Instagram | social | sí | 7 publicaciones con texto, hashtags y esquema de carrusel sacados de páginas reales. | archivos del repositorio | diaria | ok |
| `v09_youtube_titulos` | Títulos y descripciones de YouTube | social | sí | Títulos (<60), descripciones y capítulos a partir de las secciones h2 de las mejores páginas. | archivos del repositorio | diaria | ok |
| `v10_email_bienvenida` | Secuencia de bienvenida por correo | email | sí | Borrador de 5 correos de bienvenida para Brevo con las páginas reales de la web (solo borrador, nunca se envía). | archivos del repositorio | diaria | ok |
| `v11_email_reactivacion` | Reactivación y recuperación de altas | email | sí | Borrador de flujo de reactivación (30/60/90 días sin abrir) y de recuperación de quien empezó el alta y no terminó. | archivos del repositorio | diaria | ok |
| `v12_newsletter_semana` | Boletín semanal | email | sí | Boletín de la semana con las páginas más nuevas o actualizadas de la web. | archivos del repositorio | diaria | ok |
| `v13_lead_magnets` | Imanes de suscriptores | email | sí | Ideas de regalo gratuito (lista de comprobación, plantilla, mini-guía) a partir de los temas con más páginas. | archivos del repositorio | diaria | ok |
| `v14_cta_auditoria` | Auditoría de llamadas a la acción | cro | sí | Lista las páginas con contenido que no enlazan a ninguna página de conversión y propone dónde colocar el botón. | archivos del repositorio | diaria | ok |
| `v15_embudo_mapa` | Mapa del embudo | cro | sí | Calcula cuántos clics hay desde cada página hasta la conversión y señala las que están a más de 3. | archivos del repositorio | diaria | ok |
| `v16_cro_movil` | Conversión en móvil | cro | sí | Comprueba viewport, imágenes sin tamaño, texto sin respiración y si la llamada a la acción aparece en el primer pantallazo. | archivos del repositorio | diaria | ok |
| `v17_afiliados_alianzas` | Alianzas y afiliados | alianzas | sí | Busca categorías de socios y redacta la búsqueda y el mensaje de contacto (sin inventar empresas). | archivos del repositorio | diaria | ok |
| `v18_foros_respuestas` | Respuestas útiles para foros | comunidad | sí | Borradores de respuestas útiles (con aviso de afiliación) a preguntas frecuentes de Reddit/Quora, tomadas de las dudas de la propia web. | archivos del repositorio | diaria | ok |
| `v19_marketplace_borradores` | Fichas para tiendas externas | marketplace | sí | Fichas listas para Gumroad, Hotmart, KDP, Udemy, Etsy... a partir del contenido real de la web. | archivos del repositorio | diaria | ok |
| `v20_backlinks_directorios` | Directorios y enlaces entrantes | alianzas | sí | Lista de comprobación de directorios y comunidades gratuitas donde dar de alta la web, con seguimiento de lo ya hecho. | archivos del repositorio | diaria | ok |
| `v21_notas_prensa` | Notas de prensa | alianzas | sí | Nota de prensa y mensaje a periodistas/bloggers a partir del contenido más nuevo. | archivos del repositorio | diaria | ok |
| `v22_precios_propuesta` | Propuesta de planes y precios | precios | sí | Revisa los planes de negocio.json y propone estructura de precios (solo propuesta: nunca toca precios ni pagos). | archivos del repositorio | diaria | ok |
| `v23_prueba_social` | Prueba social real | cro | sí | Localiza páginas clave sin testimonios ni cifras reales y prepara la forma de pedir opiniones (no inventa reseñas). | archivos del repositorio | diaria | ok |
| `v24_utm_enlaces` | Hoja de enlaces con UTM | social | sí | Genera la hoja de enlaces con UTM por canal para las 20 páginas principales, para saber qué red vende. | archivos del repositorio | diaria | ok |
| `v25_clusters_contenido` | Grupos de contenido | seo | sí | Agrupa páginas por tema, elige la página eje y detecta páginas huérfanas sin enlaces entrantes. | archivos del repositorio | diaria | ok |
| `v26_calendario_estacional` | Calendario estacional | social | sí | Próximos 60 días de fechas que mueven búsquedas en este nicho, con idea de contenido y de campaña. | archivos del repositorio | diaria | ok |
| `v27_comparativas` | Páginas «X frente a Y» | seo | sí | Propone páginas de comparación y alternativas (búsquedas de compra) con esquema listo para redactar. | archivos del repositorio | diaria | ok |
| `v28_preguntas_gente` | Preguntas de la gente | seo | sí | Genera las preguntas típicas (precio, mejor opción, errores, paso a paso) por palabra clave y marca cuáles ya responde alguna página. | archivos del repositorio | diaria | ok |
| `v29_b2b_alianzas` | Ventas a empresas e instituciones | alianzas | sí | Borradores de mensaje a empresas/instituciones que podrían usar o recomendar la web (solo borradores). | archivos del repositorio | diaria | ok |
| `v30_referidos` | Programa de recomendación | email | sí | Diseño del programa «trae a un amigo» con texto del correo y reglas, sin tocar pagos. | archivos del repositorio | diaria | ok |
| `v31_metricas_ventas` | Métricas de ventas y altas | cro | sí | Lee los datos de suscriptores y analítica del propio repo y calcula la tendencia de altas. | archivos del repositorio | diaria | ok |
| `v32_og_social` | Vista previa al compartir | seo | sí | Añade en vivo og:title, og:description y og:url a las páginas que no los tienen, para que se vean bien al compartirlas. | archivos del repositorio | diaria | ok |
| `v33_imagenes_discover` | Imágenes grandes para Discover | seo | sí | Comprueba que la imagen og de cada página sea de al menos 1200 px (requisito de Google Discover y buenas vistas previas). | archivos del repositorio | diaria | ok |
| `v34_schema_oportunidades` | Oportunidades de datos estructurados | seo | sí | Detecta qué tipo de dato estructurado encaja en cada página (Article, HowTo, Recipe, Course, Breadcrumb) y falta. | archivos del repositorio | diaria | ok |
| `v36_intencion_cobertura` | Cobertura de intención de búsqueda | seo | sí | Clasifica las páginas en aprender, comparar y comprar y propone las etapas que faltan. | archivos del repositorio | diaria | ok |
| `x01_aprendizaje` | Aprendizaje: utilidad de cada motor | mejora |  | Puntúa de 0 a 100 la utilidad de cada motor en sus últimas 30 ejecuciones (fiabilidad, aporte y novedad) y deja el ranking. | archivos del repositorio | diaria | ok |
| `x02_evolucion` | Evolución: propuestas de reemplazo y huecos | mejora |  | Propone sustituir el 10 % de motores menos útiles y crear motores nuevos para las áreas con huecos. Solo propone: nunca borra ni apaga nada. | archivos del repositorio | diaria | ok |
| `x03_informe_director` | Informe diario al director | mejora |  | Compone INFORME_AL_DIRECTOR.md: ventas, cinco acciones principales, qué necesita al dueño y estado de los motores. | archivos del repositorio | diaria | ok |

Reglas: los motores solo actúan dentro de este negocio; los cambios en vivo se limitan a arreglos seguros de la web (alt, meta, FAQ, vista previa); precios, pagos, Stripe, descuentos, correos a clientes y publicaciones públicas son siempre propuesta o pasan por el aviso de Telegram «🚫 No publicar».

— Equipo Babel, LinguaTurbo (reporta a ALTAIR)
<!-- motores80:fin -->
