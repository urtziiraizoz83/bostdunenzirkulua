# Teoría musical — círculo de quintas

Sitio web estático sobre teoría de la música. La página principal es un
**círculo de quintas** con las 30 tonalidades (15 mayores + 15 menores,
contando las enarmónicas hasta 7 alteraciones). Al pinchar en una tonalidad
vas a su página, donde puedes alternar entre:

1. Diatónico
2. Con dominantes secundarias
3. Con sensibles y dominantes secundarias
4. Acordes y recursos

Idiomas: **euskera** (por defecto, en `/`) y **castellano** (en `/es/`).

Las páginas se generan con **Python** (Jinja2) y se publican en **Netlify**
desde **GitHub**. Tú solo subes las imágenes de Sibelius; el resto es automático.

---

## Cómo se monta (Python + GitHub + Netlify)

Netlify no ejecuta Python como servidor: lo usa como **generador**. En cada
push a GitHub, Netlify corre `python build.py`, que construye la carpeta
`dist/`, y publica esa carpeta. Tú trabajas con las plantillas y las imágenes;
Python arma las 62 páginas (30 tonalidades × 2 idiomas + 2 portadas).

### 1. Subir a GitHub
```bash
git init
git add .
git commit -m "Sitio de teoría musical"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/TU-REPO.git
git push -u origin main
```

### 2. Conectar en Netlify
1. En Netlify: **Add new site → Import an existing project → GitHub** y elige el repo.
2. Netlify leerá `netlify.toml` y usará automáticamente:
   - Build command: `python build.py`
   - Publish directory: `dist`
   - Python 3.12 (variable `PYTHON_VERSION`)
3. **Deploy**. En cada `git push` posterior, el sitio se reconstruye solo.

### Ver el sitio en tu ordenador (lo más sencillo)
Un solo comando: reconstruye, sirve `dist/` y abre el navegador.
```bash
python serve.py
```
Cada vez que añadas una imagen o cambies un texto, para con Ctrl+C y vuelve a
lanzar `python serve.py` (o simplemente recarga con Cmd+Shift+R si ya lo tienes
abierto y solo has reconstruido).

La primera vez, instala la dependencia:
```bash
pip install -r requirements.txt
```

**Con Go Live (opcional).** Ya viene preconfigurado en `.vscode/settings.json`
para servir `dist/` como raíz. Ejecuta antes `python build.py` y pulsa Go Live.
Importante: no uses el botón ▶ "Run" — el generador se lanza desde la terminal.

---

## Añadir tus imágenes de Sibelius

Exporta desde Sibelius a **PNG, JPG o WebP** y colócalas en la carpeta de cada
tonalidad, con estos nombres de archivo:

| Pestaña | Nombre de archivo | Dónde |
|---|---|---|
| Diatónico | `diatonico.png` | en la carpeta de cada tono |
| Con dominantes secundarias | `dominantes-secundarias.png` | en la carpeta de cada tono |
| Con sensibles y dominantes secundarias | `sensibles-dominantes.png` | en la carpeta de cada tono |
| Acordes y recursos | `acordes1.png`, `acordes2.png`, `acordes3.png`… | en la carpeta de cada tono |
| Cifrados | `cifrados.png` | **una sola**, en `img/_comun/` |

Formatos: se aceptan `.webp`, `.png`, `.jpg` y `.jpeg`. Las láminas
diatónico, dominantes secundarias y sensibles secundarias de los 30 tonos
vienen ya generadas en **WebP sin pérdida**: pesan unas 4 veces menos que en
PNG y son idénticas píxel a píxel. Si en una carpeta hay a la vez
`diatonico.webp` y `diatonico.png`, **se usa el `.webp`**. Para sustituir una
lámina por tu versión de Sibelius, borra el `.webp` correspondiente.

Dos casos especiales:

- **Acordes y recursos** admite **varias imágenes**. Numéralas `acordes1.png`,
  `acordes2.png`, `acordes3.png`… (hasta 20). En la web salen con flechas ‹ ›
  y un contador «1/3, 2/3…» para pasar de una a otra. Si solo pones una, se ve
  esa sin flechas.
- **Cifrados** es **común a todas las tonalidades**: hay un único archivo en
  `img/_comun/cifrados.png` que se muestra en todos los tonos. No hay que
  repetirlo por carpeta.

Ejemplo para Do mayor:
```
img/do-mayor/diatonico.png
img/do-mayor/dominantes-secundarias.png
img/do-mayor/sensibles-dominantes.png
img/do-mayor/acordes1.png
img/do-mayor/acordes2.png
img/do-mayor/acordes3.png
img/_comun/cifrados.png          ← compartido por todos los tonos
```

Ya están creadas las **30 carpetas** (una por tonalidad). El nombre de cada
carpeta está en `MAPA-TONALIDADES.md`. Se usan nombres como `fas-mayor` en vez
de `FA#M` porque el símbolo `#` no es válido en direcciones web y porque
`DOM`/`dom` chocarían en Windows/Mac (no distinguen mayúsculas). En la web se
ve el nombre bonito (FA♯ M); la carpeta solo es la etiqueta interna.

Si una imagen aún no existe, la página muestra un aviso «imagen no disponible»
con la ruta exacta que le falta. No hay que tocar nada más: subes la imagen,
haces push, y aparece.

### Imágenes distintas por idioma (opcional)
Si quisieras una versión distinta en euskera y castellano, crea una subcarpeta
`eu/` o `es/` dentro de la tonalidad. Se usa esa si existe; si no, la común.
```
img/do-mayor/eu/diatonico.png   # solo para euskera
img/do-mayor/diatonico.png      # común (respaldo)
```

---

## Editar los textos (¡revisa el euskera!)

Todos los textos de la interfaz están en **`data/i18n.py`**. Las cadenas en
euskera son mi mejor traducción y están marcadas con `# REVISAR`: cámbialas a
tu gusto, tú dominas el idioma. Tras editar, `python build.py` (o un push a
GitHub) las aplica.

---

## Estructura del proyecto

```
build.py                 Generador (dibuja la rueda y crea las páginas)
netlify.toml             Configuración de Netlify
requirements.txt         Dependencias (Jinja2)
data/
  keys.py                Las 30 tonalidades y la geometría del círculo
  i18n.py                Textos EUSK / CAST y modalidades
templates/               Plantillas HTML (base, portada, tonalidad)
static/css/style.css     Estilos
static/js/main.js        Cambio de modalidad sin recargar
img/<tonalidad>/         Aquí van tus PNG/JPG de Sibelius
dist/                    Salida generada (Netlify la reconstruye)
MAPA-TONALIDADES.md      Tabla nombre ↔ carpeta ↔ alteraciones
```

## Añadir contenido nuevo
- **Cambiar colores/tipografías:** `static/css/style.css` (variables al inicio).
- **Cambiar textos o traducciones:** `data/i18n.py`.
- **Añadir más modalidades:** añade el id en `MODALITIES` y su archivo en
  `MODALITY_FILE` (en `data/i18n.py`) y las etiquetas `nav_...` en cada idioma.

---

## Acordes que suenan

Cada lámina generada lleva al lado un `.json` con el mismo nombre
(`diatonico.webp` → `diatonico.json`). Contiene la zona de cada acorde en la
imagen y sus notas. En la web, al pulsar un acorde, el navegador lo sintetiza
con Web Audio: no hay archivos de audio.

- Si sustituyes una lámina por otra tuya (por ejemplo de Sibelius), **borra
  también su `.json`**, porque las zonas ya no coincidirían.
- En los ejemplos a dos pentagramas, pulsar en la clave de sol o en la de fa
  hace sonar el acorde completo.


---

## Estructura de cada página de tonalidad (versión actual)

- **Tres pestañas:** Diatónico, Con dominantes secundarias y Con sensibles
  secundarias (`diatonico`, `dominantes-secundarias`, `sensibles-dominantes`).
- **Debajo, siempre visibles, tres secciones:**
  - Acordes y recursos → `img/<tono>/acordes.webp`
  - Cadencias → `img/_comun/cadencias.webp` (común a todos los tonos)
  - Cifrados → `img/_comun/cifrados.webp` (común a todos los tonos)
- Los títulos de las secciones están en `data/i18n.py` (`sec_chords`,
  `sec_cadences`, `sec_figures`).
- La pestaña elegida se mantiene al cambiar de tono.
