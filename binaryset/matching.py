"""Parameter-space matching between SWAPI planets and NASA exoplanets.

> *"Size matters not. Look at me. Judge me by my size, do you?"*
> -- Yoda, The Empire Strikes Back (1980)

Yoda is right: a small dwarf star matters as much as a big one. The
matcher therefore operates in LOG space so an order of magnitude
mismatch costs the same on either side of the reference.

Distance metric (per component, all logs natural):

    d_R = | log(R_SW / R_real) |          (radius)
    d_P = | log(P_SW / P_real) |          (orbital period)
    d_g = | log(g_SW / g_real) |          (surface gravity)
    d_sun = 0 if suns_match else penalty  (binary vs single host)

    D = sqrt(d_R^2 + d_P^2 + d_g^2 + d_sun^2)

A perfect match gives D = 0. Typical good matches fall under D = 0.5
(i.e. within a factor ~1.65 on every parameter). We also return the
per-axis pulls so callers can see WHICH parameter drove the mismatch
(useful for the report).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

from .exoarchive import Exoplanet
from .swapi import SwapiPlanet


BINARY_MISMATCH_PENALTY = 0.75


@dataclass(frozen=True)
class AxisPull:
    """Log-distance contribution from one axis, plus human-readable ratio."""
    axis: str
    ratio: float
    log_distance: float


@dataclass(frozen=True)
class MatchResult:
    swapi: SwapiPlanet
    exoplanet: Exoplanet
    total_distance: float
    pulls: tuple[AxisPull, ...]
    rank: int = 0

    @property
    def dominant_axis(self) -> AxisPull:
        return max(self.pulls, key=lambda p: p.log_distance)

    @property
    def passes_loose(self) -> bool:
        return self.total_distance < 0.75

    @property
    def passes_strict(self) -> bool:
        return self.total_distance < 0.25


def parameter_distance(sw: SwapiPlanet, ex: Exoplanet) -> tuple[float, tuple[AxisPull, ...]]:
    """Compute D(SW, real) and the per-axis pulls."""
    pulls: list[AxisPull] = []

    if sw.radius_earth is not None and ex.radius_earth > 0:
        ratio = sw.radius_earth / ex.radius_earth
        pulls.append(AxisPull("radius", ratio, abs(math.log(ratio))))

    if sw.orbital_period_days is not None and ex.orbital_period_days > 0:
        ratio = sw.orbital_period_days / ex.orbital_period_days
        pulls.append(AxisPull("orbital_period", ratio, abs(math.log(ratio))))

    if sw.gravity_g is not None and ex.surface_gravity_g > 0:
        ratio = sw.gravity_g / ex.surface_gravity_g
        pulls.append(AxisPull("surface_gravity", ratio, abs(math.log(ratio))))

    # Suns-count mismatch is a categorical penalty, not a ratio.
    if sw.canon_suns >= 2 and not ex.is_circumbinary:
        pulls.append(AxisPull("host_suns", 0.5, BINARY_MISMATCH_PENALTY))
    elif sw.canon_suns == 1 and ex.is_circumbinary:
        pulls.append(AxisPull("host_suns", 2.0, BINARY_MISMATCH_PENALTY))

    total = math.sqrt(sum(p.log_distance ** 2 for p in pulls))
    return total, tuple(pulls)


def match_planet(
    sw: SwapiPlanet,
    catalog: list[Exoplanet],
    top_k: int = 3,
) -> list[MatchResult]:
    """Return the top-k closest real exoplanets in log-parameter space.

    Ranked best-first (lowest D). Planets without a complete SWAPI record
    raise ValueError; call ``sw.has_complete_record`` first.
    """
    if not sw.has_complete_record:
        raise ValueError(
            f"{sw.name} has incomplete SWAPI record; "
            f"diameter/gravity/orbital_period must all be known."
        )
    scored: list[MatchResult] = []
    for ex in catalog:
        total, pulls = parameter_distance(sw, ex)
        scored.append(MatchResult(sw, ex, total, pulls))
    scored.sort(key=lambda m: m.total_distance)
    return [
        MatchResult(m.swapi, m.exoplanet, m.total_distance, m.pulls, rank=i + 1)
        for i, m in enumerate(scored[:top_k])
    ]
