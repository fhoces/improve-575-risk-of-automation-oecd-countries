"""Share of workers at high risk of automation in 21 OECD countries (Arntz, Gregory, Zierahn 2016, OECD working paper 189).
Usage: python3 -I code/run_all.py <inputs folder> [<out folder>]      Needs numpy, pandas, scipy, openpyxl, PyMuPDF.
The choices, their reasons and places in the paper are in log/frozen.txt and out/choices.tsv.
The printed numbers of the paper are never read here: the comparison is test/check.py, run at the end."""
import os, sys, subprocess
for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ[k] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import model as M

# country code of the public-use file, name in the paper, model by the variables its public-use file holds (log/frozen.txt)
COUNTRIES = [("aut", "Austria", "B"), ("bel", "Belgium", "A"), ("can", "Canada", "D"), ("cze", "Czech Republic", "A"),
             ("dnk", "Denmark", "A"), ("est", "Estonia", "A"), ("fin", "Finland", "A"), ("fra", "France", "C"), ("deu", "Germany", "A"),
             ("irl", "Ireland", "B"), ("ita", "Italy", "C"), ("jpn", "Japan", "A"), ("kor", "Korea", "A"), ("nld", "Netherlands", "A"),
             ("nor", "Norway", "A"), ("pol", "Poland", "A"), ("svk", "Slovak Republic", "A"), ("esp", "Spain", "C"), ("swe", "Sweden", "A"),
             ("gbr", "United Kingdom", "A"), ("usa", "United States", "A")]
FILE = lambda c: f"prg{c}p1_2012.csv" if c == "usa" else f"prg{c}p1.csv"


def read(folder, c):
    p = M.need(os.path.join(folder, "piaac", FILE(c)))
    keep = set(M.TASKS + M.OTHER + "GENDER_R AGEG5LFS B_Q01A EDCAT7 D_Q03 D_Q06A D_Q08A D_Q12A D_Q12C D_Q16A YEARLYINCPR F_Q07A F_Q07B G_Q06 F_Q01B ISCO2C ISCO1C SPFWT0 C_D05".split()
               + [f"PV{s}{i}" for s in ("LIT", "NUM", "PSL") for i in range(1, 11)])
    return pd.read_csv(p, low_memory=False, usecols=lambda v: v.upper() in keep)


def fit_all(xus, pairs, **kw):
    fits = {}
    for m in M.DROP:
        cc = M.complete(xus, m); X, _ = M.design(cc, m)
        fits[m] = M.em(X, cc.isco.astype(int).values, pairs, cc.w.values, **kw); fits[m]["n"] = len(cc)
    return fits


def country_table(data, fits, model_of=None, isco_filter=False):
    rows = []
    for c, name, m in COUNTRIES:
        m = model_of(c, m) if model_of else m
        x = data[c] if c != "usa" else data["usa_est"]
        if isco_filter and c != "usa" and x.isco.between(11, 96).any():
            x = x[x.isco.between(11, 96)]
        cc = M.complete(x, m if c != "usa" else "A"); p = M.predict(cc, m if c != "usa" else "A", fits[m if c != "usa" else "A"])
        hi = p >= M.CUT
        rows.append(dict(code=c, country=name, model=m if c != "usa" else "A", n=len(cc), share=100 * hi.mean(),
                         share_weighted=100 * np.average(hi, weights=cc.w), mean=100 * p.mean(), median=100 * np.median(p)))
    return pd.DataFrame(rows)


def main():
    inp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
    os.makedirs(out, exist_ok=True)
    fo = M.frey_osborne(os.path.join(inp, "frey_osborne_2013.pdf")); cw = M.crosswalk(os.path.join(inp, "isco_soc_crosswalk.xlsx"))
    pairs = {i: g.p.values for i, g in cw.merge(fo, on="soc").groupby("i2")}
    raw = {c: read(inp, c) for c, _, _ in COUNTRIES}
    data = {c: M.variables(raw[c], us=False) for c, _, _ in COUNTRIES if c != "usa"}
    xus = M.variables(raw["usa"], us=True); data["usa_est"] = M.complete(xus, "A")
    L = []; say = lambda s: (L.append(s), print(s, flush=True))
    say(f"US sample: {len(xus)} employed with a 2-digit occupation; complete cases, Model A: {len(data['usa_est'])}")

    fits = fit_all(xus, pairs)
    for m, f in fits.items():
        say(f"Model {m}: {f['n']} US workers, {len(f['b'])} coefficients, {f['it']} rounds")
    _, names = M.design(data["usa_est"], "A")
    pd.DataFrame(dict(variable=names, coef=fits["A"]["b"])).to_csv(f"{out}/coefficients_model_A.tsv", sep="\t", index=False, float_format="%.4f")

    T = country_table(data, fits); T.to_csv(f"{out}/countries.tsv", sep="\t", index=False, float_format="%.2f")
    say(T.round(2).to_string(index=False))
    runs = [("frozen: mean of 21 country shares", T.share.mean())]
    say(f"MAIN: mean of the 21 country shares {T.share.mean():.2f} percent")

    runs += [("S1 weighted within country", T.share_weighted.mean()),
             ("S2 US occupation filter where the file has ISCO2C", country_table(data, fits, isco_filter=True).share.mean()),
             ("S3 Ireland left out (20 countries)", T[T.code != "irl"].share.mean()),
             ("S4 every country on Model D (Spain, France, Italy on C)", country_table(data, fits, model_of=lambda c, m: "C" if m == "C" else "D").share.mean())]
    z = fo.assign(p=np.random.default_rng(575).permutation(fo.p.values)); shuf = {i: g.p.values for i, g in cw.merge(z, on="soc").groupby("i2")}
    runs.append(("T1 test: probabilities shuffled", country_table(data, fit_all(xus, shuf)).share.mean()))
    runs.append(("T2 test: logit, predicted probability in the weights", country_table(data, fit_all(xus, pairs, link="logit", rule="prob")).share.mean()))
    d3 = dict(data); d3.update({c: M.variables(raw[c], us=False, swap_edu=True) for c, _, _ in COUNTRIES if c != "usa"})
    runs.append(("T3 test: education reversed outside the US", country_table(d3, fits).share.mean()))
    R = pd.DataFrame(runs, columns=["run", "mean_share"]); R.to_csv(f"{out}/runs.tsv", sep="\t", index=False, float_format="%.2f")
    say(R.round(2).to_string(index=False))
    open(f"{out}/run_log.txt", "w").write("\n".join(L) + "\n")
    subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "test", "check.py"), inp, out], check=True)


main()
