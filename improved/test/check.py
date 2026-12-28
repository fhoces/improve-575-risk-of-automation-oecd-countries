"""Compare our outputs with the paper's printed Table 4 and Table 3, read from the paper's PDF. Writes out/checks.txt.
Usage: python3 -I test/check.py <inputs folder> <out folder>
Main rule (log/frozen.txt): the mean of our 21 country shares rounds to the printed 9."""
import os, re, sys
import numpy as np, pandas as pd, fitz

inp, out = sys.argv[1], sys.argv[2]
text = "\n".join(p.get_text() for p in fitz.open(os.path.join(inp, "oecd_wp189.pdf")))
t = text[text.index("Automatibility by OECD Countries"):]; t = t[:t.index("Share of People with High Automatibility by Education")]
P = pd.DataFrame(re.findall(r"\n([A-Z][A-Za-z .]+?)\s*\n(\d+)%\s*\n(\d+)%\s*\n(\d+)%", t), columns=["country", "share", "mean", "median"])
P[["share", "mean", "median"]] = P[["share", "mean", "median"]].astype(int)
if len(P) != 21: sys.exit(f"STOP: Table 4 read with {len(P)} rows")
T = pd.read_csv(f"{out}/countries.tsv", sep="\t").merge(P, on="country", suffixes=("", "_paper"), how="outer", indicator=True)
if (T._merge != "both").any(): sys.exit("STOP: country names differ: " + ", ".join(T.country[T._merge != "both"]))
ok = lambda b: "PASSED" if b else "FAILED"
L = []
m, mp = T.share.mean(), P.share.mean()
L.append(f"MAIN mean of 21 country shares: ours {m:.2f}, paper 9 (abstract; mean of the printed Table 4 shares {mp:.2f}): {ok(round(m) == 9)}")
for k in ("share", "mean", "median"):
    r = (T[k].round() == T[f"{k}_paper"]); w = (T[k] - T[f"{k}_paper"]).abs() <= 1
    L.append(f"Table 4 {k}: rounds to the printed integer in {r.sum()} of 21; within one point in {w.sum()} of 21; mean gap {(T[k]-T[f'{k}_paper']).abs().mean():.2f} points")
L.append(f"correlation of country shares, ours and printed: {np.corrcoef(T.share, T.share_paper)[0,1]:.3f}")
s = T.sort_values("share"); L.append(f"lowest two ours: {', '.join(s.country[:2])} (paper text: Korea, Estonia); highest two ours: {', '.join(s.country[-2:][::-1])} (paper text: Germany, Austria)")
for _, r in T.iterrows():
    yn = lambda k: "yes" if round(r[k]) == r[f"{k}_paper"] else "NO"            # ours and whether it rounds to the printed value (no row-by-row copy of Table 4)
    L.append(f"  {r.country:16s} model {r.model} n {r.n:5d}  share {r.share:5.2f} {yn('share')}  mean {r['mean']:5.1f} {yn('mean')}  median {r['median']:5.1f} {yn('median')}  weighted share {r.share_weighted:5.2f}")
# Table 3, Model A coefficients (the constant is printed last)
t3 = text[text.index("Determinants of job automatib"):]; t3 = t3[:t3.index("In the main text, the reference model")]
r3 = re.findall(r"\n(-?\d+\.\d{3})\s*\n(\d+\.\d{3})\s*\n(\d+\.\d{3})", t3); r3 = [(float(a), float(b)) for a, b, _ in r3]; r3 = np.array(r3[-1:] + r3[:-1])
c = pd.read_csv(f"{out}/coefficients_model_A.tsv", sep="\t")
if len(c) != len(r3): sys.exit("STOP: Table 3 rows differ")
near = (c.coef - r3[:, 0]).abs() <= np.maximum(r3[:, 1], .0005)
L.append(f"Table 3, Model A on the US: {near.sum()} of {len(c)} coefficients within one printed standard error")
R = pd.read_csv(f"{out}/runs.tsv", sep="\t")
for _, r in R.iterrows():
    tag = f" must miss 9: {ok(round(r.mean_share) != 9)}" if r.run.startswith("T") else ""
    L.append(f"{r.run}: {r.mean_share:.2f}{tag}")
open(f"{out}/checks.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
