"""binaryset - a SWAPI x NASA Exoplanet Archive crosswalk.

> *"Your eyes can deceive you. Don't trust them."*
> -- Obi-Wan Kenobi, A New Hope (1977)

For every Star Wars planet in SWAPI with a complete parameter record, this
package finds its nearest real-world body-double in the NASA Exoplanet
Archive (5,800+ confirmed planets). It is meant to read like a small
piece of working astrophysics that happens to be pointed at canonically
fictional targets.

The central claim: the NASA/Smithsonian-endorsed "Kepler-16 b is a
real-life Tatooine" mapping (Doyle et al., Science 2011) survives a
rigorous multi-parameter match on SKY alone; under a strict planetary
match it FAILS -- Kepler-16 b is a gas giant, while Tatooine is a
rocky desert world. That disconnect, not the famous headline, is the
paper.

Public API
----------
    load_swapi_planets()        offline-safe SWAPI catalog
    load_nasa_exoplanets()      offline-safe NASA cache
    match_planet()              nearest-neighbour search in log-parameter space
    kepler16_sky()              real angular geometry of the binary from the planet
    coruscant_heat_budget()     Stefan-Boltzmann failure test

The SWAPI fixture and NASA cache in ./data/*.json are the source of truth
for deterministic runs. Live HTTP clients are opt-in.
"""
from .swapi import load_swapi_planets, SwapiPlanet
from .exoarchive import load_nasa_exoplanets, Exoplanet, HostStar
from .matching import match_planet, MatchResult, parameter_distance
from .checks import (
    kepler16_sky,
    coruscant_heat_budget,
    golden_tatooine_kepler16,
    SkyGeometry,
    HeatBudget,
)

__all__ = [
    "load_swapi_planets",
    "load_nasa_exoplanets",
    "match_planet",
    "SwapiPlanet",
    "Exoplanet",
    "HostStar",
    "MatchResult",
    "parameter_distance",
    "kepler16_sky",
    "coruscant_heat_budget",
    "golden_tatooine_kepler16",
    "SkyGeometry",
    "HeatBudget",
]

__version__ = "0.1.0"
