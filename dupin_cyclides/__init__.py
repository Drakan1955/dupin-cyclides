# SPDX-License-Identifier: GPL-3.0-or-later
# Dupin Cyclides - Copyright (C) 2026 Drakan
#
# This program is free software: you can redistribute it and/or modify it under the terms
# of the GNU General Public License as published by the Free Software Foundation, either
# version 3 of the License, or (at your option) any later version.
# This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY;
# without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details: <https://www.gnu.org/licenses/>.

bl_info = {
    "name": "Dupin Cyclides",
    "author": "Drakan",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Add > Mesh > Dupin Cyclides, Sidebar (N) > Dupin",
    "description": "Dupin cyclides as an editable primitive: ring, horn and spindle, "
                   "with a catalog of sculptural shapes and a wedge cut for the spindle",
    "category": "Add Mesh",
}

import bpy

from . import dupin_cyclides_i18n, operators, panel, properties

classes = (
    properties.DupinCyclideProps,
    operators.MESH_OT_dupin_cyclides_add,
    operators.DUPIN_OT_apply_preset,
    operators.DUPIN_OT_freeze,
    panel.DUPIN_MT_catalog,
    panel.DUPIN_MT_add,
    panel.DUPIN_PT_panel,
)


def register():
    bpy.app.translations.register(__name__, dupin_cyclides_i18n.translations())
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Object.dupin_cyclide = bpy.props.PointerProperty(
        type=properties.DupinCyclideProps)
    bpy.types.VIEW3D_MT_mesh_add.append(panel.menu_add)


def unregister():
    bpy.types.VIEW3D_MT_mesh_add.remove(panel.menu_add)
    del bpy.types.Object.dupin_cyclide
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
    bpy.app.translations.unregister(__name__)
