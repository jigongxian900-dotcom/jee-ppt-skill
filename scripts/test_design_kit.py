import unittest

from design_kit import brief, component, custom_profile, icon_search, library, recipe, stage_icon_terms, tabler_catalog
from engine import path_commands, scatter_domain
from report_parts import attainment_strip, office_kpi_card


class DesignKitTests(unittest.TestCase):
    def setUp(self):
        self.catalog = library()

    def test_all_look_font_and_family_move_references_resolve(self):
        move_ids = {row["id"] for row in self.catalog["moves"]}
        font_ids = {row["id"] for row in self.catalog["fonts"]}
        for family in self.catalog["families"]:
            self.assertTrue(set(family["moves"]) <= move_ids)
        for look in self.catalog["looks"]:
            self.assertIn(look["font"], font_ids)
        for group, rows in self.catalog.items():
            ids = [row["id"] for row in rows]
            self.assertEqual(len(ids), len(set(ids)), group)

    def test_each_icon_uses_native_paths_and_preserves_aspect(self):
        for icon in self.catalog["icons"]:
            with self.subTest(icon=icon["id"]):
                square = component(self.catalog, "icons", icon["id"],
                                   x=0, y=0, w=24, h=24, color="#202821")["ops"][0]
                wide = component(self.catalog, "icons", icon["id"],
                                 x=10, y=15, w=48, h=24, color="#202821")["ops"][0]
                self.assertEqual(square["kind"], "path")
                path_commands(wide)
                self.assertEqual(wide["width"], square["width"])
                for a, b in zip(square["commands"], wide["commands"], strict=True):
                    self.assertEqual(a[0], b[0])
                    for j, (v1, v2) in enumerate(zip(a[1:], b[1:], strict=True)):
                        self.assertAlmostEqual(v2 - v1, 22 if j % 2 == 0 else 15, places=5)

    def test_attainment_strip_uses_shared_scale_and_preserves_overachievement(self):
        options = dict(target=100, scale_max=110, track="#EEEEEE", achieved="#236851",
                       shortfall="#9F3049", tick="#17292D")
        below, above = [attainment_strip("goal", (8, 8, 110, 16), actual=rate, **options)
                        for rate in (69.6, 105.4)]
        self.assertAlmostEqual(below[1]["w"], 69.6)
        self.assertAlmostEqual(above[1]["w"], 105.4)
        self.assertEqual(below[2], above[2])
        self.assertEqual((below[1]["color"], above[1]["color"]), ("#9F3049", "#236851"))
        with self.assertRaises(ValueError):
            attainment_strip("goal", (8, 8, 110, 16), actual=111, **options)

    def test_focus_band_keeps_opacity_and_explicit_coordinates(self):
        placed = component(self.catalog, "elements", "focus-band", x=20, y=30, w=400, h=60,
                           color="#214F88", name="joint-period")["ops"][0]
        self.assertEqual((placed["id"], placed["kind"], placed["opacity"]), ("joint-period-shape", "rect", 0.12))
        self.assertEqual(tuple(placed[k] for k in ("x", "y", "w", "h")), (20, 30, 400, 60))

    def test_identity_kpi_cards_keep_a_shared_scale_and_in_bar_readouts(self):
        design = recipe(self.catalog, "report-office-ledger")
        options = dict(label="北区", amount=1459.2, change=-38.6, scale_max=125)
        for rate, color in ((0, "#6D87A3"), (59.8, "#CABC88"), (123.4, "#B6606D")):
            with self.subTest(rate=rate):
                card = office_kpi_card(design, "area", (0, 0, 244, 212),
                                       unit="万", rate=rate, identity_color=color, **options)
                ops = {item["id"].removeprefix("area-"): item for item in card["ops"]}
                rail, label = ops["attainment-track"], ops["rate"]
                self.assertEqual((label["x"], label["w"], label["align"]), (rail["x"], rail["w"], "center"))
                self.assertEqual(label["text"], f"{rate:.1f}%")
                self.assertEqual(ops["unit"]["text"], "万")
                self.assertAlmostEqual(ops["attainment-target"]["x"]+.5, rail["x"]+rail["w"])
                if rate:
                    mark = ops["attainment-actual"]
                    self.assertEqual((mark["color"], mark["h"]), (color, rail["h"]))
                    self.assertAlmostEqual(mark["w"]/rail["w"], rate/100)
                else:
                    self.assertNotIn("attainment-actual", ops)
        legacy = office_kpi_card(design, "area", (0, 0, 244, 240), rate=59.8, **options)
        legacy_ops = {op["id"]: op for op in legacy["ops"]}
        self.assertGreater(legacy_ops["area-rate"]["y"], legacy_ops["area-attainment-target"]["y"])

    def test_mixing_families_gives_a_specific_review_question(self):
        selected = brief(self.catalog, family="object-stage", move="shared-scale",
                         look="academic-blue", font=None, density="D4", task="test",
                         evidence="pair", focus="figure", keep=["same baseline"])
        self.assertEqual(selected["font_roles"]["id"], "academic-sans")
        self.assertEqual(selected["preserve_in_pptx"], ["same baseline"])
        self.assertEqual(len(selected["review_questions"]), 2)

    def test_invalid_resource_or_nonfinite_size_fails(self):
        for name, width in (("missing", 24), ("focus-band", float("nan"))):
            with self.subTest(name=name), self.assertRaises(ValueError):
                component(self.catalog, "elements", name, x=0, y=0, w=width, h=24, color="#000000")

    def test_full_tabler_search_and_placement_preserve_stroke_and_fill(self):
        icon = icon_search(self.catalog, "building warehouse", "tabler-outline")
        self.assertTrue(any("warehouse" in row["id"] for row in icon))
        for name, expected_outline in (("tabler-filled/flask", False), ("tabler-outline/building-warehouse", True)):
            placed = component(self.catalog, "icons", name, x=0, y=0, w=48, h=24, color="#224416")
            for shape in placed["ops"]:
                path_commands(shape)
            self.assertEqual(placed["ops"][0]["width"] > 0, expected_outline)
            self.assertEqual(bool(placed["ops"][0]["fill"]), not expected_outline)

    def test_stage_icon_terms_are_searchable_and_reference_existing_icons(self):
        self.assertLessEqual(set(stage_icon_terms()), set(tabler_catalog()["outline"]))
        for term, name in (("AI 助手", "robot"), ("开源项目维护", "git-pull-request"),
                           ("验收负责人", "clipboard-check")):
            matches = icon_search(self.catalog, term, "tabler-outline")
            self.assertIn(f"tabler-outline/{name}", {row["id"] for row in matches})
            icon = component(self.catalog, "icons", f"tabler-outline/{name}", x=0, y=0,
                             w=24, h=24, color="#FFFFFF")
            self.assertTrue(all(path_commands(op) for op in icon["ops"]))

    def test_custom_composition_with_actual_font_roles(self):
        profile = dict(identity="研讨风格", layout="研究问题和图组共轴",
                       look={"palette": self.catalog["looks"][0]["palette"]},
                       font_roles=self.catalog["fonts"][0])
        result = brief(self.catalog, family=None, move=None, look=None, font=None, density="D4",
                       task="explain", evidence="four panels", focus="different distributions",
                       keep=["fixed plot scales"], custom=profile)
        self.assertEqual(result["layout_move"]["description"], profile["layout"])
        with self.assertRaises(ValueError):
            custom_profile({**profile, "look": {"palette": {}}})

    def test_scatter_requires_true_pairs_and_inclusive_domain(self):
        spec = {"x_min": 0, "x_max": 20, "scatter_mode": "markers",
                "data": {"series": [{"x": [8, 19], "values": [7, 12.5]}]}}
        self.assertEqual(scatter_domain(spec), (0, 20, [[(8, 7), (19, 12.5)]]))
        with self.assertRaises(ValueError):
            scatter_domain({**spec, "x_max": 16})


if __name__ == "__main__":
    unittest.main()
