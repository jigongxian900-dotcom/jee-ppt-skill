#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""色彩预设系统的回归测试。"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("palette", HERE / "palette.py")
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def test_ordinal_picks_porcelain():
    assert P.choose('ordinal')['name'] == 'porcelain'
    print("PASS test_ordinal_picks_porcelain")


def test_categorical_picks_palm():
    assert P.choose('categorical', 3)['name'] == 'palm'
    print("PASS test_categorical_picks_palm")


def test_many_categories_falls_back_to_mono():
    assert P.choose('categorical', 8)['name'] == 'mono'
    print("PASS test_many_categories_falls_back_to_mono")


def test_neutral_picks_wire():
    assert P.choose('neutral')['name'] == 'wire'
    print("PASS test_neutral_picks_wire")


def test_default_is_mono():
    assert P.choose()['name'] == 'mono'
    print("PASS test_default_is_mono")


def test_preset_has_semantic_roles():
    p = P.choose('ordinal')
    for role in ('BG', 'TXT', 'MUT', 'GRID', 'DATA', 'HERO', 'RAMP', 'CAT'):
        assert role in p, role
    assert len(p['RAMP']) >= 3
    print("PASS test_preset_has_semantic_roles")


if __name__ == "__main__":
    test_ordinal_picks_porcelain()
    test_categorical_picks_palm()
    test_many_categories_falls_back_to_mono()
    test_neutral_picks_wire()
    test_default_is_mono()
    test_preset_has_semantic_roles()
    print("ALL PASS")
