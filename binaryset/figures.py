"""Publication-quality figures for the binaryset project.

Styling follows the Okabe-Ito colourblind-safe palette, Nature double-column
widths, 300 dpi export to PDF + PNG. Where a NASA/JPL public-domain artist
concept exists, we embed it with attribution rather than trying to
out-render it.

> *"Luminous beings are we, not this crude matter."*
> -- Yoda, The Empire Strikes Back (1980)
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable, Optional

import matplotlib as mpl
import matplotlib.image as mpimg
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

from .checks import (
    AU_M, R_SUN_M, SIGMA_SB, T_SUN_ANGULAR_ARCMIN,
    coruscant_heat_budget, kepler16_sky,
)
from .exoarchive import Exoplanet, load_nasa_exoplanets
from .matching import match_planet, parameter_distance
from .swapi import SwapiPlanet, load_swapi_planets


# --- Okabe-Ito palette, colourblind-safe -----------------------------------
OKABE = {
    "orange":      "#E69F00",
    "skyblue":     "#56B4E9",
    "bluishgreen": "#009E73",
    "yellow":      "#F0E442",
    "blue":        "#0072B2",
    "vermillion":  "#D55E00",
    "reddishpurple":"#CC79A7",
    "black":       "#111111",
}

_DEEP_SPACE = "#0b1d3a"
_K_DWARF = "#ffb26a"      # orange-yellow K-type
_M_DWARF = "#d14a2a"      # deep red M-type
_G_DWARF = "#fff3b8"      # Sun-like yellow-white
_HORIZON_BASE = "#0b1020"
_SUNSET_MID = "#6e2f21"
_SUNSET_TOP = "#d55e3c"

# Locations of bundled NASA public-domain assets.
_REPO_ROOT = Path(__file__).resolve().parent.parent
_NASA_DIR = _REPO_ROOT / "assets" / "nasa"


def _apply_rc() -> None:
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 8.5,
        "axes.labelsize": 9,
        "axes.titlesize": 10,
        "axes.linewidth": 0.8,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "xtick.major.width": 0.7,
        "ytick.major.width": 0.7,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "legend.fontsize": 7.5,
        "legend.frameon": False,
        "figure.dpi": 140,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def _panel_label(ax, letter: str, dx: float = -0.12, dy: float = 1.05) -> None:
    ax.text(dx, dy, letter, transform=ax.transAxes,
            fontsize=10, fontweight="bold", va="top", ha="left")


def save_figure(fig, stem: str, outdir: Path, formats: Iterable[str] = ("pdf", "png")) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    for fmt in formats:
        fig.savefig(outdir / f"{stem}.{fmt}", format=fmt)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 1: "exoplanet zoo" Batalha-style, with SWAPI planets overlaid
# ---------------------------------------------------------------------------

def figure_crosswalk(
    swapi: list[SwapiPlanet],
    exos: list[Exoplanet],
    outdir: Path,
    stem: str = "fig1_crosswalk",
) -> None:
    """Radius vs period scatter with R_Earth / R_Neptune / R_Jupiter reference bands.

    Modelled on Batalha et al. 2013 (ApJS 204, 24) Fig. 7 and the NASA
    Exoplanet Archive's pre-generated radius-period plot. SWAPI planets
    are overlaid; their best NASA match is shown as a thin connecting
    segment, not a plotted line, to avoid clutter.
    """
    _apply_rc()
    fig, ax = plt.subplots(figsize=(6.6, 4.4))

    # Horizontal reference bands (radius categories).
    for R, name, color in [
        (1.0,   r"Earth (1 R$_\oplus$)",       "#6f7683"),
        (3.86,  r"Neptune (3.86 R$_\oplus$)",  "#6f7683"),
        (11.2,  r"Jupiter (11.2 R$_\oplus$)",  "#6f7683"),
    ]:
        ax.axhline(R, color=color, lw=0.6, linestyle=":", zorder=1)
        ax.text(1.05, R * 1.04, name, fontsize=6.5, color=color,
                ha="left", va="bottom")

    # Real NASA Exoplanet Archive catalog as grey circles.
    ex_r = np.array([e.radius_earth for e in exos])
    ex_p = np.array([e.orbital_period_days for e in exos])
    ax.scatter(ex_p, ex_r, s=50, c="#d1d6df", edgecolor="#6e7a8a",
               linewidth=0.7, zorder=2,
               label="NASA Exoplanet Archive (confirmed)")

    # Annotate a handful of named real exoplanets that matter.
    highlight_exos = {"Kepler-16 b", "Kepler-442 b", "Proxima Cen b", "Kepler-70 b"}
    for e in exos:
        if e.name in highlight_exos:
            ax.annotate(
                e.name, (e.orbital_period_days, e.radius_earth),
                xytext=(6, -4), textcoords="offset points",
                fontsize=6.8, color="#33414f", style="italic", zorder=7,
            )

    # SWAPI planets: shape depends on is_circumbinary; color from match
    # quality. Connect to best match with a thin line.
    for sw in swapi:
        if not sw.has_complete_record or sw.radius_earth is None:
            continue
        best = match_planet(sw, exos, top_k=1)[0]
        is_good = best.passes_strict
        color = OKABE["vermillion"] if sw.name == "Tatooine" else OKABE["blue"]
        line_color = OKABE["bluishgreen"] if is_good else "#a9b0bb"
        ax.plot(
            [sw.orbital_period_days, best.exoplanet.orbital_period_days],
            [sw.radius_earth, best.exoplanet.radius_earth],
            color=line_color, lw=0.6, alpha=0.5, zorder=3,
        )

    # Highlight the Tatooine -> Kepler-16 b pairing in red.
    tat = next(p for p in swapi if p.name == "Tatooine")
    tat_best = match_planet(tat, exos, top_k=1)[0]
    ax.plot(
        [tat.orbital_period_days, tat_best.exoplanet.orbital_period_days],
        [tat.radius_earth, tat_best.exoplanet.radius_earth],
        color=OKABE["vermillion"], lw=1.1, alpha=0.9, zorder=4,
        linestyle="-",
    )

    # Overplot the SWAPI markers last.
    for sw in swapi:
        if not sw.has_complete_record or sw.radius_earth is None:
            continue
        if sw.name == "Tatooine":
            ax.scatter(sw.orbital_period_days, sw.radius_earth,
                       s=160, c=OKABE["vermillion"], edgecolor="white",
                       linewidth=1.1, marker="*", zorder=6, label="Tatooine")
        else:
            ax.scatter(sw.orbital_period_days, sw.radius_earth,
                       s=52, c=OKABE["blue"], edgecolor="white",
                       linewidth=0.8, zorder=5,
                       label="SWAPI planet"
                       if sw.name == "Alderaan" else None)

    # Only the high-information SWAPI planets get labels.  The "Earth-like"
    # cluster (Alderaan, Naboo, Geonosis, Endor, Kamino) is indicated with
    # a single bracket.
    label_offsets = {
        "Tatooine":  (10, -20),
        "Hoth":      (12, 0),
        "Bespin":    (-8, 14),
        "Coruscant": (10, 12),
        "Mustafar":  (-8, -16),
    }
    for sw in swapi:
        if sw.name in label_offsets and sw.has_complete_record:
            dx, dy = label_offsets[sw.name]
            ax.annotate(
                sw.name, (sw.orbital_period_days, sw.radius_earth),
                xytext=(dx, dy), textcoords="offset points",
                fontsize=7.4, color=OKABE["black"],
                fontweight="bold" if sw.name == "Tatooine" else "normal",
                zorder=8,
                arrowprops=dict(arrowstyle="-", lw=0.5, color="#8892a1",
                                shrinkA=2, shrinkB=3),
            )

    # Callout for the Earth-like SWAPI cluster.
    ax.annotate(
        "Alderaan, Naboo,\nGeonosis, Endor, Kamino\n(Earth-like cluster)",
        xy=(350, 0.92), xytext=(1100, 2.0),
        fontsize=6.8, color="#4a5363", style="italic", ha="left", va="center",
        arrowprops=dict(arrowstyle="-", lw=0.5, color="#8892a1"),
        zorder=8,
    )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.15, 1e4)
    ax.set_ylim(0.22, 45)
    ax.set_xlabel("Orbital period (days)")
    ax.set_ylabel(r"Planet radius (R$_\oplus$)")
    ax.set_title(
        "SWAPI planets on the exoplanet census",
        loc="left", pad=14, fontweight="bold",
    )
    ax.text(0.0, 1.025,
            "after Batalha et al. 2013, ApJS 204, 24 -- Fig. 7 style",
            transform=ax.transAxes,
            fontsize=6.5, color="#6f7683", style="italic")
    ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0),
              fontsize=7, borderaxespad=0.0)
    ax.grid(alpha=0.1, linestyle="--", linewidth=0.5, which="both")

    save_figure(fig, stem, outdir)


# ---------------------------------------------------------------------------
# Figure 2: "What Luke Would Actually See" (three panels, with NASA art)
# ---------------------------------------------------------------------------

def _make_sunset_gradient(ax, x0: float, x1: float, y0: float, y1: float) -> None:
    """Paint a horizontal band as a horizon-to-zenith sunset gradient."""
    n = 200
    ys = np.linspace(y0, y1, n)
    # Bottom colour (horizon orange) -> top (deep navy).
    cmap = mpl.colors.LinearSegmentedColormap.from_list(
        "sunset", [_HORIZON_BASE, "#2b1a2d", _SUNSET_MID, _SUNSET_TOP, "#e8b070"],
    )
    img = np.linspace(0, 1, n)[::-1][:, None]
    img = np.repeat(img, 2, axis=1)
    ax.imshow(
        img, aspect="auto", cmap=cmap, extent=(x0, x1, y0, y1),
        origin="lower", zorder=0,
    )


def _draw_star(ax, cx: float, cy: float, radius_deg: float, color: str,
               glow_factor: float = 3.4) -> None:
    """Disk + soft glow. cx/cy/radius_deg in the panel's angular coordinates."""
    ax.add_patch(mpatches.Circle((cx, cy), radius_deg * glow_factor,
                                  color=color, alpha=0.12, zorder=3))
    ax.add_patch(mpatches.Circle((cx, cy), radius_deg * glow_factor * 0.65,
                                  color=color, alpha=0.20, zorder=3))
    ax.add_patch(mpatches.Circle((cx, cy), radius_deg,
                                  color=color, zorder=4))
    # hot core
    ax.add_patch(mpatches.Circle((cx, cy), radius_deg * 0.45,
                                  color="#ffe6c7", alpha=0.35, zorder=5))


def figure_kepler16_sky(outdir: Path, stem: str = "fig2_kepler16_sky") -> None:
    """Top: orbital schematic. Bottom-left: physics-correct sky. Bottom-right: NASA art."""
    _apply_rc()
    sky = kepler16_sky()
    exos = load_nasa_exoplanets()
    ex = next(e for e in exos if e.name == "Kepler-16 b")

    fig = plt.figure(figsize=(8.2, 5.8))
    gs = fig.add_gridspec(
        2, 2, height_ratios=[0.95, 1.15], width_ratios=[1.1, 1.0],
        hspace=0.32, wspace=0.22,
    )

    # --- Panel A: top-down orbital schematic --------------------------------
    axA = fig.add_subplot(gs[0, :])
    axA.set_aspect("equal")
    axA.set_facecolor(_DEEP_SPACE)

    a_bin = ex.binary_semimajor_axis_au or 0.22431
    m_tot = ex.primary.mass_sun + (ex.secondary.mass_sun if ex.secondary else 0.0)
    a_A_bc = a_bin * (ex.secondary.mass_sun / m_tot) if ex.secondary else 0.0
    a_B_bc = a_bin * (ex.primary.mass_sun / m_tot) if ex.secondary else 0.0
    a_p = ex.semimajor_axis_au

    theta = np.linspace(0, 2 * np.pi, 360)
    axA.plot(a_p * np.cos(theta), a_p * np.sin(theta),
             color="#9fb3d1", lw=0.9)
    axA.plot(a_A_bc * np.cos(theta), a_A_bc * np.sin(theta),
             color=_K_DWARF, lw=0.6, alpha=0.65)
    axA.plot(-a_B_bc * np.cos(theta), -a_B_bc * np.sin(theta),
             color=_M_DWARF, lw=0.6, alpha=0.65)
    axA.scatter([a_A_bc], [0], s=160, c=_K_DWARF, edgecolor="white",
                linewidth=0.6, zorder=5)
    axA.scatter([-a_B_bc], [0], s=65, c=_M_DWARF, edgecolor="white",
                linewidth=0.6, zorder=5)
    axA.scatter([a_p], [0], s=55, c=OKABE["skyblue"], edgecolor="white",
                linewidth=0.6, zorder=6)

    # Labels placed well clear of the star markers.
    axA.text(a_A_bc + 0.03, 0.12, "Kepler-16 A (K)", color=_K_DWARF,
             fontsize=7.2, ha="left")
    axA.text(-a_B_bc - 0.03, 0.12, "Kepler-16 B (M)", color=_M_DWARF,
             fontsize=7.2, ha="right")
    axA.text(a_p + 0.02, 0.05, "Kepler-16 b", color=OKABE["skyblue"],
             fontsize=7.2, ha="left")
    axA.text(0.0, -0.78, "planet orbit: 0.705 AU    binary sep: 0.224 AU",
             color="#9fb3d1", fontsize=6.8, ha="center")

    axA.set_xlim(-0.95, 0.95)
    axA.set_ylim(-0.85, 0.85)
    axA.set_xticks([-0.5, 0, 0.5])
    axA.set_yticks([-0.5, 0, 0.5])
    axA.tick_params(colors="white", labelsize=6.5)
    for spine in axA.spines.values():
        spine.set_color("white")
    axA.set_xlabel("x (AU)", color="white", fontsize=8)
    axA.set_ylabel("y (AU)", color="white", fontsize=8)
    axA.set_title(
        "Top-down view of the Kepler-16 triple (to scale, AU)",
        color="white", fontsize=9.5, loc="left", pad=4,
    )
    _panel_label(axA, "A", dx=-0.06, dy=1.06)

    # --- Panel B: physics-correct sky --------------------------------------
    axB = fig.add_subplot(gs[1, 0])
    axB.set_aspect("equal")
    axB.set_xlim(-14, 14)
    axB.set_ylim(-3.5, 6.5)
    axB.set_facecolor(_HORIZON_BASE)

    _make_sunset_gradient(axB, -14, 14, -3.5, 6.5)

    # Horizon line (desert-like silhouette).
    horizon_x = np.linspace(-14, 14, 400)
    horizon_y = -2.8 + 0.2 * np.sin(horizon_x * 0.6) + 0.05 * np.sin(horizon_x * 3.1)
    axB.fill_between(horizon_x, -3.5, horizon_y, color="#2a1208", zorder=7)

    # Stars at correct angular sizes + correct separation (degrees).
    sep = sky.max_separation_deg
    rA = sky.a_primary_arcmin / 60.0 / 2.0
    rB = sky.a_secondary_arcmin / 60.0 / 2.0
    cyA = 2.3
    cyB = 1.7
    # Larger halo for M dwarf so it is legible against gradient.
    _draw_star(axB, -sep / 2, cyA, rA, _K_DWARF, glow_factor=7.5)
    _draw_star(axB, +sep / 2, cyB, rB, _M_DWARF, glow_factor=14.0)

    # Separation indicator above both stars.
    y_arrow = 5.4
    axB.annotate(
        "", xy=(sep / 2, y_arrow), xytext=(-sep / 2, y_arrow),
        arrowprops=dict(arrowstyle="<->", lw=1.0, color="white", alpha=0.9),
    )
    axB.text(0, y_arrow + 0.35, f"{sep:.1f}" + "\u00b0",
             ha="center", color="white", fontsize=9.5, fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.2", facecolor=_HORIZON_BASE,
                       edgecolor="none", alpha=0.6))

    # Labels placed below each star glow, never overlapping.
    axB.text(-sep / 2, cyA - 1.1, "A  (K dwarf, 0.49" + "\u00b0" + ")",
             ha="center", color="white", fontsize=7.2,
             bbox=dict(boxstyle="round,pad=0.18", facecolor=_HORIZON_BASE,
                       edgecolor="none", alpha=0.5))
    axB.text(+sep / 2, cyB - 1.1, "B  (M dwarf, 0.17" + "\u00b0" + ")",
             ha="center", color="white", fontsize=7.2,
             bbox=dict(boxstyle="round,pad=0.18", facecolor=_HORIZON_BASE,
                       edgecolor="none", alpha=0.5))

    # Scale bar at lower-right.
    axB.plot([9, 11], [-3.05, -3.05], color="white", lw=1.4)
    axB.text(10, -3.30, "2" + "\u00b0", ha="center", color="white", fontsize=6.8)

    axB.set_xticks([])
    axB.set_yticks([])
    axB.set_title("Physics-correct sky from Kepler-16 b",
                  color="#1a1a1a", fontsize=9.5, loc="left", pad=4,
                  fontweight="bold")
    axB.text(0.0, -0.08,
             "Stars drawn to scale in angular diameter (arcmin) and "
             "angular separation (deg).",
             transform=axB.transAxes, fontsize=6.8, color="#4a5363", style="italic")
    _panel_label(axB, "B", dx=-0.06, dy=1.06)

    # --- Panel C: NASA artist concept --------------------------------------
    axC = fig.add_subplot(gs[1, 1])
    nasa_path = _NASA_DIR / "PIA14724_sunset_twice.jpg"
    if nasa_path.exists():
        img = mpimg.imread(nasa_path)
        axC.imshow(img, aspect="equal")
        axC.text(
            0.02, -0.04,
            "NASA/JPL-Caltech PIA14724 (2011), public domain. "
            "'Where the Sun Sets Twice.'",
            transform=axC.transAxes, fontsize=6.2, color="#4a5363",
            style="italic", ha="left", va="top",
        )
    else:
        axC.text(0.5, 0.5, "NASA asset missing\n(run curl PIA14724)",
                 ha="center", va="center", transform=axC.transAxes)
    axC.set_xticks([])
    axC.set_yticks([])
    for spine in axC.spines.values():
        spine.set_visible(False)
    axC.set_title("NASA's popular imagining (2011)",
                  color="#1a1a1a", fontsize=9.5, loc="left", pad=4,
                  fontweight="bold")
    _panel_label(axC, "C", dx=-0.06, dy=1.06)

    fig.suptitle(
        "Kepler-16 b is $\\it{almost}$ a real-life Tatooine. The word is doing work.",
        y=1.00, fontsize=11.5, fontweight="bold",
    )
    save_figure(fig, stem, outdir)


# ---------------------------------------------------------------------------
# Figure 3: Coruscant heat budget (unchanged improvements)
# ---------------------------------------------------------------------------

def figure_heat_budget(outdir: Path, stem: str = "fig3_heat_budget") -> None:
    _apply_rc()
    result = coruscant_heat_budget()

    pc = np.logspace(2, 9, 400)
    radius_m = result.radius_km * 1000.0
    surface = 4 * np.pi * radius_m ** 2
    cross = np.pi * radius_m ** 2
    stellar = result.stellar_flux_W_m2 * 0.70 * cross
    civil = result.population * pc
    total = civil + stellar
    Teq = (total / (surface * SIGMA_SB)) ** 0.25

    fig, ax = plt.subplots(figsize=(5.0, 3.5))
    ax.plot(pc, Teq, color=OKABE["vermillion"], lw=2.0,
            label=f"$T_{{eq}}(W)$  at N = {result.population:.0e} people")

    T_earth = 288.0
    T_boiling = 373.0
    T_iron = 1811.0
    ax.axhline(T_earth, color="#8892a1", lw=0.7, linestyle="--")
    ax.axhline(T_boiling, color=OKABE["skyblue"], lw=0.7, linestyle="--")
    ax.axhline(T_iron, color=OKABE["black"], lw=0.7, linestyle="--")

    ax.axvline(10_000, color="#a5adb9", lw=0.6, linestyle=":")
    ax.axvline(result.break_even_boiling_W, color=OKABE["skyblue"], lw=0.7, linestyle=":")
    ax.axvline(result.break_even_ironmelt_W, color=OKABE["black"], lw=0.7, linestyle=":")

    ax.scatter([result.per_capita_watt], [result.required_T_K],
               s=110, c=OKABE["blue"], edgecolor="white",
               linewidth=1.2, zorder=6,
               label="canon infrastructure estimate")

    ax.text(1.2e2, T_earth * 1.04, "Earth bare-rock $T_{eq}$ (288 K)",
            color="#6f7683", fontsize=7)
    ax.text(1.2e2, T_boiling * 1.04, "water boils (373 K)",
            color=OKABE["skyblue"], fontsize=7)
    ax.text(1.2e2, T_iron * 1.04, "iron melts (1811 K)",
            color=OKABE["black"], fontsize=7)
    ax.text(1.05e4, 2.0e3, "modern USA\n~10 kW/person",
            color="#6f7683", fontsize=6.5, rotation=90, va="top")
    ax.text(result.break_even_boiling_W * 1.05, 2.0e3,
            f"boiling threshold\n~{result.break_even_boiling_W/1e3:.0f} kW/person",
            color=OKABE["skyblue"], fontsize=6.5, rotation=90, va="top")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1e2, 1e9)
    ax.set_ylim(250, 5e3)
    ax.set_xlabel("Civilisation draw (watts per capita)")
    ax.set_ylabel("Equilibrium surface temperature (K)")
    ax.set_title("Coruscant's thermal ceiling -- "
                 "where flying traffic boils the air",
                 loc="left", pad=6, fontsize=9.5, fontweight="bold")
    ax.legend(loc="lower right", fontsize=7)
    ax.grid(alpha=0.12, linestyle="--", linewidth=0.5, which="both")

    save_figure(fig, stem, outdir)


# ---------------------------------------------------------------------------
# Figure 4: SWAPI x NASA parameter-distance heatmap
# ---------------------------------------------------------------------------

def figure_distance_matrix(
    swapi: list[SwapiPlanet],
    exos: list[Exoplanet],
    outdir: Path,
    stem: str = "fig4_distance_matrix",
) -> None:
    _apply_rc()
    sw_complete = [p for p in swapi if p.has_complete_record]
    D = np.zeros((len(sw_complete), len(exos)))
    for i, sw in enumerate(sw_complete):
        for j, ex in enumerate(exos):
            d, _ = parameter_distance(sw, ex)
            D[i, j] = d

    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    im = ax.imshow(D, aspect="auto", cmap="viridis", vmin=0,
                   vmax=min(3.0, float(D.max())))
    cb = fig.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cb.set_label(r"log-parameter distance  $D$")

    ax.set_xticks(range(len(exos)))
    ax.set_xticklabels([e.name.replace(" ", "\n", 1) for e in exos],
                       rotation=40, ha="right", fontsize=6.8)
    ax.set_yticks(range(len(sw_complete)))
    ax.set_yticklabels([p.name for p in sw_complete], fontsize=7.2)

    best_cols = np.argmin(D, axis=1)
    for i, j in enumerate(best_cols):
        ax.scatter(j, i, s=44, marker="*", c="white",
                   edgecolor="black", linewidths=0.6, zorder=5)

    ax.set_title("Best-match star = pipeline's top NASA pick per SWAPI planet",
                 loc="left", pad=6, fontsize=9, fontweight="bold")
    ax.tick_params(top=False, bottom=True, left=True, right=False)
    save_figure(fig, stem, outdir)


# ---------------------------------------------------------------------------
# Figure 5: Kopparapu-style habitable zone with our exoplanets overlaid
# ---------------------------------------------------------------------------

def _kopparapu_bounds(Teff_K: np.ndarray):
    """Conservative habitable-zone boundaries (runaway greenhouse / max greenhouse).

    Polynomial coefficients from Kopparapu et al. 2013, ApJ 765, 131, Table 3,
    for a 1 M_Earth planet. Returns (S_inner, S_outer) in S_Earth units.
    """
    T = Teff_K - 5780.0
    S_inner = (1.0140 + 8.1774e-5 * T + 1.7063e-9 * T ** 2
               - 4.3241e-12 * T ** 3 - 6.6462e-16 * T ** 4)          # runaway greenhouse
    S_outer = (0.3438 + 5.8942e-5 * T + 1.6558e-9 * T ** 2
               - 3.0045e-12 * T ** 3 - 5.2983e-16 * T ** 4)          # maximum greenhouse
    return S_inner, S_outer


def figure_habitable_zone(
    exos: list[Exoplanet],
    outdir: Path,
    stem: str = "fig5_habitable_zone",
) -> None:
    _apply_rc()
    fig, ax = plt.subplots(figsize=(5.4, 3.9))

    # Shade the conservative habitable zone across stellar types.
    T = np.linspace(2600, 7200, 400)
    S_in, S_out = _kopparapu_bounds(T)
    ax.fill_betweenx(T, S_out, S_in, color=OKABE["bluishgreen"], alpha=0.18,
                     zorder=1, label="Kopparapu 2013 HZ (1 M$_\\oplus$)")

    # Plot each exoplanet by stellar T_eff vs stellar flux received.
    # Flux_incident / Flux_Earth = L_star / L_sun / a_AU^2
    # L_star / L_sun ~= (R_star/R_sun)^2 * (T_star/T_sun)^4
    # Hand-tuned label offsets to avoid collisions.
    label_offsets = {
        "Kepler-16 b":   (8,  8),
        "Kepler-442 b":  (-72, -8),
        "Proxima Cen b": (8, -2),
        "TRAPPIST-1 e":  (8, 10),
        "Kepler-22 b":   (8, 4),
        "Kepler-70 b":   (8, 4),
        "51 Pegasi b":   (8, 4),
        "55 Cancri e":   (8, 4),
    }
    for e in exos:
        L = (e.primary.radius_sun ** 2) * (e.primary.teff_K / 5780.0) ** 4
        S_eff = L / (e.semimajor_axis_au ** 2)
        kw = dict(s=62, zorder=5, edgecolor="white", linewidth=0.8)
        hz_lo = _kopparapu_bounds(np.array([e.primary.teff_K]))[1][0]
        hz_hi = _kopparapu_bounds(np.array([e.primary.teff_K]))[0][0]
        in_hz = hz_lo <= S_eff <= hz_hi
        color = OKABE["bluishgreen"] if in_hz else OKABE["vermillion"]
        ax.scatter(S_eff, e.primary.teff_K, c=color, **kw)
        dx, dy = label_offsets.get(e.name, (8, -3))
        ax.annotate(e.name, (S_eff, e.primary.teff_K),
                    xytext=(dx, dy), textcoords="offset points",
                    fontsize=6.6, color=OKABE["black"])

    # Sun marker for reference.
    ax.scatter(1.0, 5780, s=90, marker="*", c="#ffcf4a",
               edgecolor="black", linewidth=0.8, zorder=6, label="Earth (for reference)")
    ax.annotate("Sun", (1.0, 5780), xytext=(6, 4),
                textcoords="offset points", fontsize=7, color="#5a4500")

    ax.set_xscale("log")
    ax.set_xlim(5e3, 5e-3)                 # reversed so brighter -> left, a la Kopparapu
    ax.set_ylim(2500, 7500)
    ax.set_xlabel(r"Stellar flux received (S$_\oplus$)")
    ax.set_ylabel(r"Stellar effective temperature $T_\mathrm{eff}$ (K)")
    ax.set_title(
        "Conservative habitable zone with our real-exoplanet census",
        loc="left", pad=16, fontsize=9.5, fontweight="bold",
    )
    ax.text(0.0, 1.04,
            "after Kopparapu et al. 2013, ApJ 765, 131  (runaway-greenhouse "
            "inner edge, maximum-greenhouse outer)",
            transform=ax.transAxes, fontsize=6.3, color="#6f7683", style="italic")
    ax.legend(loc="lower left", fontsize=7)
    ax.grid(alpha=0.1, linestyle="--", linewidth=0.5)

    save_figure(fig, stem, outdir)


# ---------------------------------------------------------------------------
# Convenience
# ---------------------------------------------------------------------------

def render_all(outdir: Path | str = "figures") -> list[Path]:
    out = Path(outdir)
    swapi = load_swapi_planets()
    exos = load_nasa_exoplanets()
    figure_crosswalk(swapi, exos, out)
    figure_kepler16_sky(out)
    figure_heat_budget(out)
    figure_distance_matrix(swapi, exos, out)
    figure_habitable_zone(exos, out)
    return sorted(out.glob("*.pdf"))
