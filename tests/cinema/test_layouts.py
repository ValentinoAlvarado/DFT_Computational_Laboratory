import pytest

from dft_studio.cinema.layouts import (
    FreeformLayout,
    GridLayout,
    HeroWithInsetsLayout,
    LayoutError,
    LayoutTransition,
    MosaicLayout,
    NormalizedRect,
    ViewportPlacement,
)


def test_grid_layout_supports_four_simultaneous_views() -> None:
    placements = GridLayout(columns=2).resolve(("waveform", "spectrum", "phase", "error"))
    assert len(placements) == 4
    assert all(0.0 <= item.rect.x < 1.0 for item in placements)
    assert all(0.0 <= item.rect.y < 1.0 for item in placements)
    assert len({item.viewport_id for item in placements}) == 4


def test_grid_layout_auto_selects_columns_for_six_views() -> None:
    placements = GridLayout().resolve(tuple(f"plot-{i}" for i in range(6)))
    assert len(placements) == 6
    assert len({round(item.rect.x, 5) for item in placements}) == 3


def test_hero_insets_deliberately_overlay_hero_canvas() -> None:
    placements = HeroWithInsetsLayout("hero").resolve(("hero", "spectrum", "phase", "error"))
    hero = next(item for item in placements if item.viewport_id == "hero")
    assert hero.rect == NormalizedRect(0.0, 0.0, 1.0, 1.0)
    assert all(item.z_index > hero.z_index for item in placements if item.viewport_id != "hero")


def test_freeform_rejects_unintentional_overlap() -> None:
    placements = (
        ViewportPlacement("a", NormalizedRect(0.0, 0.0, 0.6, 0.6)),
        ViewportPlacement("b", NormalizedRect(0.4, 0.4, 0.6, 0.6)),
    )
    with pytest.raises(LayoutError, match="overlap"):
        FreeformLayout(placements).resolve(("a", "b"))


def test_freeform_allows_explicit_overlay() -> None:
    placements = (
        ViewportPlacement("hero", NormalizedRect(0.0, 0.0, 1.0, 1.0), 0),
        ViewportPlacement("inset", NormalizedRect(0.7, 0.05, 0.25, 0.25), 10),
    )
    resolved = FreeformLayout(placements, allow_overlap=True).resolve(("hero", "inset"))
    assert [item.z_index for item in resolved] == [0, 10]


def test_mosaic_layout_supports_asymmetric_spans() -> None:
    layout = MosaicLayout(rows=2, columns=3, cell_spans=((0, 0, 2, 2), (0, 2, 1, 1), (1, 2, 1, 1)))
    placements = layout.resolve(("hero", "spectrum", "residual"))
    assert placements[0].rect.width > placements[1].rect.width
    assert placements[0].rect.height > placements[1].rect.height



def test_layout_transition_interpolates_viewport_geometry_and_z_order() -> None:
    start = (
        ViewportPlacement("hero", NormalizedRect(0.0, 0.0, 0.48, 1.0), 0),
        ViewportPlacement("spectrum", NormalizedRect(0.52, 0.0, 0.48, 0.48), 0),
        ViewportPlacement("phase", NormalizedRect(0.52, 0.52, 0.48, 0.48), 0),
    )
    end = (
        ViewportPlacement("hero", NormalizedRect(0.0, 0.0, 1.0, 1.0), 0),
        ViewportPlacement("spectrum", NormalizedRect(0.68, 0.05, 0.28, 0.26), 10),
        ViewportPlacement("phase", NormalizedRect(0.68, 0.36, 0.28, 0.26), 10),
    )
    transition = LayoutTransition(start, end)
    halfway = transition.sample(0.5)
    hero = next(item for item in halfway if item.viewport_id == "hero")
    inset = next(item for item in halfway if item.viewport_id == "spectrum")
    assert hero.rect.width > start[0].rect.width
    assert inset.z_index == 10
    assert transition.sample(0.0) == start
    assert transition.sample(1.0) == end


def test_mosaic_rejects_overlapping_cell_spans() -> None:
    layout = MosaicLayout(rows=2, columns=2, cell_spans=((0, 0, 2, 1), (1, 0, 1, 1)))
    with pytest.raises(LayoutError, match="overlap"):
        layout.resolve(("left", "overlap"))
