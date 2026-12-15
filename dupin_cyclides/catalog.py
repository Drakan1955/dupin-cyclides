# SPDX-License-Identifier: GPL-3.0-or-later
# Dupin Cyclides - Copyright (C) 2026 Drakan
#
# Catalogo delle forme: una decina di ciclidi scelte per l'aspetto scultoreo.
# Ogni voce: (gruppo, etichetta, tipo, Thickness, Asymmetry, Parts[, taglio in gradi])

import math

GROUPS = ("Ring", "Horn", "Spindle")

CATALOG = {
    "SMOOTH_RING":    ("Ring", "Smooth Ring", 'RING', 0.45, 0.30, 'MAIN'),
    "SEASHELL":       ("Ring", "Seashell", 'RING', 0.60, 0.93, 'MAIN'),
    "PEBBLE_RING":    ("Ring", "Pebble Ring", 'RING', 0.92, 0.40, 'MAIN'),
    "BANGLE":         ("Ring", "Bangle", 'RING', 0.16, 0.55, 'MAIN'),
    "TWIN_HORNS":     ("Horn", "Twin Horns", 'HORN', 0.60, 0.35, 'BOTH'),
    "CORNUCOPIA":     ("Horn", "Cornucopia", 'HORN', 0.75, 0.55, 'MAIN'),
    "CRESCENT":       ("Horn", "Crescent", 'HORN', 0.80, 0.15, 'SECOND'),
    "APPLE":          ("Spindle", "Apple", 'SPINDLE', 0.10, 0.0, 'MAIN'),
    "LEMON":          ("Spindle", "Lemon", 'SPINDLE', 0.30, 0.0, 'SECOND'),
    "LOPSIDED_APPLE": ("Spindle", "Lopsided Apple", 'SPINDLE', 0.12, 0.60, 'MAIN'),
    "SLICED_APPLE":   ("Spindle", "Sliced Apple", 'SPINDLE', 0.20, 0.30, 'BOTH', 90.0),
}


def values(key):
    """Valori della voce come dizionario di proprieta' (il taglio torna a 0 se manca)."""
    entry = CATALOG[key]
    _g, _label, kind, thickness, asymmetry, parts = entry[:6]
    cut = math.radians(entry[6]) if len(entry) > 6 else 0.0
    return {"kind": kind, "thickness": thickness, "asymmetry": asymmetry, "parts": parts,
            "cut_angle": cut, "cut_rotation": 0.0}
