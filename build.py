# -*- coding: utf-8 -*-
"""Generador del sitio estático «Teoría musical — círculo de quintas».

Uso local:
    pip install -r requirements.txt
    python build.py
    python -m http.server -d dist 8000   # y abrir http://localhost:8000

En Netlify esto lo ejecuta el build automáticamente (ver netlify.toml).
Genera todo en dist/, que es lo que se publica.
"""

import math
import os
import shutil

from jinja2 import Environment, FileSystemLoader, select_autoescape

from data.keys import all_keys, circle_positions
from data import i18n

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
IMG_SRC = os.path.join(ROOT, "img")

# ---------- geometría de la rueda ----------
CX = CY = 300
R_OUT = 288
R_MID = 202
R_IN = 118
LAB_MAJ = 246
LAB_MIN = 160
HALF = 15
GAP = 1.4  # separación angular entre sectores


def polar(r, ang_deg):
    a = math.radians(ang_deg)
    return (CX + r * math.cos(a), CY + r * math.sin(a))


def annular_sector(r_in, r_out, a0, a1):
    x0o, y0o = polar(r_out, a0)
    x1o, y1o = polar(r_out, a1)
    x1i, y1i = polar(r_in, a1)
    x0i, y0i = polar(r_in, a0)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return ("M {:.2f} {:.2f} A {:.2f} {:.2f} 0 {} 1 {:.2f} {:.2f} "
            "L {:.2f} {:.2f} A {:.2f} {:.2f} 0 {} 0 {:.2f} {:.2f} Z").format(
        x0o, y0o, r_out, r_out, large, x1o, y1o,
        x1i, y1i, r_in, r_in, large, x0i, y0i)


def side_class(pos):
    if pos in (1, 2, 3, 4, 5):
        return "sharp-side"
    if pos in (7, 8, 9, 10, 11):
        return "flat-side"
    return ""


def _mode_label(label, ring):
    """Añade el modo: 'DO' -> 'DO M' (mayor), 'la' -> 'la m' (menor)."""
    return "{} {}".format(label, "M" if ring == "major" else "m")


def build_wheel_svg(lang, current_slug=None):
    """Devuelve el SVG completo de la rueda para un idioma dado."""
    parts = ['<svg viewBox="0 0 600 600" xmlns="http://www.w3.org/2000/svg" '
             'role="img" aria-label="Circulo de quintas">']

    for p in circle_positions():
        ang = p["angle_deg"]
        a0, a1 = ang - HALF + GAP, ang + HALF - GAP
        sc = side_class(p["pos"])

        for ring, r_in, r_out, lab_r in (
            ("major", R_MID, R_OUT, LAB_MAJ),
            ("minor", R_IN, R_MID, LAB_MIN),
        ):
            entries = p[ring]
            path_d = annular_sector(r_in, r_out, a0, a1)
            ring_cls = "ring-minor" if ring == "minor" else "ring-major"
            wedge_current = any(e["slug"] == current_slug for e in entries)
            wcur = " is-current" if wedge_current else ""
            lx, ly = polar(lab_r, ang)
            lab_cls = "wlabel minor" if ring == "minor" else "wlabel"

            if len(entries) == 1:
                e = entries[0]
                href = i18n.key_url(lang, e["slug"])
                cur = " current" if e["slug"] == current_slug else ""
                parts.append('<a class="wedge-link{cur}" href="{href}">'.format(
                    cur=cur, href=href))
                parts.append('<path class="wedge {rc} {sc}{wc}" d="{d}"/>'.format(
                    rc=ring_cls, sc=sc, wc=wcur, d=path_d))
                if ring == "major":
                    parts.append('<text class="{lc}" x="{x:.1f}" y="{y:.1f}">'
                                 '{lab}</text>'.format(lc=lab_cls, x=lx, y=ly - 5,
                                                       lab=_mode_label(e["label"], ring)))
                    parts.append('<text class="wacc" x="{x:.1f}" y="{y:.1f}">'
                                 '{a}</text>'.format(x=lx, y=ly + 10,
                                                     a=e["acc_label"]))
                else:
                    parts.append('<text class="{lc}" x="{x:.1f}" y="{y:.1f}">'
                                 '{lab}</text>'.format(lc=lab_cls, x=lx, y=ly,
                                                       lab=_mode_label(e["label"], ring)))
                parts.append('</a>')
            else:
                # posición enarmónica: sector no enlazado + 2 etiquetas enlazadas
                parts.append('<path class="wedge {rc} {sc}{wc}" d="{d}"/>'.format(
                    rc=ring_cls, sc=sc, wc=wcur, d=path_d))
                stack = 16 if ring == "major" else 13
                hit_r = 25 if ring == "major" else 21
                offs = (-stack, stack)
                for e, dy in zip(entries, offs):
                    href = i18n.key_url(lang, e["slug"])
                    cur = " is-current" if e["slug"] == current_slug else ""
                    cy_ = ly + dy
                    parts.append('<a class="enh-link" href="{href}">'.format(href=href))
                    parts.append('<circle class="enh-hit" cx="{x:.1f}" cy="{y:.1f}" '
                                 'r="{r}"/>'.format(x=lx, y=cy_, r=hit_r))
                    parts.append('<text class="{lc}{cur}" x="{x:.1f}" y="{y:.1f}">'
                                 '{lab}</text>'.format(lc=lab_cls, cur=cur,
                                                       x=lx, y=cy_, lab=_mode_label(e["label"], ring)))
                    parts.append('</a>')
                # divisoria entre las dos etiquetas
                parts.append('<line class="enh-div" x1="{x0:.1f}" y1="{y:.1f}" '
                             'x2="{x1:.1f}" y2="{y:.1f}"/>'.format(
                                 x0=lx - 16, x1=lx + 16, y=ly))

    parts.append('</svg>')
    return "".join(parts)


# ---------- detección de imágenes ----------
EXTS = ("webp", "png", "jpg", "jpeg", "WEBP", "PNG", "JPG", "JPEG")
MAX_CAROUSEL = 20  # nº máximo de imágenes que se buscan para el carrusel


def _first_existing(prefixes, fname):
    """Devuelve la URL del primer archivo <fname>.<ext> que exista."""
    for folder, prefix in prefixes:
        for ext in EXTS:
            fpath = os.path.join(folder, "{}.{}".format(fname, ext))
            if os.path.isfile(fpath):
                return "{}{}.{}".format(prefix, fname, ext)
    return None


def find_images(slug, lang):
    """Devuelve {modalidad: [url, ...]} (lista, para admitir carrusel)."""
    base = os.path.join(IMG_SRC, slug)
    per_key = [
        (os.path.join(base, lang), "/img/{}/{}/".format(slug, lang)),
        (base, "/img/{}/".format(slug)),
    ]
    shared_base = os.path.join(IMG_SRC, i18n.SHARED_DIR)
    shared = [
        (os.path.join(shared_base, lang),
         "/img/{}/{}/".format(i18n.SHARED_DIR, lang)),
        (shared_base, "/img/{}/".format(i18n.SHARED_DIR)),
    ]

    result = {}
    for mod_id in i18n.MODALITIES:
        fname = i18n.MODALITY_FILE[mod_id]
        if mod_id in i18n.SHARED_MODALITIES:
            url = _first_existing(shared, fname)
            result[mod_id] = [url] if url else []
        elif mod_id in i18n.MULTI_MODALITIES:
            urls = []
            for n in range(1, MAX_CAROUSEL + 1):
                u = _first_existing(per_key, "{}{}".format(fname, n))
                if u:
                    urls.append(u)
            if not urls:  # respaldo: un único 'acordes' sin número
                u = _first_existing(per_key, fname)
                if u:
                    urls.append(u)
            result[mod_id] = urls
        else:
            url = _first_existing(per_key, fname)
            result[mod_id] = [url] if url else []
    return result


def find_sections(slug, lang, t):
    """Secciones fijas bajo la lámina: acordes (por tono), cadencias y cifrados (comunes)."""
    out = []
    for sid, fname, shared in i18n.SECTIONS:
        if shared:
            base = os.path.join(IMG_SRC, i18n.SHARED_DIR)
            prefixes = [(os.path.join(base, lang), "/img/{}/{}/".format(i18n.SHARED_DIR, lang)),
                        (base, "/img/{}/".format(i18n.SHARED_DIR))]
            hint = "img/{}/{}.webp".format(i18n.SHARED_DIR, fname)
        else:
            base = os.path.join(IMG_SRC, slug)
            prefixes = [(os.path.join(base, lang), "/img/{}/{}/".format(slug, lang)),
                        (base, "/img/{}/".format(slug))]
            hint = "img/{}/{}.webp".format(slug, fname)
        out.append({"id": sid, "title": t["sec_" + sid],
                    "src": _first_existing(prefixes, fname), "hint": hint})
    return out


def hot_for(src):
    """URL del .json de acordes pulsables junto a la imagen, si existe."""
    if not src:
        return ""
    rel = os.path.splitext(src[len("/img/"):])[0] + ".json"
    return "/img/" + rel if os.path.isfile(os.path.join(IMG_SRC, rel)) else ""


def placeholder_hint(mod_id, slug):
    """Ruta de ejemplo que se muestra cuando falta la imagen."""
    fname = i18n.MODALITY_FILE[mod_id]
    if mod_id in i18n.SHARED_MODALITIES:
        return "img/{}/{}.webp".format(i18n.SHARED_DIR, fname)
    if mod_id in i18n.MULTI_MODALITIES:
        return "img/{}/{}1.png".format(slug, fname)
    return "img/{}/{}.png".format(slug, fname)


# ---------- renderizado ----------
def lang_links(url_for_lang):
    return [{"code": l, "label": i18n.LANG_LABEL[l],
             "url": url_for_lang(l), "current": False}
            for l in i18n.LANGS]


def render_site():
    env = Environment(
        loader=FileSystemLoader(os.path.join(ROOT, "templates")),
        autoescape=select_autoescape(["html"]),
    )
    env.globals["hot_for"] = hot_for
    keys = all_keys()
    by_slug = {k["slug"]: k for k in keys}

    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)

    for lang in i18n.LANGS:
        t = i18n.STRINGS[lang]
        base_out = DIST if i18n.LANG_PATH[lang] == "" else os.path.join(
            DIST, i18n.LANG_PATH[lang])
        os.makedirs(base_out, exist_ok=True)

        # --- página principal (rueda) ---
        links = lang_links(lambda l: i18n.home_url(l))
        for x in links:
            x["current"] = (x["code"] == lang)
        html = env.get_template("index.html").render(
            html_lang=i18n.HTML_LANG[lang], t=t,
            page_title="{} · {}".format(t["site_title"], t["circle_title"]),
            home_url=i18n.home_url(lang),
            lang_links=links,
            wheel_svg=build_wheel_svg(lang),
        )
        with open(os.path.join(base_out, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)

        # --- páginas de tonalidad ---
        modalities = [{"id": m, "label": i18n.nav_label(t, m),
                       "file": i18n.MODALITY_FILE[m],
                       "shared": m in i18n.SHARED_MODALITIES} for m in i18n.MODALITIES]

        for k in keys:
            klinks = lang_links(lambda l, s=k["slug"]: i18n.key_url(l, s))
            for x in klinks:
                x["current"] = (x["code"] == lang)

            enh = None
            if k["enh_of"] and k["enh_of"] in by_slug:
                enh = {"pretty": by_slug[k["enh_of"]]["pretty"],
                       "url": i18n.key_url(lang, k["enh_of"])}

            html = env.get_template("key.html").render(
                html_lang=i18n.HTML_LANG[lang], t=t,
                page_title="{} · {}".format(k["pretty"], t["circle_title"]),
                home_url=i18n.home_url(lang),
                lang_links=klinks,
                key=k, enh=enh, modalities=modalities,
                images=find_images(k["slug"], lang),
                sections=find_sections(k["slug"], lang, t),
                hints={m: placeholder_hint(m, k["slug"])
                       for m in i18n.MODALITIES},
                mini_svg=build_wheel_svg(lang, current_slug=k["slug"]),
            )
            out_dir = os.path.join(base_out, k["slug"])
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
                f.write(html)

    # --- estáticos e imágenes ---
    shutil.copytree(os.path.join(ROOT, "static"),
                    os.path.join(DIST, "static"), dirs_exist_ok=True)
    if os.path.isdir(IMG_SRC):
        shutil.copytree(IMG_SRC, os.path.join(DIST, "img"), dirs_exist_ok=True)

    return keys


def write_mapping(keys):
    """Escribe una tabla de referencia carpeta <-> tonalidad."""
    lines = ["# Mapa de tonalidades\n",
             "Nombre visible · carpeta de imágenes (`img/<carpeta>/`) · alteraciones\n",
             "| Tonalidad | Carpeta | Alteraciones |",
             "|---|---|---|"]
    for k in keys:
        lines.append("| {} | `{}` | {} |".format(
            k["pretty"], k["slug"], k["acc_label"]))
    with open(os.path.join(ROOT, "MAPA-TONALIDADES.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def apply_base_path():
    """GitHub Pages publica en /<repositorio>/: antepone BASE_PATH a las rutas absolutas."""
    import re
    base = os.environ.get("BASE_PATH", "").rstrip("/")
    if not base:
        return
    pat = re.compile(r'((?:href|src|data-hot)=")/(?!/)')
    for folder, _, files in os.walk(DIST):
        for fn in files:
            if fn.endswith(".html"):
                fp = os.path.join(folder, fn)
                with open(fp, encoding="utf-8") as f:
                    html = f.read()
                with open(fp, "w", encoding="utf-8") as f:
                    f.write(pat.sub(r"\1" + base + "/", html))


if __name__ == "__main__":
    keys = render_site()
    apply_base_path()
    write_mapping(keys)
    print("OK — {} tonalidades x {} idiomas generadas en dist/".format(
        len(keys), len(i18n.LANGS)))
