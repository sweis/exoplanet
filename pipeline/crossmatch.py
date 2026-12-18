"""Cross-matches against ExoFOP TOIs/CTOIs, eclipsing-binary / variable-star
catalogs, and the TIC neighbourhood. All remote queries are cached."""
from __future__ import annotations

import json
import time
import warnings

import numpy as np
import pandas as pd

from . import catalogs, config as cfg

CONE_ARCMIN = 3.0
VIZIER_SERVERS = ("vizier.cfa.harvard.edu", "vizier.cds.unistra.fr")
VIZIER_CATS = {
    "VSX": "B/vsx/vsx",                 # AAVSO Variable Star Index (aggregates ASAS-SN, ATLAS, ZTF, ...)
    "TESS-EB": "J/ApJS/258/16/tess-ebs",  # Prsa et al. 2022, sectors 1-26
    "Gaia-DR3-EB": "I/358/veb",         # Gaia DR3 eclipsing binaries
}
PERIOD_RATIOS = (1.0, 0.5, 2.0, 1 / 3, 3.0, 2 / 3, 1.5)


def period_match(p1, p2, tol=0.01):
    """Return the ratio label if p1 ~= r * p2 for a small-integer ratio r."""
    if not (p1 and p2) or not (np.isfinite(p1) and np.isfinite(p2)) or p2 <= 0:
        return None
    for r in PERIOD_RATIOS:
        if abs(p1 / (r * p2) - 1) < tol:
            return f"{r:.3g}x"
    return None


def _sex2deg(ra_s, dec_s):
    from astropy.coordinates import SkyCoord
    import astropy.units as u

    c = SkyCoord(ra_s, dec_s, unit=(u.hourangle, u.deg))
    return c.ra.deg, c.dec.deg


def _sep_arcsec(ra1, dec1, ra2, dec2):
    d2r = np.pi / 180
    dra = (np.asarray(ra2) - ra1) * np.cos(dec1 * d2r)
    ddec = np.asarray(dec2) - dec1
    return 3600 * np.hypot(dra, ddec)


_TOI_POS = None


def _toi_positions():
    """TOI and CTOI tables with decimal coordinates (computed once)."""
    global _TOI_POS
    if _TOI_POS is None:
        toi = catalogs.exofop_toi().copy()
        ra, dec = _sex2deg(toi["RA"].astype(str).values, toi["Dec"].astype(str).values)
        toi["ra_deg"], toi["dec_deg"] = ra, dec
        ctoi = catalogs.exofop_ctoi().copy()
        ok = ctoi["RA"].notna() & ctoi["Dec"].notna()
        ctoi = ctoi[ok].copy()
        try:
            ra, dec = _sex2deg(ctoi["RA"].astype(str).values, ctoi["Dec"].astype(str).values)
        except Exception:  # noqa: BLE001  (some tables give decimal degrees)
            ra, dec = ctoi["RA"].astype(float).values, ctoi["Dec"].astype(float).values
        ctoi["ra_deg"], ctoi["dec_deg"] = ra, dec
        _TOI_POS = (toi, ctoi)
    return _TOI_POS


def exofop(tic: int, ra: float, dec: float, period=None, t0=None, known_toi=None) -> dict:
    """TOIs/CTOIs on the target and within CONE_ARCMIN, with period matches."""
    toi, ctoi = _toi_positions()
    out = dict(same_star=[], neighbours=[], matches=[])
    for name, tab, idc, pc, ec in (("TOI", toi, "TOI", "Period (days)", "Epoch (BJD)"),
                                   ("CTOI", ctoi, "CTOI", "Period (days)", "Transit Epoch (BJD)")):
        sep = _sep_arcsec(ra, dec, tab["ra_deg"].values, tab["dec_deg"].values)
        near = tab[(sep < CONE_ARCMIN * 60) | (tab["TIC ID"] == tic)].copy()
        near["sep"] = sep[(sep < CONE_ARCMIN * 60) | (tab["TIC ID"].values == tic)]
        for _, r in near.iterrows():
            p = r[pc] if pd.notna(r[pc]) else None
            rec = dict(kind=name, id=str(r[idc]), tic=int(r["TIC ID"]), sep_arcsec=round(float(r["sep"]), 1),
                       period=float(p) if p else None,
                       disposition=str(r.get("TFOPWG Disposition", "")),
                       match=period_match(period, p) if period else None)
            same = int(r["TIC ID"]) == int(tic)
            if same and name == "TOI" and known_toi is not None and abs(float(r[idc]) - known_toi) < 1e-6:
                rec["is_known_planet"] = True
            (out["same_star"] if same else out["neighbours"]).append(rec)
            if rec["match"] and not rec.get("is_known_planet"):
                out["matches"].append(rec)
    return out


def vizier_cone(tic: int, ra: float, dec: float, refresh=False) -> dict:
    """Variable-star / EB catalog entries within CONE_ARCMIN (cached)."""
    path = cfg.CATALOGS / "xmatch" / f"{tic}_vizier.json"
    path.parent.mkdir(exist_ok=True)
    if path.exists() and not refresh:
        return json.loads(path.read_text())
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    from astroquery.vizier import Vizier

    c = SkyCoord(ra, dec, unit="deg")
    out = {"_status": {}}
    for name, cat in VIZIER_CATS.items():
        rows, status = [], "failed"
        for server in VIZIER_SERVERS:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    v = Vizier(columns=["**", "+_r"], row_limit=200, vizier_server=server)
                    res = v.query_region(c, radius=CONE_ARCMIN * u.arcmin, catalog=cat)
                time.sleep(0.5)
                status = f"ok ({server})"
                if len(res):
                    df = res[0].to_pandas()
                    for _, r in df.iterrows():
                        d = {}
                        for col in df.columns:
                            val = r[col]
                            if isinstance(val, bytes):
                                val = val.decode()
                            if isinstance(val, (np.floating, float)):
                                val = float(val) if np.isfinite(val) else None
                            elif isinstance(val, (np.integer,)):
                                val = int(val)
                            elif val is pd.NA or (not isinstance(val, str) and pd.isna(val)):
                                val = None
                            d[col] = val if isinstance(val, (str, int, float, type(None))) else str(val)
                        rows.append(d)
                break
            except Exception as e:  # noqa: BLE001
                status = f"failed ({server}: {e!r})"[:200]
        out[name] = rows
        out["_status"][name] = status
    if all(s.startswith("ok") for s in out["_status"].values()):
        path.write_text(json.dumps(out, indent=1))
    return out


def _period_of(row: dict):
    for k in ("Period", "Per", "P", "PGfit", "Porb", "Freq", "frequency"):
        if k in row and row[k]:
            try:
                val = float(row[k])
            except (TypeError, ValueError):
                continue
            if k in ("Freq", "frequency"):
                val = 1.0 / val if val > 0 else None
            return val
    return None


def variables(tic: int, ra: float, dec: float, period=None) -> dict:
    """Summarise catalogued variables/EBs near the target."""
    raw = vizier_cone(tic, ra, dec)
    out = dict(status=raw["_status"], entries=[], matches=[], eb_within_cone=[])
    for name in VIZIER_CATS:
        for r in raw.get(name, []):
            p = _period_of(r)
            vtype = str(r.get("Type") or ("EB" if name != "VSX" else ""))
            sep = r.get("_r")
            sep = float(sep) * 60 if sep is not None else None      # arcmin -> arcsec
            ident = str(r.get("Name") or r.get("TIC") or r.get("Source") or "")
            rec = dict(catalog=name, id=ident, type=vtype, period=p,
                       sep_arcsec=round(sep, 1) if sep is not None else None,
                       match=period_match(period, p) if period else None)
            out["entries"].append(rec)
            is_eb = name != "VSX" or any(k in vtype.upper() for k in ("EA", "EB", "EW", "ECL", "E/", "EC", "ED"))
            if vtype.strip().upper() == "E":
                is_eb = True
            if is_eb:
                out["eb_within_cone"].append(rec)
            if rec["match"]:
                out["matches"].append(rec)
    return out


def tic_neighbours(tic: int, ra: float, dec: float, radius_arcsec=210.0, refresh=False) -> pd.DataFrame:
    """TIC sources within ~10 TESS pixels (cached)."""
    path = cfg.CATALOGS / "xmatch" / f"{tic}_tic_cone.csv"
    path.parent.mkdir(exist_ok=True)
    if path.exists() and not refresh:
        return pd.read_csv(path)
    from astroquery.mast import Catalogs

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tab = Catalogs.query_region(f"{ra} {dec}", radius=radius_arcsec / 3600.0, catalog="TIC")
    time.sleep(cfg.MAST_SLEEP_S)
    df = tab[["ID", "ra", "dec", "Tmag", "dstArcSec", "Teff", "rad", "mass", "disposition"]].to_pandas()
    df = df[df["disposition"].astype(str).isin(["", "--", "nan", "None"]) | df["disposition"].isna()]
    df = df.sort_values("dstArcSec").reset_index(drop=True)
    df.to_csv(path, index=False)
    return df


def contaminants(tic: int, ra: float, dec: float, tmag: float, depth: float) -> dict:
    """Neighbours bright enough to produce the observed depth if they were
    eclipsing binaries (eclipse depth <= 100 %)."""
    nb = tic_neighbours(tic, ra, dec)
    nb = nb[nb["ID"].astype("int64") != int(tic)].copy()
    nb = nb[np.isfinite(nb["Tmag"])]
    # a neighbour with flux ratio f = 10^(-0.4 dT) can produce at most depth ~ f/(1+f)
    fr = 10 ** (-0.4 * (nb["Tmag"] - tmag))
    nb["max_depth_ppm"] = 1e6 * fr / (1 + fr)
    cap = nb[nb["max_depth_ppm"] > depth * 1e6]
    cosd = np.cos(np.radians(dec))
    rows = [dict(tic=int(r.ID), sep_arcsec=round(float(r.dstArcSec), 1), tmag=round(float(r.Tmag), 2),
                 d_east_arcsec=round(float((r.ra - ra) * cosd * 3600), 1),
                 d_north_arcsec=round(float((r.dec - dec) * 3600), 1),
                 max_depth_ppm=round(float(r.max_depth_ppm), 0),
                 required_eclipse_depth=round(float(depth * 1e6 / r.max_depth_ppm), 4))
            for r in cap.itertuples()]
    return dict(n_tic_sources=int(len(nb)), n_capable=len(rows),
                n_capable_within_1px=int(sum(1 for r in rows if r["sep_arcsec"] < 21)),
                n_capable_within_3px=int(sum(1 for r in rows if r["sep_arcsec"] < 63)),
                capable=rows[:40])
