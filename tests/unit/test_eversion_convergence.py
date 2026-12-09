from __future__ import annotations

from scripts.cinema.export_eversion_convergence import _summarize


def _sample_row(
    *,
    minimum_sine_angle: float = 0.41,
    minimum_area_jacobian: float = 0.77,
    gauss_degree: float = 1.0,
    gauss_nearest_integer: int = 1,
    gauss_integer_residual: float = 1e-14,
    gauss_is_integer_degree: bool = True,
    is_immersion_on_sample: bool = True,
) -> dict[str, object]:
    return {
        "minimum_sine_angle": minimum_sine_angle,
        "minimum_area_jacobian": minimum_area_jacobian,
        "gauss_degree": gauss_degree,
        "gauss_nearest_integer": gauss_nearest_integer,
        "gauss_integer_residual": gauss_integer_residual,
        "gauss_is_integer_degree": gauss_is_integer_degree,
        "is_immersion_on_sample": is_immersion_on_sample,
    }


def test_low_sine_angle_is_conditioning_warning_not_immersion_failure() -> None:
    report = _summarize([_sample_row()], threshold=0.45)

    assert report["immersion_gate"] is True
    assert report["positive_area_gate"] is True
    assert report["gauss_degree_gate"] is True
    assert report["conditioning_margin_gate"] is False
    assert report["conditioning_status"] == "LOW_MARGIN_REVIEW"
    assert report["regularity_status"] == "PASS"
    assert report["status"] == "PASS"


def test_underresolved_gauss_degree_fails_even_when_it_is_an_integer() -> None:
    report = _summarize(
        [
            _sample_row(
                gauss_degree=-31.0,
                gauss_nearest_integer=-31,
                gauss_integer_residual=3.5e-14,
            )
        ],
        threshold=0.45,
    )

    assert report["immersion_gate"] is True
    assert report["positive_area_gate"] is True
    assert report["gauss_degree_gate"] is False
    assert report["regularity_status"] == "FAIL"
    assert report["status"] == "FAIL"


def test_rank_deficiency_fails_regardless_of_gauss_degree() -> None:
    report = _summarize(
        [_sample_row(is_immersion_on_sample=False)],
        threshold=0.45,
    )

    assert report["immersion_gate"] is False
    assert report["regularity_status"] == "FAIL"
