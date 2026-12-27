"""The documents contain no broken links and agree with the tables in results/."""
import json
import re

import pandas as pd
import pytest

from pipeline.config import ROOT

DOCS = [*ROOT.glob("*.md"), *ROOT.glob("results/*.md")]


def anchors(path):
    titles = [line.lstrip("#").strip().lower() for line in path.read_text().splitlines() if line.startswith("#")]
    return {re.sub(r"[^\w\- ]", "", t).replace(" ", "-") for t in titles}


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: str(p.relative_to(ROOT)))
def test_links(doc):
    for target in re.findall(r"\]\((?!http)([^)\s]+)\)", doc.read_text()):
        name, _, anchor = target.partition("#")
        path = doc.parent / name if name else doc
        assert path.exists(), target
        assert not anchor or anchor in anchors(path), target


def parse(text):
    """Value and mean uncertainty of "1.2 ± 0.1" or "1.2 +0.2/−0.1"."""
    v, *u = map(float, re.split(r"\s±\s|\s\+|/−", text))
    return v, sum(u) / len(u)


def tables(text):
    """{first column: {header: cell}} of every table of a Markdown document."""
    lines = [[x.strip() for x in line.split("|")[1:-1]] if line.startswith("|") else None for line in text.splitlines()]
    out = []
    for i, cells in enumerate(lines):
        if cells is None:
            continue
        if i == 0 or lines[i - 1] is None:
            head, rows = cells, {}
            out.append(rows)
        elif not set("".join(cells)) <= set("-:"):
            rows[cells[0]] = dict(zip(head, cells))
    return out


def test_candidate_tables():
    c = pd.read_csv(ROOT / "results" / "candidates.csv").set_index("tic")
    overview, transit, detection, vetting = tables((ROOT / "SUMMARY.md").read_text())
    readme = tables((ROOT / "README.md").read_text())[0]
    assert {len(t) for t in (overview, transit, detection, vetting, readme)} == {len(c)}
    for tic, r in c.iterrows():
        first, second, third = overview[str(tic)], transit[str(tic)], detection[str(tic)]
        for text, value, unc in ((first["Rp (R⊕)"], r.radius, r.radius_unc), (second["P (d)"], r.period, r.period_unc),
                                 (second["T0 (BTJD)"], r.epoch - 2457000, r.epoch_unc),
                                 (second["T14 (h)"], r.duration, r.duration_unc), (second["Depth (ppm)"], r.depth, r.depth_unc),
                                 (second["Rp/Rs"], r.r_planet, r.r_planet_err), (second["b"], r.imp, r.imp_unc)):
            v, u = parse(text)
            assert abs(v - value) < 0.5 * unc and u == pytest.approx(unc, rel=0.25), (tic, text)
        assert float(third["S/N"]) == r.snr
        assert float(third["FPP"]) == pytest.approx(r.fpp, rel=0.05) and float(third["NFPP"]) == pytest.approx(r.nfpp, rel=0.05)
        assert first["Disp."] == readme[f"TIC {tic}"]["Disposition"] == r.disp


def test_vetting_table():
    """The table of warnings and the statement about the other tests agree with vetting.json."""
    names = {"Significance": "transit_snr", "Odd–even": "odd_even", "Systematics": "systematics", "Inversion": "inversion",
             "Ephemeris match": "ephemeris_match", "Difference image": "difference_image"}
    for tic, row in tables((ROOT / "SUMMARY.md").read_text())[3].items():
        tests = json.loads((ROOT / "results" / tic / "vetting.json").read_text())["tests"]
        assert {n: row[n].replace("–", "n/a") for n in names} == {n: tests[k]["status"] for n, k in names.items()}, tic
        assert all(tests[k]["status"] == "pass" for k in ("period_alias", "secondary", "shape", "sector_consistency", "centroid"))
