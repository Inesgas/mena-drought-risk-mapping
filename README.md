# Hidden drought in the Middle East and North Africa

### Green fields, falling water reserves: what 24 years of satellite data reveal about the water each drought really costs

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25136039.svg)](https://doi.org/10.5281/zenodo.25136039)

**Live outlook, renewed every month:** [inesgas.github.io/mena-drought-early-warning](https://inesgas.github.io/mena-drought-early-warning/)

In the summer of 2008, Iraq was in the grip of a severe drought. Its rivers ran low, its rain-fed
wheat in the north failed, and the country drew 16 km³ of water from its soils, aquifers and
reservoirs, half as much again as the Mosul Dam holds when full. Two years later none of that water
had come back.

None of that lost water shows on a standard drought map. Those maps look for brown vegetation:
they show where crops fail, not how much water was drawn from storage, and where farms are
irrigated, vegetation stays green while the reserves drain. The drought has not gone away. It has moved
into the water stored in soils, aquifers and reservoirs, where nobody sees it until a well runs dry
or a reservoir empties. Hydrologists have argued for a decade that drought in places like this is no longer a
purely natural event but one shaped by how people store and pump water (AghaKouchak et al., 2015;
Van Loon et al., 2016). What has been missing is a way to see it, place by place and drought by
drought.

This study goes looking for that hidden drought. It combines satellite records of rainfall,
vegetation and the weight of water stored on land, from 2001 to 2024, on a grid of 0.25° cells
(about 25 km across), and asks three questions: **where is drought hidden, how much water has each
drought cost, and can these answers be trusted?**

![Where vegetation stays green through meteorological drought](outputs/figures/hidden_drought_map.png)

## Five things the satellites show

**1. In 33 places, vegetation barely notices drought, and most of them are irrigated.** Across the
region, 82 cells, grouped in 33 areas, are almost as green in dry months as in their other months,
where vegetated land in general browns sharply. In 18 of those areas the land evaporates far more
water than falls on it: the Nile valley, the Fayoum and the Delta, the Gezira scheme and the Nile
north of Khartoum in Sudan, Golestan in Iran, and farms around Tabuk in Saudi Arabia. Nine are not
farms at all: the Caspian lowlands get enough rain to ride out a dry spell.

**2. Every major drought leaves a water debt, and some debts are never repaid.** Iran lost 45 km³ of
water stored on land (soils, aquifers and reservoirs together) in the 2021–23 drought. Morocco lost 22 km³ in the drought of 2019–2024, about as much as
all of its dams can hold. Iraq's 2008 loss never came back, and Syria's in 2014 barely did.

**3. The Maghreb is drying faster than anywhere else in the region.** The water balance of the
year has fallen significantly over 83% of Morocco's vegetated land and 93% of Algeria's since 2001
(63% and 81% once the test allows for checking thousands of cells at once).
Every year from 2021 to 2024 was a drought year in Morocco, Algeria and Tunisia.

**4. Irrigation is not one thing.** Farming fed by large dams, as on the Nile, rides out local
drought. Mesopotamia uses almost as much water beyond its own rainfall, yet its vegetation
collapses whenever the Tigris and Euphrates run low. Its protection is decided upstream.

**5. Vegetation remembers the past year, not the past month.** Across 89% of vegetated land, plant
condition follows the water balance of the previous 6 to 12 months. Bulletins that rely on one- to
three-month rainfall deficits alone miss most of what drives vegetation here.

## What this adds

None of the statistical methods is new. I checked each part against the published literature,
including a title-and-abstract search in December 2026, and say for each what it builds on and what
differs here.

* **Drought hidden by irrigation (closest work appeared in 2026).** That irrigation weakens the link
  between drought and greenness is well known, and studies that compare irrigated and rain-fed cropland
  show it (for example in northern China; Zhu et al., 2021). Two recent studies come closest to
  measuring it: one compares flash-drought signals from an irrigation-free land-surface model with
  satellite vegetation in an irrigated basin in China (Chen et al., 2026), and one quantifies the
  masking of drought by irrigation in crop water-use efficiency across the North China Plain (Rahman et
  al., 2026). What differs here is that the counterfactual is learned from observations rather than
  from a land-surface model, and is applied across a whole region. The comparison is made cell by
  cell: a model trained only on land
  that receives no water beyond rainfall predicts how drought-stricken each watered cell would be on
  rainfall alone. It gives the share of drought months that irrigation hides from satellite
  monitoring, country by country, flags where the counterfactual extrapolates, and shows that this
  protection fades as a drought lasts.
* **A drought water ledger (an extension of earlier work).** GRACE storage deficits have measured
  drought severity and recovery since Thomas et al. (2014), mostly for basins elsewhere; in this
  region GRACE has mainly measured long-term depletion (Voss et al., 2013; Joodaki et al., 2014), and
  for the Tigris–Euphrates basin the losses of the 2007–2018 drought and the 2019 recovery
  (Abdelmohsen et al., 2022).
  Here every drought in the region gets a bill: the water drawn down beyond the decline already
  under way, its uncertainty, and how much came back after two years.
* **An honest measure of the low point (a refinement).** Noise and trends bias GRACE drought
  indicators (Gerdener et al., 2020). I measure the low point as a three-month average and remove
  the remaining bias by simulation, which shrank some earlier estimates by a third.
* **A gap filler built on the water balance (a variant).** The year-long gap between the two GRACE
  missions is usually bridged with statistical or machine-learning reconstructions, and
  occasionally with a full hydrological model (Zhang et al., 2022). The *water-balance bridge*
  carries storage across the gap with rainfall minus evaporation and lands on the next real
  observation. Averaged with the best published reconstruction, it cuts the error over the gap by
  22% here.
* **A test that separates irrigation from natural moisture (a combination of known tools).**
  Greenness in dry months and evaporation above rainfall are both standard signs of irrigation.
  Combined with a test that compares each place with itself, allows for runs of dry months and for
  testing four thousand cells at once, and passes a placebo in which it finds nothing, they show
  that 9 of the 33 areas where vegetation ignores drought are humid land, not irrigation.

## How the hidden drought was found

A month is *dry* when the climatic water balance, rainfall minus the
atmosphere's demand for water, falls well below normal (SPEI-6 ≤ −1; Vicente-Serrano et al.,
2010). Vegetation is *green* when it sits in the upper half of its own historical range (VCI ≥ 0.5;
Kogan, 1995). On rain-fed land the two rarely meet: when it is dry, plants brown. A place whose
vegetation stays as green in dry months as in other months is getting water from somewhere other
than the season's rain. That might be a river, an aquifer or a spring, or simply rain so plentiful
that a dry spell never runs it short.

Each of the 4,189 vegetated cells is compared with itself: the odds of being green in its dry
months against the odds in its other months. Across vegetated land these odds fall to about a
quarter in a dry month. A cell that is green more often in every kind of month has both odds raised,
so general greenness cancels out and only the response to drought remains. Dry months come in runs,
so the test allows for that persistence; and when four thousand cells are tested at once, some will
pass by luck, so the threshold keeps the share of false discoveries below 10% (Benjamini and
Hochberg, 1995). 82 cells pass. To check the test, each cell's water balance was shifted by five,
eight and eleven years, which breaks any link with its vegetation: no cell passes. An earlier
version compared each cell with the regional rate instead, and flagged 378 cells; it still flagged
up to 345 when the link was broken, because it also picked out cells that are simply greener than
average, so it was replaced.

Neighbouring cells share their weather and often their water, so the honest unit is the area they
form: 33 areas, 6 of them with four cells or more. To tell irrigation from the rest, each area was
checked against FAO's WaPOR estimate of how much water it evaporates, minus the rain it receives.
In 18 areas, holding 51 cells, the land uses more than 100 mm a year beyond its rain, the
signature of irrigation or wetland: above all the Nile valley and Delta, Gezira and Golestan. In 9
areas, holding 21 cells, it uses no more than falls on it: the Caspian lowlands of Gilan and Mazandaran,
wet enough to ride out a dry spell, and a few single cells. The test finds
places where vegetation has come loose from the rain. The water budget says which of them are
irrigated.

## The water bill

The GRACE and GRACE-FO satellites measure tiny changes in Earth's gravity as water moves through
soils, aquifers and reservoirs. Summed over a country, they show how much stored water each drought
consumed. For each drought, I measured the fall from the three months before it to the lowest
three-month average during it, corrected that low point for the noise in the measurements, and
subtracted the decline that was already under way, so that what remains is the drought's own cost:

| Drought | Water lost from storage, beyond the long-term decline | Back two years later |
|---|---|---|
| Iraq, 2008 | 16 ± 2 km³ | none |
| Syria, 2008–09 | 6 ± 2 km³ | 54% |
| Syria, 2014 | 8 ± 1 km³ | 5% |
| Libya, 2021–22 | 7 ± 3 km³ | 93% |
| Syria, 2021–22 | 12 ± 1 km³ | 22% |
| Iraq, 2021–22 | 15 ± 2 km³ | too recent to tell |
| Iran, 2021–23 | 45 ± 4 km³ | too recent to tell |
| Morocco, 2019–24 | 22 ± 2 km³ | in drought to the end of the record |
| Algeria, 2020–24 | 26 ± 3 km³ | in drought to the end of the record |

![Storage and droughts](outputs/figures/storage_and_droughts.png)

These numbers fit what is known from independent work. The 2007–09 drought in the Fertile Crescent
was the worst in the instrumental record (Kelley et al., 2015), part of a long dry run in the Levant
that tree rings place among the driest of the past nine centuries (Cook et al., 2016). Over the same
years, GRACE showed the Tigris–Euphrates basin and western Iran losing fresh water faster than
almost anywhere on Earth, most of it from groundwater (Voss et al., 2013).

Two patterns stand out. First, the droughts sit on top of a steady decline that is, in places, just
as serious: Iran loses 19 km³ a year, Saudi Arabia 14, Algeria 7 and Libya 4, drought or no
drought. Saudi Arabia's decline, driven by irrigation from fossil aquifers, is among the largest
freshwater trends measured anywhere (Rodell et al., 2018). Part of Iran's figure is probably the
Caspian Sea, whose falling level the satellites cannot fully separate from the land beside it;
south of 35.5°N, out of its reach, Iran still loses 11 km³ a year. Second, recovery is the
exception. Libya refilled almost completely after 2022, but Iraq after 2008 and Syria after 2014 and
2021–22 did not. In those countries, each drought lowered the reserve the next one would draw on.

### Groundwater, reservoirs or soil?

GRACE weighs all the water in a column of land together: soil moisture, snow, lakes and reservoirs,
and groundwater. Every figure in the water bill is therefore a loss of *total* water storage, not of
groundwater. To see how much lay below the soil, I estimated the soil-moisture and snow part of each
drought's loss over the same months and in the same way, with two land-surface models, and
subtracted it:

| Drought | Total storage lost | Soil moisture and snow: ERA5-Land / TerraClimate | Groundwater and surface water |
|---|---|---|---|
| Iraq, 2008 | 16 km³ | 0.3 / 1.2 km³ | 15–16 km³ |
| Sudan, 2021–22 | 13 km³ | 0.9 / −1.9 km³ | 12–15 km³ |
| Iraq, 2021–22 | 15 km³ | 5.4 / −1.5 km³ | 10–17 km³ |
| Syria, 2014 | 8 km³ | 2.6 / 0.3 km³ | 6–8 km³ |
| Syria, 2021–22 | 12 km³ | 5.4 / 0.8 km³ | 6–11 km³ |
| Libya, 2021–22 | 7 km³ | 2.3 / −0.5 km³ | 4–7 km³ |
| Syria, 2008–09 | 6 km³ | 2.5 / 0.3 km³ | 3–5 km³ |
| Iran, 2021–23 | 45 km³ | 34.6 / −4.0 km³ | 10–49 km³ |
| Algeria, 2020–24 | 26 km³ | 19.2 / −1.9 km³ | 6–28 km³ |
| Morocco, 2019–24 | 22 km³ | 19.5 / 3.4 km³ | 2–19 km³ |

*`outputs/tables/storage_components.csv`. A negative soil loss means the model's soils were wetter at
the low point than before the drought, after the seasonal cycle and trend are removed.*

For Iraq in 2008 and Sudan the two models agree that soils account for almost none of the loss.
For Syria, Libya and Iraq in 2021–22 they put the soil share at most at about half, so at least half
of the water came from aquifers and reservoirs. In
Morocco, Algeria and Iran they disagree. ERA5-Land, whose soil reaches 2.89 m and covers every
pixel of desert, puts most of the loss in the soil; TerraClimate, whose root zone is shallow, puts
almost none there. Which is closer cannot be settled from these data, so for these three countries
the groundwater share of the loss is not known: it lies somewhere between a tenth and nearly all of
it. Separating groundwater from reservoirs would need reservoir records, which are not used here.

## Where the water comes from

![Water used beyond local rainfall](outputs/figures/et_beyond_rain_map.png)

FAO's WaPOR data show where land evaporates more water than falls on it as rain: a third of the
vegetated cells, and 721 of them by more than 100 mm a year. The Nile Delta uses a typical 840 mm a
year more than it receives; the Mesopotamian Marshes, open water under a desert sun, up to 1,900 mm.
Laid over the hidden-drought map, this reveals two very different kinds of irrigated farming. The
Nile is fed by large dams that buffer it from local drought. Mesopotamia is just
as thirsty but has no such buffer: when the rivers coming from upstream shrink, its vegetation
collapses, as it did in 2008 and again in 2021–22.

## How much drought irrigation hides

![Drought hidden by irrigation](outputs/figures/masked_drought.png)

Satellite drought monitoring reads vegetation. On irrigated land vegetation reports the water that
was delivered, so a drought can be under way without the satellites showing it. To measure this, I
trained a model on the 2,234 cells that receive no water beyond their rainfall: from the rainfall
and water-balance anomalies of the past one to twelve months, soil moisture, heat, air dryness and
the local climate, it predicts the chance that vegetation is in drought. Tested on 2° tiles it never
saw, it separates drought from normal months with an AUC of 0.80, and in dry months it predicts
drought 71% of the time, exactly as often as it occurs. Applied to the 1,017 cells that do receive
extra water, it tells how often they would be in drought on rainfall alone.

The model has only seen climates in which vegetation can live on rain, so it is used with care
where that is not true. In 791 of the watered cells, rainfall and aridity lie within the range of
the training cells; most of the others are in hyper-arid Egypt and Saudi Arabia, where a rain-only
state of the vegetation has never been observed.

During meteorological drought, here measured over twelve months (SPEI-12 ≤ −1) because irrigation
buffers longer than the six-month window used for the map above, watered land within the training climate is in
drought 62% of the time; on rainfall alone it would be 66%. Irrigation hides 4.2 percentage points
of drought months (90% interval 1.9–6.6, resampling whole 2° tiles), or 6.4 points (4.2–8.7) when
the hyper-arid cells are included. On rain-fed land, scored by models that never saw it, the same calculation gives zero, as a sound
model should, and
cells with a little irrigation fall in between (1.3 points).

The protection is uneven. It is clear in Saudi Arabia (14 points), Syria (13), Iran (8) and Yemen
(5), where water comes from fossil groundwater, large dams or wells. Egypt's value (19 points) is
the largest but is an extrapolation. In Morocco and Algeria irrigated land fares no better than
rain-fed land would in the same drought (−1 point, interval −6 to +5 and −5 to +2): their irrigation
draws on reservoirs filled by the same rain that failed. Iraq, fed by rivers that shrink in the same
droughts, shows no clear gain (4 points, −1 to 10).

The buffer also wears out. Within the training climate it hides 6.3 points four to six months into
a meteorological drought and 1.7 after two years. Long droughts reach irrigated land in the end.

Two consequences follow. In Saudi Arabia a national drought trigger based on vegetation fires in
133 months since 2002; on rainfall alone it would fire in 173. Since much of the country lies
outside the training climate, that gap of 40 months is indicative rather than exact. And the drought that
vegetation does not show still has to be paid for in water. I tested whether hidden drought
explains the storage losses measured by GRACE, by drought event and year by year on the 1° grid.
It does not (Spearman ρ = −0.05 across 31 droughts; −0.03 within cells): GRACE sees areas of a few
hundred kilometres, where irrigated land is a small share. Nor could the storage cost of a drought
be forecast when it begins: across 27 droughts, every predictor known at onset did worse than the
average of the other droughts. Both negative results are reported in full in the tables.

## A region drying from the west

![Change in the climatic water balance](outputs/figures/spei_trend_map.png)

Between 2001 and 2024, the water balance of the calendar year fell significantly across 32% of
vegetated land, and across 22% when the test is made strict enough to allow for testing thousands
of cells at once. The losses cluster exactly where farming depends on rain. Morocco, Algeria,
Tunisia and Syria are the only countries with a significant national drying trend; Oman is the only
one getting significantly wetter. The national series cover every Arab League member, Western
Sahara and Iran, so small countries such as Qatar and Bahrain, with almost no vegetated cells, are
included alongside Palestine and Lebanon.

![Drought by country](outputs/figures/country_spei_all.png)

![Response time of vegetation to the water balance](outputs/figures/response_time_map.png)

The response-time map explains why short-term rainfall indices mislead. Outside the Nile valley
and parts of Yemen, vegetation almost everywhere tracks 6 to 12 months of accumulated water
balance. A wet month after a dry year does little; a dry month after a wet year does little harm.
This matches the global finding that vegetation in dry biomes responds to drought over longer time
scales than in humid ones, because deep roots and soil water carry plants through short dry spells
(Vicente-Serrano et al., 2013).

## Can the results be trusted?

The obvious test for a drought map is whether it matches what happened on the ground. The best long
record available is national harvests.

**Harvests.** Spring conditions on cropland pick out the years in which wheat and barley production
fell at least 15% below trend with an AUC of 0.85 (90% range 0.80–0.89), where 0.5 is a coin toss
and 1 is perfect. That is on USDA estimates for nine countries, 207 country-years, with each year
predicted by a model that had never seen it: 0.98 in Syria (0.93–1.00), 0.97 in Iraq (0.90–1.00),
0.94 in Morocco (0.82–1.00), 0.93 in Algeria (0.82–1.00) and 0.87 in Tunisia (0.72–0.97). The ranges
come from resampling whole years; with six to ten loss years per country they are wide, and Iran's
0.75 rests on three. The official FAO figures, which agree closely with the USDA where both exist,
give 0.85 (0.79–0.90) on the 154 country-years they cover. Jordan remains out of reach (0.60): its rain-fed barley is
scattered over nine small cropland cells and its losses are erratic.

One finding surprised me. Scored against *yield*, the standard measure, the same signal looks
weaker (0.77, range 0.70–0.84), though the two ranges overlap a little. In a drought, many farmers in the region do not harvest a failed crop at all; they
graze it or abandon it. Yield, measured only on harvested land, never sees those fields. Production
does.

![Spring conditions and harvest losses](outputs/figures/validation_harvest.png)

**Independent data.** The hidden-drought ranking holds when an entirely different climate dataset,
ERA5-Land, replaces the original (Spearman ρ = 0.80). The storage trends agree across the three
centres that process GRACE data (CSR, GFZ and JPL).

**Missing data.** Satellites miss months: cloudy scenes for vegetation, and an 11-month gap between
the two GRACE missions in 2017–18. Rather than pick a gap-filling method on faith, I hid real
observations in the same shapes as the real gaps and asked each method to put them back, including
the techniques recommended by the most recent comparison for GRACE (Lecomte et al., 2024). The
water-balance bridge, averaged with the best published reconstruction, put them back best (1.06 cm against
1.35 over the 11-month gap), and the bridge, alone or averaged, was best in every gap position
tested. Every filled value is
flagged, and the measured error of each fill is built into the uncertainty in the table above.

![Gap-filling benchmark](outputs/figures/gapfill_benchmark.png)

**What to read with care.** The regional patterns, the trends and the large storage losses hold up
under every test I ran. Single cells, SPEI values in true desert and the smaller entries in the
water bill are less certain, and the choice of reference period shifts the ranking of individual
cells. Water storage comes from satellites that see about 3° at a time, so it is measured for
countries, never for single cells. The water bill also depends on the release of the GRACE product. Recomputed
with the current JPL release (RL06.3) for the same months and droughts, Morocco and the three Syrian
droughts move by less than 2.5 km³, Iraq 2008 by 3 km³ (smaller) and Iraq 2021–22, Algeria and
Libya by 1–6 km³ (larger), but Iran 2021–23 grows by about a third and Sudan 2021–22 shrinks by
about a third (`outputs/tables/validation_grace_release.csv`). The ordering of the losses holds;
Iran's and Sudan's figures are the least settled. An irrigation map from 2010 does not confirm the hidden-drought
cells, probably because it predates much of the spread of centre-pivot farming in the desert, and
the drying trends in the Maghreb are, if anything, understated: recent years there are drier than
any year in the reference period, and the index cannot go lower than its floor.

## Drought, adaptation and the water that is not counted

In integrated drought management, the second pillar, after monitoring and early warning, is the
assessment of impacts and risk (WMO and GWP, Integrated Drought Management Programme). Drought
impact assessments usually start from what is visible: failed harvests and lost herds. This
study adds the two costs they miss: the drought that irrigation keeps off the vegetation maps, and
the water each drought draws from aquifers, reservoirs and soils.

Irrigation is the region's oldest adaptation to drought, and where its water comes from outside the
failed rain it works: it removes about 4 percentage points of drought months across the region,
and 13 to 14 in Syria and Saudi Arabia, where it draws on dams, wells and fossil groundwater. Where
it depends on reservoirs filled by the same rain, as in Morocco and Algeria, it gives no measurable
protection. And when it draws on water that does not come back, it moves today's drought onto the next one. Iraq's 2008 loss never returned, and Syria recovered
only 5% of what it lost in 2014. A measure that protects this season while lowering the reserve
for the next is what the adaptation literature calls maladaptation, and national adaptation plans
should treat drought-time pumping as a risk to be managed, not only as a buffer.

The global targets point the same way. The UAE Framework for Global Climate Resilience asks Parties
to significantly reduce climate-induced water scarcity and to attain climate-resilient food and
agricultural production (decision 2/CMA.5), and the Belém Adaptation Indicators adopted in 2025
include the level of water stress accounting for climate hazards and the level of water-use
efficiency (UNFCCC, 2025). SDG indicator 6.4.2 sets withdrawals against renewable water in an
average year; it does not say what a drought takes from storage. The water bill gives that number,
drought by drought and country by country, with its uncertainty, and the hidden-drought maps show
where the pressure falls. With the global drought framework still unagreed after UNCCD COP17
(IISD, 2026), these figures belong first in national drought plans and adaptation reporting.

For food security the same logic applies to the harvest. In a drought, about half of the lost
cereal production comes from fields that were sown but never harvested, grazed or abandoned
(see the companion early-warning study). Impact assessments, crop insurance and anticipatory action
that look at yield alone will miss that half.

## What should change

**For ministries of water and agriculture.** A drought's cost should include the water it takes
from storage, not only the crops it destroys. In Iraq and Syria, droughts have permanently lowered
the water stored on land, in aquifers, reservoirs and soils together, and a drought plan that ignores this underestimates every future
drought. Iraq's exposure is largely decided upstream, which makes drought-sharing agreements on the
Tigris and Euphrates as important as any measure inside the country. In Morocco, where the
2019–2024 drought cost about as much water as all of the country's dams hold, and in Algeria, groundwater use
in the irrigated zones identified here is best measured and managed now, before the next dry spell
forces the issue.

**For drought monitoring services.** Greenness alone gives a false all-clear in irrigated areas.
The irrigated hidden-drought areas need a water-use or storage indicator beside the vegetation
index. Bulletins would also match vegetation far better with 6- to 12-month indices than with 1- to
3-month indices alone. And crop losses should be reported as production, not yield.

**For humanitarian and development partners.** Spring vegetation and water balance are reliable
early signals of harvest failure for rain-fed farmers in the Maghreb, Syria and northern Iraq, and
can anchor anticipatory action there. In irrigated Egypt and Saudi Arabia they say little about
harvests, so triggers need to be built on water supply instead.

## Where this goes next

* **Ground truth for the water bill.** A satellite record of the region's major reservoirs,
  [Reservoirs of the Middle East and North Africa from space](https://github.com/Inesgas/mena-reservoir-monitor),
  agrees with the water bill: year to year, reservoir area follows total storage with r = 0.91 in
  Iraq and 0.97 in Morocco, where reservoirs carry much of the swing. With satellite water levels it
  also gives volume: on twelve-month averages, from the high after the 2019 floods to the low of
  2023–24, Mosul and Tharthar alone lost 31 km³, about two-thirds of the 46 km³ fall in Iraq's total
  storage over the same years. Well levels from national agencies,
  starting with Morocco, Jordan and Iraq, would test the groundwater share directly.
* **Sharper eyes for small countries.** The 0.25° grid now maps Palestine, Lebanon and Jordan cell
  by cell; Sentinel-2 and WaPOR at 100 m or finer would resolve single irrigation schemes and the
  Gulf states.
* **A current irrigation map** to confirm or reject each hidden-drought area.
* **Provincial harvest data**, so that the harvest test moves from countries to the scale at which
  aid is targeted.
* **A living product.** The storage record is now extended every month with the
  [drought outlook](https://inesgas.github.io/mena-drought-early-warning/), and the reservoir record
  with it; the hidden-drought maps are next.

## Data

MODIS NDVI (screened with its quality flags), CHIRPS rainfall, TerraClimate, GRACE/GRACE-FO JPL
mascons and FAO WaPOR, exported from Google Earth Engine. Everything is computed on a 0.25° grid;
the earlier 1° inputs are kept in `data/grid_1deg/` for comparison. Harvests are the USDA
Production, Supply and Distribution estimates, checked against FAOSTAT. Sources are cited as Didan
(2021) for MODIS, Funk et al. (2015) for CHIRPS, Abatzoglou et al. (2018) for TerraClimate, FAO (2024)
for WaPOR and Watkins et al. (2015) and Wiese et al. (2023) for GRACE; GRACE land data are available
at https://grace.jpl.nasa.gov, supported by the NASA MEaSUREs Program. The soil-moisture comparison
uses ERA5-Land (Muñoz-Sabater et al., 2021) and contains modified Copernicus Climate Change Service
information (2026). All inputs, code and outputs
are in this repository. Methods, checks, limits and their basis in the literature are in
[docs/methods.md](docs/methods.md).

The companion project, [mena-drought-early-warning](https://github.com/Inesgas/mena-drought-early-warning),
turns these signals into forecasts one to six months ahead.

## References

* Abatzoglou, J. T., Dobrowski, S. Z., Parks, S. A., Hegewisch, K. C. (2018). TerraClimate, a
  high-resolution global dataset of monthly climate and climatic water balance from 1958–2015.
  *Scientific Data*, 5, 170191.
* Abdelmohsen, K., Sultan, M., Save, H., Abotalib, A. Z., Yan, E., Zahran, K. H. (2022). Buffering the
  impacts of extreme climate variability in the highly engineered Tigris Euphrates river system.
  *Scientific Reports*, 12, 4178.
* AghaKouchak, A., Feldman, D., Hoerling, M., Huxman, T., Lund, J. (2015). Water and climate:
  recognize anthropogenic drought. *Nature*, 524, 409–411.
* Benjamini, Y., Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful
  approach to multiple testing. *Journal of the Royal Statistical Society B*, 57(1), 289–300.
* Chen, H., Huang, Y., Liu, Y., Gao, M., Fei, L., Shi, H. (2026). Evaluating divergence between modeled
  flash-drought signals from irrigation-free land-surface estimates and satellite vegetation observations
  in an intensively irrigated humid basin. SSRN preprint 7115966.
* Cook, B. I., Anchukaitis, K. J., Touchan, R., Meko, D. M., Cook, E. R. (2016). Spatiotemporal
  drought variability in the Mediterranean over the last 900 years. *Journal of Geophysical
  Research: Atmospheres*, 121, 2060–2074.
* Didan, K. (2021). MODIS/Terra Vegetation Indices 16-Day L3 Global 250m SIN Grid V061 (MOD13Q1) and
  Monthly L3 Global 1km SIN Grid V061 (MOD13A3). NASA EOSDIS Land Processes DAAC.
* FAO (2024). WaPOR methodology: version 3 release. Rome: FAO.
* Funk, C., Peterson, P., Landsfeld, M., et al. (2015). The climate hazards infrared precipitation
  with stations, a new environmental record for monitoring extremes. *Scientific Data*, 2, 150066.
* Gerdener, H., Engels, O., Kusche, J. (2020). A framework for deriving drought indicators from the
  Gravity Recovery and Climate Experiment (GRACE). *Hydrology and Earth System Sciences*, 24, 227–248.
* IISD (2026). Summary report, 17–28 August 2026: UNCCD COP 17. *Earth Negotiations Bulletin*.
  https://enb.iisd.org/convention-combat-desertification-unccd-cop17-summary
* Joodaki, G., Wahr, J., Swenson, S. (2014). Estimating the human contribution to groundwater
  depletion in the Middle East, from GRACE data, land surface models, and well observations.
  *Water Resources Research*, 50. https://doi.org/10.1002/2013WR014633
* Kelley, C. P., Mohtadi, S., Cane, M. A., Seager, R., Kushnir, Y. (2015). Climate change in the
  Fertile Crescent and implications of the recent Syrian drought. *Proceedings of the National
  Academy of Sciences*, 112(11), 3241–3246.
* Kogan, F. N. (1995). Application of vegetation index and brightness temperature for drought
  detection. *Advances in Space Research*, 15(11).
* Lecomte, H., Rosat, S., Mandea, M. (2024). Gap filling between GRACE and GRACE-FO missions:
  assessment of interpolation techniques. *Journal of Geodesy*, 98, 107.
* Muñoz-Sabater, J., Dutra, E., Agustí-Panareda, A., et al. (2021). ERA5-Land: a state-of-the-art
  global reanalysis dataset for land applications. *Earth System Science Data*, 13, 4349–4383.
* Rahman, K. U., Abbas, S., Mao, D. et al. (2026). Unmasking human-subsidized resilience through
  hydrological drivers of water use efficiency during compound droughts across the North China Plain.
  *Journal of Hydrology: Regional Studies*, 103394.
* Rodell, M., Famiglietti, J. S., Wiese, D. N., Reager, J. T., Beaudoing, H. K., Landerer, F. W.,
  Lo, M.-H. (2018). Emerging trends in global freshwater availability. *Nature*, 557, 651–659.
* Thomas, A. C., Reager, J. T., Famiglietti, J. S., Rodell, M. (2014). A GRACE-based water storage
  deficit approach for hydrological drought characterization. *Geophysical Research Letters*, 41,
  1537–1545.
* UNFCCC (2023). Decision 2/CMA.5, Global goal on adaptation (UAE Framework for Global Climate
  Resilience). UNFCCC (2025). Belém Adaptation Indicators, adopted at CMA 7.
* Van Loon, A. F., Gleeson, T., Clark, J., et al. (2016). Drought in the Anthropocene. *Nature
  Geoscience*, 9, 89–91.
* Vicente-Serrano, S. M., Beguería, S., López-Moreno, J. I. (2010). A multiscalar drought index
  sensitive to global warming: the Standardized Precipitation Evapotranspiration Index. *Journal
  of Climate*, 23(7).
* Vicente-Serrano, S. M., Gouveia, C., Camarero, J. J., et al. (2013). Response of vegetation to
  drought time-scales across global land biomes. *Proceedings of the National Academy of
  Sciences*, 110(1), 52–57.
* Voss, K. A., Famiglietti, J. S., Lo, M., de Linage, C., Rodell, M., Swenson, S. C. (2013).
  Groundwater depletion in the Middle East from GRACE with implications for transboundary water
  management in the Tigris-Euphrates-Western Iran region. *Water Resources Research*, 49(2).
  https://doi.org/10.1002/wrcr.20078
* Watkins, M. M., Wiese, D. N., Yuan, D.-N., Boening, C., Landerer, F. W. (2015). Improved methods
  for observing Earth's time variable mass distribution with GRACE using spherical cap mascons.
  *Journal of Geophysical Research: Solid Earth*, 120, 2648–2671.
* Wiese, D. N., Yuan, D.-N., Boening, C., Landerer, F. W., Watkins, M. M. (2023). JPL GRACE and GRACE-FO
  Mascon CRI Filtered, RL06.3Mv04. PO.DAAC. https://doi.org/10.5067/TEMSC-3JC634
* WMO and GWP. Integrated Drought Management Programme.
  https://wmo.int/activities/integrated-drought-management-programme-idmp/integrated-drought-management-programme
* Zhang, X., Li, J., Dong, Q., Wang, Z., Zhang, H., Liu, X. (2022). Bridging the gap between GRACE
  and GRACE-FO using a hydrological model. *Science of the Total Environment*, 822, 153659.
* Zhu, X., Liu, Y., Xu, K., Pan, Y. (2021). Effects of drought on vegetation productivity of
  farmland ecosystems in the drylands of northern China. *Remote Sensing*, 13(6), 1179.
  https://doi.org/10.3390/rs13061179

Further references are listed in [docs/methods.md](docs/methods.md).

## Citation and reuse

This work, including its methods, results, figures and text, was designed and carried out by
Dr. Ines Gasmi. Reuse is welcome with credit; presenting it, or substantial parts of it, without
attribution is not permitted under the licences below.

Gasmi, I. (2026). *Hidden drought and the water bill of the Middle East and North Africa*. Zenodo. https://doi.org/10.5281/zenodo.25136039

The text, figures and derived results are licensed under
[Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/) (see
[LICENSE-CONTENT.md](LICENSE-CONTENT.md)); the code is under the [MIT licence](LICENSE). Both
require the copyright notice to be kept. Citation metadata is in [CITATION.cff](CITATION.cff).

Dr. Ines Gasmi works on climate adaptation and resilience, drought management and agricultural
science, and on turning satellite and climate data into evidence for policy.

Dr. Ines Gasmi · [ines-gasmi.netlify.app](https://ines-gasmi.netlify.app)
