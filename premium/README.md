# LinguaTurbo Premium – Guías PDF descargables

Este programa crea las guías Premium en PDF (tamaño A4) de los 15 idiomas, en español y en inglés.
Usa solo los datos que ya están en los archivos del repositorio; no inventa nada.

## Qué lleva cada guía

1. Portada con el logo, el nombre LinguaTurbo, el idioma y su nombre original.
2. Tu perfil del idioma: hablantes, escritura, dificultad, horas FSI y un gráfico que lo compara con los otros 14 idiomas.
3. Verbos clave (con pronunciación y ejemplos), frases esenciales, estructuras útiles y números del 1 al 10.
4. Falsos amigos y consejos.
5. Plan de 30, 90 y 180 días.
6. Exámenes oficiales (y una página de resumen con gráfico de pesos si existe `examenes_resumen.json`).
7. "Piensa en el idioma" (si existe `metodo_cerebro.json`) y técnicas de estudio (`tecnicas.json`).
8. Registro de estudio de 30 días para imprimir.

Todas las páginas llevan el pie "LinguaTurbo · linguaturbo.com · © Community16 LLC" y el número de página.

## Cómo se usa

Desde la carpeta principal del repositorio:

```
python3 premium/generar_guias.py
```

Crea las 30 guías en `premium/dist/` (por ejemplo `premium/dist/fr-es.pdf`).

Opciones:

- `--langs en,fr` → solo esos idiomas.
- `--ui es` → solo en español (o `en` solo en inglés).
- `--out carpeta` → guarda los PDF en otra carpeta.
- `--sample` → crea solo la muestra gratis de inglés (6 primeras páginas, con la banda "Muestra gratuita / Free sample") en
  `muestras/linguaturbo-guia-ingles-muestra-es.pdf` y `muestras/linguaturbo-guia-ingles-muestra-en.pdf`.

Para comprobar que todo funciona:

```
python3 premium/test_generar.py
```

Necesita Python 3 con reportlab, matplotlib, Pillow (con raqm) y pypdf, y las fuentes Fira Sans, DejaVu Sans,
Poppins, WenQuanYi Zen Hei e IPAGothic instaladas en `/usr/share/fonts`.
