# SPDX-License-Identifier: GPL-3.0-or-later
# Dupin Cyclides - Copyright (C) 2026 Drakan
#
# Parametri della ciclide, salvati sull'oggetto. Ogni cursore rigenera la mesh in tempo
# reale (callback 'update' della proprieta', nessun handler). Durante l'applicazione di
# una voce del catalogo gli aggiornamenti sono sospesi e la mesh si rigenera una volta.

import math

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty

from . import mesh_build

CTX = "DupinCyclides"

# tetti della risoluzione (rigenerazione in tempo reale senza blocchi)
MAX_SEG_U = 384
MAX_SEG_V = 192

KIND_ITEMS = (
    ('RING', "Ring", "Ring cyclide: a torus with one side thicker than the other", 'MESH_TORUS', 0),
    ('HORN', "Horn", "Horn cyclide: two horns joined at two pointed tips", 'MESH_CONE', 1),
    ('SPINDLE', "Spindle", "Spindle cyclide: an apple-like shape with an inner "
                           "lemon-like part", 'MESH_UVSPHERE', 2),
)

PARTS_ITEMS = (
    ('MAIN', "Main", "Horn: the large horn. Spindle: the outer part (apple)", 0),
    ('SECOND', "Second", "Horn: the small horn. Spindle: the inner part (lemon)", 1),
    ('BOTH', "Both", "Both parts, as two closed shells touching at the two tips", 2),
)

_suspended = [0]


class suspend_updates:
    """with suspend_updates(): ...  — niente rigenerazioni dentro il blocco."""

    def __enter__(self):
        _suspended[0] += 1

    def __exit__(self, *exc):
        _suspended[0] -= 1
        return False


def _update(self, context):
    if _suspended[0]:
        return
    obj = self.id_data
    if isinstance(obj, bpy.types.Object):
        mesh_build.rebuild(obj)


def _update_kind(self, context):
    """Cambio di tipo: parti predefinite del tipo (fuso: solo la mela, corno: entrambe)."""
    if _suspended[0]:
        return
    with suspend_updates():
        if self.kind == 'SPINDLE':
            self.parts = 'MAIN'
        elif self.kind == 'HORN':
            self.parts = 'BOTH'
    _update(self, context)


def _common_props(update, update_kind=None):
    """Proprieta' condivise da oggetto e operatore Add (update=None per l'operatore)."""
    kw = {} if update is None else {"update": update}
    return {
        "kind": EnumProperty(
            name="Type", translation_context=CTX, items=KIND_ITEMS, default='RING',
            description="Kind of cyclide",
            **({"update": update_kind} if update_kind else {})),
        "size": FloatProperty(
            name="Size", translation_context=CTX, default=1.0, min=0.001, soft_max=50.0,
            unit='LENGTH', precision=3,
            description="Overall radius, as the large radius of a torus (parameter a)", **kw),
        "thickness": FloatProperty(
            name="Thickness", translation_context=CTX, default=0.5, min=0.0, max=1.0,
            subtype='FACTOR',
            description="How thick the tubes are. Every position is valid for the chosen "
                        "type: for Spindle the tubes always overlap", **kw),
        "asymmetry": FloatProperty(
            name="Asymmetry", translation_context=CTX, default=0.4, min=0.0, max=1.0,
            subtype='FACTOR',
            description="How much one side is thinner than the other (0 = symmetric, "
                        "a torus for Ring)", **kw),
        "parts": EnumProperty(
            name="Parts", translation_context=CTX, items=PARTS_ITEMS, default='BOTH',
            description="Which parts of a Horn or Spindle cyclide to build", **kw),
        "segments_u": IntProperty(
            name="Ring segments", translation_context=CTX, default=96, min=8,
            max=MAX_SEG_U,
            description="Segments along the large circle", **kw),
        "segments_v": IntProperty(
            name="Tube segments", translation_context=CTX, default=48, min=4,
            max=MAX_SEG_V,
            description="Segments around the tube", **kw),
        "even_spacing": BoolProperty(
            name="Even spacing", translation_context=CTX, default=True,
            description="Space the vertices at equal distances along the surface "
                        "instead of equal angles", **kw),
        "cut_angle": FloatProperty(
            name="Cut", translation_context=CTX, default=0.0, min=0.0,
            max=math.radians(300.0), subtype='ANGLE', precision=0,
            description="Spindle only: opening of a wedge cut out of the outer part, "
                        "showing the inner part (0 = no cut). The result is one closed shell",
            **kw),
        "cut_rotation": FloatProperty(
            name="Cut rotation", translation_context=CTX, default=0.0,
            min=-math.pi, max=math.pi, subtype='ANGLE', precision=0,
            description="Spindle only: where the wedge is cut, around the axis through "
                        "the two tips", **kw),
        "smooth": BoolProperty(
            name="Shade smooth", translation_context=CTX, default=True,
            description="Smooth shading of the faces", **kw),
    }


class DupinCyclideProps(bpy.types.PropertyGroup):
    is_cyclide: BoolProperty(default=False, options={'HIDDEN'})


# le annotazioni vengono aggiunte alla classe prima della registrazione
DupinCyclideProps.__annotations__.update(_common_props(_update, _update_kind))

PROP_NAMES = ("kind", "size", "thickness", "asymmetry", "parts",
              "segments_u", "segments_v", "even_spacing", "cut_angle", "cut_rotation",
              "smooth")


def copy_values(src, dst):
    """Copia i parametri da un operatore (o gruppo) a un altro, senza rigenerare."""
    with suspend_updates():
        for name in PROP_NAMES:
            setattr(dst, name, getattr(src, name))
