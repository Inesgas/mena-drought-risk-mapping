# Hidden drought in the Middle East and North Africa

Where irrigation keeps fields green through drought, standard drought maps show nothing wrong. The
cost is paid from rivers, reservoirs and aquifers, and it only becomes visible when wells fail.
This project maps where that happens across the Middle East and North Africa and measures how much
stored water each drought has cost, using 24 years of satellite data (2001–2024).

![Where crops stay green through meteorological drought](outputs/figures/hidden_drought_map.png)

## Key findings

* **Thirty places stay green through drought far more often than chance allows.** They are the
  irrigated heartlands of the region: the Nile valley and Delta, Khuzestan, Kerman–Rafsanjan, the
  Zagros valleys and Caspian lowlands of Iran, Qassim and Al-Jouf in Saudi Arabia, and the
  Mafraq–Azraq farms in Jordan.
* **Droughts leave a lasting water debt.** Beyond the long-term decline, Iraq lost 26 km³ of
  stored water in the 2008 drought and only 5% had returned two years later. Iran lost 68 km³ in
  2021–23, Algeria 42 km³ and Morocco 27 km³ in the drought that began in 2019–20.
* **The Maghreb is drying fastest.** The climatic water balance fell significantly in 84% of
  Morocco and 78% of Algeria. Morocco, Algeria, Tunisia and Syria are the only countries with a
  significant national drying trend since 2001.
* **Not all irrigated land is protected.** The Nile valley and Khuzestan, fed by large dams, stay
  green through local drought. Mesopotamia uses almost as much water beyond its rainfall but
  collapses when the upper Tigris and Euphrates are dry.
* **Vegetation remembers.** In 93% of vegetated land, vegetation follows the water balance of the
  past 6 to 12 months, so monitoring built on one- to three-month rainfall deficits misses most
  agricultural drought.

## Drought has a water bill

GRACE/GRACE-FO satellites weigh the water stored on land. Summed by country and set against each
drought, they show what every dry spell drew from storage, over and above the long-term decline
(±1σ, measurement and gap-filling error):

| Drought | Storage lost beyond the trend | Back after two years |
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

Long-term losses run at 18 km³ a year in Iran, 14 in Saudi Arabia, 7 in Algeria and 4 in Libya.
The near-zero recovery after 2008 in Iraq and after 2014 in Syria is the central point: those
droughts were paid for with water that has not come back.

## Where the water comes from

![Water used beyond local rainfall](outputs/figures/et_beyond_rain_map.png)

FAO WaPOR evapotranspiration exceeds local rainfall in 96 grid cells, by up to 760 mm a year in
the Nile Delta. Read together with the map above, this separates two kinds of farming that both
look irrigated from space. Dam-fed systems (the Nile, the Karun) stay green when it does not rain
locally. Mesopotamia inherits drought from upstream, and Iraq's vegetation collapsed in 2008 and
again in 2021–22.

## A drying climate

![Change in the climatic water balance](outputs/figures/spei_trend_map.png)

The annual climatic water balance (SPEI-12) fell significantly in 35% of vegetated land between
2001 and 2024, concentrated where rain-fed farming depends on it. Every year since 2021 has been a
drought year in Morocco, Algeria and Tunisia.

![Drought by country](outputs/figures/country_spei_all.png)

National series cover all 22 Arab League members, Western Sahara and Iran, each averaged over its
own borders, so small countries such as Qatar, Bahrain and Palestine are included even where the
1° grid cannot resolve them. In the Gulf, where rainfall is below 110 mm a year, the index mostly
reflects heat and evaporative demand.

## How far the results can be trusted

* **Against harvests.** Spring conditions on cropland separate years when wheat and barley
  production fell 15% or more below trend from normal years with an AUC of 0.86 (official FAO
  figures, 148 country-years, each year left out in turn): 0.99 in Algeria, 0.97 in Syria, 0.94 in
  Morocco, 0.90 in Tunisia and 0.87 in Iraq. Scored on yield alone the AUC is 0.75, because in a dry
  year much of the loss is fields that are never harvested. In irrigated Egypt and Saudi Arabia
  spring conditions do not relate to harvests, as expected.
* **Against other data.** The hidden-drought ranking holds with ERA5-Land climate (ρ = 0.85), and
  GRACE trends agree across the CSR, GFZ and JPL solutions.
* **Data quality.** NDVI is screened with the MODIS quality band, outliers are removed, and gaps
  are filled with the method that won a benchmark of eleven candidates (nine for GRACE). Every
  filled value is flagged and its error carried into the uncertainty.
* **Where to be careful.** Single 1° cells, desert SPEI values and the smaller storage losses are
  less certain than the regional patterns. An independent irrigation map from 2010 does not
  confirm the hidden-drought cells, most likely because it misses desert pivot fields.

Full details of the screening, gap filling, validation, sensitivity tests and limits are in
[docs/methods.md](docs/methods.md).

![Gap-filling benchmark](outputs/figures/gapfill_benchmark.png)

## What is new

The building blocks are established; SPEI, VCI and GRACE have long literatures, and GRACE
depletion in the region has been measured before (Voss et al., 2013; Joodaki et al., 2014). Two
things had not been done for the region as a whole: an event-by-event ledger of the storage each
country drew down in each drought, net of the background decline and with recovery measured
afterwards; and a map of where vegetation stays green through drought, read together with where
water use exceeds rainfall.

## Data

Built in Google Earth Engine from MODIS, CHIRPS, TerraClimate, GRACE/GRACE-FO JPL mascons and FAO
WaPOR v3, with ERA5-Land, GFSAD and FAOSTAT for validation; map outlines from Natural Earth. All
inputs, code and outputs are in this repository (`data/`, `src/`, `scripts/`, `outputs/`).

The companion project
[mena-drought-early-warning](https://github.com/Inesgas/mena-drought-early-warning) uses the same
data to forecast drought one to six months ahead.

## References

* Joodaki, G., Wahr, J., Swenson, S. (2014). Estimating the human contribution to groundwater
  depletion in the Middle East, from GRACE data, land surface models, and well observations.
  *Water Resources Research*, 50. https://doi.org/10.1002/2013WR014633
* Kogan, F. N. (1995). Application of vegetation index and brightness temperature for drought
  detection. *Advances in Space Research*, 15(11).
* Vicente-Serrano, S. M., Beguería, S., López-Moreno, J. I. (2010). A multiscalar drought index
  sensitive to global warming: the Standardized Precipitation Evapotranspiration Index. *Journal
  of Climate*, 23(7).
* Voss, K. A., Famiglietti, J. S., Lo, M., de Linage, C., Rodell, M., Swenson, S. C. (2013).
  Groundwater depletion in the Middle East from GRACE with implications for transboundary water
  management in the Tigris-Euphrates-Western Iran region. *Water Resources Research*, 49(2).
  https://doi.org/10.1002/wrcr.20078

Further references are listed in [docs/methods.md](docs/methods.md).

Ines Gasmi · [ines-gasmi.netlify.app](https://ines-gasmi.netlify.app)
