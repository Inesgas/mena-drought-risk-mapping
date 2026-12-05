# Hidden drought in the Middle East and North Africa

### Green fields, empty aquifers: what 24 years of satellite data reveal about the water each drought really costs

In the summer of 2008, Iraq was in the grip of a severe drought. Its rivers ran low, its rain-fed
wheat in the north failed, and the country drew 16 km³ of water from its soils, aquifers and
reservoirs, half as much again as the Mosul Dam holds when full. Two years later none of that water
had come back.

Almost none of this shows on a standard drought map. Those maps look for brown vegetation, and
where farms are irrigated, vegetation stays green. The drought is still there; it has simply moved
underground, into falling water tables and shrinking reservoirs, where nobody sees it until a well
runs dry.

This study goes looking for that hidden drought across the Middle East and North Africa. It
combines satellite records of rainfall, vegetation and the weight of water stored on land, from
2001 to 2024, on a grid of 0.25° cells (about 25 km across), to answer three questions: **where is drought hidden, how much water has each
drought cost, and can these answers be trusted?**

![Where vegetation stays green through meteorological drought](outputs/figures/hidden_drought_map.png)

## Five things the satellites show

**1. About a hundred places stay green when they should be dry, and half of them are irrigated.**
Across the region, 378 cells, grouped in 101 areas, stay green through drought far more often than
chance can explain. In 32 of those areas, holding 178 cells, the land evaporates far more water than
falls on it: the Nile valley and Delta, the Gezira scheme in Sudan, the southern marshes of Iraq,
Golestan, Khuzestan and the Kerman pistachio belt in Iran, and the farms of Tabuk and Al-Ahsa in
Saudi Arabia. Most of the others are not irrigated at all. The Caspian lowlands and the Zagros
receive enough rain to stay green, the Jabal al-Akhdar in Libya lives on springs, and part of the
Sudanese savanna is most likely noise.

**2. Every major drought leaves a water debt, and some debts are never repaid.** Iran lost 45 km³ of
stored water in the 2021–23 drought. Morocco has lost 22 km³ since 2019, about as much as all of
its dams can hold. Iraq's 2008 loss never came back, and Syria's in 2014 barely did.

**3. The Maghreb is drying faster than anywhere else in the region.** The climatic water balance
has fallen significantly over 83% of Morocco's vegetated land and 93% of Algeria's since 2001. Every
year since 2021 has been a drought year in Morocco, Algeria and Tunisia.

**4. Irrigation is not one thing.** Farming fed by large dams, on the Nile and the Karun, rides
out local drought. Mesopotamia uses almost as much water beyond its own rainfall, yet it collapses
whenever the upper Tigris and Euphrates run dry. Its protection depends on decisions taken
upstream.

**5. Vegetation remembers the past year, not the past month.** Across 89% of vegetated land, plant
condition follows the water balance of the previous 6 to 12 months. Drought bulletins built on
one- to three-month rainfall deficits are looking at the wrong time scale.

## How the hidden drought was found

The idea is simple. A month is *dry* when the climatic water balance, rainfall minus atmospheric
demand, falls well below normal (SPEI-6 ≤ −1; Vicente-Serrano et al., 2010). Vegetation is *green*
when it sits in the upper half of its own historical range (VCI ≥ 0.5; Kogan, 1995). On rain-fed
land the two rarely coincide: when it is dry, vegetation browns. A place that stays green through
dry month after dry month is getting water from somewhere other than the season's rain: a river, an
aquifer, a spring, or simply rain so plentiful that a dry spell never runs it short.

For each of the 4,189 vegetated 0.25° cells in the region, I counted how often that happens and
compared it with the regional rate, using a binomial test adjusted for the fact that dry months
come in runs, with a 10% false discovery rate across the whole map. 378 cells pass. Neighbouring
cells share their weather and their water, so the honest unit is the area they form: 101 areas,
17 of them with four cells or more. To tell irrigation from the rest, each area was checked against
the water it actually uses (FAO WaPOR evapotranspiration minus rainfall). In 32 areas, holding 178
cells, the land uses more than 100 mm a year beyond its rain, the signature of irrigation or
wetland. In 46 areas, holding 168 cells, it uses no more than falls on it. The largest of these is
the Caspian lowland, wet enough to stay green through a dry spell; others are the Zagros uplands,
the Jabal al-Akhdar in Libya, an upland of forest and springs, and about two dozen Sudanese cells
on the Darfur–Kordofan border that are most likely noise in the vegetation record. The test finds
places where vegetation is cut loose from the rain; the water budget says which of them are
irrigated.

## The water bill

The GRACE and GRACE-FO satellites measure tiny changes in Earth's gravity as water moves through
the ground, rivers and reservoirs. Summed over a country, they show how much stored water each
drought consumed. For each drought, I measured the fall from the three months before it to the
lowest three-month average during it, corrected that low point for the noise in the measurements,
and subtracted the decline that was already under way, so that the numbers below are the
drought's own cost:

| Drought | Water lost from storage, beyond the long-term decline | Back two years later |
|---|---|---|
| Iraq, 2008 | 16 ± 2 km³ | none |
| Syria, 2008–09 | 6 ± 2 km³ | 57% |
| Syria, 2014 | 8 ± 1 km³ | 15% |
| Libya, 2021–22 | 7 ± 3 km³ | all |
| Syria, 2021–22 | 12 ± 1 km³ | 32% |
| Iraq, 2021–22 | 15 ± 2 km³ | too recent to tell |
| Iran, 2021–23 | 45 ± 4 km³ | too recent to tell |
| Morocco, 2019–24 | 22 ± 2 km³ | drought ongoing |
| Algeria, 2020–24 | 26 ± 3 km³ | drought ongoing |

![Storage and droughts](outputs/figures/storage_and_droughts.png)

Two patterns stand out. First, the droughts sit on top of a steady decline that is, in places,
just as serious: Iran loses 19 km³ a year, Saudi Arabia 14, Algeria 7 and Libya 4, drought or no
drought. Part of Iran's figure is probably the Caspian Sea, whose falling level the satellites
cannot fully separate from the land beside it; south of 35.5°N, out of its reach, Iran still loses
11 km³ a year. Second, recovery is the exception. Libya refilled completely after 2022, but Iraq
after 2008 and Syria after 2014 and 2021–22 did not. In those countries, each drought permanently lowered the
reserve that the next one would draw on.

## Where the water comes from

![Water used beyond local rainfall](outputs/figures/et_beyond_rain_map.png)

FAO's WaPOR data show where land evaporates more water than falls on it as rain: a third of the
vegetated cells, and 721 of them by more than 100 mm a year. The Nile Delta uses a typical 840 mm
a year more than it receives; the Mesopotamian Marshes, open water under a desert sun, up to
1,900 mm. Laid over the hidden-drought map,
this reveals two very different kinds of irrigated farming. The Nile and the Karun are fed by
large dams that buffer them from local drought. Mesopotamia is just as thirsty but has no such
buffer: when the rivers coming from upstream shrink, its vegetation collapses, as it did in 2008
and again in 2021–22.

## A region drying from the west

![Change in the climatic water balance](outputs/figures/spei_trend_map.png)

Between 2001 and 2024, the water balance of the calendar year fell significantly across 32% of
vegetated land, and across 22% even when the test is made strict enough to allow for testing
thousands of cells at once. The losses cluster exactly where farming depends on rain. Morocco,
Algeria, Tunisia and Syria are the only countries with a significant national drying trend; Oman is
the only one getting significantly wetter. National series cover every Arab
League member, Western Sahara and Iran, so small countries such as Qatar and Bahrain, which have
almost no vegetated cells, are included alongside Palestine and Lebanon.

![Drought by country](outputs/figures/country_spei_all.png)

![Response time of vegetation to the water balance](outputs/figures/response_time_map.png)

The response-time map explains why short-term rainfall indices mislead. Outside the Nile valley
and parts of Yemen, vegetation almost everywhere responds to 6 to 12 months of accumulated water
balance. A wet month after a dry year does little; a dry month after a wet year does little harm.

## Can the results be trusted?

The obvious test for a drought map is whether it matches what happened on the ground. The best
long record available is national harvests.

**Harvests.** Spring conditions on cropland pick out the years in which wheat and barley
production fell at least 15% below trend with an AUC of 0.85, where 0.5 is a coin toss and 1 is
perfect (USDA estimates for nine countries, 207 country-years, each year predicted by a model that
had never seen it): 0.98 in Syria, 0.97 in Iraq, 0.94 in Morocco, 0.93 in Algeria and 0.87 in
Tunisia. The official FAO figures, which agree closely with the USDA where both exist, give 0.85
on the 154 country-years they cover. Jordan remains out of reach (0.60): its rain-fed barley is
scattered over nine small cropland cells and its losses are erratic. One finding surprised me.
Scored against *yield*, the standard measure, the same signal looks much weaker (0.77). In a drought, many farmers in the region do not
harvest a failed crop at all; they graze it or abandon it. Yield, measured only on harvested land,
never sees those fields. Production does.

![Spring conditions and harvest losses](outputs/figures/validation_harvest.png)

**Independent data.** The hidden-drought ranking holds when an entirely different climate dataset
(ERA5-Land) replaces the original (Spearman ρ = 0.80). The storage trends agree across the three
centres that process GRACE data (CSR, GFZ and JPL).

**Missing data, and a new way to fill it.** Satellites miss months: cloudy scenes for vegetation,
and an 11-month gap between the two GRACE missions in 2017–18. Rather than pick a gap-filling
method on faith, I hid real observations in the same shapes as the real gaps and asked each method
to put them back, among them the techniques recommended by the most recent comparison for GRACE
(Lecomte et al., 2024). None of the published methods uses the one thing we know for certain about
stored water: it changes by what rain brings in and evaporation takes out. So I built a method that
does. The *water-balance bridge* adds up rainfall minus evaporation across the gap, starting from
the last observed month and arriving exactly on the next one. Averaged with the best published
reconstruction, it cuts the error over the 11-month gap by 22% (1.06 cm against 1.35), and it wins
in every gap position tested. Every filled value is flagged, and the measured error of each fill
is built into the uncertainty ranges in the table above.

![Gap-filling benchmark](outputs/figures/gapfill_benchmark.png)

**What to read with care.** The regional patterns, the trends and the large storage losses hold up
under every test I ran. Single cells, SPEI values in true desert and the smaller entries in the
water bill are less certain, and the choice of reference period shifts the ranking of individual
cells. Water storage comes from satellites that see about 3° at a time, so it is measured for
countries, never for single cells. An independent irrigation map from 2010 does not confirm the
hidden-drought cells, probably because it predates much of the expansion of desert centre-pivot
farming.

## What should change

**For ministries of water and agriculture.** A drought's cost should include the water it takes
from storage, not only the crops it destroys. In Iraq and Syria, droughts have permanently lowered
groundwater and reservoir levels, and a drought plan that ignores this underestimates every future
drought. Iraq's exposure is largely decided upstream, which makes drought-sharing agreements on
the Tigris and Euphrates as important as any measure inside the country. In Morocco and Algeria,
where the current drought has already cost about as much as Morocco's entire dam capacity, groundwater
use in the irrigated zones identified here is best measured and managed now, before the next dry
spell forces the issue.

**For drought monitoring services.** Greenness alone gives a false all-clear in irrigated areas.
The hidden-drought places need a water-use or storage indicator beside the vegetation
index. Bulletins would also match vegetation far better with 6- to 12-month indices than with the
1- to 3-month indices most use today. And crop losses should be reported as production, not yield.

**For humanitarian and development partners.** Spring vegetation and water balance are reliable
early signals of harvest failure for rain-fed farmers in the Maghreb, Syria and northern Iraq, and
can anchor anticipatory action there. In irrigated Egypt and Saudi Arabia they say little about
harvests, so triggers need to be built on water supply instead.

## Where this goes next

* **Ground truth for the water bill.** Well levels and reservoir records from national agencies,
  starting with Morocco, Jordan and Iraq, would test the storage losses directly.
* **Sharper eyes for small countries.** The 0.25° grid now maps Palestine, Lebanon and Jordan
  cell by cell; Sentinel-2 and WaPOR at 100 m or finer would resolve single irrigation schemes
  and the Gulf states.
* **A current irrigation map** to confirm or reject each hidden-drought cell.
* **Provincial harvest data**, so that the harvest test moves from countries to the scale at which
  aid is targeted.
* **A living product.** Every step can be rerun as new satellite data arrive each month, turning
  this study into a regional monitoring service.

## Data and methods

Built in Google Earth Engine from MODIS, CHIRPS, TerraClimate, GRACE/GRACE-FO (JPL mascons) and
FAO WaPOR v3, with ERA5-Land, GFSAD, FAOSTAT and USDA used for validation; map outlines from Natural
Earth. Everything is computed on a 0.25° grid; the earlier 1° inputs are kept in `data/grid_1deg/`
for comparison. All inputs, code and outputs are in this repository. The full methods, every check, the
limits, and how each choice compares with the published literature are in
[docs/methods.md](docs/methods.md).

The companion study,
[mena-drought-early-warning](https://github.com/Inesgas/mena-drought-early-warning), turns the
same data into forecasts one to six months ahead.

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
