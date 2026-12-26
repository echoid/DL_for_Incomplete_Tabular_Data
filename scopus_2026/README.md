# Scopus keyword trends for incomplete data

[Figure 1](figures/Figure_1_2026.pdf) compares learning-related keyword groups. [Figure 3](figures/Figure_3_2026.pdf) tracks explicit mentions of missingness mechanisms. The plots describe indexed vocabulary across disciplines. A match alone cannot establish the use of a method, the type of data, or the mechanism that generated missing values.

## Check the source counts

The [ten Year exports](year_exports/) contain query headers and aggregate counts from the 25 December 2026 searches. The original interface labels are in Chinese. The year/count rows supply the data. The number in the header is not the total number of records.

From this directory, run the following commands to compare every annual cell, including absent years, and redraw the plots from the individual exports.

```sh
python -B verify_counts.py
python -B plot_scopus_2026.py --exports year_exports --out figures_from_exports
```

For Figure 3, summing Q10 over the full window and dividing by the corresponding Q01 total gives 1,861 / 62,452 = 2.98%. This is the share of records matching the full phrases. It does not measure how often models account for missingness.

## Reproduce the figures offline

Run the following command from this directory with Python, NumPy and Matplotlib. The reference environment used Python 3.10.16, NumPy 2.2.3 and Matplotlib 3.10.0.

~~~sh
python -B plot_scopus_2026.py --out my_figures
~~~

The script checks the annual counts and writes vector PDFs and PNG previews to a new folder. Choose a fresh output path for another run. The PDF for each panel excludes its letter so a typesetting system can supply the labels.

## Repeat the searches

The [ten Advanced Search queries](Scopus_2026_queries.txt) correspond to the columns in [annual_counts.csv](annual_counts.csv). The snapshot uses the export date of 25 December 2026. Publication years span 2000 through 2026. Treat 2026 as provisional. A later search can also change earlier counts as indexing evolves.

Run each TITLE-ABS-KEY expression separately in Scopus on the same day. Include all matching records without further subject, language, document type, source or manual screening filters. Export the Year breakdown from Analyze search results. Use the annual rows, ignoring the header count. Name each CSV after the query label, for example Q01_Total.csv. To draw a new snapshot from your own exports, run the following command with a directory containing those ten files.

~~~sh
python -B plot_scopus_2026.py --exports /path/to/exports --out new_snapshot
~~~

The import path expects the same UTF-8 Year export layout as the reference data, including the search expression and two-column year/count rows. The script checks query headers and the years required by each panel. Blank cells in the published CSV indicate years absent from those exports. They are never converted to zeros.

## Counting rules

- **Figure 1a.** Let T, M, D and U denote Q01 (base), Q02 (ML), Q03 (DL) and Q04 (ML or DL) for a given year. The four bands are ML only (U - D), DL only (U - M), both (M + D - U), and neither (T - U). Divide each by T and multiply by 100. For 2025 these four counts are 1109, 959, 710 and 3911 out of 6689.
- **Figure 1b.** Plot M, D and T on a logarithmic vertical axis. The first two series overlap.
- **Figure 1c.** Use five separate searches within the base set, ordered as AE (Q05), diffusion (Q08), GAN (Q06), VAE (Q07) and Others (Q09). All five return annual rows for 2020 through 2026. These groups can overlap and need not be subsets of Q03. Others combines selected flow, masked autoencoder, BERT imputation and Transformer terms. Acronyms such as AE and terms such as diffusion model can have other meanings.
- **Figure 3.** Plot Q01 and Q10 on a logarithmic vertical axis. Q10 requires at least one of three exact phrases in braces. A record matching multiple phrases contributes once. Abbreviations alone and alternate phrasings may be missed. The annual counts sum to 1861 matches among 62452 base records.

The shared files contain annual aggregates only. No record-level exports or credentials are needed to reproduce the published plots.
