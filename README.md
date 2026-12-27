American businesses hold 1.3 months of sales in stock, the least since early 2022. This dataset shows how much stock US factories, wholesalers and shops hold and how much they sell, month by month since 1992.

## What stands out

- **Stock is worth $2.9 trillion, a record in dollars.** It is up 6% in a year, while sales rose 14%.
- **Beer, wine and spirits wholesalers hold 1.8 months of stock**, up from 1.35 in 2019. That is a little below the peak of 1.85 in May 2025.
- **Garden and building material stores hold 2.6 months**, up from 1.8 in 2019.
- **Electrical and electronic goods wholesalers hold just under one month**, the lowest in records since 1992. Their stock is up 27% in a year and their sales 47%.
- **In April 2020 stock would have lasted 1.7 months**, the most in the series, because sales collapsed.

These figures run to October 2026. Those for 2019 are averages of the year.

## Data

`data/monthly.csv`: one row per month and kind of business, with stock, sales and months of stock. It covers all businesses, manufacturers, 18 kinds of wholesaler and seven kinds of shop.

## Caveats

- **Months of stock is stock divided by one month's sales.** Stock is mostly valued at cost and sales at selling prices, so goods last longer than the figure suggests, above all in shops.
- **Dollars are not adjusted for inflation.** Months of stock is affected less, but not free of it: for wholesalers, prices explain nearly half of the fall in the year to October 2026, going by the price-adjusted ratios of the US Bureau of Economic Analysis.
- **Figures are adjusted for season**, so the build-up before Christmas is smoothed out.
- **The newest months are estimates from a survey** and are revised, sometimes by a lot. The figure for drink wholesalers in July 2026 was first published as 1.66 and has since become 1.80. Older years are usually revised once a year.
- **Wholesale leaves out the sales offices that manufacturers run themselves.**
- **The total counts some goods more than once**, as they pass from factory to wholesaler to shop. Factories' stock includes materials and unfinished goods.
- **The kinds of shop are a selection** and don't add up to all retailers. Department stores are also part of general merchandise stores.

## Source and licence

US Census Bureau, [Manufacturing and Trade Inventories and Sales](https://www.census.gov/mtis/), [Monthly Wholesale Trade](https://www.census.gov/wholesale/) and [Monthly Retail Trade](https://www.census.gov/retail/), retrieved 27 December 2026. Work of the US government, in the public domain in the United States.

See also [US retail sales](https://datahub.io/core/us-retail-sales), [US durable goods orders](https://datahub.io/core/us-durable-goods-orders) and [US alcohol consumption since 1850](https://datahub.io/core/us-alcohol-consumption).

## Upkeep

Updated monthly: the Census Bureau publishes around the middle of each month with figures for two months earlier, and a job fetches and checks them.
