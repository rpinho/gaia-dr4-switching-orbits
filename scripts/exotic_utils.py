#!/usr/bin/env python3
"""Shared astrophysics, TAP, anti-cluster, stability, and mass-estimation utilities."""
import io
import math
import os
import time
import numpy as np
import pandas as pd
import requests

WORK = os.path.dirname(os.path.abspath(__file__))
CAT_DIR = os.path.join(WORK, "catalogs")
DATA_DIR = os.path.join(WORK, "data")
os.makedirs(DATA_DIR, exist_ok=True)

TAP_SYNC = "https://gea.esac.esa.int/tap-server/tap/sync"
TAP_ASYNC = "https://gea.esac.esa.int/tap-server/tap/async"
SIMBAD_CFA = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
VIZIER_CFA = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"


def _df_to_votable_bytes(df: pd.DataFrame) -> bytes:
    """Serialize a small upload DataFrame to VOTable XML without external dependencies."""
    df_u = df.drop_duplicates()
    fields = []
    for col in df_u.columns:
        dt = df_u[col].dtype
        if pd.api.types.is_integer_dtype(dt):
            ftype = 'datatype="long"'
        elif pd.api.types.is_float_dtype(dt):
            ftype = 'datatype="double"'
        else:
            ftype = 'datatype="char" arraysize="*"'
        fields.append(f'<FIELD name="{col}" {ftype}/>')
    rows_xml = []
    for row in df_u.itertuples(index=False, name=None):
        tds = "".join(f"<TD>{'' if pd.isna(v) else v}</TD>" for v in row)
        rows_xml.append(f"<TR>{tds}</TR>")
    xml = (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3">'
        "<RESOURCE><TABLE>"
        + "".join(fields)
        + "<DATA><TABLEDATA>"
        + "".join(rows_xml)
        + "</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>"
    )
    return xml.encode("utf-8")


def tap_async(sql: str, max_wait: int = 300, upload_df: pd.DataFrame = None, upload_name: str = "t", maxrec: int = 500000) -> pd.DataFrame:
    """Run an async ESA Gaia TAP query (with optional VOTable upload) and robust retries."""
    for att in range(5):
        t0 = time.time()
        try:
            data = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "PHASE": "RUN", "MAXREC": str(maxrec), "QUERY": sql}
            files = None
            if upload_df is not None:
                data["UPLOAD"] = f"{upload_name},param:tfile"
                files = {"tfile": ("ids.xml", _df_to_votable_bytes(upload_df), "application/x-votable+xml")}

            r = requests.post(TAP_ASYNC, data=data, files=files, allow_redirects=False, timeout=60)
            if r.status_code in (429, 500, 502, 503, 504):
                print(f"    [TAP retry {att+1}] HTTP {r.status_code}", flush=True)
                time.sleep(4 * (att + 1))
                continue
            if r.status_code not in (200, 303):
                raise RuntimeError(f"TAP async {r.status_code}: {r.text[:500]}")
            job_url = r.headers["Location"]
            while time.time() - t0 < max_wait:
                st_r = requests.get(f"{job_url}/phase", timeout=20)
                st = st_r.text.strip()
                if st == "COMPLETED":
                    res = requests.get(f"{job_url}/results/result", timeout=180)
                    res.raise_for_status()
                    df = pd.read_csv(io.BytesIO(res.content))
                    print(f"    [TAP async {time.time()-t0:.1f}s] -> {len(df)} rows", flush=True)
                    return df
                if st in ("ERROR", "ABORTED"):
                    err = requests.get(f"{job_url}/error", timeout=20).text
                    raise RuntimeError(f"TAP {st}: {err[:600]}")
                time.sleep(2.5)
            raise TimeoutError(f"TAP async timeout ({max_wait}s): {job_url}")
        except requests.RequestException as e:
            print(f"    [TAP net retry {att+1}] {e}", flush=True)
            time.sleep(4 * (att + 1))
    raise RuntimeError("TAP async exhausted retries")


def ang_sep_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    sin_d = math.sin(0.5 * (d2 - d1))
    sin_r = math.sin(0.5 * (r2 - r1))
    a = sin_d * sin_d + math.cos(d1) * math.cos(d2) * sin_r * sin_r
    return math.degrees(2.0 * math.asin(min(1.0, math.sqrt(a)))) * 3600.0


def ang_sep_vec_arcsec(ra1: float, dec1: float, ra2: np.ndarray, dec2: np.ndarray) -> np.ndarray:
    r1, d1 = math.radians(ra1), math.radians(dec1)
    r2, d2 = np.radians(ra2), np.radians(dec2)
    sin_d = np.sin(0.5 * (d2 - d1))
    sin_r = np.sin(0.5 * (r2 - r1))
    a = sin_d * sin_d + math.cos(d1) * np.cos(d2) * sin_r * sin_r
    return np.degrees(2.0 * np.arcsin(np.clip(np.sqrt(a), 0.0, 1.0))) * 3600.0


def load_cluster_catalogs() -> pd.DataFrame:
    """Load unified open cluster / moving group catalog from HR24, HR23, CG20."""
    frames = []
    for fname, tag in [("hr24_clusters.tsv", "HR24"), ("hr23_clusters.tsv", "HR23")]:
        p = os.path.join(CAT_DIR, fname)
        if os.path.exists(p):
            df = pd.read_csv(p, sep="\t", low_memory=False)
            sub = pd.DataFrame({
                "catalog": tag,
                "cluster_name": df["Name"].astype(str).str.strip(),
                "type": df["Type"].astype(str).str.strip(),
                "ra": pd.to_numeric(df["RA_ICRS"], errors="coerce"),
                "dec": pd.to_numeric(df["DE_ICRS"], errors="coerce"),
                "r50_deg": pd.to_numeric(df["r50"], errors="coerce"),
                "rt_deg": pd.to_numeric(df.get("rtot", df["rt"]), errors="coerce"),
                "pmra": pd.to_numeric(df["pmRA"], errors="coerce"),
                "s_pmra": pd.to_numeric(df["s_pmRA"], errors="coerce").fillna(1.0),
                "pmdec": pd.to_numeric(df["pmDE"], errors="coerce"),
                "s_pmdec": pd.to_numeric(df["s_pmDE"], errors="coerce").fillna(1.0),
                "plx": pd.to_numeric(df["Plx"], errors="coerce"),
                "s_plx": pd.to_numeric(df["s_Plx"], errors="coerce").fillna(0.1),
            })
            frames.append(sub)
    p_cg = os.path.join(CAT_DIR, "cg20_clusters.tsv")
    if os.path.exists(p_cg):
        df = pd.read_csv(p_cg, sep="\t", low_memory=False)
        sub = pd.DataFrame({
            "catalog": "CG20",
            "cluster_name": df["Cluster"].astype(str).str.strip(),
            "type": "o",
            "ra": pd.to_numeric(df["RA_ICRS"], errors="coerce"),
            "dec": pd.to_numeric(df["DE_ICRS"], errors="coerce"),
            "r50_deg": pd.to_numeric(df["r50"], errors="coerce"),
            "rt_deg": pd.to_numeric(df["r50"], errors="coerce") * 3.0,
            "pmra": pd.to_numeric(df["pmRA*"], errors="coerce"),
            "s_pmra": pd.to_numeric(df["e_pmRA*"], errors="coerce").fillna(1.0),
            "pmdec": pd.to_numeric(df["pmDE"], errors="coerce"),
            "s_pmdec": pd.to_numeric(df["e_pmDE"], errors="coerce").fillna(1.0),
            "plx": pd.to_numeric(df["plx"], errors="coerce"),
            "s_plx": pd.to_numeric(df["e_plx"], errors="coerce").fillna(0.1),
        })
        frames.append(sub)
    out = pd.concat(frames, ignore_index=True).dropna(subset=["ra", "dec", "plx", "pmra", "pmdec"])
    out["search_rad_deg"] = np.maximum(np.maximum(out["rt_deg"].fillna(0.5), out["r50_deg"].fillna(0.3) * 3.0), 0.5).clip(upper=10.0)
    return out


def match_open_cluster(ra: float, dec: float, plx: float, plx_err: float, pmra: float, pmdec: float, cl_df: pd.DataFrame):
    """Return matching cluster dict if (ra, dec, plx, pm) lies inside a known HR23/HR24/CG20 cluster."""
    sep_deg = ang_sep_vec_arcsec(ra, dec, cl_df["ra"].to_numpy(), cl_df["dec"].to_numpy()) / 3600.0
    m_pos = sep_deg <= cl_df["search_rad_deg"].to_numpy()
    if not np.any(m_pos):
        return None
    sub = cl_df[m_pos].copy()
    sub["sep_deg"] = sep_deg[m_pos]
    dplx = np.abs(sub["plx"].to_numpy() - plx)
    plx_tol = np.maximum(0.4, 3.0 * np.hypot(sub["s_plx"].to_numpy(), max(plx_err, 0.05)) + 0.1 * plx)
    dpm = np.hypot(sub["pmra"].to_numpy() - pmra, sub["pmdec"].to_numpy() - pmdec)
    pm_tol = np.maximum(4.0, 3.5 * np.hypot(sub["s_pmra"].to_numpy(), sub["s_pmdec"].to_numpy()))
    hit = sub[(dplx <= plx_tol) & (dpm <= pm_tol)]
    if hit.empty:
        return None
    best = hit.sort_values("sep_deg").iloc[0]
    return {
        "cluster_name": best["cluster_name"],
        "catalog": best["catalog"],
        "type": best["type"],
        "sep_deg": float(best["sep_deg"]),
        "r50_deg": float(best["r50_deg"]),
        "rt_deg": float(best["rt_deg"]),
        "cl_plx": float(best["plx"]),
        "cl_pmra": float(best["pmra"]),
        "cl_pmdec": float(best["pmdec"]),
    }


def load_mamajek():
    """Load Mamajek MS table for M_G -> Mass and (BP-RP) -> Mass interpolation."""
    df = pd.read_csv(os.path.join(CAT_DIR, "mamajek_ms_clean.csv"))
    df = df.dropna(subset=["M_G", "Msun"]).sort_values("M_G")
    return df


def estimate_ms_mass(mg_abs: float, mamajek_df: pd.DataFrame) -> float:
    """Interpolate MS stellar mass from absolute Gaia G magnitude M_G."""
    if not np.isfinite(mg_abs):
        return np.nan
    mg_arr = mamajek_df["M_G"].to_numpy()
    ms_arr = mamajek_df["Msun"].to_numpy()
    return float(np.interp(mg_abs, mg_arr, ms_arr))


def is_wd_locus(mg_abs: float, bprp: float) -> bool:
    """Conservative Gaia CMD white dwarf cooling sequence locus."""
    if not (np.isfinite(mg_abs) and np.isfinite(bprp)):
        return False
    return (mg_abs > 9.5) and (bprp < 1.2) and (mg_abs > 3.0 * bprp + 7.5)


def mardling_aarseth_crit(q_out: float, e_out: float, phi_deg: float = 0.0) -> float:
    """Mardling & Aarseth (2001) critical R_p,out / a_in ratio for dynamical stability."""
    e_c = min(max(e_out, 0.0), 0.99)
    return 2.8 * ((1.0 + q_out) * (1.0 + e_c) / math.sqrt(1.0 - e_c)) ** 0.4 * (1.0 - 0.3 * math.radians(phi_deg) / math.pi)


def load_skydex_ids() -> dict[int, set[str]]:
    """Load Skydex finding Gaia IDs from the bundled catalogs/skydex_findings_ids.json index."""
    import json
    cache = os.path.join(CAT_DIR, "skydex_findings_ids.json")
    if os.path.exists(cache):
        data = json.load(open(cache))
        return {int(k): set(v) for k, v in data.get("ids", {}).items()}
    return {}
