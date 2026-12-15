from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from compile_slide_prompt import compile_prompt


class CompileSlidePromptTest(unittest.TestCase):
    def setUp(self):
        self.brief = {
            "style": "竖式档案册的浅纸深墨",
            "takeaway": "船从船闸中通过",
            "scene": "船在两道闸门之间，标记紧贴迎水侧",
            "reading": "从船到闸门再到水面",
            "on_slide": ["船闸通行", "上游", "下游"],
        }

    def test_full_slide_is_requested_with_actual_copy(self):
        prompt = compile_prompt(self.brief)
        self.assertIn("16:9 的完整幻灯片设计稿", prompt)
        self.assertIn("船闸通行\n上游\n下游", prompt)
        self.assertLess(prompt.index("标记紧贴迎水侧"), prompt.index("【逐字上屏文字】"))

    def test_reference_roles_follow_attachment_order(self):
        self.brief["reference_roles"] = ["作为同套母图", "采用它的原始证据"]
        prompt = compile_prompt(self.brief)
        self.assertIn("图 1。作为同套母图\n图 2。采用它的原始证据", prompt)

    def test_asset_request_is_missing_actual_slide_copy(self):
        self.brief.pop("on_slide")
        with self.assertRaises(ValueError):
            compile_prompt(self.brief)

    def test_same_layout_is_used_for_full_slide_and_clean_plate_requests(self):
        self.brief["editable_layout"] = {
            "backdrop": "右侧为原有船闸场景，保持原裁切。",
            "quiet_area": "左侧为蓝灰暗部，河面延展至左缘。",
            "editable_content": "标题、−14.62 的标值、柱形与轴线。",
        }
        prompt = compile_prompt(self.brief)
        self.assertIn("为实际文字与图表留净区：左侧为蓝灰暗部", prompt)
        self.assertNotIn("−14.62", prompt)  # value from the removal list only
        self.assertNotIn("清除原图的刻度", compile_prompt(dict(self.brief,
            editable_layout=dict(self.brief["editable_layout"],quiet_area="清除原图的刻度"))))
        with TemporaryDirectory() as directory:
            root = Path(directory)
            brief_path = root / "brief.json"
            selected = root / "selected.png"
            output = root / "plate.txt"
            record = root / "request.json"
            brief_path.write_text(json.dumps(self.brief), encoding="utf-8")
            selected.write_bytes(b"image selected for the clean plate")
            script = Path(__file__).with_name("compile_slide_prompt.py")
            subprocess.run([sys.executable, str(script), "--brief", str(brief_path),
                            "--backdrop-from", str(selected), "--out", str(output),
                            "--request-record", str(record)], check=True, capture_output=True)
            text = output.read_text(encoding="utf-8")
            self.assertIn("完全移除并补净这些前景：标题、−14.62 的标值", text)
            self.assertNotIn("船闸通行", text)
            attachment = json.loads(record.read_text(encoding="utf-8"))["attachments"]
            self.assertEqual(attachment, [{"position":1,"file":str(selected.resolve()),
                                           "sha256":sha256(selected.read_bytes()).hexdigest()}])

    def test_report_keeps_visual_grouping_and_real_data_in_one_prompt(self):
        self.brief["reading_mode"] = "report"
        self.brief["on_slide"] += ["上游数量 10", "下游数量 7"]
        prompt = compile_prompt(self.brief)
        self.assertIn("同一对象的月份或类别从图延续到明细", prompt)
        self.assertIn("上游数量 10\n下游数量 7", prompt)
        self.assertNotIn("去掉与内容无关的占位图标、描边框", prompt)
        with self.assertRaisesRegex(ValueError, "reading_mode"):
            compile_prompt(dict(self.brief, reading_mode="other"))

    def test_chart_details_and_composition_baseline_are_in_the_actual_request(self):
        chart = {
            "question": "哪些对象发生迁移",
            "form": "迁移矩阵",
            "encoding": "颜色深度对应同一标尺下的门店数。配对数值依次为 [9, 2]、[1, 11]。",
            "hierarchy": "对角线给出留档，降档用同色阶强调",
            "labels": "保留每格原值和两期档位",
            "check": "沿一行找到去向，原尺寸对账",
        }
        prompt = compile_prompt(dict(self.brief, reading_mode="report", chart=chart))
        for detail in chart.values():
            self.assertIn(detail, prompt)
        self.assertLess(prompt.index("主画面与动作"), prompt.index("【主图制作要求】"))
        self.assertLess(prompt.index("【主图制作要求】"), prompt.index("【构图与读序】"))
        self.assertIn("原值用于定位置和比例", prompt)
        self.assertIn("主图先占一块连续画幅", prompt)
        self.assertIn("将最强对比给证明结论的图形或差值", prompt)
        self.assertIn("图点以图标的锚点读值", prompt)
        talk_prompt = compile_prompt(dict(self.brief, chart=chart))
        self.assertNotIn("主图先占一块连续画幅", talk_prompt)
        self.assertNotIn("将最强对比给证明结论的图形或差值", talk_prompt)
        self.assertNotIn("[9, 2]", prompt.split("【逐字上屏文字】")[1])
        self.assertIn("让标题、主体与解释沿一条读序相接", prompt)
        with self.assertRaisesRegex(ValueError, "encoding"):
            compile_prompt(dict(self.brief, chart={**chart, "encoding": ""}))

    def test_explicit_lettering_and_icon_style_are_not_countermanded(self):
        brief = dict(self.brief, style="展陈页。标题用金墨毛笔书法，图例采用同套矢量图标。")
        prompt = compile_prompt(brief)
        self.assertIn(brief["style"], prompt)
        self.assertLess(prompt.index("【风格优先级】"), prompt.index("【整套画风】"))
        self.assertIn("按附图分工使用参考", prompt)
        self.assertNotIn("不要书法体", prompt)
        self.assertNotIn("图标库图标", prompt)

    def test_page_composition_steers_the_actual_request_without_becoming_visible_copy(self):
        details = {
            "focal_point": "闸门在画面中央，占据大部分视觉重量",
            "alignment": "上游和下游共用水位基准",
            "layers": "河面从暗部延续到留字区",
            "lettering": "正文用黑体，强调色仅给水位差",
        }
        prompt = compile_prompt(dict(self.brief, visual_composition=details))
        direction, visible = prompt.split("【逐字上屏文字】")
        for detail in details.values():
            self.assertIn(detail, direction)
            self.assertNotIn(detail, visible)
        self.assertIn("只排以下文案", visible)
        self.assertNotIn("【本页视觉构成】", compile_prompt(self.brief))
        with self.assertRaisesRegex(ValueError, "Unknown visual_composition fields"):
            compile_prompt(dict(self.brief, visual_composition={"layer": "拼错的字段"}))

    def test_deck_style_stays_fixed_as_the_shot_changes(self):
        del self.brief["style"]
        self.brief["reference_roles"] = ["真实船闸截图"]
        style = {
            "style": "档案册的浅纸深墨",
            "master_image": "master.png",
            "background_image": "plate.png",
        }
        for shot in ("船闸全景", "闸门细节特写"):
            with self.subTest(shot=shot):
                prompt = compile_prompt(dict(self.brief, shot=shot), deck_style=style)
                self.assertIn("【整套画风】\n档案册的浅纸深墨", prompt)
                self.assertIn(f"本页镜头：{shot}", prompt)
                self.assertIn("图 1。本套获选母图", prompt)
                self.assertIn("图 2。本套无字底景", prompt)
                self.assertIn("图 3。真实船闸截图", prompt)

    def test_deck_style_needs_a_shot_and_disallows_a_page_style_override(self):
        style = {"style": "墨色", "master_image": "master.png"}
        with self.assertRaisesRegex(ValueError, "Keep shared style"):
            compile_prompt(dict(self.brief, shot="船闸全景"), deck_style=style)
        del self.brief["style"]
        with self.assertRaisesRegex(ValueError, "shot"):
            compile_prompt(self.brief, deck_style=style)

    def test_verified_mark_is_a_composition_asset_not_an_image_request_attachment(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp).resolve()
            brief_path = folder / "brief.json"
            asset = folder / "mark.png"
            output = folder / "prompt.txt"
            record = folder / "request.json"
            self.brief["brand_identity"] = {
                "subject": "企业甲",
                "source": "用户提供的品牌手册",
                "asset": asset.name,
                "placement": "页眉左端留一方形净区",
                "visual_roles": "橙用于重点数量关系，墨色用在正文",
            }
            script = Path(__file__).with_name("compile_slide_prompt.py")
            brief_path.write_text(json.dumps(self.brief), encoding="utf-8")
            args = [sys.executable, str(script), "--brief", str(brief_path),
                    "--out", str(output), "--request-record", str(record)]
            missing = subprocess.run(args, capture_output=True)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn(b"Official mark asset is missing", missing.stderr)
            self.assertFalse(output.exists())

            asset.write_bytes(b"approved source mark")
            subprocess.run(args, check=True, capture_output=True)
            prompt = output.read_text(encoding="utf-8")
            self.assertIn("页眉左端留一方形净区", prompt)
            self.assertIn("后续使用官方原件单独合成", prompt)
            result = json.loads(record.read_text(encoding="utf-8"))
            self.assertEqual(result["attachments"], [])
            self.assertEqual(result["overlay_assets"][0]["sha256"], sha256(asset.read_bytes()).hexdigest())
            self.assertEqual(result["overlay_assets"][0]["source"], "用户提供的品牌手册")

    def test_cli_reports_files_to_attach_and_rejects_missing_references(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp).resolve()
            brief_path = folder / "brief.json"
            style_path = folder / "style.json"
            output = folder / "prompt.txt"
            del self.brief["style"]
            brief_path.write_text(json.dumps(dict(self.brief, shot="船闸全景")), encoding="utf-8")
            style_path.write_text(
                json.dumps({"style": "浅纸深墨", "master_image": "m.png", "background_image": "b.png"}),
                encoding="utf-8",
            )
            script = Path(__file__).with_name("compile_slide_prompt.py")
            command = [
                sys.executable, str(script), "--brief", str(brief_path),
                "--deck-style", str(style_path), "--out", str(output),
            ]
            missing = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("Reference image is missing", missing.stderr)
            self.assertFalse(output.exists())

            for name in ("m.png", "b.png"):
                (folder / name).touch()
            ok = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(ok.stdout)["attach_first_in_order"],
                             [str(folder / name) for name in ("m.png", "b.png")])
            self.assertIn("船闸全景", output.read_text(encoding="utf-8"))

            spec = json.loads(style_path.read_text(encoding="utf-8"))
            spec["swatch_image"] = "swatch.png"
            style_path.write_text(json.dumps(spec), encoding="utf-8")
            (folder / "swatch.png").touch()
            style_only = subprocess.run([*command, "--style-only"], capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(style_only.stdout)["attach_first_in_order"],
                             [str(folder / "swatch.png")])
            prompt = output.read_text(encoding="utf-8")
            self.assertIn("图 1。本套的材质与色板采样", prompt)
            self.assertNotIn("无字底景", prompt)
            self.assertIn("【整套画风】\n浅纸深墨", prompt)

    def test_cli_binds_page_reference_files_and_the_actual_written_prompt(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp).resolve()
            brief_path = folder / "brief.json"
            style_path = folder / "deck-style.json"
            prompt = folder / "prompt.txt"
            record = folder / "request.json"
            images = [folder / name for name in ("master.png", "plate.png", "evidence.png")]
            for image in images:
                image.write_bytes(image.name.encode())
            del self.brief["style"]
            self.brief.update(shot="闸门特写", reference_roles=["采用真实设备截图"])
            style_path.write_text(json.dumps({"style": "浅纸深墨", "master_image": "master.png",
                                             "background_image": "plate.png"}), encoding="utf-8")
            command = [sys.executable, str(Path(__file__).with_name("compile_slide_prompt.py")),
                       "--brief", str(brief_path), "--deck-style", str(style_path),
                       "--out", str(prompt), "--request-record", str(record)]
            brief_path.write_text(json.dumps(self.brief), encoding="utf-8")
            failure = subprocess.run(command, capture_output=True, text=True)
            self.assertIn("one reference_files path", failure.stderr)
            self.assertFalse(prompt.exists())
            self.assertFalse(record.exists())

            self.brief["reference_files"] = ["evidence.png"]
            brief_path.write_text(json.dumps(self.brief), encoding="utf-8")
            success = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(success.stdout)["attach_in_order"], [str(path) for path in images])
            evidence = json.loads(record.read_text(encoding="utf-8"))
            self.assertEqual(evidence["prompt_sha256"], sha256(prompt.read_bytes()).hexdigest())
            self.assertEqual(evidence["attachments"], [
                {"position": index, "file": str(path), "sha256": sha256(path.read_bytes()).hexdigest()}
                for index, path in enumerate(images, 1)])
            self.assertIn("图 3。采用真实设备截图", prompt.read_text(encoding="utf-8"))
