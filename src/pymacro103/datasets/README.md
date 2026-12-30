# The data of the library

`pm.data()` lists the tables, and `pm.data("variables")` explains each column.

- **penn.csv:** 185 countries, 1950 to 2023. Source: [Penn World Table 11.0](https://www.rug.nl/ggdc/productivity/pwt/), Feenstra, Inklaar, and Timmer (2015), "The Next Generation of the Penn World Table", American Economic Review 105(10), 3150-3182. License: CC BY 4.0. The columns have other names, the numbers have five significant digits, and GDP and capital per person are GDP and capital divided by the population. `capital_per_person` is an estimate by perpetual inventory with 5 percent depreciation, made for the book Intermediate Macroeconomics (Macro 102).
- **united_states_quarterly.csv:** consumption per person (A794RX0Q048SBEA), GDP per person (A939RX0Q048SBEA), and the price index of consumption (PCECTPI) from the U.S. Bureau of Economic Analysis, and the rate of Treasury bills with 3 months (TB3MS) from the Board of Governors of the Federal Reserve System. Retrieved from FRED, Federal Reserve Bank of St. Louis, on October 15, 2026. Public domain. The interest rate is the average of the three months of a quarter.
- **groups.csv:** the region and the income level of each country (World Bank, CC BY 4.0), and the members of the OECD, the G7, the G20, and the euro area.
