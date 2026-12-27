"""The documents contain no broken links and agree with the tables in results/."""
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
    v, *u = map(float, re.split(r" ± | \+|/−", text))
    return v, sum(u) / len(u)


def test_candidate_tables():
    c = pd.read_csv(ROOT / "results" / "candidates.csv").set_index("tic")
    summary, readme = (ROOT / "SUMMARY.md").read_text(), (ROOT / "README.md").read_text()
    for tic, r in c.iterrows():
        first, second, _ = [[x.strip() for x in line.split("|")[2:-1]] for line in summary.splitlines()
                            if line.startswith(f"| {tic} |")]
        assert first[0] == r.disp
        for text, value, unc in ((first[1], r.period, r.period_unc), (first[2], r.epoch - 2457000, r.epoch_unc),
                                 (first[4], r.depth, r.depth_unc), (first[7], r.radius, r.radius_unc)):
            v, u = parse(text)
            assert abs(v - value) < 0.5 * unc and u == pytest.approx(unc, rel=0.2)
        assert float(second[7]) == r.snr
        assert float(second[8]) == pytest.approx(r.fpp, rel=0.05) and float(second[9]) == pytest.approx(r.nfpp, rel=0.05)
        assert re.search(rf"\| TIC {tic} .*\| {r.disp} \|", readme)
