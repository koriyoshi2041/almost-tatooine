"""Pytest for the three physics claims binaryset depends on.

These tests are the repo's CI guardrails. If the underlying data moves
and these start failing, the README is lying and needs updating.
"""
from __future__ import annotations

import pytest

from binaryset import (
    coruscant_heat_budget, golden_tatooine_kepler16, kepler16_sky,
    load_nasa_exoplanets, load_swapi_planets, match_planet,
)


# ---------------------------------------------------------------------------
# Tier-1 golden check
# ---------------------------------------------------------------------------

def test_tatooine_circumbinary_rank_is_one():
    """Among CB hosts the pipeline must pick Kepler-16 b."""
    report = golden_tatooine_kepler16()
    assert report.kepler16_circumbinary_rank == 1
    assert report.sky_pass is True


def test_tatooine_strict_planetary_fails():
    """Strict planetary match must NOT rank Kepler-16 b first."""
    report = golden_tatooine_kepler16()
    assert report.strict_planet_pass is False
    assert report.kepler16_rank >= 2


def test_nasa_almost_qualifier_holds():
    """The project's load-bearing thesis."""
    report = golden_tatooine_kepler16()
    assert report.thesis_holds is True


def test_tatooine_strict_top_is_kepler442b():
    """As of the cached catalogue, Kepler-442 b wins the strict match."""
    report = golden_tatooine_kepler16()
    assert report.top_match_name == "Kepler-442 b"


# ---------------------------------------------------------------------------
# Kepler-16 sky geometry
# ---------------------------------------------------------------------------

def test_primary_angular_diameter_within_arcmin():
    """0.49 deg primary, within 5% of canon."""
    s = kepler16_sky()
    # 29.44 arcmin ~ 0.491 deg
    assert 28.0 < s.a_primary_arcmin < 31.0


def test_secondary_smaller_than_primary():
    """The M dwarf must be smaller (it is)."""
    s = kepler16_sky()
    assert s.a_secondary_arcmin < s.a_primary_arcmin
    ratio = s.a_primary_arcmin / s.a_secondary_arcmin
    assert 2.5 < ratio < 3.2


def test_max_separation_far_exceeds_cinematic():
    """If max separation is less than 5 deg, reality looks like the film."""
    s = kepler16_sky()
    assert s.max_separation_deg > 10.0     # physics is nothing like film


# ---------------------------------------------------------------------------
# Coruscant heat budget
# ---------------------------------------------------------------------------

def test_coruscant_breakeven_above_modern_USA():
    """Boiling-point break-even must exceed 10 kW/person (modern USA)."""
    h = coruscant_heat_budget()
    assert h.break_even_boiling_W > 10_000


def test_coruscant_breakeven_below_megawatt():
    """It must also fall *below* megawatt per person, else thesis is weak."""
    h = coruscant_heat_budget()
    assert h.break_even_boiling_W < 1_000_000


def test_ironmelt_strictly_harder_than_boiling():
    h = coruscant_heat_budget()
    assert h.break_even_ironmelt_W > h.break_even_boiling_W


# ---------------------------------------------------------------------------
# Catalogue integrity
# ---------------------------------------------------------------------------

def test_swapi_fixture_has_tatooine():
    names = [p.name for p in load_swapi_planets()]
    assert "Tatooine" in names
    assert "Coruscant" in names
    assert "Hoth" in names


def test_exoplanets_have_doi():
    for e in load_nasa_exoplanets():
        assert e.discovery_doi, f"{e.name} missing DOI"
        assert "/" in e.discovery_doi, f"{e.name} DOI looks malformed"


def test_only_one_circumbinary():
    """Only Kepler-16 b should be tagged circumbinary in the fixture."""
    cb = [e for e in load_nasa_exoplanets() if e.is_circumbinary]
    assert len(cb) == 1
    assert cb[0].name == "Kepler-16 b"


def test_every_complete_swapi_planet_matches():
    exos = load_nasa_exoplanets()
    for sw in load_swapi_planets():
        if sw.has_complete_record:
            results = match_planet(sw, exos, top_k=1)
            assert len(results) == 1
            assert results[0].total_distance >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
