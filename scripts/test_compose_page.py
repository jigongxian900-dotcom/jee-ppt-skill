#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""compose_page 合成引擎的回归测试：三重拦截 + 重叠检查。"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("compose_page", HERE / "compose_page.py")
cp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cp)


def test_valid_passes():
    spec = {"canvas": {"width": 1280, "height": 720},
            "texts": [{"id": "a", "text": "标题", "x": 72, "y": 100, "w": 400, "h": 60, "size": 40, "color": "#000000"}]}
    assert cp.validate(spec) == [], "valid spec should pass"
    print("PASS test_valid_passes")


def test_overflow_detected():
    spec = {"canvas": {"width": 1280, "height": 720},
            "texts": [{"id": "a", "text": "这是一段很长的文字" * 20, "x": 72, "y": 100, "w": 200, "h": 40,
                       "size": 20, "color": "#000000"}]}
    errs = cp.validate(spec)
    assert any(("高度溢出" in e) or ("行超宽" in e) for e in errs), f"should detect overflow, got {errs}"
    print("PASS test_overflow_detected")


def test_overlap_detected():
    spec = {"canvas": {"width": 1280, "height": 720},
            "texts": [
                {"id": "a", "text": "标题", "x": 72, "y": 100, "w": 400, "h": 100, "size": 40, "color": "#000000"},
                {"id": "b", "text": "副标题", "x": 72, "y": 150, "w": 400, "h": 60, "size": 14, "color": "#000000"},
            ]}
    errs = cp.validate(spec)
    assert any("重叠" in e for e in errs), f"should detect overlap, got {errs}"
    print("PASS test_overlap_detected")


def test_out_of_canvas():
    spec = {"canvas": {"width": 1280, "height": 720},
            "texts": [{"id": "a", "text": "x", "x": 1200, "y": 100, "w": 400, "h": 60, "size": 20, "color": "#000"}]}
    errs = cp.validate(spec)
    assert any("越界" in e for e in errs), f"should detect out-of-canvas, got {errs}"
    print("PASS test_out_of_canvas")


if __name__ == "__main__":
    test_valid_passes()
    test_overflow_detected()
    test_overlap_detected()
    test_out_of_canvas()
    print("ALL PASS")
