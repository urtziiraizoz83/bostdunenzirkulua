# -*- coding: utf-8 -*-
"""Modelo de datos de las 30 tonalidades del círculo de quintas.

Cada posición del reloj (0..11) tiene una tonalidad MAYOR (anillo exterior)
y su relativa MENOR (anillo interior). Las posiciones 5, 6 y 7 tienen además
un nombre ENARMÓNICO (la misma tonalidad escrita de otra forma), lo que da
15 mayores + 15 menores = 30 tonalidades en total.

Nombres de nota en notación latina (DO RE MI FA SOL LA SI).
MAYÚSCULAS = mayor, minúsculas = menor (igual que DOM / lam).
"""

SHARP = "\u266f"  # ♯
FLAT = "\u266d"   # ♭


def _acc(count, kind):
    # kind: 'sharp' | 'flat' | 'natural'
    return {"count": count, "kind": kind}


# Las 12 posiciones del reloj. maj/min = (nota_visible, alteraciones).
# maj_enh/min_enh = variante enarmónica (solo posiciones 5, 6, 7).
POSITIONS = [
    dict(pos=0,
         maj=("DO", _acc(0, "natural")),
         min=("la", _acc(0, "natural"))),
    dict(pos=1,
         maj=("SOL", _acc(1, "sharp")),
         min=("mi", _acc(1, "sharp"))),
    dict(pos=2,
         maj=("RE", _acc(2, "sharp")),
         min=("si", _acc(2, "sharp"))),
    dict(pos=3,
         maj=("LA", _acc(3, "sharp")),
         min=("fa" + SHARP, _acc(3, "sharp"))),
    dict(pos=4,
         maj=("MI", _acc(4, "sharp")),
         min=("do" + SHARP, _acc(4, "sharp"))),
    dict(pos=5,
         maj=("SI", _acc(5, "sharp")),
         min=("sol" + SHARP, _acc(5, "sharp")),
         maj_enh=("DO" + FLAT, _acc(7, "flat")),
         min_enh=("la" + FLAT, _acc(7, "flat"))),
    dict(pos=6,
         maj=("FA" + SHARP, _acc(6, "sharp")),
         min=("re" + SHARP, _acc(6, "sharp")),
         maj_enh=("SOL" + FLAT, _acc(6, "flat")),
         min_enh=("mi" + FLAT, _acc(6, "flat"))),
    dict(pos=7,
         maj=("DO" + SHARP, _acc(7, "sharp")),
         min=("la" + SHARP, _acc(7, "sharp")),
         maj_enh=("RE" + FLAT, _acc(5, "flat")),
         min_enh=("si" + FLAT, _acc(5, "flat"))),
    dict(pos=8,
         maj=("LA" + FLAT, _acc(4, "flat")),
         min=("fa", _acc(4, "flat"))),
    dict(pos=9,
         maj=("MI" + FLAT, _acc(3, "flat")),
         min=("do", _acc(3, "flat"))),
    dict(pos=10,
         maj=("SI" + FLAT, _acc(2, "flat")),
         min=("sol", _acc(2, "flat"))),
    dict(pos=11,
         maj=("FA", _acc(1, "flat")),
         min=("re", _acc(1, "flat"))),
]


def slugify(note_display, quality):
    """URL/carpeta segura y sin colisiones de mayúsculas/minúsculas.

    Ej.: ('FA♯', 'major') -> 'fas-mayor'   ('sol♯', 'minor') -> 'sols-menor'
    Se usa 'mayor'/'menor' completo (no solo M/m) para que 'DO mayor' y
    'do menor' no colisionen en sistemas de archivos que ignoran mayúsculas.
    """
    n = note_display.lower().replace(SHARP, "s").replace(FLAT, "b")
    q = "mayor" if quality == "major" else "menor"
    return "{}-{}".format(n, q)


def _pretty(note_display, quality):
    return "{} {}".format(note_display, "M" if quality == "major" else "m")


def _acc_label(acc):
    if acc["kind"] == "natural":
        return "0"
    sym = SHARP if acc["kind"] == "sharp" else FLAT
    return "{}{}".format(acc["count"], sym)


def _make_key(note, acc, quality, pos, ring, enh_of=None):
    slug = slugify(note, quality)
    return {
        "slug": slug,
        "note": note,                 # etiqueta visible en la rueda
        "quality": quality,           # 'major' | 'minor'
        "pretty": _pretty(note, quality),   # p. ej. "FA♯ M"
        "acc": acc,
        "acc_label": _acc_label(acc),       # p. ej. "5♯"
        "pos": pos,
        "ring": ring,                 # 'major' | 'minor'
        "enharmonic": enh_of is not None,
        "enh_of": enh_of,             # slug de la pareja enarmónica
    }


def all_keys():
    """Lista plana de las 30 tonalidades."""
    keys = []
    for p in POSITIONS:
        maj_note, maj_acc = p["maj"]
        min_note, min_acc = p["min"]
        maj_enh = p.get("maj_enh")
        min_enh = p.get("min_enh")

        maj_slug = slugify(maj_note, "major")
        min_slug = slugify(min_note, "minor")
        maj_enh_slug = slugify(maj_enh[0], "major") if maj_enh else None
        min_enh_slug = slugify(min_enh[0], "minor") if min_enh else None

        keys.append(_make_key(maj_note, maj_acc, "major", p["pos"], "major",
                              enh_of=maj_enh_slug))
        keys.append(_make_key(min_note, min_acc, "minor", p["pos"], "minor",
                              enh_of=min_enh_slug))
        if maj_enh:
            keys.append(_make_key(maj_enh[0], maj_enh[1], "major", p["pos"],
                                  "major", enh_of=maj_slug))
        if min_enh:
            keys.append(_make_key(min_enh[0], min_enh[1], "minor", p["pos"],
                                  "minor", enh_of=min_slug))
    return keys


def circle_positions():
    """Estructura por posición para dibujar la rueda.

    Devuelve 12 dicts con 'angle_deg', 'major' y 'minor', cada uno una lista
    de 1 (normal) o 2 (enarmónico) entradas {slug, label, acc_label}.
    """
    out = []
    for p in POSITIONS:
        angle = -90 + p["pos"] * 30  # 0 arriba (12 en punto), horario
        maj_note, maj_acc = p["maj"]
        min_note, min_acc = p["min"]

        major = [{"slug": slugify(maj_note, "major"),
                  "label": maj_note, "acc_label": _acc_label(maj_acc)}]
        minor = [{"slug": slugify(min_note, "minor"),
                  "label": min_note, "acc_label": _acc_label(min_acc)}]

        if p.get("maj_enh"):
            n, a = p["maj_enh"]
            major.append({"slug": slugify(n, "major"),
                          "label": n, "acc_label": _acc_label(a)})
        if p.get("min_enh"):
            n, a = p["min_enh"]
            minor.append({"slug": slugify(n, "minor"),
                          "label": n, "acc_label": _acc_label(a)})

        out.append({"angle_deg": angle, "pos": p["pos"],
                    "major": major, "minor": minor})
    return out


if __name__ == "__main__":
    ks = all_keys()
    print("Total tonalidades:", len(ks))
    for k in ks:
        print("  {:14s} {:8s} {}".format(k["slug"], k["pretty"], k["acc_label"]))
