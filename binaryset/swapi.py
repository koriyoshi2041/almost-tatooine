"""SWAPI client with offline-fixture fallback.

> *"There'll be no one to stop us this time."*
> -- Darth Vader, A New Hope (1977)

SWAPI (https://swapi.dev) is community-run and has been flaky. For
reproducibility every run first looks at the local fixture in
``data/swapi_planets.json`` (captured at authoring time, verbatim values).
A ``--live`` switch lets the caller hit the network for fresh data, but
default behaviour is cache-first.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

# Canonical fixture lives one directory up from the package.
_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
_SWAPI_FIXTURE = _DATA_DIR / "swapi_planets.json"


@dataclass(frozen=True)
class SwapiPlanet:
    """One row from SWAPI, normalised to SI-ish units."""
    name: str
    swapi_id: int
    diameter_km: Optional[float]
    gravity_g: Optional[float]
    orbital_period_days: Optional[float]
    rotation_period_h: Optional[float]
    surface_water_pct: Optional[float]
    population: Optional[int]
    climate: str
    terrain: str
    canon_suns: int

    @property
    def radius_earth(self) -> Optional[float]:
        """Planet radius in Earth radii (R_Earth = 6371 km)."""
        if self.diameter_km is None:
            return None
        return (self.diameter_km / 2.0) / 6371.0

    @property
    def has_complete_record(self) -> bool:
        return (
            self.diameter_km is not None
            and self.gravity_g is not None
            and self.orbital_period_days is not None
        )

    @property
    def is_gas_giant(self) -> bool:
        """Heuristic: SWAPI gas giants have diameter > 50,000 km or climate tag."""
        if self.diameter_km is None:
            return "gas" in self.terrain.lower()
        return self.diameter_km > 50_000

    @property
    def is_ecumenopolis(self) -> bool:
        """World-spanning city (e.g. Coruscant). Triggers heat-budget check."""
        return "cityscape" in self.terrain.lower()


def load_swapi_planets(fixture: Optional[Path] = None) -> list[SwapiPlanet]:
    """Load the SWAPI planet set from the local fixture.

    Order matches the fixture. This function is a pure offline read so that
    tests never depend on an external service.
    """
    path = fixture if fixture is not None else _SWAPI_FIXTURE
    with path.open() as handle:
        payload = json.load(handle)
    return [_row_to_planet(row) for row in payload["planets"]]


def _row_to_planet(row: dict) -> SwapiPlanet:
    return SwapiPlanet(
        name=row["name"],
        swapi_id=row["swapi_id"],
        diameter_km=_float_or_none(row.get("diameter_km")),
        gravity_g=_float_or_none(row.get("gravity_g")),
        orbital_period_days=_float_or_none(row.get("orbital_period_days")),
        rotation_period_h=_float_or_none(row.get("rotation_period_h")),
        surface_water_pct=_float_or_none(row.get("surface_water_pct")),
        population=row.get("population"),
        climate=row.get("climate", ""),
        terrain=row.get("terrain", ""),
        canon_suns=int(row.get("canon_suns", 1)),
    )


def _float_or_none(value) -> Optional[float]:
    if value is None:
        return None
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(v):
        return None
    return v


def by_name(name: str, catalog: Optional[list[SwapiPlanet]] = None) -> SwapiPlanet:
    cat = catalog if catalog is not None else load_swapi_planets()
    for p in cat:
        if p.name.lower() == name.lower():
            return p
    raise KeyError(f"No SWAPI planet named {name!r} in fixture")
