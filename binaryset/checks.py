"""Three verification checks that stand on their own feet.

> *"I have a bad feeling about this."*
> -- Every Star Wars film, just before something ruptures the heat budget.

1. ``kepler16_sky`` -- real angular geometry of Kepler-16 A and B as seen
   from the planet. Used to check Luke Skywalker's cinematic double
   sunset against what the physics would actually render.

2. ``coruscant_heat_budget`` -- Stefan-Boltzmann failure test for a fully
   urbanised terrestrial body. Honest failure: Coruscant at its stated
   population density violates the thermal radiation cap.

3. ``golden_tatooine_kepler16`` -- a Tier-1 reproducibility check: does
   the pipeline independently recover the NASA/Smithsonian mapping
   (Kepler-16 b = Tatooine on SKY alone, FAILS on planetary body)?

Every number in this module reduces to textbook astrophysics: inverse
square law, Stefan-Boltzmann, Newtonian two-body COM. No tuning knobs.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

from .exoarchive import Exoplanet, HostStar, by_name as exo_by_name, load_nasa_exoplanets
from .matching import match_planet
from .swapi import SwapiPlanet, by_name as sw_by_name, load_swapi_planets


# Physical constants (IAU 2015 nominal values where relevant).
R_SUN_M = 6.957e8            # Nominal solar radius (IAU 2015)
AU_M = 1.495978707e11         # Astronomical unit
R_EARTH_M = 6.371e6           # Mean volumetric radius of Earth
SIGMA_SB = 5.670374419e-8     # Stefan-Boltzmann constant, W m^-2 K^-4
L_SUN_W = 3.828e26            # Solar luminosity
T_SUN_ANGULAR_ARCMIN = 31.98  # Sun's angular diameter from Earth, arcmin


# ---------------------------------------------------------------------------
# 1. Kepler-16 sky geometry
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SkyGeometry:
    """Angular properties of a binary host viewed from the planet."""
    planet_name: str
    primary_name: str
    secondary_name: str
    a_primary_arcmin: float       # primary angular diameter (arcmin)
    a_secondary_arcmin: float     # secondary angular diameter (arcmin)
    max_separation_deg: float     # maximum sky separation of primary-secondary
    min_separation_deg: float     # minimum (0 if they occult each other)
    sun_comparison_ratio: float   # primary / Earth's Sun angular diameter

    @property
    def mean_separation_deg(self) -> float:
        return 0.5 * (self.max_separation_deg + self.min_separation_deg)


def kepler16_sky(exoplanet: Optional[Exoplanet] = None) -> SkyGeometry:
    """Compute the real on-sky geometry from the circumbinary planet's point of view.

    The planet orbits the barycentre at radius a_p. Each star orbits the
    barycentre at a_i = a_binary * m_j / (m_total). The angular diameter
    of a star at distance d is 2 arctan(R_star / d); we compute it at the
    fiducial planet-barycentre distance a_p.
    """
    ex = exoplanet if exoplanet is not None else exo_by_name("Kepler-16 b")
    if ex.secondary is None or ex.binary_semimajor_axis_au is None:
        raise ValueError(f"{ex.name} is not circumbinary.")

    a_p = ex.semimajor_axis_au * AU_M
    a_binary = ex.binary_semimajor_axis_au * AU_M
    m_tot = ex.primary.mass_sun + ex.secondary.mass_sun
    # Each star's offset from the barycentre.
    a_primary_offset = a_binary * ex.secondary.mass_sun / m_tot
    a_secondary_offset = a_binary * ex.primary.mass_sun / m_tot

    R_primary_m = ex.primary.radius_sun * R_SUN_M
    R_secondary_m = ex.secondary.radius_sun * R_SUN_M

    a_primary_arcmin = math.degrees(2.0 * math.atan(R_primary_m / a_p)) * 60.0
    a_secondary_arcmin = math.degrees(2.0 * math.atan(R_secondary_m / a_p)) * 60.0

    # When stars are at the far ends of their little orbits, their sky
    # separation is the arctan of (a_primary_offset + a_secondary_offset)
    # over a_p, i.e. the binary semimajor axis over the planet's radius.
    max_sep_rad = math.atan(a_binary / a_p)
    max_sep_deg = math.degrees(max_sep_rad)

    # Minimum separation is zero (the stars eclipse each other when aligned
    # along the line of sight). We preserve that as the honest answer.
    min_sep_deg = 0.0

    sun_ratio = a_primary_arcmin / T_SUN_ANGULAR_ARCMIN

    return SkyGeometry(
        planet_name=ex.name,
        primary_name=ex.primary.name,
        secondary_name=ex.secondary.name if ex.secondary else "",
        a_primary_arcmin=a_primary_arcmin,
        a_secondary_arcmin=a_secondary_arcmin,
        max_separation_deg=max_sep_deg,
        min_separation_deg=min_sep_deg,
        sun_comparison_ratio=sun_ratio,
    )


# ---------------------------------------------------------------------------
# 2. Coruscant heat-budget failure
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class HeatBudget:
    planet_name: str
    radius_km: float
    population: int
    per_capita_watt: float
    total_civil_watt: float
    stellar_flux_W_m2: float
    surface_area_m2: float
    required_T_K: float
    reference_T_K: float                # bare-rock equilibrium, sans civilisation
    violation_factor: float             # power-waste / stellar-input
    break_even_boiling_W: float         # per-capita draw that pushes T to 373 K
    break_even_ironmelt_W: float        # per-capita draw that pushes T to 1811 K
    verdict: str


def coruscant_heat_budget(
    planet: Optional[SwapiPlanet] = None,
    per_capita_watt: float = 100_000.0,      # W per person; canon flying-traffic infra
    stellar_flux_W_m2: float = 1361.0,        # solar constant at 1 AU
    albedo: float = 0.30,
) -> HeatBudget:
    """Compute the equilibrium temperature required to radiate all civilisation waste heat.

    We add the civilisation's waste heat to the absorbed stellar flux and
    solve for the blackbody temperature a SPHERE of that area would
    equilibrate at. If the answer is above the melting point of steel,
    the planet cannot host its stated population at modern energy use.
    """
    sw = planet if planet is not None else sw_by_name("Coruscant")
    if sw.population is None or sw.diameter_km is None:
        raise ValueError(f"{sw.name} lacks population or diameter for heat check.")

    radius_m = (sw.diameter_km * 1000.0) / 2.0
    surface_area = 4 * math.pi * radius_m ** 2
    cross_section = math.pi * radius_m ** 2

    civil_watt = sw.population * per_capita_watt
    stellar_absorbed = stellar_flux_W_m2 * (1.0 - albedo) * cross_section
    total_emitted = civil_watt + stellar_absorbed

    # Surface-averaged emission -> Stefan-Boltzmann to get T_eq.
    required_T = (total_emitted / (surface_area * SIGMA_SB)) ** 0.25
    reference_T = (stellar_absorbed / (surface_area * SIGMA_SB)) ** 0.25
    violation = civil_watt / stellar_absorbed

    # Break-even: per-capita draw that pushes T_eq to a given threshold.
    #   required_T^4 * surface * sigma = population * W + stellar_absorbed
    #   W = (required_T^4 * surface * sigma - stellar_absorbed) / population
    def breakeven(T_threshold: float) -> float:
        needed = (T_threshold ** 4) * surface_area * SIGMA_SB
        return max(0.0, (needed - stellar_absorbed) / sw.population)

    break_even_boiling = breakeven(373.0)
    break_even_ironmelt = breakeven(1811.0)

    if required_T > 1811.0:            # melting point of iron (K)
        verdict = "IRON-MELT: steel-framed structures would liquefy."
    elif required_T > 373.0:
        verdict = "BOILING: liquid water impossible on the surface."
    elif required_T > reference_T * 1.10:
        verdict = "ELEVATED: civilisation adds detectable global warming."
    else:
        verdict = "WITHIN-BUDGET at this per-capita draw."

    return HeatBudget(
        planet_name=sw.name,
        radius_km=sw.diameter_km / 2.0,
        population=sw.population,
        per_capita_watt=per_capita_watt,
        total_civil_watt=civil_watt,
        stellar_flux_W_m2=stellar_flux_W_m2,
        surface_area_m2=surface_area,
        required_T_K=required_T,
        reference_T_K=reference_T,
        violation_factor=violation,
        break_even_boiling_W=break_even_boiling,
        break_even_ironmelt_W=break_even_ironmelt,
        verdict=verdict,
    )


# ---------------------------------------------------------------------------
# 3. Golden test: does the pipeline rediscover Kepler-16 b = Tatooine?
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class GoldenReport:
    swapi_name: str
    top_match_name: str
    top_match_distance: float
    kepler16_rank: int
    kepler16_distance: float
    kepler16_circumbinary_rank: int   # rank among circumbinary hosts only
    sky_pass: bool                    # Kepler-16 shares the 'binary suns' feature
    strict_planet_pass: bool          # Kepler-16 b also matches Tatooine parameters
    thesis_holds: bool                # the NASA 'almost' qualifier is physically meaningful
    verdict: str


def golden_tatooine_kepler16() -> GoldenReport:
    """Reproduce the NASA/Smithsonian 'Tatooine = Kepler-16 b' crosswalk.

    This is our Tier-1 check (the analogue of baboonedit's Crispo 2015
    sgRNA recovery). We give the matcher nothing but SWAPI's Tatooine
    record and ask it to produce a ranking over 8 confirmed real
    exoplanets. We then check two things:

      (a) Among SKIES -- i.e., circumbinary hosts only -- is Kepler-16 b
          the closest match? This is the question NASA answered when it
          nicknamed Kepler-16 b Tatooine.
      (b) Among PLANETARY BODIES, does Kepler-16 b rank #1 in strict
          parameter-space distance? (Spoiler: no. It is a Saturn-sized
          gas giant, while Tatooine is a desert world ~0.82 R_Earth.
          A rocky K-dwarf super-Earth like Kepler-442 b scores closer.)

    The test PASSES if (a) holds and (b) fails -- exactly the shape of
    NASA's wording, "*almost* a real-life Tatooine". The qualifier is
    load-bearing and we can quantify it.
    """
    tatooine = sw_by_name("Tatooine")
    exos = load_nasa_exoplanets()
    matches = match_planet(tatooine, exos, top_k=len(exos))

    top = matches[0]
    kep_match = next(m for m in matches if m.exoplanet.name == "Kepler-16 b")
    kep_rank = kep_match.rank

    # Rank among circumbinary-hosted planets only.
    circumbinary = [m for m in matches if m.exoplanet.is_circumbinary]
    circumbinary.sort(key=lambda m: m.total_distance)
    kep_cb_rank = next(
        (i + 1 for i, m in enumerate(circumbinary)
         if m.exoplanet.name == "Kepler-16 b"),
        -1,
    )

    sky_pass = kep_cb_rank == 1 and kep_match.exoplanet.is_circumbinary
    strict_planet = kep_match.passes_strict
    thesis_holds = sky_pass and not strict_planet

    if thesis_holds:
        verdict = (
            f"THESIS HELD. On SKY (circumbinary hosts only) pipeline "
            f"picks Kepler-16 b at rank #{kep_cb_rank}. On STRICT "
            f"PLANETARY parameters Kepler-16 b ranks #{kep_rank} with "
            f"D={kep_match.total_distance:.2f}, driven by a radius "
            f"mismatch of ~10x (gas giant vs desert world). Pipeline's "
            f"strict top pick is {top.exoplanet.name} (D={top.total_distance:.2f}). "
            f"NASA's wording 'almost a real-life Tatooine' is exactly right."
        )
    else:
        verdict = (
            f"THESIS DID NOT HOLD: sky_pass={sky_pass}, "
            f"strict_planet_pass={strict_planet}, rank={kep_rank}."
        )

    return GoldenReport(
        swapi_name=tatooine.name,
        top_match_name=top.exoplanet.name,
        top_match_distance=top.total_distance,
        kepler16_rank=kep_rank,
        kepler16_distance=kep_match.total_distance,
        kepler16_circumbinary_rank=kep_cb_rank,
        sky_pass=sky_pass,
        strict_planet_pass=strict_planet,
        thesis_holds=thesis_holds,
        verdict=verdict,
    )
