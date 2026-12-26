# Deep learning for incomplete tabular data

## Reproduce the publication trends

The [December 2026 snapshot](scopus_2026/) contains the inputs used for [Figure 1](scopus_2026/figures/Figure_1_2026.pdf) and [Figure 3](scopus_2026/figures/Figure_3_2026.pdf). The searches cover publication years 2000–2026. Counts for 2026 are provisional.

- [Ten Scopus queries](scopus_2026/Scopus_2026_queries.txt) and [individual Year exports](scopus_2026/year_exports/)
- [Combined annual counts](scopus_2026/annual_counts.csv) and [counting rules](scopus_2026/README.md)
- [Verification script](scopus_2026/verify_counts.py) and [plotting script](scopus_2026/plot_scopus_2026.py)

Run from the repository root. The first command uses only the Python standard library. Plotting also requires NumPy and Matplotlib. Choose a fresh output directory.

```sh
python -B scopus_2026/verify_counts.py
python -B scopus_2026/plot_scopus_2026.py --exports scopus_2026/year_exports --out reproduced_figures
```

The original `data/` folder, notebooks and top-level plots document earlier work. Use `scopus_2026/` for the current publication trends.

## Find the datasets and metrics used in published evaluations

- [Tabular evaluations](evaluation_data/tabular_evaluations.csv) lists 24 method entries from Tables 3–5. Read the evaluation title alongside the study title to identify a later benchmark of an existing method.
- [Broader study inventory](evaluation_data/study_inventory.csv) lists 81 entries from the supplementary method tables, including time series, images and related tasks. The evidence column uses T for a direct tabular evaluation in the original study and L for a tabular evaluation in a later study. An empty field means the inventory makes neither attribution.

The two files overlap. They index published experiments and provide examples of datasets and evaluation measures. Some methods report results on the same data. In particular, KnewImp and NewImp share results in the broader inventory and appear as one entry in the tabular comparison. A dash indicates an unspecified or inapplicable field. The datasets and individual experimental runs remain with the cited studies.
