"""DIAGNOSTIC WRITTEN AFTER THE RESULT WAS KNOWN (not part of the frozen run). The United Kingdom misses (19.6 against 10).
Its public-use file codes a coarsened top category of education (B_Q01A = 16, EDCAT7 = 8, "bachelor degree or higher") and of
the education the job requires (D_Q12A = 15, YRSGET = 16), which the frozen recode, taken from the US work, reads as missing.
Here both codes are read as high (ISCED 5A or 6) and the UK and France (13 workers with code 16) are predicted again.
Usage: python3 -I code/diagnostic_after_result.py <inputs folder> <out folder>"""
import os, sys
sys.argv = sys.argv[:3]
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
src = open(os.path.join(here, "run_all.py")).read(); assert src.endswith("\nmain()\n"); g = {"__file__": os.path.join(here, "run_all.py")}
exec(compile(src[:-7], "run_all", "exec"), g)
import numpy as np, pandas as pd
M = g["M"]; inp, out = sys.argv[1], sys.argv[2]
fo = M.frey_osborne(os.path.join(inp, "frey_osborne_2013.pdf")); cw = M.crosswalk(os.path.join(inp, "isco_soc_crosswalk.xlsx"))
pairs = {i: k.p.values for i, k in cw.merge(fo, on="soc").groupby("i2")}
raw = {c: g["read"](inp, c) for c, _, _ in g["COUNTRIES"]}
xus = M.variables(raw["usa"], us=True); fits = g["fit_all"](xus, pairs)
def fix(d):
    d = d.copy(); d.columns = d.columns.str.upper()
    b = pd.to_numeric(d.B_Q01A, errors="coerce"); d["B_Q01A"] = b.where(b != 16, 13)
    q = pd.to_numeric(d.D_Q12A, errors="coerce"); d["D_Q12A"] = q.where(q != 15, 13); return d
data = {c: M.variables(fix(raw[c]), us=False) for c, _, _ in g["COUNTRIES"] if c != "usa"}; data["usa_est"] = M.complete(xus, "A")
T = g["country_table"](data, fits); T.to_csv(f"{out}/diagnostic_countries.tsv", sep="\t", index=False, float_format="%.2f")
L = [f"DIAGNOSTIC after the result, top codes read as high: {r.country} n {r.n}, share {r.share:.2f}, mean {r['mean']:.1f}, median {r['median']:.1f}"
     for _, r in T[T.code.isin(["gbr", "fra"])].iterrows()]
L.append(f"DIAGNOSTIC mean of 21 country shares with this reading: {T.share.mean():.2f}; weighted within country {T.share_weighted.mean():.2f}")
open(f"{out}/diagnostic.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
