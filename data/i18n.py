# -*- coding: utf-8 -*-
"""Cadenas de texto de la interfaz en euskera (eu) y castellano (es).

⚠️  REVISA las cadenas en euskera: son mi mejor traducción, pero tú eres
quien domina el idioma. Están todas aquí para que las corrijas en un sitio.
El euskera es el idioma por defecto (página raíz "/"); el castellano cuelga
de "/es/".
"""

DEFAULT_LANG = "eu"
LANGS = ["eu", "es"]

# Prefijo de ruta por idioma. eu = raíz, es = /es/
LANG_PATH = {"eu": "", "es": "es"}

# Nombre que se muestra en el selector de idioma
LANG_LABEL = {"eu": "EUSK", "es": "CAST"}

# Atributo lang="" del <html>
HTML_LANG = {"eu": "eu", "es": "es"}

# Identificadores y orden de las modalidades (pestañas de cabecera)
MODALITIES = [
    "diatonic",
    "secondary_dominants",
    "leading_secondary",
    "cadences",      # común a todos los tonos (pestaña de otro color)
    "figures",       # común a todos los tonos (pestaña de otro color)
]

# Nombre base del archivo de imagen para cada modalidad.
# (se aceptan extensiones .png / .jpg / .jpeg)
MODALITY_FILE = {
    "diatonic": "diatonico",
    "secondary_dominants": "dominantes-secundarias",
    "leading_secondary": "sensibles-dominantes",
    "cadences": "cadencias",
    "figures": "cifrados",
}

# Secciones fijas que aparecen debajo de la lámina de la pestaña elegida:
# (id, archivo, compartida por todos los tonos)
SECTIONS = [
    ("other_chords", "otros-acordes", False),  # img/<tono>/otros-acordes.webp
    ("resources", "recursos", False),          # img/<tono>/recursos.webp
]

# Modalidades con VARIAS imágenes en carrusel (acordes1, acordes2, ...).
MULTI_MODALITIES = set()

# Modalidades COMPARTIDAS por todas las tonalidades: un único archivo que vive
# en img/<SHARED_DIR>/ (no una copia por tono).
SHARED_MODALITIES = {"cadences", "figures"}
SHARED_DIR = "_comun"

STRINGS = {
    "eu": {
        "site_title": "Musika teoria",
        "circle_title": "Bostdunen Zirkuloa",          # REVISAR
        "circle_subtitle": "Aukeratu tonalitate bat",
        "choose_key": "Aukeratu tonalitate bat zirkuluan",
        "ring_major": "Maiorrak",                    # REVISAR (mayores)
        "ring_minor": "Minorrak",                     # REVISAR (menores)
        "nav_diatonic": "Diatonikoa",
        "nav_secondary_dominants": "Dominante sekundarioekin",   # REVISAR
        "nav_leading_secondary": "Sensible sekundarioekin",  # REVISAR
        "nav_chords": "Akorde eta baliabideak",    # REVISAR
        "nav_cifrados": "Kadentziak eta zifratuak",                 # REVISAR (cifrados)
        "back_to_circle": "Bostdunen zirkulua",
        "image_missing": "Irudia ez dago eskuragarri oraindik",
        "you_are_here": "Hemen zaude",               # REVISAR
        "footer": "Musika teoria — Bostdunen zirkulua",
        "nav_cadences": "Kadentziak",
        "nav_figures": "Zifratuak",
        "sec_other_chords": "Beste akordeak",
        "sec_resources": "Baliabideak",
    },
    "es": {
        "site_title": "Teoría musical",
        "circle_title": "Círculo de quintas",
        "circle_subtitle": "Elige una tonalidad",
        "choose_key": "Elige una tonalidad en el círculo",
        "ring_major": "Mayores",
        "ring_minor": "menores",
        "nav_diatonic": "Diatónico",
        "nav_secondary_dominants": "Con dominantes secundarias",
        "nav_leading_secondary": "Con sensibles secundarias",
        "nav_chords": "Acordes y recursos",
        "nav_cifrados": "Cadencias y cifrados",
        "back_to_circle": "Círculo de quintas",
        "image_missing": "Imagen no disponible todavía",
        "you_are_here": "Estás aquí",
        "footer": "Teoría musical — círculo de quintas",
        "nav_cadences": "Cadencias",
        "nav_figures": "Cifrados",
        "sec_other_chords": "Otros acordes",
        "sec_resources": "Recursos",
    },
}


def nav_label(t, modality):
    return t["nav_" + modality]


def home_url(lang):
    p = LANG_PATH[lang]
    return "/" if p == "" else "/{}/".format(p)


def key_url(lang, slug):
    p = LANG_PATH[lang]
    return "/{}/".format(slug) if p == "" else "/{}/{}/".format(p, slug)
