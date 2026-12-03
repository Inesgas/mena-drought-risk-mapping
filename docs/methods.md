# Methods, checks and limits

This page documents how the results in the [README](../README.md) were produced and tested: data
screening, gap filling, validation against independent data, sensitivity to analysis choices, and
the limits of the approach.

## Notes on the hidden-drought cells

Thirty cells pass the significance test (binomial test against the regional rate, with the number
of dry months reduced for autocorrelation and a 10% false-discovery rate). Nine are in Egypt: the
Nile valley from Luxor to Fayoum, and the Delta. Eleven are in Iran: Khuzestan, the pistachio belt
of Kerman–Rafsanjan, the irrigated Zagros valleys west of Isfahan, and the Caspian lowlands of
Mazandaran and Golestan. The rest are Qassim and Al-Jouf in Saudi Arabia, the groundwater-fed
farms around Mafraq and Azraq in Jordan, the Jebel Akhdar in Libya, and six cells in Sudan. One of
those holds the Kenana sugar scheme on the White Nile. The other five, on the Darfur–Kordofan
border and in the Blue Nile rain-fed belt, cannot be explained by irrigation; noisy NDVI at the
edge of the vegetation mask is the likelier cause.

An earlier run without MODIS cloud and snow screening flagged much more of the high Iranian
plateau and the Alborz. That signal came from snow-affected winter images and disappeared once
they were screened out. The vegetation index already has each cell's greening trend removed;
removing the drying trend from SPEI as well leaves the ranking almost unchanged (Spearman ρ =
0.92, 28 of the top 30 cells kept).

Palestine is treated as one territory: two cells on the 1° grid, and one national series covering
its whole land area (`outputs/tables/country_series_summary.csv`).

## Data quality and missing data

Before computing any index (`src/mena_drought/quality.py`):

* NDVI comes from a re-export screened with the MODIS SummaryQA band, keeping good and marginal
  pixels only. A cell-month is used only if at least 30% of its vegetated pixels passed.
* Single-month spikes are removed: 16 values far from both neighbours while the neighbours agree,
  the signature of residual cloud, dust or snow.
* PDSI values beyond ±10 are clipped. That is 3,459 values, or 0.6%.
* Vegetated cells have usable NDVI in 99.8% of months on average (at least 90.6% in every cell).
  GRACE is missing 43 of 270 months. Completeness per cell and per country is in
  `outputs/tables/data_completeness_*.csv`.

The screening mattered: it removed a snow-driven false signal on the Iranian plateau, and it is
why the results below differ slightly from earlier versions of this repository.

**Missing data.** Two inputs have gaps worth treating. I did not assume a method. I hid values
that were actually observed, in the shapes real gaps take, and scored eleven methods for NDVI and twelve for GRACE on how well they gave them back (`scripts/gapfill_benchmark.py`,
`src/mena_drought/gapfill.py`, `src/mena_drought/imputers.py`). The candidates range from simple
interpolation to the standard imputers (KNN, MICE, missForest) and the methods built for satellite
fields: DINEOF, a Whittaker smoother and singular spectrum analysis. For GRACE I also designed a method of my own, the water-balance bridge described below, because none of the published ones uses the one thing we know about storage: it changes by what rain brings in and evaporation takes out.

![Gap-filling benchmark](../outputs/figures/gapfill_benchmark.png)

* *NDVI* is missing in 0.24% of vegetated cell-months after screening, nearly all single or double
  months in January and February. A boosted-tree model using the months either side, the
  neighbouring cells, soil moisture and rainfall recovers hidden values best (RMSE 0.013, r =
  0.99, and the right dry/not-dry call 87% of the time). DINEOF is the best of the classical
  methods (0.017). MICE, missForest, KNN and the Whittaker smoother come close to one another
  (0.019–0.020). Linear interpolation errs twice as much as the boosted model, and the seasonal
  average nearly three times as much. Stacking DINEOF, Whittaker and KNN under a boosted model did
  not beat the boosted model alone.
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
  wins every repeat, so its score stands. For the 11-month GRACE gap, choosing without the held-out
  gap gives 1.11 cm rather than 1.06, still well below the 1.49 cm the same test gave for the best
  published method. The ledger's filling error is scaled up by that ratio
  (`outputs/tables/gapfill_selection_check.csv`).

Every filled value is flagged. The filling error found in the benchmark is added to the ledger's
uncertainty wherever a drought's low point or baseline falls in a filled month. Filling changes
little: the same 30 hidden-drought cells pass the test, and most ledger figures move by less than
3 km³. Iran 2021–23 moves by 9 km³, and Saudi Arabia 2021, already within its uncertainty, by 10.
It does make three droughts in the mission gap measurable: Morocco 2017–18, Egypt 2018 and Iran
2018. All three are within their uncertainty, so I do not report them as losses
(`outputs/tables/gapfill_effect_on_ledger.csv`).

## Independent checks

I checked the results against data that played no part in producing them. The scripts are
`scripts/validate.py` and `scripts/sensitivity.py`, and the inputs come from
`notebooks/02_validation_export.ipynb`.

**Crop yields (FAOSTAT wheat and barley, 2001–2023).** I compared cropland conditions in
February–April with each country's yield departure from trend. I used only figures FAOSTAT flags
as official, dropping its estimates and imputations (15% of records), which leaves 293
country-years in seven rain-fed countries. Detrended VCI tracks yields best (Spearman ρ = 0.52).
It separates years with losses of 15% or more from the rest with an AUC of 0.78, against 0.76 for
raw VCI, 0.75 for SPEI-6 and 0.65 for SPI-3. With estimated figures included the fit was clearly
weaker (ρ = 0.38): FAO's gap-filled values do not follow the weather. In Egypt and Saudi Arabia,
where cereals are irrigated, no index relates to yields (ρ ≈ 0), which is what the hidden-drought
argument predicts. By country the fit ranges from strong (Morocco ρ = 0.83, Syria 0.58, Jordan and
Algeria 0.49, Tunisia 0.45, Iran 0.43) to weak in Iraq (0.17), consistent with its river-fed
agriculture. Libya and Lebanon have too few official yield figures to test. Even a correlation of
0.52 means that most year-to-year yield variation comes from things a drought index does not see:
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
the AUC is 0.86 (ρ = 0.73); against yield losses it is 0.73. The gap is
largest where the yield test looked weakest: Tunisia rises from 0.59 to 0.90 and Iraq from 0.53 to
0.86, so the weak yield fit in Iraq came from the measure, not from river-fed farming. Syria
(0.98), Algeria (0.96) and Morocco (0.94) are close to perfect. Jordan stays near chance (0.58): its
wheat and barley (about 50,000 hectares) are scattered across a strip that only one 1° cell
counts as cropland, too little to resolve.

**A second harvest record.** FAOSTAT's official figures leave gaps: Libya and Lebanon have none
flagged official, and Iraq is missing several years. USDA's Production, Supply and Distribution
estimates are complete for every country and year (`data/validation/usda_psd_wheat_barley.csv`).
Where both exist, the two agree closely: production departures correlate at r = 0.90 and give the
same loss call in 91% of country-years. With USDA as the record, the check covers nine countries
and 207 country-years (49 loss years) and the AUC is 0.84 (ρ = 0.61); against yield it is 0.76.
By country: Iraq 0.99, Syria 0.97, Morocco 0.94, Algeria 0.93, Tunisia 0.88, Iran 0.82. Jordan
(0.56) and Lebanon, with one cropland cell each, cannot be resolved at 1°; Libya has only one loss
year in the record. The chart below shows the USDA results by country.

![Spring conditions and harvest losses](../outputs/figures/validation_harvest.png)

**Does a more flexible model do better?** Ten model families were compared on the same country-years:
ridge, elastic net, partial least squares and logistic regression, a support vector machine,
nearest neighbours, random forest, extra trees, and gradient boosting with and without the
constraint that wetter or greener conditions can only lower the risk. Each was tried on the three
inputs above and on a fuller set that adds raw VCI, SPEI-3, SPEI-12, SPI-3 and PDSI. The comparison
is nested: for each left-out year, the settings of every family, the family itself and the input
set are chosen by five-fold cross-validation, grouped by year, on the other years.

On the USDA record (207 country-years), all twenty combinations fall between 0.81 and 0.88 for
production losses, with 90% intervals of about ±0.05. The fuller input set scores a little higher
in every family (0.84–0.88 against 0.81–0.86), but choosing the best combination on the training
years gives 0.82, below the plain ridge regression, because the winner changes from fold to fold
(logistic regression in twelve years, the support vector machine and partial least squares in
four each, others in the rest). Gradient boosting and the random forest do worst, especially on
yield losses. With about 200 country-years the information is in the inputs and in the choice of
target, not in the algorithm, so the check keeps the ridge regression
(`outputs/tables/validation_harvest_models.csv`). The fuller input set is ahead in every family,
which suggests the longer drought indices carry real information, but it was not fixed in advance,
so the headline figure stays with the three inputs chosen before the comparison.

![Ten model families](../outputs/figures/validation_harvest_models.png)

**A second climate dataset (ERA5-Land).** I recomputed SPEI from ERA5-Land precipitation and
temperature (Hargreaves reference ET). Over vegetated cells, monthly SPEI-12 agrees with the main
version at ρ = 0.69, and the direction of the 2001–2024 trend agrees in 78% of cells. Over the
whole region agreement is only 0.47. The reason is rainfall itself: in hyper-arid cells, CHIRPS
and ERA5-Land disagree about rare rain events (ρ = 0.56 for 12-month rainfall). Desert SPEI values
should be read with that in mind. The hidden-drought ranking hardly changes with ERA5-Land (ρ =
0.85, 21 of the top 30 cells kept).

**An independent irrigation map (GFSAD1000, 2010).** This check does not support the
hidden-drought map. After quality screening, the green-through-drought share does not correlate
with the share of cropland the map marks as irrigated (ρ = −0.02). It did weakly (ρ = 0.19) before
screening. The map is a single year at 1 km, and it is known to miss centre-pivot fields in the
desert and small groundwater-irrigated plots, which is where the strongest signals are. So for now
the hidden-drought cells are supported by place names and by yields, not by this map. An
irrigation map that tracks change through time (for example from Landsat) would be the proper
test.

**GRACE uncertainty and other solutions.** The CSR, GFZ and JPL spherical-harmonic solutions give
the same long-term trends as the JPL mascons over 2002–2016. Iran ranges from −16 to −21 km³/yr,
Saudi Arabia from −12 to −16, Iraq from −5.3 to −5.8 and Algeria from −4.4 to −6.2. The ± values
in the ledger use the mascon uncertainties: errors are linked within one ~3° mascon and
independent between mascons. All droughts in the table are more than twice their uncertainty.
Saudi Arabia 2021 (3 ± 10 km³) and Tunisia 2021 (2 ± 2 km³) are not, so I do not report them as
storage losses.

## Sensitivity to my own choices

Moving the dry and green thresholds (SPEI-6 from −0.8 to −1.3, VCI from 0.4 to 0.6) leaves the
hidden-drought ranking nearly unchanged (ρ ≥ 0.94, 27 of the top 30 cells kept). The reference
period matters more. Using 2001–2015 or 2006–2024 instead of 2001–2020 gives ρ = 0.63–0.72, with
only 12–19 of the top 30 cells kept, so individual cells should not be over-read. The ledger
events survive every event definition I tried. Their size moves within a range: Iraq 2008 12–26
km³, Iran 2021–23 68–90 km³, Algeria 2020–24 42–52 km³ (`outputs/tables/sensitivity_*.csv`).

**In brief.** The regional patterns hold up, and so do the trends and the large storage losses.
Single-cell values, desert SPEI and the smaller ledger entries are not. This is an open,
reproducible analysis, not a peer-reviewed dataset; cite it as such.

## What is new here, and what is not

The pieces are established. SPEI, VCI and GRACE drought indices all have large literatures. GRACE
depletion in the region has been measured before: Voss et al. (2013) for the Tigris–Euphrates,
Joodaki et al. (2014) for the Middle East, Ouatiki et al. (2022) for Morocco. Post-drought
recovery has been tracked in California's Central Valley (Alam et al., 2021). To my knowledge, two
things have not been done for MENA:

* an event-by-event ledger of the storage each country drew down during each drought, separated
  from the background decline, with recovery measured two years later;
* a regional map of where vegetation stays green through drought, read together with where water
  use exceeds rainfall. Together the two layers separate groundwater-buffered agriculture from
  river-fed agriculture that inherits drought from upstream.

## How each choice stands against the literature

| Step | What is done here | Basis in the literature | Where it departs, and why |
|---|---|---|---|
| Testing gap filling | Observed values hidden in the shapes real gaps take, then restored and scored | Standard design for remote-sensing time series (Kandasamy et al., 2013; Moreno-Martínez et al., 2020) and for GRACE (Lecomte et al., 2024) | Gap shapes copied from this record's own cloud and mission gaps, not drawn at random |
| NDVI gaps | Ten methods compared; boosted trees on neighbours, climate and season chosen | Whittaker smoother (Eilers, 2003; Atzberger and Eilers, 2011), DINEOF (Beckers and Rixen, 2003), KNN (Troyanskaya et al., 2001), MICE (van Buuren and Groothuis-Oudshoorn, 2011), missForest (Stekhoven and Bühlmann, 2012) | The winner is a learned model rather than a smoother; it wins all five repeats |
| GRACE gaps | A water-balance bridge of my own design for short gaps; its average with an EOF-climate-SSA reconstruction for the 11-month mission gap | The families compared by Lecomte et al. (2024): trend plus seasonal fit, SSA (Kondrashov and Ghil, 2006; Yi and Sneeuw, 2021) and autoregressive prediction; climate-driven reconstruction (Humphrey and Gudmundsson, 2019) | The bridge is new. It cuts the 11-month error to 1.06 cm, against 1.35 for the best published method and 1.53 for autoregressive prediction, the best in the global test of Lecomte et al. Errors are at the low end of the 0.9–1.7 cm range they report |
| Optimism of the winner | Method chosen without the gap it is scored on; ledger error scaled up accordingly | Selection bias in model choice (Cawley and Talbot, 2010) | — |
| Uncertainty of filled values | Benchmark error carried into the storage ledger's uncertainty | Multiple imputation is the general remedy (Rubin, 1987) | A single fill plus its measured error is used instead, because the error of each method is known directly from the benchmark |
| Drought indices | VCI (Kogan, 1995) with drought below 0.35; SPEI (Vicente-Serrano et al., 2010) | 0.35 is the VCI threshold used operationally by Kenya's drought authority (Klisch and Atzberger, 2016) | VCI is detrended per cell, because greening and irrigation expansion raise NDVI over time and would otherwise make early years look dry; this is an adaptation of the standard index |
| Harvest losses | Production and yield departures from a log-linear trend, at least 15% below | Log-linear and linear detrending are the common choices (Lu et al., 2017) | Production is preferred to yield: in drought, rain-fed fields are abandoned, which yield does not record (JRC, 2021, on northern Syria and Iraq) |
| Testing on harvests | Each year left out; trend, scaling and gap filling refitted without it; model family chosen by inner folds | Leakage from preprocessing on the full data (Kaufman et al., 2012; Kapoor and Narayanan, 2023); nested leave-one-year-out for national grain yields (Meroni et al., 2021) | — |
| Choice of model | Ten families compared; plain ridge kept | Meroni et al. (2021) found simple benchmarks beat many machine-learning models on small national yield data | — |

## Limits

* **The vegetation drought index uses 2001–2020 as its reference.** It also removes each cell's
  linear NDVI trend, because large parts of the region greened over the period (irrigation
  expansion, CO₂, wetter recent years in the south). Without that, early years read as drought and
  recent years as normal. The price is that slow, real degradation is partly removed as well.
* **VCI responds to any loss of vegetation.** In Syria after 2012, low values also reflect
  farmland abandoned during the conflict, not only drought.
* **GRACE mascons are about 3° across.** Country totals are meaningful; single 1° cells are not,
  and I found no cell-level relationship between the green-through-drought share and GRACE trends.
  Countries smaller than ten cells are left out of the ledger. Northern Iran's totals may include
  some leakage from the shrinking Caspian Sea.
* **"Drought" in the ledger is meteorological** (SPEI-12). The storage loss comes from less
  recharge and from more pumping; GRACE cannot separate the two.
* **TerraClimate reference evapotranspiration is a model product at about 4 km**, and CHIRPS is
  less reliable over high mountains. Both matter most in the Atlas and the Zagros.

## Repository contents

`data/` holds the Earth Engine exports:

| File | What it is |
|---|---|
| `mena_monthly_grid_2001_2024.parquet` | NDVI (vegetated pixels only, MOD13A3), CHIRPS rainfall, and TerraClimate reference and actual ET, water deficit, soil moisture, VPD, PDSI and maximum temperature, per cell and month |
| `mena_cells.csv` | cell centre, country, land, vegetation and cropland fractions (MCD12Q1, 2015) |
| `mena_grace_2002_2024.parquet` | GRACE/GRACE-FO terrestrial water storage, JPL mascons (CRI) |
| `mena_wapor_2018_2025.parquet` | FAO WaPOR v3 actual evapotranspiration and interception, dekadal |
| `mena_ndvi_qa_2001_2024.parquet` | NDVI screened with MODIS SummaryQA, and the share of vegetated pixels that passed |
| `naturalearth_50m_countries_region.geojson` | Natural Earth 1:50m land and border outlines for the maps (public domain) |
| `validation/` | ERA5-Land, GRACE CSR/GFZ/JPL and uncertainty, GFSAD1000, FAOSTAT (with flags), national series |

They were exported with `notebooks/01_earth_engine_export.ipynb` and
`notebooks/02_validation_export.ipynb`.

```
src/mena_drought/
    quality.py         MODIS QA screening, spike removal, completeness
    gapfill.py         gap filling, and the benchmark that chooses between methods
    imputers.py        KNN, MICE, missForest, DINEOF, Whittaker, SSA and EOF climate regression
    indices.py         SPEI, SPI, VCI and detrended VCI, standardised per cell and calendar month
    hidden_drought.py  response time, green-through-drought share and its significance test
    ledger.py          country storage from GRACE, drought events, drawdown and recovery
    grid_maps.py       cell maps with borders traced from the grid
scripts/
    gapfill_benchmark.py  scores the gap-filling methods, records the choice and checks it
    build_outputs.py      main results
    validate.py           yields, harvest losses, ERA5-Land, irrigation map, GRACE uncertainty
    harvest_models.py     nested comparison of ten model families for the harvest check
    sensitivity.py        thresholds, reference period, event definition
    country_series.py     national series for every country
notebooks/01_earth_engine_export.ipynb
notebooks/02_validation_export.ipynb
```

## References

* Alam, S., Gebremichael, M., Ban, Z., Scanlon, B. R., Senay, G., Lettenmaier, D. P. (2021).
  Post-drought groundwater storage recovery in California's Central Valley. *Water Resources
  Research*, 57. https://doi.org/10.1029/2021WR030352
* Atzberger, C., Eilers, P. H. C. (2011). A time series for monitoring vegetation activity and
  phenology at 10-daily time steps covering large parts of South America. *International Journal
  of Digital Earth*, 4(5), 365–386.
* Beckers, J.-M., Rixen, M. (2003). EOF calculations and data filling from incomplete
  oceanographic datasets. *Journal of Atmospheric and Oceanic Technology*, 20(12), 1839–1856.
* Cawley, G. C., Talbot, N. L. C. (2010). On over-fitting in model selection and subsequent
  selection bias in performance evaluation. *Journal of Machine Learning Research*, 11, 2079–2107.
* Eilers, P. H. C. (2003). A perfect smoother. *Analytical Chemistry*, 75(14), 3631–3636.
* Humphrey, V., Gudmundsson, L. (2019). GRACE-REC: a reconstruction of climate-driven water storage
  changes over the last century. *Earth System Science Data*, 11, 1153–1170.
  https://doi.org/10.5194/essd-11-1153-2019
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
* Yi, S., Sneeuw, N. (2021). Filling the data gaps within GRACE missions using singular spectrum
  analysis. *Journal of Geophysical Research: Solid Earth*, 126, e2020JB021227.

Data: MODIS MOD13A3 and MCD12Q1/MCD12C1 (NASA LP DAAC), CHIRPS (UCSB Climate Hazards Center),
TerraClimate (Abatzoglou et al., 2018), GRACE/GRACE-FO JPL mascons (Watkins et al., 2015), FAO
WaPOR v3, country boundaries from US Department of State LSIB 2017, all accessed through Google
Earth Engine. Map outlines: Natural Earth 1:50m (public domain).

Ines Gasmi · [ines-gasmi.netlify.app](https://ines-gasmi.netlify.app)
