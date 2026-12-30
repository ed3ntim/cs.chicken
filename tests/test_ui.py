# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 ed3n
"""Every sidebar panel draws, with only existing properties, operators and icons."""

import unittest

import bpy

from cs_chicken import properties
from cs_chicken.library import registry
from cs_chicken.ops import spawn
from cs_chicken.ui import panels
from panel_probe import draw


class PanelTest(unittest.TestCase):
    def test_all_panels_draw(self):
        wm = bpy.context.window_manager
        properties.rebuild_list(wm)
        self.assertEqual(draw(panels.CSCHICKEN_PT_active) if not bpy.context.active_object else [], [])
        root, _w = spawn.create_chicken(bpy.context, registry.get("demo_hen_white"), seed=0)
        bpy.context.view_layer.objects.active = root
        library = draw(panels.CSCHICKEN_PT_library)
        self.assertIn(("list", "CSCHICKEN_UL_library"), library)
        self.assertIn(("operator", "cs_chicken.spawn"), draw(panels.CSCHICKEN_PT_placement))
        active = draw(panels.CSCHICKEN_PT_active)
        self.assertEqual(active[-1], ("operator", "cs_chicken.remove"), "Delete comes last")
        self.assertIn(("section", "cs_chicken_integrations"), active)


if __name__ == "__main__":
    unittest.main()
