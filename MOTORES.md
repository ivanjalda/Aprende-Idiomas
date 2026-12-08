# Motores de LinguaTurbo

Catálogo de todos los motores automáticos de linguaturbo.com (repositorio `Aprende-Idiomas`). Cada motor tiene un número, hace una sola cosa y deja su resultado en un archivo que se puede medir. Los 10 últimos (27 a 36) son el lote 1 de `motores_extra.py`; sus resultados están en `data/motores/<nombre>.json` y el resumen para el director en `data/motores/resumen.json`.

Horarios en UTC. Se comprueba este catálogo con `python3 test_motores_extra.py`.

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

Total de motores: **36**

Objetivo: llegar a 70. Faltan 34.
