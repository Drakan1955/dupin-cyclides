# SPDX-License-Identifier: GPL-3.0-or-later
# Dupin Cyclides - Copyright (C) 2026 Drakan
#
# Operatori: aggiunta della ciclide (Add > Mesh, con il pannello Adjust Last Operation),
# applicazione di una voce del catalogo all'oggetto attivo, "congelamento" in mesh normale.

import bpy
from bpy.app.translations import pgettext_iface as iface_
from bpy.props import StringProperty
from bpy_extras.object_utils import AddObjectHelper, object_data_add

from . import catalog, mesh_build, properties
from .properties import CTX, copy_values, suspend_updates

try:
    from bpy.app.translations import pgettext_rpt as _rpt
except ImportError:
    _rpt = iface_


def rpt_(text):
    return _rpt(text, CTX)


class MESH_OT_dupin_cyclides_add(bpy.types.Operator, AddObjectHelper):
    """Add a Dupin cyclide (ring, horn or spindle) that stays editable in the Sidebar"""
    bl_idname = "mesh.dupin_cyclides_add"
    bl_label = "Dupin Cyclide"
    bl_translation_context = CTX
    bl_options = {'REGISTER', 'UNDO'}

    __annotations__ = dict(properties._common_props(None))
    __annotations__["preset_name"] = StringProperty(default="", options={'HIDDEN', 'SKIP_SAVE'})

    def draw(self, context):
        lay = self.layout
        lay.use_property_split = True
        lay.use_property_decorate = False
        lay.prop(self, "kind", text_ctxt=CTX)
        col = lay.column(align=True)
        col.prop(self, "size", text_ctxt=CTX)
        col.prop(self, "thickness", text_ctxt=CTX)
        col.prop(self, "asymmetry", text_ctxt=CTX)
        cut = self.kind == 'SPINDLE' and self.cut_angle > 0.0
        if self.kind != 'RING' and not cut:
            lay.prop(self, "parts", text_ctxt=CTX)
        if self.kind == 'SPINDLE':
            col = lay.column(align=True)
            col.prop(self, "cut_angle", text_ctxt=CTX)
            sub = col.column(align=True)
            sub.active = cut
            sub.prop(self, "cut_rotation", text_ctxt=CTX)
        col = lay.column(align=True)
        col.prop(self, "segments_u", text_ctxt=CTX)
        col.prop(self, "segments_v", text_ctxt=CTX)
        lay.prop(self, "even_spacing", text_ctxt=CTX)
        lay.prop(self, "smooth", text_ctxt=CTX)
        lay.separator()
        lay.prop(self, "align")
        lay.prop(self, "location")
        lay.prop(self, "rotation")

    def execute(self, context):
        if context.mode != 'OBJECT' and context.active_object is not None:
            bpy.ops.object.mode_set(mode='OBJECT')
        name = self.preset_name or "Dupin Cyclide"
        mesh = mesh_build.new_mesh(name)
        mesh_build.write_from_props(mesh, self)
        obj = object_data_add(context, mesh, operator=self)
        obj.name = name
        p = obj.dupin_cyclide
        copy_values(self, p)
        p.is_cyclide = True
        return {'FINISHED'}


class DUPIN_OT_apply_preset(bpy.types.Operator):
    """Give the active cyclide this shape from the catalog (location, materials and modifiers are kept). Without an active cyclide, a new one is added"""
    bl_idname = "dupin.apply_preset"
    bl_label = "Catalog shape"
    bl_translation_context = CTX
    bl_options = {'REGISTER', 'UNDO'}

    key: StringProperty(options={'HIDDEN', 'SKIP_SAVE'})

    def execute(self, context):
        if self.key not in catalog.CATALOG:
            return {'CANCELLED'}
        obj = context.active_object
        vals = catalog.values(self.key)
        if not mesh_build.is_cyclide(obj):
            label = catalog.CATALOG[self.key][1]
            return bpy.ops.mesh.dupin_cyclides_add('EXEC_DEFAULT', preset_name=label, **vals)
        if obj.mode == 'EDIT':
            self.report({'WARNING'}, rpt_("Switch to Object Mode to change the cyclide"))
            return {'CANCELLED'}
        p = obj.dupin_cyclide
        with suspend_updates():
            for k, v in vals.items():
                setattr(p, k, v)
        mesh_build.rebuild(obj)
        return {'FINISHED'}


class DUPIN_OT_freeze(bpy.types.Operator):
    """Keep the mesh as it is and remove the cyclide parameters (it becomes an ordinary mesh)"""
    bl_idname = "dupin.freeze"
    bl_label = "Freeze"
    bl_translation_context = CTX
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return mesh_build.is_cyclide(context.active_object)

    def execute(self, context):
        context.active_object.dupin_cyclide.is_cyclide = False
        self.report({'INFO'}, rpt_("The cyclide is now an ordinary mesh"))
        return {'FINISHED'}
