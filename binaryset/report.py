"""Markdown report builder -- one file per SWAPI planet.

> *"Always in motion is the future."* -- Yoda. These reports try to be
> slightly less in motion than that by citing every number to an
> archive-level source.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from .checks import coruscant_heat_budget, kepler16_sky, golden_tatooine_kepler16
from .exoarchive import Exoplanet, load_nasa_exoplanets
from .matching import MatchResult, match_planet
from .swapi import SwapiPlanet, load_swapi_planets


def build_planet_report(sw: SwapiPlanet, matches: list[MatchResult]) -> str:
    """Return a markdown report for a single SWAPI planet."""
    top = matches[0]
    lines: list[str] = []
    lines.append(f"# {sw.name} -> {top.exoplanet.name}")
    lines.append("")
    lines.append(f"*Pipeline match distance*: **D = {top.total_distance:.3f}** "
                 f"({'strict pass' if top.passes_strict else 'sky-only'})")
    lines.append("")

    lines.append("## SWAPI record")
    lines.append("")
    lines.append(f"- diameter: {sw.diameter_km:.0f} km "
                 f"(= {sw.radius_earth:.2f} R_Earth)" if sw.diameter_km else "- diameter: unknown")
    lines.append(f"- surface gravity: {sw.gravity_g} g" if sw.gravity_g else "- gravity: unknown")
    lines.append(f"- orbital period: {sw.orbital_period_days:.0f} d"
                 if sw.orbital_period_days else "- orbital period: unknown")
    lines.append(f"- climate: {sw.climate}")
    lines.append(f"- terrain: {sw.terrain}")
    lines.append(f"- canon suns: {sw.canon_suns}")
    lines.append("")
    lines.append(f"*Source*: SWAPI entry {sw.swapi_id} "
                 f"(<https://swapi.dev/api/planets/{sw.swapi_id}/>).")
    lines.append("")

    lines.append("## Best NASA match")
    lines.append("")
    ex = top.exoplanet
    lines.append(f"**{ex.name}** -- {ex.planet_class.replace('_', ' ')}")
    lines.append("")
    lines.append(f"- radius: {ex.radius_earth:.2f} R_Earth")
    lines.append(f"- mass: {ex.mass_earth:.2f} M_Earth")
    lines.append(f"- surface gravity (uniform-density proxy): "
                 f"{ex.surface_gravity_g:.2f} g")
    lines.append(f"- orbital period: {ex.orbital_period_days:.2f} d")
    lines.append(f"- semi-major axis: {ex.semimajor_axis_au:.3f} AU")
    lines.append(f"- equilibrium T: {ex.equilibrium_temp_K:.0f} K")
    lines.append(f"- host: {ex.host_summary}")
    lines.append(f"- distance to Earth: {ex.distance_pc:.1f} pc")
    lines.append("")
    lines.append(f"*Discovery*: {ex.discovery_paper}  ")
    lines.append(f"*DOI*: <https://doi.org/{ex.discovery_doi}>")
    lines.append("")

    lines.append("## Per-axis disagreement")
    lines.append("")
    lines.append("| axis | SWAPI / real | log-distance |")
    lines.append("|---|---:|---:|")
    for pull in top.pulls:
        lines.append(f"| {pull.axis} | {pull.ratio:.3f} | {pull.log_distance:.3f} |")
    lines.append("")
    dom = top.dominant_axis
    lines.append(f"**Dominant mismatch**: `{dom.axis}` contributes "
                 f"{dom.log_distance:.3f} of total {top.total_distance:.3f}.")
    lines.append("")

    lines.append("## Runners-up")
    lines.append("")
    lines.append("| rank | exoplanet | D | host |")
    lines.append("|---:|---|---:|---|")
    for m in matches[1:4]:
        lines.append(f"| {m.rank} | {m.exoplanet.name} | "
                     f"{m.total_distance:.3f} | {m.exoplanet.host_summary} |")
    lines.append("")

    if sw.name == "Tatooine":
        sky = kepler16_sky()
        lines.append("## Sky geometry from Kepler-16 b")
        lines.append("")
        lines.append("> *\"But I was going into Tosche Station to pick up "
                     "some power converters!\"* -- Luke, A New Hope")
        lines.append("")
        lines.append(f"- primary angular diameter: "
                     f"**{sky.a_primary_arcmin:.2f} arcmin** "
                     f"({100 * sky.sun_comparison_ratio:.1f}% of Earth's Sun)")
        lines.append(f"- secondary angular diameter: "
                     f"**{sky.a_secondary_arcmin:.2f} arcmin**")
        lines.append(f"- max on-sky separation: "
                     f"**{sky.max_separation_deg:.2f}**")
        lines.append(f"- diameter ratio A:B = "
                     f"{sky.a_primary_arcmin / sky.a_secondary_arcmin:.2f} : 1")
        lines.append("")
        lines.append("The cinematic Tatooine binary sits on-screen with "
                     "two similar-size suns a fraction of a degree apart. "
                     "Kepler-16 sits up to {0:.0f}x further apart and "
                     "wildly unequal in size.".format(
                         sky.max_separation_deg / 1.2))
        lines.append("")

    if sw.name == "Coruscant":
        hb = coruscant_heat_budget()
        lines.append("## Heat-budget failure")
        lines.append("")
        lines.append("> *\"So this is how liberty dies... "
                     "with thunderous applause.\"* -- Padme, Revenge of the Sith")
        lines.append("")
        lines.append(f"- canon population: {hb.population:,.0f}")
        lines.append(f"- assumed civilisation draw: "
                     f"{hb.per_capita_watt:.0f} W per capita "
                     f"(rough US-industrial heavy mix)")
        lines.append(f"- total civilisation waste: {hb.total_civil_watt:.2e} W")
        lines.append(f"- absorbed stellar flux: "
                     f"{hb.stellar_flux_W_m2 * 0.7 * 3.14159 * (hb.radius_km * 1000) ** 2:.2e} W")
        lines.append(f"- resulting equilibrium T: "
                     f"**{hb.required_T_K:.0f} K**  "
                     f"(Earth baseline {hb.reference_T_K:.0f} K)")
        lines.append(f"- civilisation / stellar power ratio: "
                     f"**{hb.violation_factor:.1e}**")
        lines.append("")
        lines.append(f"*Verdict*: **{hb.verdict}**")
        lines.append("")

    return "\n".join(lines)


def build_all_reports(outdir: Path | str = "reports") -> list[Path]:
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    swapi = load_swapi_planets()
    exos = load_nasa_exoplanets()
    written: list[Path] = []
    for sw in swapi:
        if not sw.has_complete_record:
            continue
        matches = match_planet(sw, exos, top_k=len(exos))
        content = build_planet_report(sw, matches)
        path = out / f"{sw.name.lower().replace(' ', '_')}.md"
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return written
