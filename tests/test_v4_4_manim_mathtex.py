from __future__ import annotations

import ast
import re
import unicodedata
from pathlib import Path


SCENE_SOURCE = (
    Path(__file__).resolve().parents[1]
    / "production"
    / "manim"
    / "scenes"
    / "v4_4_critical_scenes.py"
)


def _string_fragments(node: ast.AST) -> list[str]:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.JoinedStr):
        return [fragment for value in node.values for fragment in _string_fragments(value)]
    return []


def test_mathtex_literals_use_tex_safe_ascii_characters() -> None:
    tree = ast.parse(SCENE_SOURCE.read_text(encoding="utf-8"))
    offenders: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Name) or node.func.id != "MathTex":
            continue
        for argument in node.args:
            for fragment in _string_fragments(argument):
                accented = [
                    character
                    for character in fragment
                    if ord(character) > 127 and unicodedata.category(character).startswith("L")
                ]
                if accented:
                    offenders.append(repr(fragment))
    assert not offenders, "Non-ASCII letters inside MathTex: " + "; ".join(offenders)


def test_mathtex_control_words_are_terminated_before_following_letters() -> None:
    tree = ast.parse(SCENE_SOURCE.read_text(encoding="utf-8"))
    offenders: list[str] = []
    glued_control_word = re.compile(r"\\(?:quad|qquad|Longrightarrow|longrightarrow)[A-Za-z]")
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Name) or node.func.id != "MathTex":
            continue
        for argument in node.args:
            joined = "".join(_string_fragments(argument))
            if glued_control_word.search(joined):
                offenders.append(f"line {node.lineno}: {joined!r}")
    assert not offenders, "Unterminated TeX control words: " + "; ".join(offenders)


def test_m105_scene_displays_the_correct_bistatic_vertical_wavenumber() -> None:
    source = SCENE_SOURCE.read_text(encoding="utf-8")
    expected = r"\hat k_z=\sqrt{k^2-k_{xt}^2}+\sqrt{k^2-k_{xr}^2-k_y^2}"
    assert expected in source
    assert r"\sqrt{k^2-k_{xr}^2 k_y^2}" not in source
