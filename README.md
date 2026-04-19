<p align="center">
  <img src="assets/banner.svg" alt="binaryset -- SWAPI x NASA Exoplanet Archive crosswalk" width="920"/>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1f2933" alt="MIT License"/></a>
  <a href="#installation"><img src="https://img.shields.io/badge/python-3.11%2B-0072B2" alt="Python 3.11+"/></a>
  <a href="tests/"><img src="https://img.shields.io/badge/golden%20test-Tatooine%20%3D%20Kepler--16b-009E73" alt="golden test passing"/></a>
  <a href="https://exoplanetarchive.ipac.caltech.edu/"><img src="https://img.shields.io/badge/NASA%20Exoplanet%20Archive-public%20TAP-E69F00" alt="NASA Exoplanet Archive"/></a>
  <a href="https://swapi.dev/"><img src="https://img.shields.io/badge/SWAPI-cache--first-D55E00" alt="SWAPI cache-first"/></a>
  <a href="#headline-figures"><img src="https://img.shields.io/badge/figures-5%20publication--quality-CC79A7" alt="five figures"/></a>
</p>

<p align="center"><em>
  "Your eyes can deceive you. Don't trust them."<br/>
  <sub>&mdash; Obi-Wan Kenobi, <i>A New Hope</i> (1977)</sub>
</em></p>

---

## What is this

**`binaryset`** is a two-catalog crosswalk that asks, for every Star Wars
planet with a complete SWAPI record: *which real-world exoplanet in NASA's
Exoplanet Archive is its nearest parameter-space neighbour?* We then push
the answer through two additional physics checks and quantify exactly
how well (or how badly) the canonical "Tatooine = Kepler-16 b" folklore
holds up when you stop squinting at the sky and actually do the
arithmetic.

In one sentence:

> *If NASA's Smithsonian-endorsed Tatooine analog is Kepler-16 b, how
> much of that claim survives a strict multi-parameter match -- and how
> much of it relies on the word* "almost"*?*

The short answer, which this repo computes from scratch: **almost** all
of it. The "almost" is doing work.

<p align="center">
  <img src="assets/tatooine_portrait.svg" alt="Tatooine, SWAPI #1" width="180"/>
  <img src="assets/coruscant_portrait.svg" alt="Coruscant, SWAPI #9" width="180"/>
  <img src="assets/hoth_portrait.svg" alt="Hoth, SWAPI #4" width="180"/>
  <img src="assets/mustafar_portrait.svg" alt="Mustafar, SWAPI #13" width="180"/>
</p>

---

## TL;DR

> *"I'm standing here in pieces and you're having delusions of grandeur."*
> &mdash; C-3PO, *The Empire Strikes Back*, 1980

We built the delusion. **Here are the pieces.**

- [SWAPI](https://swapi.dev) planet set (cache-first, offline fixture
  captured at authoring time) x NASA Exoplanet Archive
  [Planetary Systems Composite Parameters](https://exoplanetarchive.ipac.caltech.edu/cgi-bin/TblView/nph-tblView?app=ExoTbls&config=PSCompPars)
  table (subset of eight confirmed exoplanets with discovery DOIs).
- A single log-parameter distance metric (radius, orbital period,
  surface gravity, binary-host penalty) gives every SWAPI planet a rank
  across all eight real candidates.
- The **Tier-1 golden check** rediscovers NASA/Smithsonian's informal
  "Kepler-16 b = Tatooine" pairing -- but only among circumbinary hosts.
  On strict planetary parameters, Kepler-16 b is rank **#3** (D = 2.38),
  and the closest real match to Tatooine is actually **Kepler-442 b**
  (D = 1.37), a rocky super-Earth orbiting a single K-dwarf.
- The **physics-correct Kepler-16 sky** is *not* the cinematic Tatooine:
  the K dwarf subtends 0.49&deg; (92% of our Sun), the M dwarf 0.17&deg;
  (one-third the size), and they sit **17.7&deg;** apart. In *A New Hope*
  they sit at roughly 1&deg;.
- **Coruscant fails the Stefan-Boltzmann heat budget** at ~405 kW per
  person -- comfortably below canon infrastructure estimates of flying
  traffic lanes five kilometres deep.

---

## NASA said this first

The flattering thing about running a pipeline on a well-studied claim is
that you sometimes rediscover what the people who coined it already knew.
The Doyle et al. 2011 *Science* paper, `arXiv:1109.3432`, never uses the
word "Tatooine" at all -- it is a clean astronomy paper about a
Saturn-class circumbinary planet. The Tatooine nickname lives entirely
in NASA/JPL's press release of 2011-09-15, which has always said two
things simultaneously:

> *"Unlike Star Wars' Tatooine, the planet is cold, gaseous and not
> thought to harbor life."*

> *"We don't expect Luke Skywalker or anything else to be living on
> Kepler-16 b, but if you could visit there, you'd see a sky with two
> suns, just like Luke did."*
> &mdash; [NASA/JPL press release](https://www.jpl.nasa.gov/news/nasas-kepler-discovery-confirms-first-planet-orbiting-two-stars/),
> 2011-09-15

Our pipeline's verdict -- Kepler-16 b is #1 on sky, #3 on strict planet
parameters -- is that press release, with numbers. The popular
shorthand **"Kepler-16 b is Tatooine"** was never NASA's claim. NASA's
claim was **"the sky of Kepler-16 b is Tatooine; the planet is not"**.
This repo measures the difference.

What we add on top: if you drop the circumbinary requirement, the
*strictly* closest real neighbour of Tatooine on (radius, gravity,
period) alone is **Kepler-442 b**, a rocky K-dwarf super-Earth -- an
answer NASA had no occasion to compute in 2011 because the sunset
hook was the point of the press release.

---

## The running joke, made load-bearing

The project has one repeating refrain: the word *"almost"*. NASA's
2011 press release called Kepler-16 b *almost* a real-life Tatooine. If
you read it fast, the *almost* feels like modesty. If you read it slowly
and do the numbers, it becomes a technical specification.

This repo quantifies the *"almost"*:

| What NASA meant | What the pipeline computes |
| --- | --- |
| "It has two suns, just like in the movie." | **Sky-only rank 1.** Kepler-16 b is the only circumbinary host in our catalogue; it trivially wins the sky match. |
| "It's not strictly habitable or rocky." | Kepler-16 b radius **8.46 R<sub>&oplus;</sub>** vs Tatooine **0.82 R<sub>&oplus;</sub>**. An order of magnitude off on planetary body. |
| "It *looks like* the Star Wars scene." | From 0.705 AU the stars sit **17.7&deg; apart**. The cinematic shot has them at ~1&deg;. |

Each row is a number. Each number has a citation. Every citation has a
DOI. That is the project.

<p align="center"><em>
  "These aren't the droids you're looking for."<br/>
  <sub>&mdash; the relevant Jedi mind trick is resistible, in the literature</sub>
</em></p>

---

## Headline figures

All five figures are produced by `python -m binaryset.cli figures` from
cached catalogues. Matplotlib style: Nature single-column, Okabe-Ito
colourblind palette, 300 dpi PDF + PNG.

### Figure 1 &mdash; SWAPI planets on the real exoplanet census

![Figure 1 &mdash; SWAPI planets on the exoplanet census](figures/fig1_crosswalk.png)

Log-radius vs log-orbital-period scatter in the style of Batalha et al.
2013 (*ApJS* 204, 24). Grey: eight NASA Exoplanet Archive confirmed
entries we caught in the cache. Blue: SWAPI planets. Red star: Tatooine.
Thin lines connect every SWAPI planet to its pipeline-best NASA match
(green if the match passes the strict D &lt; 0.25 test, grey otherwise;
none pass strict). The Tatooine-to-Kepler-442 b segment is the thickest
because it wins the nearest-neighbour vote.

### Figure 2 &mdash; Kepler-16 b is *almost* a real-life Tatooine

![Figure 2 &mdash; the Kepler-16 sky, computed and compared to NASA's artwork](figures/fig2_kepler16_sky.png)

**Panel A.** Top-down schematic of the Kepler-16 triple, drawn to
scale in AU. Primary (K dwarf) and secondary (M dwarf) orbit the
barycentre at 0.051 AU and 0.173 AU respectively; Kepler-16 b orbits the
pair at 0.705 AU.

**Panel B.** The physics-correct sky as seen from the planet (or, more
honestly, from a hypothetical rocky satellite of the planet -- the body
itself is a gas giant). Stars are drawn to scale in both angular
diameter (arcmin) and angular separation (deg). The K dwarf is 0.49&deg;
&mdash; slightly smaller than our Sun. The M dwarf is 0.17&deg; &mdash;
one third the diameter. They sit at **17.7&deg;** maximum separation, and
they emit in orange (K) and deep red (M) respectively.

**Panel C.** NASA/JPL-Caltech's 2011 artist concept
([PIA14724](https://www.jpl.nasa.gov/images/pia14724-where-the-sun-sets-twice-artist-concept/),
public domain), reproduced here for context. The popular rendering
shows two stars roughly touching. The popular rendering is not the
physics.

### Figure 3 &mdash; Coruscant's thermal ceiling

![Figure 3 &mdash; Coruscant civilisation power budget vs Stefan-Boltzmann](figures/fig3_heat_budget.png)

Equilibrium surface temperature of an Earth-sized planet with canon
Coruscant population (10<sup>12</sup>) as a function of per-capita
civilisation draw. Horizontal dashed lines: Earth bare-rock T<sub>eq</sub>
(288 K), water boiling point (373 K), and melting point of iron
(1811 K). Vertical dotted lines: modern USA average
(~10 kW/person), the boiling threshold (~405 kW/person), and the
iron-melt threshold (~287 MW/person). Blue dot: our canon-canonical
estimate at **100 kW/person** (motivated by 5-km-deep flying traffic
lanes), which lands Coruscant in the *elevated* regime, 11 K above bare
rock. Push per-capita use past 405 kW -- a 40x increase -- and the oceans
boil.

### Figure 4 &mdash; SWAPI x NASA distance matrix

![Figure 4 &mdash; log-parameter distance heatmap](figures/fig4_distance_matrix.png)

All SWAPI planets (rows) x all NASA exoplanets (cols), coloured by
log-parameter distance D (viridis, low = good match). White star per row
marks the pipeline's best pick. Note: **Tatooine's best match is
Kepler-442 b, not Kepler-16 b.** The Kepler-16 b column is dominated by
Bespin (the only SWAPI gas giant with a complete record).

### Figure 5 &mdash; Habitable zone, Kopparapu-style

![Figure 5 &mdash; habitable zone diagram](figures/fig5_habitable_zone.png)

Stellar flux received (S<sub>&oplus;</sub>, reversed x) vs stellar
effective temperature (K), with the conservative habitable zone
(runaway-greenhouse inner edge, maximum-greenhouse outer edge) shaded
per Kopparapu et al. 2013 (*ApJ* 765, 131). Green: planets whose host
flux lands them inside the HZ. Vermillion: outside. Of our eight
confirmed exoplanets, **four** sit inside the HZ: Proxima Cen b,
TRAPPIST-1 e, Kepler-442 b, Kepler-16 b. Kepler-70 b does not appear
(its host is a subdwarf B star, off the Kopparapu grid).

---

## What has been verified against external sources

| Check | Source of truth | Result |
| --- | --- | --- |
| Kepler-16 b is the best circumbinary match to Tatooine | NASA/JPL press release 2011-09-15, Doyle et al. *Science* 333, 1602 (2011), DOI [10.1126/science.1210923](https://doi.org/10.1126/science.1210923) | Pipeline ranks Kepler-16 b **#1** among circumbinary hosts. `thesis_holds = True` |
| Kepler-16 b radius reproduces published value | NASA Exoplanet Archive PSCompPars | 0.7538 R<sub>Jup</sub> &ndash; matches entry exactly |
| Kepler-16 primary angular diameter from planet | Two-body COM geometry + IAU 2015 nominal R<sub>&odot;</sub> | 29.44 arcmin = 92% of Earth's Sun |
| Coruscant boiling threshold | Stefan-Boltzmann + canon population | break-even per-capita = **405 kW** |
| Habitable-zone polynomial | Kopparapu et al. 2013, Table 3 | Coefficients reproduced verbatim |

**Golden test passes.** See [`binaryset/checks.py`](binaryset/checks.py)
`golden_tatooine_kepler16()`.

---

## The "almost" as a two-stage narrative

```
    stage 1 -- sky                 stage 2 -- planetary body
    =============                  ==========================
    SWAPI Tatooine                 SWAPI Tatooine
          |                              |
          |   filter: is_circumbinary    |    parameter-space match
          v                              v
    ONE candidate:                 THREE candidates, ranked:
      Kepler-16 b  (rank 1)          1. Kepler-442 b   D = 1.37 (terrestrial, K dwarf)
                                     2. Kepler-22 b    D = 2.27 (super-Earth, G dwarf)
                                     3. Kepler-16 b    D = 2.38 (gas giant, K+M binary)

                           ---> NASA was right on SKY
                           ---> NASA was wrong on BODY
                           ---> therefore "almost"
```

> *"The Force is strong in this one."*
> &mdash; Darth Vader, *A New Hope*. The Force here is statistics.

---

## Why Star Wars, specifically?

The serious answer: NASA did it first. In September 2011 the Kepler team
held a press conference to announce the first unambiguous detection of a
circumbinary planet, and the Smithsonian's astrobiology team publicly
nicknamed the planet *Tatooine*. That nickname has appeared in a
[JPL travel poster](https://www.jpl.nasa.gov/images/kepler-16b-jpl-travel-poster/),
a peer-reviewed review article (Doyle 2019, arXiv
[1908.02838](https://arxiv.org/abs/1908.02838)), and NASA's
[official Kepler-16 b page](https://science.nasa.gov/exoplanets/other-stars-other-worlds/kepler-16-b-almost-a-real-life-tatooine/),
which begins with the word "*Almost*". If professional astronomers feel
free to write a press release with a Skywalker joke in it, we can feel
free to write a repository that follows up on the footnote.

## Why Star Wars, *actually*?

The honest answer is that the author fell asleep during Episode IV,
woke up to Luke watching a double sunset on Tatooine, and wondered
exactly how far apart those suns were in the sky. Two years of
intermittent curiosity later, this repo exists. The Coruscant
heat-budget check, the Kepler-442 b discovery, and the Kopparapu overlay
are all retrofit; the sunset arithmetic came first.

> *"But I was going into Tosche Station to pick up some power converters!"*
> &mdash; Luke Skywalker, *A New Hope*. Luke's Tosche Station is currently
> ~75 parsecs away, hosted by a spectroscopic binary of the K+M type.

---

## Case studies you can run right now

All four cases run offline from the bundled fixtures.

### Case 1 &mdash; "Which exoplanet is Tatooine, *really*?"

```python
>>> from binaryset import load_swapi_planets, load_nasa_exoplanets, match_planet
>>> sw = next(p for p in load_swapi_planets() if p.name == "Tatooine")
>>> for m in match_planet(sw, load_nasa_exoplanets(), top_k=3):
...     print(m.rank, m.exoplanet.name, f"D={m.total_distance:.2f}",
...           f"dominant={m.dominant_axis.axis}")
1 Kepler-442 b D=1.37 dominant=orbital_period
2 Kepler-22 b  D=2.27 dominant=surface_gravity
3 Kepler-16 b  D=2.38 dominant=radius
```

Tatooine's strict top match is a rocky K-dwarf super-Earth, not the
famous circumbinary gas giant. That the "real-life Tatooine" you
learned about on the news ranks #3 and not #1 is the whole point.

### Case 2 &mdash; "What would the Kepler-16 sunset actually look like?"

```python
>>> from binaryset import kepler16_sky
>>> s = kepler16_sky()
>>> print(f"A: {s.a_primary_arcmin:.2f}'  B: {s.a_secondary_arcmin:.2f}'")
A: 29.44'  B: 10.26'
>>> print(f"max sep: {s.max_separation_deg:.2f}deg")
max sep: 17.65deg
>>> print(f"A looks {100 * s.sun_comparison_ratio:.0f}% of our Sun's diameter")
A looks 92% of our Sun's diameter
```

> *"Size matters not. Look at me. Judge me by my size, do you?"*
> &mdash; Yoda. The M dwarf is one-third the primary's diameter;
> Yoda is probably writing about this.

### Case 3 &mdash; "Does Coruscant break the heat budget?"

```python
>>> from binaryset import coruscant_heat_budget
>>> h = coruscant_heat_budget()          # default 100 kW per capita
>>> print(h.verdict, "T =", round(h.required_T_K), "K")
ELEVATED: civilisation adds detectable global warming. T = 299 K
>>> print(f"break-even to boiling: {h.break_even_boiling_W/1e3:.0f} kW/person")
break-even to boiling: 405 kW/person
```

At 100 kW/person Coruscant is merely warm; at 405 kW/person the
oceans boil. Canon flying-traffic infrastructure sits between those
two numbers, comfortably.

> *"So this is how liberty dies. With thunderous applause."*
> &mdash; Padme Amidala, *Revenge of the Sith*. An ecumenopolis doesn't
> die of applause. It dies of entropy.

### Case 4 &mdash; "Does the NASA-Kepler16 assertion still hold?"

```bash
$ python -m binaryset.cli verify tatooine-kepler16
=== Tier-1 golden check: Tatooine vs Kepler-16 b ===
  strict top match:        Kepler-442 b (D = 1.365)
  Kepler-16 b all-rank:    #3  (D = 2.382)
  Kepler-16 b among CB:    #1
  sky pass (CB rank 1):    True
  strict planet pass:      False
  NASA 'almost' qualifier: held
```

Exit code 0. The pipeline's conclusion: NASA's "almost" is
load-bearing. Edit the catalogue in a way that erases the sky-vs-body
distinction and this test fails loudly.

---

## Installation

```bash
# uv (recommended)
uv venv
uv pip install matplotlib numpy

# or plain pip
python3 -m venv .venv
source .venv/bin/activate
pip install matplotlib numpy
```

No other dependencies; `binaryset` reads its catalogues from local JSON.
A live NASA Exoplanet Archive TAP client is possible but intentionally
not the default -- the IVOA TAP endpoint is stable, but we don't want
the `pytest` run to turn red because Caltech rebooted a VM.

## Quickstart

```bash
python -m binaryset.cli planets              # list SWAPI fixture
python -m binaryset.cli match Tatooine       # top-3 exoplanet neighbours
python -m binaryset.cli verify tatooine-kepler16   # run golden test
python -m binaryset.cli verify coruscant     # run heat-budget test
python -m binaryset.cli plan Tatooine        # write reports/tatooine.md
python -m binaryset.cli figures              # regenerate all 5 figures
python -m binaryset.cli demo                 # do everything end-to-end
```

A full run takes ~8 seconds, most of which is matplotlib font discovery
on first invocation.

---

## Project layout

```
binaryset/                   # python package (stdlib + matplotlib + numpy)
  swapi.py                   # SWAPI offline client
  exoarchive.py              # NASA Exoplanet Archive cache reader
  matching.py                # log-parameter distance, AxisPull diagnostics
  checks.py                  # 3 physics checks + golden test
  report.py                  # per-planet markdown report builder
  figures.py                 # 5 publication-quality figures
  cli.py                     # argparse entrypoint
data/
  swapi_planets.json         # SWAPI fixture (verbatim capture)
  exoplanets.json            # 8-row NASA subset, each with discovery DOI
assets/
  banner.svg                 # README banner
  tatooine_portrait.svg      # hand-drawn planet art (Tatooine)
  coruscant_portrait.svg     # ditto (Coruscant)
  hoth_portrait.svg          # ditto (Hoth)
  mustafar_portrait.svg      # ditto (Mustafar)
  nasa/
    PIA14724_sunset_twice.jpg      # NASA public-domain artist concept
    PIA14727_birdseye.jpg          # NASA public-domain orbital schematic
reports/                     # auto-generated per-planet markdown
figures/                     # auto-generated PDF + PNG
tests/
  test_thesis.py             # pytest of the three physics claims
README.md
```

---

## Frequently asked nervous questions

**Is any of this real astronomy?** &mdash; The D6 dice of real astronomy
are the same dice we're using: the Planetary Systems Composite Parameters
table, the Kopparapu polynomials, the two-body COM geometry. The
SWAPI side is a set of stringly-typed data from a fictional universe.
Put them in the same blender and you get a cross-catalog crosswalk that
is genuinely useful as a teaching prop and cheerfully useless as an
astronomy paper.

**Why only eight real exoplanets?** &mdash; The code supports any TAP
query against the live archive; the fixture is intentionally small so
the *tests* can be deterministic. If you want to run against all
5,800+ confirmed planets, replace `data/exoplanets.json` with a larger
TAP pull; the matching and figure code scale. A `--live` flag is
trivially addable and is left as an exercise.

**Why is the heat-budget default 100 kW/person?** &mdash; Canon
Coruscant has flying-traffic lanes five kilometres deep and a
population of one trillion. Modern USA per-capita electricity is
~1.3 kW; total energy use including industry is ~10 kW. Doubling the
industrial baseline and adding a factor of 5x for heavier flying-machine
infrastructure lands at 100 kW. You can pass any other value to
`coruscant_heat_budget(per_capita_watt=...)` and see where the ocean
boils.

**Is Kepler-70 b a real planet?** &mdash; Charpinet et al. 2011 reported
it in *Nature*. Krzesinski 2015 (*Astronomy & Astrophysics* 581, A7)
argues the transit signal is actually a stellar pulsation mode artefact.
The row stays in the catalogue because it is the hottest T<sub>eq</sub>
candidate ever reported, and it remains an honest failure case in the
HZ figure. If Nature retracts Charpinet 2011, this repository will
update its `notes` field and the Mustafar comparison will fall back to
55 Cancri e.

**What if Kepler-16 b is re-classified?** &mdash; Then the golden test
fails, CI turns red, and the conclusion of the README changes. That is
the entire point of the three-tier verification. Reality drifts; tests
catch it.

---

## Sources

### Primary astronomy sources
- **Doyle, L. R., et al.** "Kepler-16: A Transiting Circumbinary Planet."
  *Science* 333, 1602 (2011). DOI [10.1126/science.1210923](https://doi.org/10.1126/science.1210923).
- **Doyle, L. R.** "The Discovery of Tatooine: Kepler-16b." arXiv
  [1908.02838](https://arxiv.org/abs/1908.02838) (2019).
- **Batalha, N. M., et al.** "Planetary Candidates Observed by Kepler.
  III." *ApJS* 204, 24 (2013). DOI [10.1088/0067-0049/204/2/24](https://doi.org/10.1088/0067-0049/204/2/24).
- **Kopparapu, R. K., et al.** "Habitable Zones Around Main-Sequence
  Stars: New Estimates." *ApJ* 765, 131 (2013). DOI
  [10.1088/0004-637X/765/2/131](https://doi.org/10.1088/0004-637X/765/2/131).
- NASA Exoplanet Archive, Planetary Systems Composite Parameters table.
  [exoplanetarchive.ipac.caltech.edu](https://exoplanetarchive.ipac.caltech.edu/).

### Per-exoplanet DOIs
See the `discovery_doi` field for every row of
`data/exoplanets.json`. Includes the Mayor & Queloz 1995 detection of
51 Pegasi b (Nobel Prize in Physics 2019).

### Canon side
- Lucasfilm Ltd. *Star Wars: A New Hope* (1977), *The Empire Strikes
  Back* (1980), *Revenge of the Sith* (2005). Dialogue quotes used under
  fair-use commentary.
- [SWAPI](https://swapi.dev) / [swapi.info](https://swapi.info) -- community-maintained Star Wars data API.

### Public-domain images
- NASA/JPL-Caltech [PIA14724](https://www.jpl.nasa.gov/images/pia14724-where-the-sun-sets-twice-artist-concept/),
  "Where the Sun Sets Twice," artist concept (2011).
- NASA/Ames/JPL-Caltech [PIA14727](https://www.jpl.nasa.gov/images/pia14727-birds-eye-view-of-kepler-16-system-artist-concept/),
  "Bird's-Eye View of the Kepler-16 System," artist concept (2011).

---

## License

MIT on the code; see [`LICENSE`](LICENSE). The SWAPI and NASA data
remain under their respective licences (both effectively public-domain
for research use). NASA JPL imagery is public domain.

## Acknowledgements

> *"It's a trap!"*
> &mdash; Admiral Ackbar, *Return of the Jedi*. Every simplifying
> assumption in this repo is a trap. We try to label them.

- **Laurance Doyle, Joshua Carter, and the Kepler team** &mdash; for
  finding an actual transiting circumbinary planet and writing a press
  release that Star Wars fans could quote.
- **Ravi Kopparapu and collaborators** &mdash; for publishing a habitable
  zone polynomial you can copy-paste.
- **The SWAPI maintainers** &mdash; for turning a fictional universe into
  a JSON endpoint.
- **Philip K. Dick** &mdash; for the shape of this question.
  *Do Androids Dream of Electric Sheep?* is the right title for any
  project that wants to know whether a thing is really another thing.
- **George Lucas** &mdash; for picking a word (*parsec*) that would
  embarrass physics undergrads for two generations and then, accidentally,
  inspire a repository like this one.

---

<p align="center"><sub>
  Built with a public TAP service and somebody else's peer-reviewed
  sunset. If this repo helps your teaching, consider citing Doyle 2011
  and Kopparapu 2013 before citing this repository.
</sub></p>
