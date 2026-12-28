# The Risk of Automation for Jobs in OECD Countries (Arntz, Gregory and Zierahn, 2016): code written from the paper

The report of this improvement is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md). Where to get the inputs: `../README.md` and
`inputs/SOURCES.tsv`.

- `code/model.py`: inputs, the variables of Table 3, the fractional probit with the EM weights.
- `code/run_all.py`: the four models on the US, the shares of the 21 countries, sensitivity runs and tests that must miss.
- `code/diagnostic_after_result.py`: the United Kingdom diagnostic, written after the result.
- `test/check.py`: comparison with Tables 3 and 4 of the paper, read from its PDF. `test/clean_run.sh`: run from a clean copy.
- `out/`: our numbers. `log/frozen.txt`: the choices written before the first country result.
