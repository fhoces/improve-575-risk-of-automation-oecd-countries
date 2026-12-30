# Improvement report: share of jobs at high risk of automation in 21 OECD countries

| | |
|---|---|
| Study | The Risk of Automation for Jobs in OECD Countries: A Comparative Analysis |
| Authors | Melanie Arntz, Terry Gregory and Ulrich Zierahn, 2016 |
| Version used | OECD Social, Employment and Migration Working Paper 189, https://doi.org/10.1787/5jlz9h56dvq7-en |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 5 of 6: code written by the census project runs from the public survey files and the printed Frey-Osborne probabilities; the frozen mean matches under the 10 percent match rule (notes of 29 and 30 December 2026 below); marks "our code", "model form chosen with Table 3 of this paper in view" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5 (search, code, checks, report), under the census project's improvement protocol |
| Cost | 5.19 dollars at API list prices: 2.58 for the searches, the code and its checks and 2.61 for the second check and this repository |

## Note of 29 December 2026: the level under the full match rule

On 29 December 2026 the project lead ruled that every improvement is scored by the full match rule of the census project: within
4 percent of the printed number in the same direction, and, when the printed number has one or two digits, it must also round to the
printed digits. A number that rounds to the printed one but lies outside the 4 percent band is a miss. The frozen result, 9.41 percent
against the printed 9, rounds to 9 but is 4.6 percent above it, so on its own it is now a miss.

The level stays at 5 under another ruling of the project lead (25 December 2026): a form found after a miss that gives the printed main
numbers raises the level from 4 to 5, with the mark "form chosen after the miss". Here that form is the frozen chain with the two top
codes of the United Kingdom's public file read as the highest category of education (the diagnostic of section 4, from
`improved/code/diagnostic_after_result.py`, confirmed by the second check). It gives a mean of 8.96 percent over the 21 countries,
0.4 percent from the printed 9 and rounding to it, and 10.14 percent for the United Kingdom against the printed 10. The frozen result
stays on record as a miss.

## 1. Summary
The authors published no code and no data. This repository adds code that goes from the public files of the OECD Survey of Adult Skills (PIAAC, first round) and the printed Frey-Osborne probabilities to the share of workers at high risk of automation in each of the 21 countries. The mean of the 21 shares is 9.41 percent, which rounds to the 9 percent of the abstract, and 20 of the 21 country shares round to the integer printed in Table 4. The one miss is the United Kingdom, at 19.6 percent against the printed 10, and it stays the result. A diagnostic written after the result found the cause: two coarsened education codes in the UK public file, which the recode fixed beforehand reads as missing. Read as the top category, they give 10.14 percent.

## 2. What the authors published
- The paper (OECD working paper) with its method, the coefficients of the US model (Table 3) and the results by country (Table 4). No code, no data, no list of the files used.
- Searched on 18 November 2026 (census intake): the publisher's page (refused the script), Zenodo, OSF, Harvard Dataverse, GitHub, Crossref and the web. Nothing.
- Searched on 28 December 2026: GitHub (two searches by title and by the authors' names) and DataCite. Nothing.
- The census earlier improved the authors' companion article, "Revisiting the risk of automation" (2017), for the United States only. That work supplied the code for the variables and the model, and three inputs. It is named wherever it is used.

## 3. What was improved
- `code/model.py` reads the inputs, builds the variables of Table 3 and fits the authors' model: a fractional probit of the printed Frey-Osborne probabilities on the US workers' tasks and traits. Each worker carries every probability of his or her 2-digit occupation, and the lines are weighed in rounds (the EM algorithm of paragraph 23 and footnote 3). It is taken from the census work on the companion article, with two changes: education from a derived variable where a country's file lacks the detailed one, and no occupation filter outside the US.
- `code/run_all.py` fits the four models of the paper on the US (A, and B, C, D without the variables some files lack), applies the US coefficients to the workers of each country, and gives the share with a predicted risk of at least 70 percent, the mean and the median. It also runs four sensitivity runs and three tests that must miss.
- `test/check.py` compares the outputs with Table 3 and Table 4, read from the paper's PDF. The printed numbers never enter `code/`.
- `code/diagnostic_after_result.py` was written after the result, to explain the miss of the United Kingdom.

## 4. How it was checked
All choices were written down before any country outside the US was computed, with two dated additions (below).

| Check | Ours | Study | Result |
|---|---|---|---|
| Mean of the 21 country shares at high risk | 9.41 percent | 9 percent (abstract; the printed shares average 8.95) | matches (rounds to 9) |
| Country shares, Table 4 | 20 of 21 round to the printed integer | | United Kingdom 19.6 against 10 |
| Mean risk by country, Table 4 | 18 of 21 round to the printed integer, 20 within one point | | |
| Median risk by country, Table 4 | 16 of 21 round to the printed integer, 20 within one point | | |
| Lowest two countries | Korea, Estonia | Korea, Estonia (paragraph 29) | agrees |
| Highest two countries | United Kingdom, Austria | Germany and Austria, 12 (paragraph 29) | Germany 12.0 and Spain 11.8 follow the United Kingdom |
| US coefficients, Table 3 | 53 of 53 within one printed standard error | | agrees |

- Tests that had to miss, and did: probabilities shuffled across occupations give 0.51 percent. The first form of the companion work (logit, predicted probability in the weights) gives 12.92. Education reversed outside the US gives 8.39; this one misses by little, so it is a weak test.
- Sensitivity: survey weights within each country 9.78 (it would round to 10, and it fits single countries less well, for example Poland 5.6 and Italy 12.0 against 7 and 10); the US occupation filter where a file allows it 9.42; Ireland left out 9.47; Model D for every country that has problem-solving scores 9.03.
- Diagnostic after the result: the UK public file codes "bachelor degree or higher" as B_Q01A = 16 and the matching job requirement as D_Q12A = 15. The frozen recode, taken from the US work, read both as missing, which kept mostly less educated workers. Read as high, the United Kingdom gives 10.14, mean 38.6 and median 37.3 (printed 10, 39 and 37), and the mean of the 21 shares becomes 8.96. Thirteen French workers carry the same code; France moves from 8.85 to 8.87.
- The outputs were the same from a clean copy, and a missing input stops the run.
- Second check, by another agent that wrote its own estimation from the frozen note before reading this code: the same 21 country shares to two decimals, mean 9.41, and the same UK diagnostic, 10.14.
- The main rule alone is weak. A planted error in the education recode (low education up to code 7) still gives 8.50, which rounds to 9, but only 9 of 21 country shares then round to Table 4, and 42 of 53 coefficients of Table 3. Education reversed gives 4 of 21. The count of countries is the stronger test.
- Without the survey weight in the US fit, the mean is 8.29 and misses. The ready-made weights of the survey file carry the match.
- Two dated additions to the frozen note: Ireland's file lacks the payment scheme, not income, so Ireland takes the paper's Model B (found before any country result); and one sensitivity run had to be redefined because Model D needs problem-solving scores (after the main number, sensitivity only).

## 5. What it does not do
- The form of the model (probit, and the linear index in the weights) is not stated in the paper. It was chosen in the census work on the companion article, after a miss there, because it returns all the coefficients of Table 3 of this paper. The US row was known before this work began; the other 20 countries were not.
- It does not rebuild the decomposition of Table 1, the results by education and income (Tables 5 and 6), or the figures.
- It uses the public files. The authors may have used fuller files: the model each country takes here follows from what its public file holds, and the paper names the model only for Canada.
- It does not judge the Frey-Osborne probabilities.

## 6. Choices the paper does not state
`out/choices.tsv` lists all of them. Those that matter most:
- The share within a country is a plain share of the sample. With survey weights the mean is 9.78.
- The 21 countries are averaged with equal weight.
- Countries outside the US keep every employed worker with complete answers, with no occupation filter: four files have no 2-digit occupation.
- The model by country: Austria and Ireland on B (no payment scheme), France, Italy and Spain on C (no problem-solving scores), Canada on D, the others on A.
- Canada and Estonia take education from the derived variable EDCAT7, which agrees with the detailed variable for every worker in every other country. In the United Kingdom both leave the coarsened top code unread, so this agreement could not reveal the UK miss.

## 7. How to get the data
The repository holds no data. `inputs/SOURCES.tsv` gives each address, date and checksum.
- PIAAC first round, public-use files of the 21 countries: OECD, direct download, no sign-in.
- Frey and Osborne (2013), appendix table: Oxford Martin School, direct download.
- Crosswalk from ISCO-08 to SOC 2010: US Bureau of Labor Statistics (the site refuses scripts; a person can download it). The copy used is the one in the public replication package of "Measuring the occupational impact of AI" (Tolan and others), as in the companion work.
- OECD working paper 189: OECD. Used for the checks only.

## 8. How to run it
Python 3.11 with numpy 1.26, pandas 2.2, scipy 1.13, openpyxl 3.1 and PyMuPDF 1.27. From the folder `improved/`, with the files of section 7 in `inputs/` (the survey files in `inputs/piaac/`):

    python3 -I code/run_all.py inputs out
    python3 -I code/diagnostic_after_result.py inputs out
    sh test/clean_run.sh inputs

The first takes under a minute. It ends by running `test/check.py`, which needs the paper's PDF as `inputs/oecd_wp189.pdf`.

## 9. Files
There is no folder with files of the authors.

- `code/`: the model, the run and the diagnostic.
- `test/`: the comparison with the paper and the run from a clean copy.
- `out/`: our shares, means and medians by country, the runs, the coefficients, the checks and the choices.
- `log/frozen.txt`: the choices written before the first country result, with dated additions.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change. The frozen mean, 9.41 percent, is 4.6 percent above the printed 9, so under this rule it matches on its own; the frozen share of the United Kingdom, 19.6 against 10, still misses. The form found after the miss gives 8.96 percent and 10.14 for the United Kingdom, as before.

## Note of 30 December 2026: the mark "form chosen after the miss" dropped

On 30 December 2026 the project lead dropped the mark "form chosen after the miss" for this study. Under the match rule in force since 29 December 2026 (within 10 percent of the printed number, same direction) the form fixed before the run matches on its own: a mean of 9.41 percent against the printed 9, 4.6 percent above, with 20 of the 21 country shares within 10 percent of Table 4 (the United Kingdom, 19.6 against 10, misses). The level rests on that form. The reading of two education codes of the United Kingdom's file found after the result (mean 8.96, United Kingdom 10.14) stays on record as a diagnostic. The level, 5 of 6, does not change.
