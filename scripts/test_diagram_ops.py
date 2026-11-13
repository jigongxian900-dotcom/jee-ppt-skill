#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""结构示意图引擎的回归测试。"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("diagram_ops", HERE / "diagram_ops.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)


def test_flowchart_draws_nodes_and_edges():
    ops = D.compile_diagram({'kind': 'flowchart', 'data': {'nodes': [{'id': 'a', 'label': 'A'}, {'id': 'b', 'label': 'B'}], 'edges': [{'from': 'a', 'to': 'b'}]}})
    assert any('node-a' in o['id'] for o in ops)
    assert any('edge-0' in o['id'] for o in ops)
    print("PASS test_flowchart_draws_nodes_and_edges")


def test_flowchart_rejects_unknown_edge():
    try:
        D.compile_diagram({'kind': 'flowchart', 'data': {'nodes': [{'id': 'a', 'label': 'A'}], 'edges': [{'from': 'a', 'to': 'z'}]}})
        assert False, "should raise"
    except ValueError:
        print("PASS test_flowchart_rejects_unknown_edge")


def test_swimlane_draws_lanes_and_steps():
    ops = D.compile_diagram({'kind': 'swimlane', 'data': {'lanes': [{'id': 'l1', 'name': 'A'}], 'steps': [{'lane': 'l1', 'label': 'S'}]}})
    assert any('lane-0' in o['id'] for o in ops)
    assert any('step-0' in o['id'] for o in ops)
    print("PASS test_swimlane_draws_lanes_and_steps")


def test_tree_draws_levels():
    ops = D.compile_diagram({'kind': 'tree', 'data': {'root': {'label': 'R', 'children': [{'label': 'C'}]}}})
    assert any(o['kind'] == 'rect' for o in ops)
    print("PASS test_tree_draws_levels")


def test_venn_requires_two_or_three_sets():
    try:
        D.compile_diagram({'kind': 'venn', 'data': {'sets': [{'label': 'A'}]}})
        assert False, "should raise"
    except ValueError:
        print("PASS test_venn_requires_two_or_three_sets")


def test_pyramid_draws_layers():
    ops = D.compile_diagram({'kind': 'pyramid', 'data': {'layers': [{'label': 'A'}, {'label': 'B'}]}})
    assert any('layer-0' in o['id'] for o in ops)
    print("PASS test_pyramid_draws_layers")


def test_timeline_draws_events():
    ops = D.compile_diagram({'kind': 'timeline', 'data': {'events': [{'time': 'T1', 'label': 'E1'}]}})
    assert any('pt-0' in o['id'] for o in ops)
    print("PASS test_timeline_draws_events")


def test_unknown_kind_fails():
    try:
        D.compile_diagram({'kind': 'nope', 'data': {}})
        assert False, "should raise"
    except ValueError:
        print("PASS test_unknown_kind_fails")


if __name__ == "__main__":
    test_flowchart_draws_nodes_and_edges()
    test_flowchart_rejects_unknown_edge()
    test_swimlane_draws_lanes_and_steps()
    test_tree_draws_levels()
    test_venn_requires_two_or_three_sets()
    test_pyramid_draws_layers()
    test_timeline_draws_events()
    test_unknown_kind_fails()
    print("ALL PASS")
