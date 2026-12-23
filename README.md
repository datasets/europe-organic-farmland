About 11% of the European Union's farmland was organic in 2024. The EU's goal is 25% by 2030. This dataset gives organic farmland in 35 European countries and the EU since 2012, by year, in hectares and as a share of all farmland.

Updated annually, as countries report to Eurostat. The latest figures are for 2024.

## What stands out

- **The EU is less than halfway to its goal.** The organic share rose from 6% in 2012 to 11% in 2024, a gain of five points in 12 years. It would need 14 more in the six years to 2030. The European Environment Agency says there is [high certainty that the goal won't be met](https://www.eea.europa.eu/en/analysis/indicators/agricultural-area-used-for-organic).
- **Growth has nearly stopped.** The EU share went up by only a tenth of a point from 2023 to 2024. It fell in 13 of the 25 EU countries with figures for both years.
- **Estonia, Portugal and Italy have the largest shares in 2024,** at 23%, 21% and 19%. Austria was ahead of them all in 2020, at 26%, but Eurostat's table has nothing for it since.
- **Sweden has gone backwards.** Its share fell from 20% in 2019 to 17% in 2024, and it lost almost a fifth of its organic land, about 120,000 hectares. It is the only one of those 25 EU countries with a lower share than in 2019.
- **Ireland and Portugal grew fastest since 2019.** Portugal went from 8% to 19% in a single year, 2021, almost all of it land just starting to convert. Ireland's organic area has tripled since 2019, and 60% of it was still being converted in 2024.

## Data

`data/organic-farmland.csv` has one row per country and year: organic hectares, how much of that is fully converted and how much is still under conversion, the share of all farmland, and Eurostat's flag.

**All farmland** here is what Eurostat calls the utilised agricultural area: fields, permanent grassland, orchards, vineyards and other permanent crops, and kitchen gardens. Woods and unused land are out.

**Under conversion** means the farm already follows organic rules but hasn't finished the waiting period, usually two or three years, before the land counts as certified organic. The total and the share include it.

## Caveats

- **The EU shares for 2021 to 2024 are estimates.** Eurostat's main table has no EU total after 2020, because some countries are missing. Eurostat estimated those years for its yearly report on the UN goals, and we use its figures. There are no EU hectares for those years here.
- **Some countries stop early:** Austria in 2020, Greece and Iceland in 2021. The European Environment Agency, using Austria's own report, puts Austria above 20% in 2024.
- **The series starts in 2012.** Eurostat has older figures, but the European Environment Agency says they can't be compared, because the way they were collected changed.
- **Austria, Germany and Switzerland give only the total,** with no split between converted and converting land. In France, the Netherlands and Poland the two parts don't quite add up to the total in 2012, nor in the Netherlands in 2013.
- **Switzerland leaves summer mountain pastures out of its farmland,** so its share isn't quite like the others. Hungary's figures have a break in 2022.
- **The United Kingdom is left out.** Eurostat doesn't allow commercial reuse of its data for countries outside the EU, its candidates and the European Free Trade Association. Kosovo and Bosnia and Herzegovina aren't in Eurostat's table.

The data doesn't show why organic land grows or shrinks, or how much food it produces.

## Source and licence

Source: Eurostat, table [org_cropar](https://ec.europa.eu/eurostat/databrowser/view/org_cropar/default/table?lang=en) (organic crop area), and for the EU share from 2021, figure 7 of [SDG 2 - Zero hunger](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=SDG_2_-_Zero_hunger), retrieved 23 December 2026. The definitions are in Eurostat's [reference metadata](https://ec.europa.eu/eurostat/cache/metadata/en/org_esms.htm). The 25% goal is in the EU's Farm to Fork and Biodiversity strategies.

Licence: free to reuse with credit. [Eurostat's notice](https://ec.europa.eu/eurostat/help/copyright-notice) says: "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged." The figures are as published; DataHub put them in one table, and Eurostat is not responsible for this version. DataHub's own work is offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/europe-organic-farmland/blob/main/.github/workflows/update.yml) downloads both sources on the 24th of February, June, October and December. The build stops if a layout changes, countries go missing or the two sources disagree on the EU. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
