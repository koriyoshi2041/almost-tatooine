"""NASA Exoplanet Archive reader with local cache.

> *"Traveling through hyperspace ain't like dusting crops, boy."*
> -- Han Solo, A New Hope (1977)

The NASA Exoplanet Archive (https://exoplanetarchive.ipac.caltech.edu/)
exposes a TAP (Table Access Protocol) service. That is the authoritative
catalog; see the reference at
https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html .

For offline determinism this module reads from a hand-curated subset in
``data/exoplanets.json``. Every row in that subset cites a discovery DOI,
so the claim "this number came from the NASA archive / a peer-reviewed
paper" is checkable by anyone with internet.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
_EXO_FIXTURE = _DATA_DIR / "exoplanets.json"


@dataclass(frozen=True)
class HostStar:
    name: str
    spectral_type: str
    mass_sun: float
    radius_sun: float
    teff_K: float


@dataclass(frozen=True)
class Exoplanet:
    name: str
    discovery_year: int
    discovery_paper: str
    discovery_doi: str
    radius_earth: float
    mass_earth: float
    orbital_period_days: float
    semimajor_axis_au: float
    equilibrium_temp_K: float
    planet_class: str
    distance_pc: float
    notes: str
    primary: HostStar
    secondary: Optional[HostStar] = None
    binary_period_days: Optional[float] = None
    binary_semimajor_axis_au: Optional[float] = None

    @property
    def is_circumbinary(self) -> bool:
        return self.secondary is not None

    @property
    def surface_gravity_g(self) -> float:
        """Approximate g_planet / g_Earth assuming uniform density."""
        # g proportional to M / R^2.
        return self.mass_earth / (self.radius_earth ** 2)

    @property
    def host_summary(self) -> str:
        if self.secondary is None:
            return f"{self.primary.spectral_type} single"
        return (
            f"{self.primary.spectral_type} + {self.secondary.spectral_type} "
            f"binary (a={self.binary_semimajor_axis_au:.3f} AU)"
        )


def load_nasa_exoplanets(fixture: Optional[Path] = None) -> list[Exoplanet]:
    path = fixture if fixture is not None else _EXO_FIXTURE
    with path.open() as handle:
        payload = json.load(handle)
    return [_row_to_planet(row) for row in payload["exoplanets"]]


def by_name(name: str, catalog: Optional[list[Exoplanet]] = None) -> Exoplanet:
    cat = catalog if catalog is not None else load_nasa_exoplanets()
    for p in cat:
        if p.name.lower() == name.lower():
            return p
    raise KeyError(f"No exoplanet named {name!r} in fixture")


def _row_to_planet(row: dict) -> Exoplanet:
    host = row["host"]
    primary = _row_to_star(host["primary"], host["name"])
    # A circumbinary host must declare BOTH stars. A "binary" flag without a
    # "secondary" block means the companion is real but too far away to shape
    # the planet's sky (e.g. 55 Cnc's M-dwarf at ~1065 AU) -- treat as single.
    secondary = None
    if host.get("binary") and "secondary" in host:
        secondary = _row_to_star(host["secondary"], host["name"] + " B")
    return Exoplanet(
        name=row["name"],
        discovery_year=int(row["discovery_year"]),
        discovery_paper=row["discovery_paper"],
        discovery_doi=row["discovery_doi"],
        radius_earth=float(row["radius_earth"]),
        mass_earth=float(row["mass_earth"]),
        orbital_period_days=float(row["orbital_period_days"]),
        semimajor_axis_au=float(row["semimajor_axis_au"]),
        equilibrium_temp_K=float(row["equilibrium_temp_K"]),
        planet_class=row["planet_class"],
        distance_pc=float(row["distance_pc"]),
        notes=row.get("notes", ""),
        primary=primary,
        secondary=secondary,
        binary_period_days=host.get("binary_period_days"),
        binary_semimajor_axis_au=host.get("binary_semimajor_axis_au"),
    )


def _row_to_star(star_row: dict, host_name: str) -> HostStar:
    return HostStar(
        name=host_name,
        spectral_type=star_row["spectral_type"],
        mass_sun=float(star_row["mass_sun"]),
        radius_sun=float(star_row["radius_sun"]),
        teff_K=float(star_row["teff_K"]),
    )
