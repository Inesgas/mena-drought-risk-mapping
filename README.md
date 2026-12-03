# Hidden drought in the Middle East and North Africa

Irrigated land stays green in a drought, so drought maps based on vegetation show nothing wrong
there. The water still has to come from somewhere: rivers, reservoirs and aquifers. That cost stays
invisible until wells run dry. Using satellite records for 2001–2024, this study maps where drought
is hidden in this way across the Middle East and North Africa, and measures how much stored water
each major drought has cost each country.

![Where crops stay green through meteorological drought](outputs/figures/hidden_drought_map.png)

## Summary

* Thirty places stay green through drought far more often than chance would allow. They are the
  region's irrigated heartlands: the Nile valley and Delta; Khuzestan, Kerman–Rafsanjan, the
  Zagros valleys and the Caspian lowlands in Iran; Qassim and Al-Jouf in Saudi Arabia; and the
  Mafraq–Azraq farms in Jordan.
* Major droughts drew heavily on stored water, beyond the long-term decline already under way.
  Iraq lost 26 km³ in the 2008 drought, and two years later only 5% had come back. Iran lost 68 km³
  in 2021–23, Algeria 42 km³ and Morocco 27 km³ in the drought that began in 2019–20.
* The Maghreb is drying fastest. The climatic water balance has fallen significantly across 84% of
  Morocco and 78% of Algeria. Morocco, Algeria, Tunisia and Syria are the only countries with a
  significant national drying trend since 2001.
* Irrigation does not protect everywhere. Farming fed by large dams (the Nile, the Karun in
  Khuzestan) rides out local drought. Mesopotamia draws almost as much water beyond its own
  rainfall, but it fails when the upper Tigris and Euphrates are dry.
* In 93% of vegetated land, vegetation responds to the water balance of the previous 6 to 12
  months. Monitoring based on one- to three-month rainfall deficits therefore misses most
  agricultural drought.

## 1. The question

Drought monitoring in the region relies mainly on rainfall indices and on vegetation greenness.
Both work on rain-fed land. Where crops are irrigated, a meteorological drought can pass without
any visible stress, because the deficit is paid with surface water or groundwater. The study asks
three questions:

1. Where does vegetation stay green through meteorological drought more often than chance
   allows?
2. How much stored water did each major drought cost, and how much of it came back?
3. How reliable are these answers when tested against independent data?

## 2. Data and approach

All data come from public satellite and climate archives, processed on a 1° grid (about 100 km)
covering 22 Arab League members, Western Sahara and Iran.

| Question | Data | Method |
|---|---|---|
| Is it dry? | CHIRPS rainfall, TerraClimate evaporation | SPEI, the climatic water balance at 1–24 months (Vicente-Serrano et al., 2010); a month is dry when SPEI-6 ≤ −1 |
| Is it green? | MODIS NDVI, screened for cloud and snow | Vegetation Condition Index (Kogan, 1995) with each cell's greening trend removed; green means VCI ≥ 0.5 |
| Hidden drought | Both of the above | The share of dry months a cell stays green, tested against the regional rate with a binomial test (corrected for autocorrelation, 10% false-discovery rate) |
| Water drawn from storage | GRACE/GRACE-FO total water storage | Country storage set against each drought, net of the long-term trend; recovery measured two years later |
| Where the water comes from | FAO WaPOR evapotranspiration | Water used beyond local rainfall |

Satellite records have gaps: cloudy months for NDVI, and 43 missing months for GRACE, including the
11-month break between the two missions in 2017–18. Each gap was filled with the method that best
restored observed values hidden on purpose in the same shapes as the real gaps. For NDVI, eleven
candidate methods were tested; for GRACE, eleven, including the techniques recommended in recent
comparisons. Every filled value is flagged, and its measured error is carried into the uncertainty
of the results.

## 3. Results

### 3.1 Where drought is hidden

Thirty cells (map above) stay green through more dry months than the regional rate can explain,
at a 10% false-discovery rate. Nine are in Egypt along the Nile, eleven in Iran's
irrigated plains and valleys, and the rest in Saudi Arabia, Jordan, Libya and Sudan. Five of the
Sudanese cells cannot be explained by irrigation and are probably noise at the edge of the
vegetation mask.

### 3.2 The water bill of each drought

Summed over each country, GRACE shows how much water each drought drew from storage beyond the
long-term decline (±1σ, including measurement and gap-filling error):

| Drought | Storage lost beyond the trend | Recovered after two years |
|---|---|---|
| Iraq, 2008 | 26 ± 5 km³ | 5% |
| Syria, 2008–09 | 7 ± 3 km³ | 50% |
| Syria, 2014 | 11 ± 3 km³ | 7% |
| Libya, 2021–22 | 13 ± 6 km³ | 92% |
| Iraq, 2021–22 | 33 ± 5 km³ | not yet measurable |
| Iran, 2021–23 | 68 ± 9 km³ | not yet measurable |
| Morocco, 2019–24 | 27 ± 3 km³ | drought ongoing |
| Algeria, 2020–24 | 42 ± 7 km³ | drought ongoing |

![Storage and droughts](outputs/figures/storage_and_droughts.png)

On top of these drought losses, storage is falling steadily: by 18 km³ a year in Iran, 14 in Saudi
Arabia, 7 in Algeria and 4 in Libya. The most important result is the near-absence of recovery
after the 2008 drought in Iraq and the 2014 drought in Syria. Those droughts were paid for with
water that has not come back.

### 3.3 Where the water comes from

![Water used beyond local rainfall](outputs/figures/et_beyond_rain_map.png)

In 96 cells, evapotranspiration exceeds local rainfall, by up to 760 mm a year in the Nile Delta.
Combined with the hidden-drought map, this separates two kinds of irrigated farming that look
alike from space. Dam-fed systems on the Nile and the Karun stay green when local rain fails.
Mesopotamia depends on flows from upstream, and its vegetation collapsed in both 2008 and
2021–22.

### 3.4 A drying climate

![Change in the climatic water balance](outputs/figures/spei_trend_map.png)

Between 2001 and 2024, the annual water balance (SPEI-12) fell significantly across 35% of
vegetated land, mostly where farming depends on rain. Every year since 2021 has been a drought year
in Morocco, Algeria and Tunisia. National series were computed for every country over its own
borders, so small countries such as Qatar, Bahrain and Palestine are included even where the 1°
grid cannot resolve them. In the Gulf, with less than 110 mm of rain a year, the index mostly
reflects heat and evaporative demand.

![Drought by country](outputs/figures/country_spei_all.png)

### 3.5 How long vegetation remembers

![Response time of vegetation to the water balance](outputs/figures/response_time_map.png)

Across 93% of vegetated land, vegetation tracks the water balance of the past 6 to 12 months, not
the past one to three. Short rainfall deficits are therefore a poor guide to crop and pasture
condition.

## 4. How reliable are the results?

* **Against harvests.** Spring conditions on cropland separate years when wheat and barley
  production fell 15% or more below trend from normal years with an AUC of 0.86 (official FAO
  figures, 154 country-years, each year tested on a model that never saw it). By country: 0.98 in
  Syria, 0.96 in Algeria, 0.94 in Morocco, 0.90 in Tunisia and 0.86 in Iraq. Scored against yield
  alone, the AUC drops to 0.73. In a drought year much of the loss is fields that are never
  harvested, and a yield figure does not count them. Ten model families were compared; none did
  better than a simple linear model.
* **Against other data.** The hidden-drought ranking holds when ERA5-Land replaces CHIRPS and
  TerraClimate (Spearman ρ = 0.85). GRACE trends agree across three independent processing centres
  (CSR, GFZ, JPL).
* **Against my own choices.** Moving the dry and green thresholds barely changes the ranking
  (ρ ≥ 0.94). The reference period matters more (ρ = 0.63–0.72), so individual cells should be
  read with care.
* **Gap filling.** The benchmark and its results are shown below. The best GRACE method was also
  checked for the optimism that comes from choosing a winner, and the storage uncertainty was
  widened to match.

![Gap-filling benchmark](outputs/figures/gapfill_benchmark.png)

**Where to be careful.** Regional patterns, trends and the large storage losses are solid. Single
1° cells, SPEI in deserts and the smaller ledger entries are less certain. An independent
irrigation map from 2010 does not confirm the hidden-drought cells, most likely because it misses
recent desert pivot fields.

## 5. What this means, and for whom

**Ministries of water and agriculture**

* In Iraq and Syria, droughts have left a storage deficit that did not recover. Drought plans
  should count groundwater and reservoir drawdown as a drought impact in its own right, not only
  crop losses. The Tigris–Euphrates basin needs drought agreements with upstream countries,
  because Mesopotamian farming fails when upstream flows fail.
* In Morocco and Algeria, the 2019–24 drought has already cost 27 and 42 km³. With the water
  balance falling across most of both countries, groundwater use in the hidden-drought zones needs
  to be measured and managed before the next drought rather than during it.
* In Iran and Saudi Arabia, the steady decline (18 and 14 km³ a year) is larger than most single
  droughts. Groundwater-fed irrigation is drawing down a reserve that droughts then make worse.

**Drought monitoring and early-warning services**

* Vegetation indices understate drought in irrigated areas. The 30 hidden-drought places need a
  storage or water-use indicator alongside greenness.
* Indices over 6 to 12 months match vegetation better than the one- to three-month indices most
  bulletins use.
* Crop losses should be tracked as production, not yield. Yield misses the fields that are
  abandoned in dry years.

**Humanitarian and development partners**

* Anticipatory action for rain-fed farmers in the Maghreb, Syria and northern Iraq can rely on
  spring vegetation and water balance, which identify production losses well. In irrigated Egypt
  and Saudi Arabia, the same signals say little about harvests, so other triggers are needed.

## 6. Way forward

1. **Field validation of the storage ledger** with well levels and reservoir records from
   national agencies, starting with Morocco, Jordan and Iraq.
2. **Finer resolution for small countries.** Sentinel-2 and WaPOR at 100 m or finer would resolve
   Palestine, Lebanon, Jordan and the Gulf states, which the 1° grid cannot.
3. **An up-to-date irrigation map** to test the hidden-drought cells. The 2010 map misses recent
   expansion of desert pivots.
4. **Sub-national production data** to move the harvest check from countries to provinces.
5. **Regular updates.** Every component can be rerun each month as new satellite data arrive.
   This turns the study into a monitoring product.

## Data

Google Earth Engine archives of MODIS, CHIRPS, TerraClimate, GRACE/GRACE-FO (JPL mascons) and FAO
WaPOR v3; ERA5-Land, GFSAD and FAOSTAT for validation; map outlines from Natural Earth. Inputs,
code and outputs are all in this repository (`data/`, `src/`, `scripts/`, `outputs/`). Full methods,
checks, limits and their basis in the literature are in [docs/methods.md](docs/methods.md).

The companion study,
[mena-drought-early-warning](https://github.com/Inesgas/mena-drought-early-warning), uses the same
data to forecast drought one to six months ahead.

## References

* Joodaki, G., Wahr, J., Swenson, S. (2014). Estimating the human contribution to groundwater
  depletion in the Middle East, from GRACE data, land surface models, and well observations.
  *Water Resources Research*, 50. https://doi.org/10.1002/2013WR014633
* Kogan, F. N. (1995). Application of vegetation index and brightness temperature for drought
  detection. *Advances in Space Research*, 15(11).
* Lecomte, H., Rosat, S., Mandea, M. (2024). Gap filling between GRACE and GRACE-FO missions:
  assessment of interpolation techniques. *Journal of Geodesy*, 98, 107.
* Vicente-Serrano, S. M., Beguería, S., López-Moreno, J. I. (2010). A multiscalar drought index
  sensitive to global warming: the Standardized Precipitation Evapotranspiration Index. *Journal
  of Climate*, 23(7).
* Voss, K. A., Famiglietti, J. S., Lo, M., de Linage, C., Rodell, M., Swenson, S. C. (2013).
  Groundwater depletion in the Middle East from GRACE with implications for transboundary water
  management in the Tigris-Euphrates-Western Iran region. *Water Resources Research*, 49(2).
  https://doi.org/10.1002/wrcr.20078

Further references are listed in [docs/methods.md](docs/methods.md).

Ines Gasmi · [ines-gasmi.netlify.app](https://ines-gasmi.netlify.app)
