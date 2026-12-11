# DAX Measures Catalogue

All **32** measures live in the `_Measures` table.

## 1. Population

### Total Population
Population in the latest year of the current selection.

```dax
Total Population =
VAR _y = MAX ( 'Year'[Year] )
RETURN CALCULATE ( SUM ( RegionPopulation[Population] ), 'Year'[Year] = _y )
```

### Population (Start Year)
Population in the first year of the current selection.

```dax
Population (Start Year) =
VAR _y0 = MIN ( 'Year'[Year] )
RETURN CALCULATE ( SUM ( RegionPopulation[Population] ), 'Year'[Year] = _y0 )
```

### Net Change
Population added between the first and last selected year.

```dax
Net Change =
[Total Population] - [Population (Start Year)]
```

### Growth %
Total growth between the first and last selected year.

```dax
Growth % =
DIVIDE ( [Net Change], [Population (Start Year)] )
```

### Avg Annual Growth %
Compound annual growth rate (CAGR) across the selected years.

```dax
Avg Annual Growth % =
VAR _n = MAX ( 'Year'[Year] ) - MIN ( 'Year'[Year] )
RETURN IF ( _n > 0, ( [Total Population] / [Population (Start Year)] ) ^ ( 1 / _n ) - 1 )
```

### YoY Growth %
Change versus the previous year.

```dax
YoY Growth % =
VAR _y = MAX ( 'Year'[Year] )
VAR _prev = CALCULATE ( SUM ( RegionPopulation[Population] ), 'Year'[Year] = _y - 1 )
RETURN IF ( NOT ISBLANK ( _prev ), DIVIDE ( [Total Population] - _prev, _prev ) )
```

### Share of Kingdom %
Share of the national population living in the region(s) in context.

```dax
Share of Kingdom % =
DIVIDE ( [Total Population], CALCULATE ( [Total Population], REMOVEFILTERS ( Regions ) ) )
```

## 2. Nationality

### Saudi Population
Saudi nationals.

```dax
Saudi Population =
CALCULATE ( [Total Population], KEEPFILTERS ( Nationality[Nationality] = "Saudi" ) )
```

### Non-Saudi Population
Non-Saudi residents.

```dax
Non-Saudi Population =
CALCULATE ( [Total Population], KEEPFILTERS ( Nationality[Nationality] = "Non-Saudi" ) )
```

### Saudi Share %
Saudi nationals as a share of the population.

```dax
Saudi Share % =
DIVIDE ( [Saudi Population], [Total Population] )
```

### Non-Saudi Peak
Highest non-Saudi population in any year of the selection.

```dax
Non-Saudi Peak =
MAXX ( VALUES ( 'Year'[Year] ), [Non-Saudi Population] )
```

### Non-Saudi Peak Year
Year in which the non-Saudi population peaked.

```dax
Non-Saudi Peak Year =
VAR _t = ADDCOLUMNS ( VALUES ( 'Year'[Year] ), "@p", [Non-Saudi Population] )
RETURN MAXX ( TOPN ( 1, _t, [@p], DESC ), 'Year'[Year] )
```

## 3. Gender

### Males
Males in the latest selected year (national level; not split by region).

```dax
Males =
VAR _y = MAX ( 'Year'[Year] )
RETURN CALCULATE ( SUM ( PopulationBySex[Population] ), 'Year'[Year] = _y, KEEPFILTERS ( Sex[Sex] = "Male" ) )
```

### Females
Females in the latest selected year (national level; not split by region).

```dax
Females =
VAR _y = MAX ( 'Year'[Year] )
RETURN CALCULATE ( SUM ( PopulationBySex[Population] ), 'Year'[Year] = _y, KEEPFILTERS ( Sex[Sex] = "Female" ) )
```

### Sex Ratio
Males per 100 females.

```dax
Sex Ratio =
DIVIDE ( [Males], [Females] ) * 100
```

### Male Share %
Males as a share of the population.

```dax
Male Share % =
DIVIDE ( [Males], [Males] + [Females] )
```

## 4. Age (Census 2022)

### Census Population
Census 2022 population in the age-structure table.

```dax
Census Population =
SUM ( AgePyramid[Population] )
```

### Pyramid Males
Males drawn to the left of the pyramid (negative values, shown positive).

```dax
Pyramid Males =
- CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Male" ) )
```

### Pyramid Females
Females drawn to the right of the pyramid.

```dax
Pyramid Females =
CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Female" ) )
```

### Saudi Males
Saudi males (pyramid, left side).

```dax
Saudi Males =
- CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Male" ), KEEPFILTERS ( Nationality[Nationality] = "Saudi" ) )
```

### Saudi Females
Saudi females (pyramid, right side).

```dax
Saudi Females =
CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Female" ), KEEPFILTERS ( Nationality[Nationality] = "Saudi" ) )
```

### Non-Saudi Males
Non-Saudi males (pyramid, left side).

```dax
Non-Saudi Males =
- CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Male" ), KEEPFILTERS ( Nationality[Nationality] = "Non-Saudi" ) )
```

### Non-Saudi Females
Non-Saudi females (pyramid, right side).

```dax
Non-Saudi Females =
CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Female" ), KEEPFILTERS ( Nationality[Nationality] = "Non-Saudi" ) )
```

### Under 30 %
Share of the population aged under 30.

```dax
Under 30 % =
DIVIDE ( CALCULATE ( [Census Population], AgePyramid[AgeOrder] < 6 ), [Census Population] )
```

### Children 0-14 %
Share aged 0-14.

```dax
Children 0-14 % =
DIVIDE ( CALCULATE ( [Census Population], AgePyramid[AgeOrder] < 3 ), [Census Population] )
```

### Working Age 15-64 %
Share aged 15-64.

```dax
Working Age 15-64 % =
DIVIDE ( CALCULATE ( [Census Population], AgePyramid[AgeOrder] >= 3, AgePyramid[AgeOrder] <= 12 ), [Census Population] )
```

### Aged 65+ %
Share aged 65 and over.

```dax
Aged 65+ % =
DIVIDE ( CALCULATE ( [Census Population], AgePyramid[AgeOrder] >= 13 ), [Census Population] )
```

### Median Age
Census 2022 median age for the region and nationality in context (national figures: 29.0 total, 25.4 Saudi, 33.9 non-Saudi).

```dax
Median Age =
VAR _nat = SELECTEDVALUE ( Nationality[Nationality] )
RETURN
    IF (
        HASONEVALUE ( Regions[Region] ),
        SWITCH ( _nat, "Saudi", MAX ( Regions[MedianAgeSaudi] ), "Non-Saudi", MAX ( Regions[MedianAgeNonSaudi] ), MAX ( Regions[MedianAgeTotal] ) ),
        SWITCH ( _nat, "Saudi", 25.4, "Non-Saudi", 33.9, 29.0 )
    )
```

### Median Age Saudi
Median age of Saudi nationals (2022).

```dax
Median Age Saudi =
IF ( HASONEVALUE ( Regions[Region] ), MAX ( Regions[MedianAgeSaudi] ), 25.4 )
```

### Median Age Non-Saudi
Median age of non-Saudi residents (2022).

```dax
Median Age Non-Saudi =
IF ( HASONEVALUE ( Regions[Region] ), MAX ( Regions[MedianAgeNonSaudi] ), 33.9 )
```

## 5. Map

### Map Longitude
Longitude of the regional capital (for the bubble map).

```dax
Map Longitude =
MAX ( Regions[Longitude] )
```

### Map Latitude
Latitude of the regional capital (for the bubble map).

```dax
Map Latitude =
MAX ( Regions[Latitude] )
```
