"""Shared pieces: reading the inputs, the variables of Table 3, the fractional probit with the EM weights.
Taken from the census project's code for the companion study "Revisiting the risk of automation" (improvement of
study 394: its run_all.py for the inputs and variables, its after_the_miss.py for the EM), with two changes for the
other countries: education from EDCAT7 where the public-use file has no B_Q01A, and no occupation filter outside the US."""
import os, re, sys
import numpy as np, pandas as pd, fitz
from scipy.stats import norm

CUT = 0.70
TASKS = ("F_Q02A F_Q02B F_Q02C F_Q02D F_Q02E F_Q03A F_Q03B F_Q03C F_Q04A F_Q04B F_Q05A F_Q05B F_Q06B F_Q06C G_Q01A G_Q01D "
         "G_Q01E G_Q01F G_Q02B G_Q02D G_Q03C G_Q03H G_Q05C G_Q05G G_Q05H").split()
OTHER = "G_Q01B G_Q01C G_Q01G G_Q01H G_Q02A G_Q02C G_Q03B G_Q03D G_Q03F G_Q03G G_Q05A G_Q05D G_Q05E G_Q05F".split()
SCALE = {1: 0.0, 2: 1 / 30, 3: 1 / 7, 4: 4 / 7, 5: 1.0}
GROUPS = dict(age=list(range(2, 11)), edu=[2, 3], firm=[2, 3])          # dummies; the lowest group is the base
ORDER = ["gender", "age", "edu", "lit", "num", "psl", "sector", "firm", "resp", "ereq", "exp", "pay", "inc", "nochal", "train",
         "lev", "coop"] + TASKS                                           # the rows of Table 3 of the paper
DROP = dict(A=[], B=["pay"], C=["psl"], D=["pay", "ereq"], E=["inc"])    # par. 60 of the paper; E is ours (no income in a file)
LINKS = dict(logit=(lambda e: 1 / (1 + np.exp(-e)), lambda e: np.exp(-e) / (1 + np.exp(-e)) ** 2), probit=(norm.cdf, norm.pdf))


def order(model):
    return [v for v in ORDER if v not in DROP[model]]


def pdf_text(path):
    return "\n".join(p.get_text() for p in fitz.open(path))


def need(path):
    if not os.path.exists(path):
        sys.exit("STOP, input missing: " + os.path.basename(path))
    return path


def frey_osborne(path):
    t = pdf_text(need(path)); t = t[t.index("Computerisable"):]
    fo = pd.DataFrame(re.findall(r"(?m)^\s*(\d{1,3})\.\s+(0?\.?\d*\.?\d*)\s+(?:[01]\s+)?(\d\d-\d{4})", t), columns=["rank", "p", "soc"])
    fo["p"] = fo.p.astype(float); fo["rank"] = fo["rank"].astype(int)
    if list(fo["rank"]) != list(range(1, 703)) or fo.soc.duplicated().any() or not fo.p.is_monotonic_increasing:
        sys.exit("STOP: the printed list of 702 probabilities was not read completely")
    return fo


def crosswalk(path):
    c = pd.read_excel(need(path), dtype=str)
    return pd.DataFrame(dict(soc=c["occ_code"].str.strip(), i2=c["ISCO-08 Code"].str.strip().str[:2].astype(int)))


def variables(d, us, swap_edu=False):
    """One row a worker. us=True: the US sample of par. 24 (employed, 2-digit ISCO 11 to 96).
    us=False: employed, armed forces out where known (ISCO1C = 0), no occupation filter."""
    d = d.copy(); d.columns = d.columns.str.upper()
    n = lambda v: pd.to_numeric(d[v], errors="coerce") if v in d else pd.Series(np.nan, index=d.index)
    f = lambda q, cond: pd.Series(np.where(q.isna(), np.nan, cond), index=q.index, dtype=float)
    x = pd.DataFrame(index=d.index)
    x["gender"] = n("GENDER_R") - 1; x["age"] = n("AGEG5LFS")
    if n("B_Q01A").notna().any():
        b = n("B_Q01A"); x["edu"] = np.select([b <= 4, b <= 11, b <= 14], [1, 2, 3], np.nan)
    else:
        x["edu"] = n("EDCAT7").map({1: 1, 2: 1, 3: 2, 4: 2, 5: 2, 6: 3, 7: 3})
    if swap_edu:
        x["edu"] = x["edu"].map({1: 3, 2: 2, 3: 1})
    for k, p in dict(lit="LIT", num="NUM", psl="PSL").items():
        x[k] = pd.concat([n(f"PV{p}{i}") for i in range(1, 11)], axis=1).mean(axis=1, skipna=False)
    x["sector"] = f(n("D_Q03"), n("D_Q03") > 1); x["firm"] = n("D_Q06A").map({1: 1, 2: 2, 3: 2, 4: 2, 5: 3})
    x["resp"] = n("D_Q08A") - 1
    q = n("D_Q12A"); q = q.where(q != 15); x["ereq"] = f(q, q >= 11)
    x["exp"] = f(n("D_Q12C"), n("D_Q12C") >= 5); x["pay"] = f(n("D_Q16A"), n("D_Q16A").isin([5, 6]))
    x["inc"] = f(n("YEARLYINCPR"), n("YEARLYINCPR") >= 5)
    x["nochal"] = n("F_Q07A") - 1; x["train"] = n("F_Q07B") - 1; x["lev"] = f(n("G_Q06"), n("G_Q06") > 1); x["coop"] = n("F_Q01B")
    h = pd.concat([n(v).map(SCALE).rename(v) for v in TASKS + OTHER], axis=1)
    x[TASKS] = h[TASKS].div(h.sum(axis=1).replace(0, np.nan), axis=0)
    x["isco"] = n("ISCO2C"); x["w"] = n("SPFWT0")
    emp = n("C_D05") == 1
    keep = emp & x.isco.between(11, 96) if us else emp & (n("ISCO1C") != 0)
    return x[keep]


def complete(x, model):
    return x.dropna(subset=order(model) + ["w"])


def design(x, model):
    cols = [np.ones(len(x))]
    names = ["constant"]
    for v in order(model):
        if v in GROUPS:
            for g in GROUPS[v]:
                cols.append((x[v].values == g).astype(float)); names.append(f"{v}{g}")
        else:
            cols.append(x[v].values.astype(float)); names.append(v)
    return np.column_stack(cols), names


def em(X, xi, pairs, sw, link="probit", rule="index", tol=1e-8):
    """Fractional GLM fitted in rounds; the weight of a duplicate line is the normal density of (prediction - y), divided by
    the worker's sum (footnote 3 of the paper). rule='index': the linear index enters; rule='prob': the predicted probability."""
    J = np.array([len(pairs[i]) for i in xi]); idx = np.repeat(np.arange(len(xi)), J); y = np.concatenate([pairs[i] for i in xi])
    F, f = LINKS[link]; k = np.abs(X).max(axis=0); Z = X / k; b = np.zeros(X.shape[1]); w = 1 / J[idx]
    for it in range(1, 501):
        t = np.bincount(idx, w * y)
        for _ in range(200):
            e = Z @ b; m = np.clip(F(e), 1e-12, 1 - 1e-12); d = f(e); v = m * (1 - m)
            s = np.linalg.solve(Z.T @ (Z * (sw * d * d / v)[:, None]), Z.T @ (sw * d * (t - m) / v)); b = b + s
            if np.abs(s).max() < 1e-10: break
        else: sys.exit("STOP: the model did not converge")
        e = Z @ b; pr = e[idx] if rule == "index" else F(e)[idx]
        q = -.5 * (pr - y) ** 2; q = q - np.maximum.reduceat(q, np.r_[0, np.cumsum(J)[:-1]])[idx]
        q = np.exp(q); nw = q / np.bincount(idx, q)[idx]; c = np.abs(nw - w).max(); w = nw
        if c < tol: return dict(b=b / k, F=F, it=it)
    sys.exit("STOP: the weights did not converge")


def predict(x, model, fit):
    return fit["F"](design(x, model)[0] @ fit["b"])
