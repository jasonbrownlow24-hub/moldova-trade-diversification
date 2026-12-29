# Moldova Working Paper V7 — replication and review archive

Run from the archive root with Python 3, pandas, numpy, scipy and matplotlib:
1. `python analyze.py` regenerates the main tables and figures from the archived original NBS extraction and long panel. It independently checks all 60,900 raw value/quantity records against the existing panel. The shift-share results and the order-sensitivity calculations are regenerated in this script. 
2. `python audit_sources.py` checks the independent re-transcriptions in inputs against the analytical tables. The audit CSV records counts and discrepancies.
3. `python prior_diagnostics/Identification_V2/analyze.py` regenerates the earlier forecast and concentration robustness exercises.
4. `python prior_diagnostics/Identification_V3/analyze.py` regenerates the small international triple-difference diagnostic; its original input files and all outputs are retained. 
5. `make_paper.py` documents the manuscript construction. Native Word notes require the original authoring environment's helper; this is not required to reproduce the empirical analysis.

## Data and source provenance

- Primary: National Bureau of Statistics Moldova, Statbank monthly export extraction (2010–16), domestic origin. See original Romanian CSV and the matched long panel. The NBS data provide HS4 only for the focal headings. Dashes in recorded cells are zero, not a rule for missing international data.
- USDA FAS Russian apple/pear/grape import matrices (2010–2016 reports): see `inputs/sources.csv` and prior diagnostic source registers. The two extracts were checked against the cited USDA PDFs: 149 numeric entries and 42 unlisted cells, zero discrepancies. The counts include overlapping entries across extracts. The World Bank and AGROinform checks cover 30 numeric entries, zero discrepancies. This verifies transcription against published sources, not the validity of the underlying national trade statistics.
- External product-specific customs evidence: World Bank, *Rapid Assessment of the Horticulture Industry in Moldova* (March 2015), Table 3, printed pp. 26–27: https://documents1.worldbank.org/curated/en/396621500264036807/pdf/117436-WP-P124627-PUBLIC-RapidAssessmentoftheHorticultureIndurstryinMoldova.pdf#page=28 . Apple/plum calendar-year exports only. Totals are as published; no forced reconciliation to NBS.
- AGROinform, *Analiza internă și externă a sectorului producerii de fructe al Republicii Moldova* (June 2018), pp. 52–53, Figs. 18 and 20: https://madrm.gov.md/sites/default/files/Documente%20atasate%20Advance%20Pagines/Studiu%20Sector%20Pomicol%20RM%20-%20%20APM_FARM%20final.pdf#page=52 . Selected calendar-year apple and plum bilateral values copied from graph labels. These are not independent of NBS and are not a complete monthly HS6 panel.
- Policy sources: IMF CR 14/346 annex I https://www.imf.org/external/pubs/ft/scr/2014/cr14346.pdf#page=26 ; EU Regulation 1383/2014 https://eur-lex.europa.eu/eli/reg/2014/1383/oj ; Moldova Ministry of Economy DCFTA quota note https://old.mded.gov.md/sites/default/files/informative_notes.pdf ; February 2015 reopening Moldpres https://www.moldpres.md/eng/economy/moldovan-agriculture-minister-gives-details-on-resumption-of-apple-exports-to-russia- .
- Literature verified via publisher abstracts and official records: Caselli et al. doi:10.1093/qje/qjz028; Crozet and Hinz doi:10.1093/epolic/eiaa006; Fisman and Wei doi:10.1086/381476; Corsetti, Demir and Javorcik CEPR DP20625 https://cepr.org/publications/dp20625 ; WTO World Trade Report 2021 https://www.wto.org/english/res_e/publications_e/wtr21_e.htm .
- Data-acquisition limitation: historical WITS apple/plum pages for Moldova 2013–2016 could not be retrieved; UN Comtrade documentation confirms the API can query annual/monthly observations but the broad harmonized monthly panel was not obtained. See https://comtrade.un.org/en/api-docs . Future acquisition and comparator screening is required before making any causal claims.

## V7 revision notes

- The concentration paradox opens the abstract and introduction, including the temporary regional-share dip and the reversal of country diversification by late 2016.
- `python belarus_monthly_audit.py` recreates the monthly table, raw-cell verification and leave-one-month-out checks (66 source cells over 33 months). Outputs: `outputs/belarus_monthly_audit.csv` and `outputs/belarus_monthly_summary.csv`. The data are monthly aggregate cells, not individual shipment records.
- The within-route and route-composition shift-share terms have no weighting-robust sign; only the sum is invariant. The full decomposition remains in the outputs.
- The international comparison appendix and the correlation-risk setup were removed from the manuscript; earlier diagnostics are preserved for transparency but are not presented as credible causal estimates.
- Prior Moldova-specific documentation added: Kamil Całus (2014), “Russian Sanctions against Moldova. Minor Effects, Major Potential,” OSW Commentary 152, November 6, p. 3. https://www.osw.waw.pl/en/publikacje/osw-commentary/2014-11-06/russian-sanctions-against-moldova-minor-effects-major . The report attributed the relabeling claim to producers.

## V6 revision notes

- The abstract is shortened, describes how responses differed and what the evidence suggests, and states the 34.4% direct Russia component.
- The exact symmetric shift-share decomposition of unit values reports within-route and route-weight changes, with both polar ordering alternatives. Unit values are not quality-adjusted prices, and the decomposition is accounting rather than causal.
- The exact regional share increase is 1.47 percentage points, using unrounded shares (97.75% and 99.22%).
- The overlapping outside-region share table was removed; concentration and share figures are reported together. Figure panels separately magnify smaller EU and other destinations.
- The narrow apple/plum comparison is explicitly distinguished by product, reporting period and underlying source. The source audit and citation checks are documented.
- The empirical archive retains earlier diagnostic exercises for transparency, not as causal evidence.

## Earlier reviewer critiques addressed
1. Regional shares, conditional HHIs and inverse HHI are reported separately. Region-grouped HHI is demoted to an accounting sensitivity.
2. Russia, Belarus, Kazakhstan, EU and other destinations are shown separately; late 2016 reveals direct Russia reconcentration.
3. Abstract states 97.8% → 99.2% by physical weight, with both endpoints and comparable country HHI.
4. Actual unit values are computed and same-month support is tested; no claim that exchange-rate or demand correlations are estimated.
5. Narrow-product apple/plum evidence is added, along with pre-restriction shipment seasonality. Perishability, preferential access, standards and composition are hypotheses, not causally separated.
6. Triple difference is moved to the appendix; historical supplier shifts and conditional increment and level comparisons are restored. Larger cross-exporter panel remains unacquired.
7. Literature is expanded and the new references verified against published source pages.

The archive is for independent author review. AI-assisted analysis and drafting must be verified and disclosure requirements checked before submission.
