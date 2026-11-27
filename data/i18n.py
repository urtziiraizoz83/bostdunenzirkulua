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
    "chords",
    "cifrados",
]

# Nombre base del archivo de imagen para cada modalidad.
# (se aceptan extensiones .png / .jpg / .jpeg)
MODALITY_FILE = {
    "diatonic": "diatonico",
    "secondary_dominants": "dominantes-secundarias",
    "leading_secondary": "sensibles-dominantes",
    "chords": "acordes",
    "cifrados": "cifrados",
}

# Modalidades con VARIAS imágenes en carrusel (acordes1, acordes2, ...).
MULTI_MODALITIES = {"chords"}

# Modalidades COMPARTIDAS por todas las tonalidades: un único archivo que vive
# en img/<SHARED_DIR>/ (no una copia por tono).
SHARED_MODALITIES = {"cifrados"}
SHARED_DIR = "_comun"

STRINGS = {
    "eu": {
        "site_title": "Musika teoria",
        "circle_title": "Kinten zirkulua",          # REVISAR
        "circle_subtitle": "Aukeratu tonalitate bat",
        "choose_key": "Aukeratu tonalitate bat zirkuluan",
        "ring_major": "Nagusiak",                    # REVISAR (mayores)
        "ring_minor": "Txikiak",                     # REVISAR (menores)
        "nav_diatonic": "Diatonikoa",
        "nav_secondary_dominants": "Bigarren mailako dominanteekin",   # REVISAR
        "nav_leading_secondary": "Sentsibleekin eta bigarren mailako dominanteekin",  # REVISAR
        "nav_chords": "Akordeak eta baliabideak",    # REVISAR
        "nav_cifrados": "Zifratuak",                 # REVISAR (cifrados)
        "back_to_circle": "Kinten zirkulua",
        "image_missing": "Irudia ez dago eskuragarri oraindik",
        "you_are_here": "Hemen zaude",               # REVISAR
        "footer": "Musika teoria — kinten zirkulua",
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
        "nav_leading_secondary": "Con sensibles y dominantes secundarias",
        "nav_chords": "Acordes y recursos",
        "nav_cifrados": "Cifrados",
        "back_to_circle": "Círculo de quintas",
        "image_missing": "Imagen no disponible todavía",
        "you_are_here": "Estás aquí",
        "footer": "Teoría musical — círculo de quintas",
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
