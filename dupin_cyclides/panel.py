# SPDX-License-Identifier: GPL-3.0-or-later
# Dupin Cyclides - Copyright (C) 2026 Drakan
#
# Interfaccia: pannello nella barra laterale (N > Dupin), catalogo in colonne per tipo
# e voci nel menu Add > Mesh.

import bpy
from bpy.app.translations import pgettext_iface as iface_

from . import catalog, geometry, mesh_build
from .a_capo import scrivi
from .properties import CTX


def tr(text):
    return iface_(text, CTX)


def _draw_catalog(layout, add_new):
    """Catalogo in tre colonne (Ring, Horn, Spindle)."""
    row = layout.row()
    for group in catalog.GROUPS:
        col = row.column()
        col.label(text=group, text_ctxt=CTX)
        col.separator()
        for key, entry in catalog.CATALOG.items():
            if entry[0] != group:
                continue
            label = entry[1]
            if add_new:
                op = col.operator("mesh.dupin_cyclides_add", text=label, text_ctxt=CTX)
                for name, value in catalog.values(key).items():
                    setattr(op, name, value)
                op.preset_name = label
            else:
                col.operator("dupin.apply_preset", text=label, text_ctxt=CTX).key = key


class DUPIN_MT_catalog(bpy.types.Menu):
    """Catalogo nella barra laterale: modifica la ciclide attiva (o ne aggiunge una)."""
    bl_idname = "DUPIN_MT_catalog"
    bl_label = "Shape catalog"
    bl_translation_context = CTX

    def draw(self, context):
        _draw_catalog(self.layout, add_new=False)


class DUPIN_MT_add(bpy.types.Menu):
    """Add > Mesh > Dupin Cyclides: forma standard e catalogo (sempre un nuovo oggetto)."""
    bl_idname = "DUPIN_MT_add"
    bl_label = "Dupin Cyclides"
    bl_translation_context = CTX

    def draw(self, context):
        lay = self.layout
        lay.operator("mesh.dupin_cyclides_add", text="Dupin Cyclide", text_ctxt=CTX,
                     icon='MESH_TORUS')
        lay.separator()
        _draw_catalog(lay, add_new=True)


def menu_add(self, context):
    self.layout.menu("DUPIN_MT_add", text="Dupin Cyclides", text_ctxt=CTX,
                     icon='MESH_TORUS')


class DUPIN_PT_panel(bpy.types.Panel):
    bl_label = "Dupin Cyclides"
    bl_idname = "DUPIN_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Dupin"
    bl_translation_context = CTX

    def draw(self, context):
        lay = self.layout
        obj = context.active_object

        row = lay.row(align=True)
        row.operator("mesh.dupin_cyclides_add", text="Add Dupin Cyclide", text_ctxt=CTX,
                     icon='ADD')
        lay.menu("DUPIN_MT_catalog", text="Shape catalog", text_ctxt=CTX, icon='PRESET')

        if not mesh_build.is_cyclide(obj):
            scrivi(lay, tr("Select a Dupin cyclide to edit it"), 'INFO')
            return

        p = obj.dupin_cyclide
        editing = obj.mode == 'EDIT'
        if editing:
            box = lay.box()
            col = box.column(align=True)
            col.label(text="Back to Object Mode", text_ctxt=CTX, icon='ERROR')
            col.label(text="to change the parameters", text_ctxt=CTX)

        body = lay.column()
        body.enabled = not editing
        body.use_property_split = True
        body.use_property_decorate = False

        box = body.box()
        box.label(text="Shape", text_ctxt=CTX, icon='MESH_TORUS')
        box.prop(p, "kind", text_ctxt=CTX)
        col = box.column(align=True)
        col.prop(p, "size", text_ctxt=CTX)
        col.prop(p, "thickness", text_ctxt=CTX)
        col.prop(p, "asymmetry", text_ctxt=CTX)
        cut = p.kind == 'SPINDLE' and p.cut_angle > 0.0
        if p.kind == 'SPINDLE':
            col = box.column(align=True)
            col.prop(p, "cut_angle", text_ctxt=CTX)
            sub = col.column(align=True)
            sub.active = cut
            sub.prop(p, "cut_rotation", text_ctxt=CTX)
            if cut:
                box.label(text="Cut: one closed shell", text_ctxt=CTX, icon='CHECKMARK')
        if p.kind != 'RING' and not cut:
            box.prop(p, "parts", text_ctxt=CTX)
            if p.parts == 'BOTH':
                warn = box.column(align=True)
                warn.alert = True
                warn.label(text="Two shells touching", text_ctxt=CTX, icon='ERROR')
                warn.label(text="at the tips: not manifold,", text_ctxt=CTX)
                warn.label(text="fragile for 3D printing", text_ctxt=CTX)
                if p.kind == 'SPINDLE':
                    warn.label(text="The inner part is hidden", text_ctxt=CTX)
                    warn.label(text="inside the outer one", text_ctxt=CTX)

        # senza use_property_split: le etichette lunghe (in italiano) non vengono tagliate
        box = lay.column().box()
        box.enabled = not editing
        box.label(text="Mesh", text_ctxt=CTX, icon='MESH_GRID')
        col = box.column(align=True)
        col.prop(p, "segments_u", text_ctxt=CTX)
        col.prop(p, "segments_v", text_ctxt=CTX)
        box.prop(p, "even_spacing", text_ctxt=CTX)
        box.prop(p, "smooth", text_ctxt=CTX)
        me = obj.data
        scrivi(box, tr("%d vertices, %d faces") % (len(me.vertices), len(me.polygons)))

        a, b, c, mu = geometry.shape_params(p.kind, p.size, p.thickness, p.asymmetry)
        r1, r2 = geometry.circle_radii(a, c, mu)
        box = lay.column().box()
        box.enabled = not editing
        box.label(text="Math values", text_ctxt=CTX, icon='INFO')
        col = box.column(align=True)
        col.label(text="a = %.4f    b = %.4f" % (a, b), translate=False)
        col.label(text="c = %.4f    μ = %.4f" % (c, mu), translate=False)
        scrivi(col, tr("Circle radii: %.4f and %.4f") % (r1, r2))

        lay.operator("dupin.freeze", text="Freeze", text_ctxt=CTX, icon='FREEZE')
