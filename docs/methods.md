# Methods, checks and limits

This page documents how the results in the [README](../README.md) were produced and tested: data
screening, gap filling, validation against independent data, sensitivity to analysis choices, and
the limits of the approach.

## The grid

All results are computed on 0.25° cells (about 25 km). A cell's id is that of the 1° cell
containing it, times 100, plus its position inside it, so each value can be traced back to the
earlier 1° grid, whose inputs are kept in `data/grid_1deg/`. There are 19,592 land cells in the
region, 4,189 of them vegetated (at least 10% vegetation and 200 months of valid VCI). Vegetated
cells carry the full set of inputs; the others carry rainfall and reference evapotranspiration
only (`data/mena_land_climate_2001_2024.parquet`), which is all the national water-balance series
need. GRACE is not refined: its mascons resolve about 3°, so every 0.25° cell takes the storage of
the 1° cell that contains it, and the GRACE gap filling runs on the 1° grid with 1° drivers.
Country totals use each cell's area and land fraction. The export is documented in
`notebooks/earth_engine_export_025.ipynb`.

## Notes on the hidden-drought cells

**What the test does and does not show.** Each cell is compared with itself: the odds of being
green (detrended VCI ≥ 0.5) in its dry months (SPEI-6 ≤ −1) against the odds in its other months.
Across vegetated land the odds ratio is about 0.23: vegetation browns sharply in drought. A cell
passes when its log odds ratio is significantly above that regional median (one-sided, variance
inflated by (1 + r1)/(1 − r1) for the persistence of the green indicator, Benjamini–Hochberg at a
10% false-discovery rate; `hidden_drought.decoupling`). A cell that is green more often in every
kind of month raises both odds, so general greenness cancels out and only the response to drought is
tested. A cell passes whenever its vegetation is decoupled from the season's water balance.
Irrigation is one reason; others are rainfall so ample that a dry spell never runs it short, natural
vegetation fed by springs or shallow groundwater, and noise. So the cells that pass are grouped into
areas (cells touching at a side or corner), and each area is checked against the water it uses
beyond rainfall (median WaPOR evapotranspiration minus CHIRPS rainfall, 2018–2024;
`outputs/tables/hidden_drought_areas.csv`). The 82 cells form 33 areas. In 18 areas (51 cells) the
land uses more than 100 mm a year beyond its rain, as irrigated land or wetland does; in 6 (10 cells)
between 0 and 100 mm; in 9 (21 cells) no more than falls on it. In hyper-arid cells, such as the
Nile valley, a "dry month" is a statement about very little rain, and the test there only confirms
that the vegetation does not depend on it.

**A placebo, and why the first test was replaced.** Shifting each cell's water balance by five,
eight or eleven years breaks any link between its dry months and its vegetation. The test then
passes no cell at all. The first version of the analysis tested each cell against the regional rate
of green dry months instead (binomial test, autocorrelation-adjusted, same false-discovery rate). It
passed 378 cells, but under the same shifts it still passed 345, 262 and 82: it also picked out
cells that are simply green more often, in any month, so its false-discovery rate did not hold. It
was replaced by the test above.

82 cells pass: 34 in Egypt, along the valley from Aswan to the Fayoum and in the Delta; 31 in Iran,
in the Caspian lowlands of Gilan and Mazandaran, in Golestan and a few in the south-east; 10 in
Sudan, in the Gezira and along the Nile north of Khartoum; 3 in Saudi Arabia, around Tabuk, Ha'il
and Al-Kharj; 3 in Syria, mostly in the Hauran; and 1 in Jordan.

An earlier run without MODIS cloud and snow screening flagged much more of the high Iranian
plateau and the Alborz. That signal came from snow-affected winter images and disappeared once
they were screened out. The vegetation index already has each cell's greening trend removed;
removing the drying trend from SPEI as well leaves the ranking almost unchanged (Spearman ρ =
0.94, 22 of the top 30 cells kept).

Palestine is treated as one territory, mapped cell by cell at 0.25° and with one national series
covering its whole land area (`outputs/tables/country_series_summary.csv`).

## Data quality and missing data

Before computing any index (`src/mena_drought/quality.py`):

* NDVI comes from a re-export screened with the MODIS SummaryQA band, keeping good and marginal
  pixels only. A cell-month is used only if at least 30% of its vegetated pixels passed.
* Single-month spikes are removed: 890 values far from both neighbours while the neighbours agree,
  the signature of residual cloud, dust or snow.
* PDSI values beyond ±10 are clipped: 6,002 values, about 0.1%.
* Vegetated cells have usable NDVI in 98.9% of months on average. The worst cells, small and
  snowy in the Alborz and the Atlas, still have 64%. GRACE is missing 43 of 270 months. Completeness per cell and per country is in
  `outputs/tables/data_completeness_*.csv`.

The screening mattered: it removed a snow-driven false signal on the Iranian plateau, and it is
why the results below differ slightly from earlier versions of this repository.

**Missing data.** Two inputs have gaps worth treating. I did not assume a method. I hid values
that were actually observed, in the shapes real gaps take, and scored eleven methods for NDVI and twelve for GRACE on how well they gave them back (`scripts/gapfill_benchmark.py`,
`src/mena_drought/gapfill.py`, `src/mena_drought/imputers.py`). The candidates range from simple
interpolation to the standard imputers (KNN, MICE, missForest) and the methods built for satellite
fields: DINEOF, a Whittaker smoother and singular spectrum analysis. For GRACE I also designed a method of my own, the water-balance bridge described below, because none of the published ones uses the one thing we know about storage: it changes by what rain brings in and evaporation takes out.

![Gap-filling benchmark](../outputs/figures/gapfill_benchmark.png)

* *NDVI* is missing in about 1% of vegetated cell-months after screening (12,778 values), nearly
  all single or double months in winter. A boosted-tree model using the months either side, the
  neighbouring cells, soil moisture and rainfall recovers hidden values best (RMSE 0.014, r =
  0.99, and the right dry/not-dry call 88% of the time). KNN and DINEOF are the best of the
  classical methods (0.018–0.019); MICE, missForest and the Whittaker smoother follow (0.022).
  Linear interpolation errs 2.4 times as much as the boosted model, and the seasonal average 2.7
  times as much. Stacking DINEOF, Whittaker and KNN under a boosted model ties with the boosted
  model alone (0.0145). At 0.25° the benchmark runs on 90 whole 1° blocks drawn at random, so that
  each cell's neighbours are present.
* *GRACE* is missing 43 of 270 months, and a missing month is missing everywhere at once, so
  methods that borrow from other cells in the same month have nothing to borrow. The published
  methods divide by gap length. For one or two months, linear interpolation is hard to beat (RMSE
  0.81 cm). For an 11-month block like the 2017–18 gap between missions it is the worst (2.8 cm,
  about 20 km³ off for a country total). The best of them reduces the storage field to its 30
  leading EOFs, predicts each component from the same month's climate with a ridge regression and
  fills the remainder with singular spectrum analysis (1.35 cm, 9.0 km³). Autoregressive prediction,
  best in a recent global comparison (Lecomte et al., 2024), gives 1.53 cm here.
* *The water-balance bridge.* Storage in a cell can only change through what enters and leaves it.
  For each cell, I regressed the observed month-to-month change in storage on rainfall minus actual
  evapotranspiration in that month and the month before, with a constant for net drainage and
  pumping and a seasonal term for what the flux data miss (irrigation return flows, snowmelt).
  Across a gap, the predicted changes are added up forward from the last observed month and
  backward from the next observed one, and the two paths are blended with weights that fall
  linearly with distance. The fill therefore starts and ends exactly on the observations and
  follows the water balance in between. It is the most accurate method for single months (0.71
  cm) and, averaged with the EOF-climate-SSA reconstruction, for the 11-month gap (1.06 cm, 7.4 km³
  for a country total): 22% less error than the best published method, and better in each of the
  five gap positions tested. The ledger uses the bridge for short gaps and the average for long
  ones.
* *Does choosing the winner flatter it?* Each repeat (NDVI) or gap position (GRACE) was held out in
  turn, the method chosen on the others and scored on the one held out. For NDVI the boosted model
  and its stacked version share the wins and score the same on the held-out repeats (0.0145), so
  the choice costs nothing. For the 11-month GRACE gap, choosing without the held-out
  gap gives 1.11 cm rather than 1.06, still well below the 1.49 cm the same test gave for the best
  published method. The ledger's filling error is scaled up by that ratio
  (`outputs/tables/gapfill_selection_check.csv`).

Every filled value is flagged. The filling error found in the benchmark is added to the ledger's
uncertainty wherever a drought's low point or baseline falls in a filled month. Filling changes
little: most ledger figures move by less than 3 km³. Iran 2021–23 moves by 11 km³ and Iran's short
drought of winter 2023–24 by 8. It does make two droughts in the mission gap
measurable, Egypt 2018 and Iran 2018. Both are within their uncertainty, so I do not report them
as losses
(`outputs/tables/gapfill_effect_on_ledger.csv`).

## Independent checks

I checked the results against data that played no part in producing them. The scripts are
`scripts/validate.py` and `scripts/sensitivity.py`, and the inputs come from
`notebooks/02_validation_export.ipynb`.

**Crop yields (FAOSTAT wheat and barley, 2001–2023).** I compared cropland conditions in
February–April with each country's yield departure from trend. I used only figures FAOSTAT flags
as official, dropping its estimates and imputations (15% of records), which leaves 293
country-years in seven rain-fed countries. Detrended VCI tracks yields best (Spearman ρ = 0.55).
It separates years with losses of 15% or more from the rest with an AUC of 0.79, against 0.78 for
raw VCI, 0.74 for SPEI-6 and 0.66 for SPI-3. With estimated figures included the fit was clearly
weaker (ρ = 0.38): FAO's gap-filled values do not follow the weather. In Egypt and Saudi Arabia,
where cereals are irrigated, no index relates to yields (ρ ≈ 0), which is what the hidden-drought
argument predicts. By country the fit ranges from strong (Morocco ρ = 0.86, Syria 0.60, Jordan
0.54, Algeria 0.52, Tunisia 0.45, Iran 0.43) to weak in Iraq (0.20), consistent with its river-fed
agriculture. Libya and Lebanon have too few official yield figures to test. Even a correlation of
0.55 means that most year-to-year yield variation comes from things a drought index does not see:
prices, policy, pests and planted area.

![Vegetation drought vs yields](../outputs/figures/validation_yields.png)

**Harvest losses: yield or production.** Yield measures what was harvested per hectare that was
harvested. In a dry year many rain-fed fields in North Africa and the Fertile Crescent are sown and
then grazed or abandoned, so the loss shows in harvested area and never reaches the yield figure.
I therefore also scored the indices against production (wheat plus barley, official figures only,
departure from trend), with three changes to the test: one value per country and year instead of
one per crop; each input expressed against its own country's record, so that a VCI of 0.4 in
Morocco and in Iran mean the same thing; and detrended VCI, SPEI-6 and soil moisture combined in a
ridge regression fitted with each year left out in turn. Within every fold the trend that defines a
loss, the scaling and the filling of missing inputs (SPEI-6 in 2001, with the country's training
mean) use the other years only. Against production losses of 15% or more (46 of 154 country-years)
the AUC is 0.85 (ρ = 0.71); against yield losses it is 0.74.

**A second harvest record.** FAOSTAT's official figures leave gaps: Libya and Lebanon have none
flagged official, and Iraq is missing several years. USDA's Production, Supply and Distribution
estimates are complete for every country and year (`data/validation/usda_psd_wheat_barley.csv`).
Where both exist, the two agree closely: production departures correlate at r = 0.90 and give the
same loss call in 91% of country-years. With USDA as the record, the check covers nine countries
and 207 country-years (49 loss years) and the AUC is 0.85 (ρ = 0.62); against yield it is 0.77.
By country: Syria 0.98, Iraq 0.97, Morocco 0.94, Algeria 0.93, Tunisia 0.87, Iran 0.75. The gap
between production and yield is largest where the yield test looked weakest: Iraq rises from
0.77 for yield to 0.97 for production and Tunisia from 0.71 to 0.87, so the weak yield fit in Iraq
came from the measure, not from river-fed farming. Jordan stays near chance (0.60): its wheat and
barley (about 50,000 hectares) are scattered over nine small cropland cells and its losses are
erratic. Lebanon and Libya have only one loss year each in the record. The chart below shows the
USDA results by country.

![Spring conditions and harvest losses](../outputs/figures/validation_harvest.png)

**Does a more flexible model do better?** Ten model families were compared on the same country-years:
ridge, elastic net, partial least squares and logistic regression, a support vector machine,
nearest neighbours, random forest, extra trees, and gradient boosting with and without the
constraint that wetter or greener conditions can only lower the risk. Each was tried on the three
inputs above and on a fuller set that adds raw VCI, SPEI-3, SPEI-12, SPI-3 and PDSI. The comparison
is nested: for each left-out year, the settings of every family, the family itself and the input
set are chosen by five-fold cross-validation, grouped by year, on the other years.

On the USDA record (207 country-years), all twenty combinations fall between 0.80 and 0.87 for
production losses, with 90% intervals of about ±0.05. The fuller input set scores a little higher
in every family (0.84–0.87 against 0.80–0.85), but choosing the best combination on the training
years gives 0.80, below the plain ridge regression, because the winner changes from fold to fold
(the support vector machine in nine years, logistic regression in six, partial least squares in
four, others in the rest). Gradient boosting and the random forest do worst, especially on yield
losses (0.67–0.75 against 0.75–0.79 for the linear models). With about 200 country-years the
information is in the inputs and in the choice of target, not in the algorithm, so the check
keeps the ridge regression (`outputs/tables/validation_harvest_models.csv`). The fuller input set
is ahead in every family, which suggests the longer drought indices carry real information, but
it was not fixed in advance, so the headline figure stays with the three inputs chosen before the
comparison.

![Ten model families](../outputs/figures/validation_harvest_models.png)

**A second climate dataset (ERA5-Land).** I recomputed SPEI from ERA5-Land precipitation and
temperature (Hargreaves reference ET), both at their native 0.25°. Over vegetated cells, monthly
SPEI-12 agrees with the main version at ρ = 0.67, and the direction of the 2001–2024 trend agrees
in 78% of cells. Over the whole region agreement is 0.65. Where they part, the reason is rainfall
itself: in hyper-arid cells, CHIRPS and ERA5-Land disagree about rare rain events (ρ = 0.61 for
12-month rainfall). Desert SPEI values should be read with that in mind. The ranking of
cells by their share of green dry months changes little with ERA5-Land (ρ = 0.80; 13 of the top 30
cells kept).

**An independent irrigation map (GFSAD1000, 2010).** Across all vegetated cells, neither the share
of green dry months nor the response to drought correlates with the share of cropland the map marks
as irrigated (ρ = 0.03 and −0.01). The cells that pass the test, however, stand out on it: a median
15% of each is irrigated, against 0.3% for the other vegetated cells. The water used beyond
rainfall correlates with it weakly (ρ = 0.13; median irrigated share 13% in the top third of cells
against 2% in the bottom third). The map is a single year at 1 km, and it is known to miss
centre-pivot fields in the desert and small groundwater-irrigated plots. The cells that pass are
supported by this map, by place names and, for 51 of the 82, by water use well beyond rainfall. WaPOR covers 2018–2024 only, so an area irrigated in
the early 2000s and abandoned since would be classed by its recent water use. An
irrigation map that tracks change through time (for example from Landsat) would be the proper
test.

**GRACE uncertainty and other solutions.** The CSR, GFZ and JPL spherical-harmonic solutions give
the same long-term trends as the JPL mascons over 2002–2016. Iran ranges from −16 to −21 km³/yr,
Saudi Arabia from −12 to −16, Iraq from −5.3 to −5.8 and Algeria from −4.4 to −6.2.

**How a drawdown is measured.** The drawdown is the mean storage of the three months before a
drought minus the lowest three-month average from its start to three months after its end, less
the decline the country's long-term trend would have produced over that time. Taking the lowest
value of a noisy series makes any loss look larger than it is, and the longer the drought, the
larger the effect: with monthly errors of 2–7 km³ per country, the lowest single month overstated
the losses by up to a fifth. Averaging three months reduces the effect; what remains was estimated
by simulating the estimator on pure noise of each country's size and subtracted
(`selection_bias_km3` in `outputs/tables/validation_ledger_uncertainty.csv`; 2–7 km³). The ± values
come from the same simulation, with errors linked within one ~3° mascon and independent between
mascons, plus the gap-filling error where it applies. All droughts in the table are more than twice
their uncertainty. Saudi Arabia 2021 and Tunisia 2021 are not, so I do not report them as storage
losses. Sudan 2021–22 (13 ± 4 km³) clears the bar but was refilled within two years by the Sahel's
wet seasons, and is left out of the README table, as is Iran's four-month drought of winter
2023–24 (19 ± 5 km³), which falls inside the larger decline that followed 2021–23.

**Iran and the Caspian Sea.** The JPL mascons treat the Caspian as land, and its level has been
falling. Mascons along Iran's northern coast therefore mix the sea's loss with the land's. North of
35.5°N, Iran loses 1.6 cm of water a year; south of it, 1.0 cm. Part of the northern excess is the
heavily pumped aquifers of Tehran, Qazvin and Mashhad, and part is likely the sea; the satellites
cannot separate the two. South of 35.5°N alone, Iran loses 11 km³ a year, against 19 km³ for the
whole country. Iran's ledger entries carry the same caveat.

**Total storage, not groundwater.** GRACE measures total water storage: soil moisture, snow, surface
water and groundwater together. `scripts/storage_components.py` estimates the soil-moisture and snow
part of each water-bill entry with the same steps as the ledger (seasonal cycle removed, the
country's 2002–2024 linear trend removed, mean of the three months before the drought against the
three-month average centred on the GRACE low point). Two estimates are used: ERA5-Land soil water in
its four layers to 2.89 m plus snow water equivalent, summed over every land pixel of the country
(LSIB 2017 boundaries, extracted with `early-warning/scripts/era5_country_water.py`), and TerraClimate
root-zone soil moisture over the vegetated cells. The remainder, groundwater and surface water
together, is given as the range between the two. They agree for Iraq 2008 (15–16 km³ below the soil)
and Sudan 2021–22 (12–15 km³) and disagree widely for Morocco, Algeria and Iran, where ERA5-Land
attributes most of the loss to deep soil and TerraClimate almost none; there the groundwater share is
not determined by these data. Reservoir storage is not separated from groundwater.

**Product release.** The stored record is the Earth Engine copy of the JPL CRI mascons. The current
release at NASA PO.DAAC (RL06.3), which the operational forecast now uses for its whole record,
agrees with it closely cell by cell (correlation 0.97 over 218 shared months) but not exactly. With
the ledger recomputed on each record for the same months and droughts, without gap filling
(`scripts/grace_release_check.py`), the drawdowns beyond trend change as follows: Morocco −1.2 km³,
Syria +0.5 to +2.2, Iraq 2008 −3.3, Iraq 2021–22 +4.8, Algeria +5.7, Libya 2021–22 +1.3, Sudan
2021–22 −5.4, Iran 2021–23 +21.7. Country trends change by less than 0.5 km³ a year. The ranking of
the large losses is the same in both; the size of Iran's 2021–23 loss is release-dependent.

## Sensitivity to my own choices

Moving the dry and green thresholds (SPEI-6 from −0.8 to −1.3, VCI from 0.4 to 0.6) leaves the
hidden-drought ranking nearly unchanged (ρ ≥ 0.94, 20–24 of the top 30 cells kept). The
reference period matters more. Using 2001–2015 or 2006–2024 instead of 2001–2020 gives ρ = 0.71,
with only 11–16 of the top 30 cells kept, so individual cells should not be over-read. The ledger
events survive almost every event definition I tried. Before the noise correction, their size moves
within a range: Iraq 2008 9–23 km³ (and too short to count as an event under the strictest
definition), Iran 2021–23 49–74 km³, Algeria 2020–24 32–42 km³, Morocco 25 km³ under every definition
(`outputs/tables/sensitivity_*.csv`).

**Trends.** Trends are tested on December SPEI-12, the standardised water balance of each calendar
year, with the Mann–Kendall test and Theil–Sen slopes. Averaging the twelve monthly SPEI-12 values
of a year instead would share half of each year's months with the year before and make the test
far too confident. At p < 0.05, 32% of vegetated land dried significantly; controlling the
false-discovery rate at 10% across all cells (Benjamini and Hochberg, 1995), which allows for
testing four thousand cells at once, 22% did, and 1% got wetter.

**In brief.** The regional patterns hold up, and so do the trends and the large storage losses.
Single-cell values, desert SPEI and the smaller ledger entries are not. This is an open,
reproducible analysis, not a peer-reviewed dataset; cite it as such.

## What is new here, and what is not

The pieces are established. SPEI, VCI and GRACE drought indices all have large literatures. GRACE
depletion in the region has been measured before: Voss et al. (2013) for the Tigris–Euphrates,
Joodaki et al. (2014) for the Middle East, Ouatiki et al. (2022) for Morocco. Post-drought
recovery has been tracked in California's Central Valley (Alam et al., 2021). To my knowledge, four
things have not been done for MENA:

* an event-by-event ledger of the storage each country drew down during each drought, separated
  from the background decline, with recovery measured two years later;
* a low point measured so that noise does not inflate it: the lowest three-month average, with the
  remaining bias estimated by simulation and removed, which shrank the largest losses by about a
  third;
* a water-balance fill for the GRACE mission gap, simpler than the hydrological-model bridge of
  Zhang et al. (2022), benchmarked against the published methods on this region's own gaps;
* a regional map of where vegetation stays green through drought, tested for significance and read
  together with where water use exceeds rainfall. Together the two layers separate irrigation from
  humid land and springs, and groundwater-buffered agriculture from river-fed agriculture that
  inherits drought from upstream.
* a counterfactual measure of the drought that irrigation hides from vegetation-based monitoring
  (next section). Comparisons of irrigated and rain-fed cropland exist elsewhere; a cell-by-cell
  rain-only counterfactual, validated out of sample and applied across the region, does not, as far
  as I could find.

The ledger builds on the storage-deficit approach of Thomas et al. (2014), and the low-point
correction answers the bias from noise and trends shown by Gerdener et al. (2020).

## Drought hidden by irrigation

**Groups of cells.** Rain-fed: under 2% irrigated in GFSAD and evapotranspiration (WaPOR) no more than
50 mm a year above CHIRPS rainfall; 2,234 vegetated cells. Watered: at least 15% irrigated, or more
than 100 mm a year above rainfall; 1,017 cells. The 938 cells in between are reported separately.

**Counterfactual.** A gradient-boosted classifier predicts whether detrended VCI is below 0.35 from
climate only: SPEI-1, 3, 6 and 12, SPI-3 and 6, standardised soil moisture, maximum temperature and
vapour-pressure deficit, the calendar month and its position relative to the wettest month, mean
rainfall, aridity, rainfall seasonality and latitude. Nothing in it describes vegetation or land
use. It is trained on rain-fed cells only.

**Validation.** Five-fold cross-validation with 2° tiles as groups: AUC 0.80, Brier score 0.177
(drought in 42% of cell-months). In months of meteorological drought it predicts drought 71.4% of
the time; observed, 71.4%.

**Hidden drought.** For each watered cell, in months with SPEI-12 ≤ −1: mean rain-only probability
minus the observed drought frequency. Region and country values weight cells by their number of
dry months. The 90% intervals come from 2,000 bootstrap resamples of whole 2° tiles, the unit used
for cross-validation: neighbouring cells share their weather, and resampling single cells gave
intervals about three times too narrow. A country is classified only when its watered cells span
at least five tiles.

**Two checks of the method.** On rain-fed cells, scored with out-of-fold predictions, the same
calculation must give zero, and it does; this is a check of calibration rather than an independent
placebo, since the model was fitted to such cells. The stronger check is the gradient: mixed cells,
with a little irrigation, sit between rain-fed and watered cells.

**Extrapolation.** The model has seen only climates in which vegetation can live on rain. A watered
cell is counted as within the training climate when its mean rainfall and aridity both lie between
the 1st and 99th percentiles of the rain-fed cells. 791 of the 1,017 watered cells pass. Most of
those that do not are in hyper-arid Egypt (88% of its watered cells) and Saudi Arabia (44%), where
a rain-only state of the vegetation has no observed counterpart. Their values are reported but are
extrapolations, and the headline result is given with and without them.

| Group | Cells | Observed | Rain only | Hidden, points (90% interval) |
|---|---|---|---|---|
| Rain-fed | 2,234 | 71.4% | 71.4% | 0.0 (−1.2 to 1.2) |
| Mixed | 938 | 67.0% | 68.3% | 1.3 (−0.1 to 2.8) |
| Watered, all | 1,017 | 58.3% | 64.7% | 6.4 (4.2 to 8.7) |
| Watered, within the training climate | 791 | 62.1% | 66.3% | 4.2 (1.9 to 6.6) |

By months into meteorological drought, hidden drought on watered cells within the training climate
is 4.6 points (1–3 months), 6.3 (4–6), 3.2 (7–12), 2.7 (13–24) and 1.7 (over 24); on all watered
cells, 6.3, 8.5, 6.4, 5.0 and 2.8.

**Effect on a national trigger.** In Saudi Arabia, a vegetation-based trigger (40% of vegetated
land in drought) fires in 133 months since 2002; on rainfall alone it would fire in 173. Because 44%
of Saudi Arabia's watered cells lie outside the training climate, this figure is indicative.

**Tests that failed.** Hidden drought does not explain GRACE storage loss, either across the 31
ledger droughts (Spearman −0.05, p = 0.79) or within 1° cells year by year with SPEI-12 partialled
out (−0.03, p = 0.07). The 12-month storage change after onset could not be forecast from the
storage anomaly before onset, rain-only exposure in the first three months or the storage trend:
leave-one-drought-out errors of 17–20 km³ against 15 km³ for the mean of the other droughts.

Script: `scripts/masked_drought.py`. Tables: `masked_drought_validation.csv`, `masked_drought_by_group.csv`,
`masked_drought_by_country.csv`, `masked_drought_by_duration.csv`, `masked_drought_cells.csv`,
`masked_drought_storage_tests.csv`, `masked_drought_water_bill_test.csv`, `masked_drought_trigger.csv`.

## How each choice stands against the literature

| Step | What is done here | Basis in the literature | Where it departs, and why |
|---|---|---|---|
| Testing gap filling | Observed values hidden in the shapes real gaps take, then restored and scored | Standard design for remote-sensing time series (Kandasamy et al., 2013; Moreno-Martínez et al., 2020) and for GRACE (Lecomte et al., 2024) | Gap shapes copied from this record's own cloud and mission gaps, not drawn at random |
| NDVI gaps | Eleven methods compared; boosted trees on neighbours, climate and season chosen | Whittaker smoother (Eilers, 2003; Atzberger and Eilers, 2011), DINEOF (Beckers and Rixen, 2003), KNN (Troyanskaya et al., 2001), MICE (van Buuren and Groothuis-Oudshoorn, 2011), missForest (Stekhoven and Bühlmann, 2012) | The winner is a learned model rather than a smoother; it and its stacked version share the wins across the five repeats |
| GRACE gaps | A water-balance bridge of my own design for short gaps; its average with an EOF-climate-SSA reconstruction for the 11-month mission gap | The families compared by Lecomte et al. (2024): trend plus seasonal fit, SSA (Kondrashov and Ghil, 2006; Yi and Sneeuw, 2021) and autoregressive prediction; climate-driven reconstruction (Humphrey and Gudmundsson, 2019) | The bridge is my own and simpler than the hydrological-model bridge of Zhang et al. (2022): it uses only rainfall minus evapotranspiration and is anchored on the observations either side of the gap. It cuts the 11-month error to 1.06 cm, against 1.35 for the best published method and 1.53 for autoregressive prediction, the best in the global test of Lecomte et al. Errors are at the low end of the 0.9–1.7 cm range they report |
| Optimism of the winner | Method chosen without the gap it is scored on; ledger error scaled up accordingly | Selection bias in model choice (Cawley and Talbot, 2010) | — |
| Uncertainty of filled values | Benchmark error carried into the storage ledger's uncertainty | Multiple imputation is the general remedy (Rubin, 1987) | A single fill plus its measured error is used instead, because the error of each method is known directly from the benchmark |
| Grid | 0.25° cells; GRACE kept at its native scale and given to each cell from its 1° cell | GRACE mascons resolve about 3° (Watkins et al., 2015) | Finer storage would be invented, not measured |
| Drought indices | VCI (Kogan, 1995) with drought below 0.35; SPEI (Vicente-Serrano et al., 2010) | 0.35 is the VCI threshold used operationally by Kenya's drought authority (Klisch and Atzberger, 2016) | VCI is detrended per cell, because greening and irrigation expansion raise NDVI over time and would otherwise make early years look dry; this is an adaptation of the standard index |
| Harvest losses | Production and yield departures from a log-linear trend, at least 15% below | Log-linear and linear detrending are the common choices (Lu et al., 2017) | Production is preferred to yield: in drought, rain-fed fields are abandoned, which yield does not record (JRC, 2021, on northern Syria and Iraq) |
| Testing on harvests | Each year left out; trend, scaling and gap filling refitted without it; model family chosen by inner folds | Leakage from preprocessing on the full data (Kaufman et al., 2012; Kapoor and Narayanan, 2023); nested leave-one-year-out for national grain yields (Meroni et al., 2021) | — |
| Choice of model | Ten families compared; plain ridge kept | Meroni et al. (2021) found simple benchmarks beat many machine-learning models on small national yield data | — |

## Limits

* **The vegetation drought index uses 2001–2020 as its reference.** It also removes each cell's
  linear NDVI trend, because large parts of the region greened over the period (irrigation
  expansion, CO₂, wetter recent years in the south). Without that, early years read as drought and
  recent years as normal. The price is that slow, real degradation is partly removed as well, and
  that the trend fitted on 2001–2020 is extended over 2021–2024; the companion forecasting
  repository shows that holding such a baseline fixed makes recent drought somewhat rarer.
* **VCI responds to any loss of vegetation.** In Syria after 2012, low values also reflect
  farmland abandoned during the conflict, not only drought.
* **GRACE mascons are about 3° across.** Country totals are meaningful; single cells are not, and
  I found no cell-level relationship between the green-through-drought share and GRACE trends.
  Countries with less than ten square degrees of land are left out of the ledger. Iran's totals
  include some leakage from the shrinking Caspian Sea (see *GRACE uncertainty* above).
* **Empirical standardisation saturates.** SPEI and SPI are ranked against 20 reference years, so a
  year drier than any in the reference takes the same value (−2.75) however extreme it is. The
  Maghreb's recent years sit at that floor, so trend slopes there understate the real change.
* **"Drought" in the ledger is meteorological** (SPEI-12). The storage loss comes from less
  recharge and from more pumping; GRACE cannot separate the two.
* **TerraClimate reference evapotranspiration is a model product at about 4 km**, and CHIRPS is
  less reliable over high mountains. Both matter most in the Atlas and the Zagros. A 0.25° cell
  averages these products over about 600 km², so the finer grid sharpens the vegetation signal
  more than the climate one.

## Repository contents

`data/` holds the Earth Engine exports:

| File | What it is |
|---|---|
| `mena_monthly_grid_2001_2024.parquet` | NDVI (vegetated pixels only, MOD13A3), CHIRPS rainfall, and TerraClimate reference and actual ET, water deficit, soil moisture, VPD, PDSI and maximum temperature, per vegetated 0.25° cell and month |
| `mena_land_climate_2001_2024.parquet` | rainfall and reference ET for the other land cells |
| `mena_cells.csv` | cell centre, country, land, vegetation and cropland fractions (MCD12Q1, 2015) |
| `mena_grace_2002_2024.parquet` | GRACE/GRACE-FO terrestrial water storage, JPL mascons (CRI), given to each cell from its 1° cell |
| `grid_1deg/` | the earlier 1° cells, monthly grid and GRACE, used for the GRACE gap filling and for comparison |
| `mena_wapor_2018_2025.parquet` | FAO WaPOR v3 actual evapotranspiration and interception, dekadal |
| `mena_ndvi_qa_2001_2024.parquet` | NDVI screened with MODIS SummaryQA, and the share of vegetated pixels that passed |
| `naturalearth_50m_countries_region.geojson` | Natural Earth 1:50m land and border outlines for the maps (public domain) |
| `validation/` | ERA5-Land, GRACE CSR/GFZ/JPL and uncertainty, GFSAD1000, FAOSTAT (with flags), national series |

They were exported as in `notebooks/earth_engine_export_025.ipynb`; the 1° files and the
validation data come from `notebooks/01_earth_engine_export.ipynb` and
`notebooks/02_validation_export.ipynb`.

```
src/mena_drought/
    quality.py         MODIS QA screening, spike removal, completeness
    gapfill.py         gap filling, and the benchmark that chooses between methods
    imputers.py        KNN, MICE, missForest, DINEOF, Whittaker, SSA and EOF climate regression
    indices.py         SPEI, SPI, VCI and detrended VCI, standardised per cell and calendar month
    hidden_drought.py  response time, green-through-drought share and its significance test
    ledger.py          country storage from GRACE, drought events, drawdown and recovery
    grid.py            grid geometry (cell size, cell area)
    grid_maps.py       cell maps with borders traced from the grid
    credit.py          author credit on every figure
scripts/
    gapfill_benchmark.py  scores the gap-filling methods, records the choice and checks it
    build_outputs.py      main results
    validate.py           yields, harvest losses, ERA5-Land, irrigation map, GRACE uncertainty
    harvest_models.py     nested comparison of ten model families for the harvest check
    sensitivity.py        thresholds, reference period, event definition
    country_series.py     national series for every country
    masked_drought.py     drought hidden by irrigation, storage tests, trigger effect
notebooks/earth_engine_export_025.ipynb
notebooks/01_earth_engine_export.ipynb
notebooks/02_validation_export.ipynb
```

## References

* Alam, S., Gebremichael, M., Ban, Z., Scanlon, B. R., Senay, G., Lettenmaier, D. P. (2021).
  Post-drought groundwater storage recovery in California's Central Valley. *Water Resources
  Research*, 57. https://doi.org/10.1029/2021WR030352
* Abatzoglou, J. T., Dobrowski, S. Z., Parks, S. A., Hegewisch, K. C. (2018). TerraClimate, a
  high-resolution global dataset of monthly climate and climatic water balance from 1958–2015.
  *Scientific Data*, 5, 170191.
* Atzberger, C., Eilers, P. H. C. (2011). A time series for monitoring vegetation activity and
  phenology at 10-daily time steps covering large parts of South America. *International Journal
  of Digital Earth*, 4(5), 365–386.
* Beckers, J.-M., Rixen, M. (2003). EOF calculations and data filling from incomplete
  oceanographic datasets. *Journal of Atmospheric and Oceanic Technology*, 20(12), 1839–1856.
* Benjamini, Y., Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful
  approach to multiple testing. *Journal of the Royal Statistical Society B*, 57(1), 289–300.
* Cawley, G. C., Talbot, N. L. C. (2010). On over-fitting in model selection and subsequent
  selection bias in performance evaluation. *Journal of Machine Learning Research*, 11, 2079–2107.
* Eilers, P. H. C. (2003). A perfect smoother. *Analytical Chemistry*, 75(14), 3631–3636.
* Humphrey, V., Gudmundsson, L. (2019). GRACE-REC: a reconstruction of climate-driven water storage
  changes over the last century. *Earth System Science Data*, 11, 1153–1170.
  https://doi.org/10.5194/essd-11-1153-2019
* Gerdener, H., Engels, O., Kusche, J. (2020). A framework for deriving drought indicators from the
  Gravity Recovery and Climate Experiment (GRACE). *Hydrology and Earth System Sciences*, 24, 227–248.
* Joodaki, G., Wahr, J., Swenson, S. (2014). Estimating the human contribution to groundwater
  depletion in the Middle East, from GRACE data, land surface models, and well observations.
  *Water Resources Research*, 50. https://doi.org/10.1002/2013WR014633
* JRC (2021). Failed winter crops in northern Syria and Iraq. ASAP Special Focus, European
  Commission Joint Research Centre, August 2021.
* Kandasamy, S., Baret, F., Verger, A., Neveux, P., Weiss, M. (2013). A comparison of methods for
  smoothing and gap filling time series of remote sensing observations. *Biogeosciences*, 10,
  4055–4071. https://doi.org/10.5194/bg-10-4055-2013
* Kapoor, S., Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based
  science. *Patterns*, 4(9), 100804.
* Kaufman, S., Rosset, S., Perlich, C., Stitelman, O. (2012). Leakage in data mining: formulation,
  detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4).
* Klisch, A., Atzberger, C. (2016). Operational drought monitoring in Kenya using MODIS NDVI time
  series. *Remote Sensing*, 8(4), 267. https://doi.org/10.3390/rs8040267
* Kogan, F. N. (1995). Application of vegetation index and brightness temperature for drought
  detection. *Advances in Space Research*, 15(11).
* Kondrashov, D., Ghil, M. (2006). Spatio-temporal filling of missing points in geophysical data
  sets. *Nonlinear Processes in Geophysics*, 13, 151–159.
* Lecomte, H., Rosat, S., Mandea, M. (2024). Gap filling between GRACE and GRACE-FO missions:
  assessment of interpolation techniques. *Journal of Geodesy*, 98, 107.
  https://doi.org/10.1007/s00190-024-01917-3
* Lu, J., Carbone, G. J., Gao, P. (2017). Detrending crop yield data for spatial visualization of
  drought impacts in the United States, 1895–2014. *Agricultural and Forest Meteorology*, 237–238,
  196–208.
* Meroni, M., Waldner, F., Seguini, L., Kerdiles, H., Rembold, F. (2021). Yield forecasting with
  machine learning and small data: what gains for grains? *Agricultural and Forest Meteorology*,
  308–309, 108555.
* Moreno-Martínez, Á., Izquierdo-Verdiguier, E., Maneta, M. P., et al. (2020). Multispectral high
  resolution sensor fusion for smoothing and gap-filling in the cloud. *Remote Sensing of
  Environment*, 247, 111901.
* Ouatiki, H., Boudhar, A., Leblanc, M., Fakir, Y., Chehbouni, A. (2022). When climate variability
  partly compensates for groundwater depletion: an analysis of the GRACE signal in Morocco.
  *Journal of Hydrology: Regional Studies*, 42, 101177.
* Rubin, D. B. (1987). *Multiple Imputation for Nonresponse in Surveys*. Wiley.
* Stekhoven, D. J., Bühlmann, P. (2012). MissForest: non-parametric missing value imputation for
  mixed-type data. *Bioinformatics*, 28(1), 112–118.
* Troyanskaya, O., Cantor, M., Sherlock, G., et al. (2001). Missing value estimation methods for
  DNA microarrays. *Bioinformatics*, 17(6), 520–525.
* van Buuren, S., Groothuis-Oudshoorn, K. (2011). mice: multivariate imputation by chained
  equations in R. *Journal of Statistical Software*, 45(3).
* Vicente-Serrano, S. M., Beguería, S., López-Moreno, J. I. (2010). A multiscalar drought index
  sensitive to global warming: the Standardized Precipitation Evapotranspiration Index. *Journal
  of Climate*, 23(7).
* Voss, K. A., Famiglietti, J. S., Lo, M., de Linage, C., Rodell, M., Swenson, S. C. (2013).
  Groundwater depletion in the Middle East from GRACE with implications for transboundary water
  management in the Tigris-Euphrates-Western Iran region. *Water Resources Research*, 49(2).
  https://doi.org/10.1002/wrcr.20078
* Watkins, M. M., Wiese, D. N., Yuan, D.-N., Boening, C., Landerer, F. W. (2015). Improved methods
  for observing Earth's time variable mass distribution with GRACE using spherical cap mascons.
  *Journal of Geophysical Research: Solid Earth*, 120, 2648–2671.
* Yi, S., Sneeuw, N. (2021). Filling the data gaps within GRACE missions using singular spectrum
  analysis. *Journal of Geophysical Research: Solid Earth*, 126, e2020JB021227.
* Thomas, A. C., Reager, J. T., Famiglietti, J. S., Rodell, M. (2014). A GRACE-based water storage
  deficit approach for hydrological drought characterization. *Geophysical Research Letters*, 41,
  1537–1545.
* Zhang, X., Li, J., Dong, Q., Wang, Z., Zhang, H., Liu, X. (2022). Bridging the gap between GRACE
  and GRACE-FO using a hydrological model. *Science of the Total Environment*, 822, 153659.

Data: MODIS MOD13A3 and MCD12Q1/MCD12C1 (NASA LP DAAC), CHIRPS (UCSB Climate Hazards Center),
TerraClimate (Abatzoglou et al., 2018), GRACE/GRACE-FO JPL mascons (Watkins et al., 2015), FAO
WaPOR v3, country boundaries from US Department of State LSIB 2017, all accessed through Google
Earth Engine. Map outlines: Natural Earth 1:50m (public domain).

Dr. Ines Gasmi · [ines-gasmi.netlify.app](https://ines-gasmi.netlify.app)
