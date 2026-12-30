# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 ed3n
"""Sidebar panels (3D Viewport > N > cs.chicken) and the library list."""

import bpy

from .. import api, utils
from ..kit import ui
from ..library import catalog as C
from ..library import registry

CATEGORY = "cs.chicken"

_KIND_ICONS = {"EGG": "MESH_UVSPHERE", "CHICK": "OUTLINER_OB_ARMATURE", "CHICKEN": "OUTLINER_OB_ARMATURE",
               "HATCHING": "MOD_EXPLODE", "ROASTED": "OUTLINER_OB_MESH", "PROP": "OUTLINER_OB_MESH"}


class CSCHICKEN_UL_library(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index=0):
        row = layout.row(align=True)
        icon_id = registry.preview_icon(registry.get(item.chicken_id)) if item.complete else 0
        if icon_id:
            row.label(text=item.label, icon_value=icon_id)
        else:
            row.label(text=item.label, icon=_KIND_ICONS.get(item.kind, "DOT") if item.complete else "ERROR")

    def filter_items(self, context, data, propname):
        return [], []  # filtering happens in properties.rebuild_list


class _Panel:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = CATEGORY


def _kind_text(chicken):
    return C.KIND_LABELS.get(chicken.kind, chicken.kind) + (f", {chicken.breed}" if chicken.breed else "")


class CSCHICKEN_PT_library(_Panel, bpy.types.Panel):
    bl_label = "Library"
    bl_idname = "CSCHICKEN_PT_library"

    def draw(self, context):
        layout = self.layout
        state = context.window_manager.cs_chicken
        cat = registry.get_catalog()
        ui.search(layout, state, "cs_chicken.refresh_library")
        if not len(cat):
            ui.empty(layout, "chickens", utils.ADDON_ID)
            return
        if not state.items and not state.search and state.kind == "ALL":
            from .. import properties
            # First draw after loading: lists can not be filled in draw(), ask a timer.
            bpy.app.timers.register(lambda: properties.rebuild_list(bpy.context.window_manager) and None,
                                    first_interval=0.0)
        row = layout.row(align=True)
        row.prop(state, "kind", text="")
        row.prop(state, "breed", text="")
        layout.template_list("CSCHICKEN_UL_library", "", state, "items", state, "index", rows=6)
        ui.count(layout, len(state.items), len(cat), "chickens")
        chicken = state.selected()
        if chicken is not None:
            ui.info(layout, "cs_chicken_preview", chicken.label, (
                (_kind_text(chicken), "INFO"),
                ("Grows with Age" if chicken.age_scale else "", "SORTTIME"),
                (f"Missing: {', '.join(chicken.missing[:2])}" if chicken.missing else "", "ERROR"),
            ), registry.preview_icon(chicken))


class CSCHICKEN_PT_placement(_Panel, bpy.types.Panel):
    bl_label = "Placement"
    bl_idname = "CSCHICKEN_PT_placement"

    def draw(self, context):
        layout = self.layout
        opts = context.scene.cs_chicken
        layout.prop(opts, "scale")
        layout.prop(opts, "random_rotation")
        row = layout.row(align=True)
        sub = row.row(align=True)
        sub.enabled = not opts.random_seed
        sub.prop(opts, "seed")
        row.prop(opts, "random_seed", text="", icon="FILE_REFRESH")
        ui.primary(layout, "cs_chicken.spawn", "Spawn at Cursor", "PIVOT_CURSOR")


class CSCHICKEN_PT_active(_Panel, bpy.types.Panel):
    bl_label = "Active Chicken"
    bl_idname = "CSCHICKEN_PT_active"

    @classmethod
    def poll(cls, context):
        return utils.active_chicken(context) is not None

    def draw(self, context):
        layout = self.layout
        root = utils.active_chicken(context)
        state = root.cs_chicken
        chicken = registry.get(state.chicken_id)
        ui.head(layout, root.name, "cs_chicken.select_in_library")
        if chicken is None:
            layout.label(text="Not in the loaded library", icon="ERROR")
        else:
            layout.prop(state, "variant", text="")
            if chicken.age_scale:
                layout.prop(state, "age", slider=True)
        if state.inputs:
            body = ui.section(layout, "cs_chicken_material", "Material")
            if body is not None:
                row = body.row(align=True)
                row.prop(state, "seed")
                row.operator("cs_chicken.randomize", text="", icon="FILE_REFRESH")
                col = body.column(align=True)
                if state.seed == C.NEUTRAL_SEED:
                    col.label(text="Seed 0: original material", icon="INFO")
                    col.enabled = False
                for item in state.inputs:
                    col.prop(item, "value", text=C.pretty_name(item.name.lstrip("$")), slider=True)
        if root.type == "ARMATURE":
            layout.label(text=f"Rig: {len(root.data.bones)} bones", icon="ARMATURE_DATA")
        body = ui.section(layout, "cs_chicken_integrations", "Integrations", closed=True)
        if body is not None:
            _draw_integrations(body, context, root)
        ui.delete(layout, "cs_chicken.remove", "Delete Chicken")


def _draw_integrations(layout, context, root):
    found = api.providers("animation", root)
    for provider in found:
        box = layout.box()
        box.label(text=provider.label)
        try:
            provider.draw(box, context, root)
        except Exception as exc:  # a broken partner must not break the panel
            box.label(text=str(exc), icon="ERROR")
    if not found:
        col = layout.column()
        col.enabled = False
        col.label(text="Animation: install cs.anim", icon="ARMATURE_DATA")


classes = (CSCHICKEN_UL_library, CSCHICKEN_PT_library, CSCHICKEN_PT_placement, CSCHICKEN_PT_active)
