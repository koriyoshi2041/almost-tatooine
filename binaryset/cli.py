"""binaryset command-line interface.

Commands:
    planets                     list the SWAPI fixture
    match <planet>              print top-3 exoplanet matches
    verify tatooine-kepler16    run the Tier-1 golden reproducibility check
    coruscant                   run the heat-budget failure test
    plan <planet>               full markdown report to ./reports/
    figures                     regenerate the four headline figures
    demo                        run everything end-to-end
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import (
    coruscant_heat_budget, golden_tatooine_kepler16,
    load_nasa_exoplanets, load_swapi_planets, match_planet,
)
from .figures import render_all
from .report import build_all_reports, build_planet_report
from .swapi import by_name as sw_by_name


def cmd_planets() -> int:
    planets = load_swapi_planets()
    print(f"{'name':<12} {'R_E':>6} {'g':>5} {'P_days':>8} {'suns':>5}  terrain")
    print("-" * 60)
    for p in planets:
        r = f"{p.radius_earth:.2f}" if p.radius_earth else "  -  "
        g = f"{p.gravity_g:.2f}" if p.gravity_g else "  -  "
        per = f"{p.orbital_period_days:.0f}" if p.orbital_period_days else "  -  "
        print(f"{p.name:<12} {r:>6} {g:>5} {per:>8} {p.canon_suns:>5}  {p.terrain[:32]}")
    return 0


def cmd_match(name: str, top_k: int) -> int:
    sw = sw_by_name(name)
    if not sw.has_complete_record:
        print(f"{sw.name} has an incomplete SWAPI record; "
              f"skipping match.", file=sys.stderr)
        return 2
    exos = load_nasa_exoplanets()
    matches = match_planet(sw, exos, top_k=top_k)
    print(f"\n{sw.name} (R={sw.radius_earth:.2f} R_E, "
          f"g={sw.gravity_g}, P={sw.orbital_period_days:.0f} d)\n")
    print(f"{'rank':>4}  {'exoplanet':<18} {'D':>6}  dominant axis")
    print("-" * 58)
    for m in matches:
        dom = m.dominant_axis
        print(f"{m.rank:>4}  {m.exoplanet.name:<18} "
              f"{m.total_distance:>6.3f}  "
              f"{dom.axis} ({dom.log_distance:.2f})")
    return 0


def cmd_verify_golden() -> int:
    report = golden_tatooine_kepler16()
    print("\n=== Tier-1 golden check: Tatooine vs Kepler-16 b ===")
    print(f"  strict top match:        {report.top_match_name} "
          f"(D = {report.top_match_distance:.3f})")
    print(f"  Kepler-16 b all-rank:    #{report.kepler16_rank}  "
          f"(D = {report.kepler16_distance:.3f})")
    print(f"  Kepler-16 b among CB:    #{report.kepler16_circumbinary_rank}")
    print(f"  sky pass (CB rank 1):    {report.sky_pass}")
    print(f"  strict planet pass:      {report.strict_planet_pass}")
    print(f"  NASA 'almost' qualifier: {'held' if report.thesis_holds else 'failed'}")
    print(f"\n{report.verdict}")
    return 0 if report.thesis_holds else 1


def cmd_coruscant() -> int:
    hb = coruscant_heat_budget()
    print("\n=== Coruscant heat-budget failure test ===")
    print(f"  population:           {hb.population:,.0f}")
    print(f"  waste heat:           {hb.total_civil_watt:.2e} W")
    print(f"  required T_eq:        {hb.required_T_K:.0f} K")
    print(f"  Earth baseline T_eq:  {hb.reference_T_K:.0f} K")
    print(f"  violation factor:     {hb.violation_factor:.2e}")
    print(f"\n{hb.verdict}")
    return 0


def cmd_plan(name: str) -> int:
    sw = sw_by_name(name)
    if not sw.has_complete_record:
        print(f"{sw.name} has an incomplete record.", file=sys.stderr)
        return 2
    exos = load_nasa_exoplanets()
    matches = match_planet(sw, exos, top_k=len(exos))
    content = build_planet_report(sw, matches)
    out = Path("reports") / f"{sw.name.lower().replace(' ', '_')}.md"
    out.parent.mkdir(exist_ok=True, parents=True)
    out.write_text(content, encoding="utf-8")
    print(f"Wrote {out}")
    return 0


def cmd_figures() -> int:
    written = render_all()
    print("\nGenerated figures:")
    for p in written:
        print(f"  {p}")
    return 0


def cmd_demo() -> int:
    cmd_planets()
    print()
    cmd_match("Tatooine", 3)
    cmd_verify_golden()
    cmd_coruscant()
    print("\nGenerating reports...")
    reports = build_all_reports()
    for r in reports:
        print(f"  {r}")
    print("\nGenerating figures...")
    cmd_figures()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="binaryset")
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("planets")
    p_match = sub.add_parser("match")
    p_match.add_argument("name")
    p_match.add_argument("--top-k", type=int, default=3)
    p_verify = sub.add_parser("verify")
    p_verify.add_argument("claim", choices=["tatooine-kepler16", "coruscant"])
    p_plan = sub.add_parser("plan")
    p_plan.add_argument("name")
    sub.add_parser("figures")
    sub.add_parser("demo")

    args = parser.parse_args(argv)
    if args.cmd == "planets":
        return cmd_planets()
    if args.cmd == "match":
        return cmd_match(args.name, args.top_k)
    if args.cmd == "verify":
        if args.claim == "tatooine-kepler16":
            return cmd_verify_golden()
        return cmd_coruscant()
    if args.cmd == "plan":
        return cmd_plan(args.name)
    if args.cmd == "figures":
        return cmd_figures()
    if args.cmd == "demo":
        return cmd_demo()
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
