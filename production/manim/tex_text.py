"""LaTeX-safe sanitation and escaping for user-facing film labels."""
from __future__ import annotations

import re

_C0_C1_CONTROLS = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x9F]")
_WHITESPACE = re.compile(r"\s+")


def escape_tex_text(value: str) -> str:
    """Sanitize PDF-extracted prose and escape it for a LaTeX \text{} context.

    U+0016 is used as a separator in the extracted screenplay; U+008A is the
    corrupted extraction glyph for the Ł in the cited author's surname Łuczak.
    Other C0/C1 controls are replaced with spaces before TeX compilation.
    """
    if not isinstance(value, str):
        raise TypeError(f"Expected str for TeX prose, got {type(value).__name__}.")

    value = value.replace("\x16", " — ").replace("\x8A", "Ł")
    value = _C0_C1_CONTROLS.sub(" ", value)
    value = _WHITESPACE.sub(" ", value).strip()

    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
    }
    math_symbols = {
        "²": r"\ensuremath{^{2}}",
        "³": r"\ensuremath{^{3}}",
        "₀": r"\ensuremath{_{0}}",
        "₁": r"\ensuremath{_{1}}",
        "₂": r"\ensuremath{_{2}}",
        "₄": r"\ensuremath{_{4}}",
        "₆": r"\ensuremath{_{6}}",
        "ₙ": r"\ensuremath{_{n}}",
        "ℓ": r"\ensuremath{\ell}",
        "ℝ": r"\ensuremath{\mathbb{R}}",
        "ℂ": r"\ensuremath{\mathbb{C}}",
        "∞": r"\ensuremath{\infty}",
        "→": r"\ensuremath{\to}",
        "←": r"\ensuremath{\leftarrow}",
        "↔": r"\ensuremath{\leftrightarrow}",
        "−": r"\ensuremath{-}",
        "–": "--",
        "—": "---",
        "°": r"\ensuremath{^\circ}",
        "≤": r"\ensuremath{\leq}",
        "≥": r"\ensuremath{\geq}",
        "×": r"\ensuremath{\times}",
        "∈": r"\ensuremath{\in}",
        "∩": r"\ensuremath{\cap}",
        "∪": r"\ensuremath{\cup}",
        "≠": r"\ensuremath{\neq}",
        "≈": r"\ensuremath{\approx}",
        "∼": r"\ensuremath{\sim}",
        "∝": r"\ensuremath{\propto}",
        "π": r"\ensuremath{\pi}",
        "ω": r"\ensuremath{\omega}",
        "α": r"\ensuremath{\alpha}",
        "λ": r"\ensuremath{\lambda}",
        "σ": r"\ensuremath{\sigma}",
        "Δ": r"\ensuremath{\Delta}",
        "δ": r"\ensuremath{\delta}",
        "φ": r"\ensuremath{\phi}",
        "θ": r"\ensuremath{\theta}",
        "μ": r"\ensuremath{\mu}",
        "Ω": r"\ensuremath{\Omega}",
        "Σ": r"\ensuremath{\Sigma}",
        "∂": r"\ensuremath{\partial}",
        "Ł": r"\L{}",
    }
    return "".join(math_symbols.get(char, replacements.get(char, char)) for char in value)
