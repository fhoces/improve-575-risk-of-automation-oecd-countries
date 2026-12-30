# Improvement of "The Risk of Automation for Jobs in OECD Countries: A Comparative Analysis" (Arntz, Gregory and Zierahn)

OECD Social, Employment and Migration Working Paper 189, 2016.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the
census project from the paper, that goes from the public files of the OECD Survey of Adult Skills to the share of workers at high risk of
automation in each of the 21 countries of the paper. The study scores 5 of 6 on the census scale. Under the match rule in force since 29 December 2026
(within 10 percent of the printed number, same direction), the frozen mean, 9.41 percent, 4.6 percent above the printed 9, matches, and the level rests on it
(since 30 December 2026 without the mark "form chosen after the miss"). Under the earlier rule (4 percent, and rounding to the printed digits)
it was a miss; the same chain with two education codes of the United Kingdom's file read as the top category, found after that result, gives
8.96 (see the notes of 29 and 30 December 2026 in the report). Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1787/5jlz9h56dvq7-en. The authors published no code and no data for it. Section 2 of the report lists
  the places searched.
- **PIAAC round 1 public-use files** (OECD, free, no sign-in): https://webfs.oecd.org/piaac/cy1-puf-data/CSV/, one file per country,
  `prg<country>p1.csv`; for the United States the 2012 file `prgusap1_2012.csv`.
- **Frey and Osborne (2013)**, "The Future of Employment", appendix table of probabilities:
  https://www.oxfordmartin.ox.ac.uk/downloads/academic/The_Future_of_Employment.pdf.
- **ISCO-08 to SOC 2010 crosswalk** (US Bureau of Labor Statistics): https://www.bls.gov/soc/isco_soc_crosswalk.xls. The site refuses
  scripts; a person can download it in a browser.

`improved/inputs/SOURCES.tsv` gives the file names, addresses, dates and checksums of the copies used.

## Running

Python 3 with numpy, pandas, scipy, openpyxl and PyMuPDF. From `improved/`, with the files above in `inputs/` (the survey files in
`inputs/piaac/`, the paper as `inputs/oecd_wp189.pdf`):

    python3 -I code/run_all.py inputs out                  # the 21 country shares, the runs and the checks, under a minute
    python3 -I code/diagnostic_after_result.py inputs out  # the United Kingdom diagnostic, written after the result
    sh test/clean_run.sh inputs                            # the same run from a clean copy, compared with out/
