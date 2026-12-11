"""Generates the TMDL semantic model (SaudiPopulation.SemanticModel)."""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(__file__))
import pbip_helpers as h
from pbip_helpers import T, tag, q, table_tmdl, csv_partition, SM, DEF

TABLES = {
 "Regions": dict(file="regions.csv", desc="The 13 administrative regions, with Arabic names, capital coordinates and 2022 median age.", cols=[
    ("RegionID", "text", {"hidden": 1}), ("Region", "text", {}), ("RegionShort", "text", {}), ("RegionArabic", "text", {}),
    ("Capital", "text", {"cat": "City"}), ("Longitude", "num", {"cat": "Longitude", "fmt": "0.00"}),
    ("Latitude", "num", {"cat": "Latitude", "fmt": "0.00"}), ("MedianAgeSaudi", "num", {"fmt": "0.0"}),
    ("MedianAgeNonSaudi", "num", {"fmt": "0.0"}), ("MedianAgeTotal", "num", {"fmt": "0.0"})]),
 "RegionPopulation": dict(file="population_by_region.csv", desc="Population by year, region and nationality, 2010-2022 (fact).", cols=[
    ("Year", "int", {"hidden": 1}), ("RegionID", "text", {"hidden": 1}), ("Nationality", "text", {"hidden": 1}),
    ("Population", "int", {"fmt": "#,0", "sum": 1})]),
 "PopulationBySex": dict(file="population_by_sex.csv", desc="National population by year, nationality and sex, 2010-2022 (fact).", cols=[
    ("Year", "int", {"hidden": 1}), ("Nationality", "text", {"hidden": 1}), ("Sex", "text", {"hidden": 1}),
    ("Population", "int", {"fmt": "#,0", "sum": 1})]),
 "AgePyramid": dict(file="age_pyramid_2022.csv", desc="Census 2022 population by five-year age group, nationality and sex (fact).", cols=[
    ("AgeGroup", "text", {"sortBy": "AgeOrder"}), ("AgeOrder", "int", {"hidden": 1}), ("Nationality", "text", {"hidden": 1}),
    ("Sex", "text", {"hidden": 1}), ("Population", "int", {"fmt": "#,0", "sum": 1})]),
}

def list_table(name, col, values, desc, sort=None):
    vals = ", ".join(f'{{"{v}", {i}}}' for i, v in enumerate(values))
    m = f'''let
    Source = #table(type table [{col} = text, {col}Order = Int64.Type], {{{vals}}})
in
    Source'''
    cols = [(col, "text", {"sortBy": f"{col}Order"}), (f"{col}Order", "int", {"hidden": 1})]
    return table_tmdl(name, cols, m, desc)

YEAR_M = '''let
    Source = Table.FromList({2010..2022}, Splitter.SplitByNothing(), {"Year"}),
    Typed = Table.TransformColumnTypes(Source, {{"Year", Int64.Type}}),
    AddLabel = Table.AddColumn(Typed, "Year Label", each Text.From([Year]), type text),
    AddCensus = Table.AddColumn(AddLabel, "Is Census Year", each [Year] = 2010 or [Year] = 2022, type logical)
in
    AddCensus'''
YEAR_COLS = [("Year", "int", {"key": 1, "fmt": "0"}), ("Year Label", "text", {"sortBy": "Year"}), ("Is Census Year", "bool", {})]

LATEST = "VAR _y = MAX ( 'Year'[Year] )"
MEASURES = [
 ("1. Population", "Total Population", "#,0", "Population in the latest year of the current selection.", f'''
{LATEST}
RETURN CALCULATE ( SUM ( RegionPopulation[Population] ), REMOVEFILTERS ( 'Year' ), 'Year'[Year] = _y )'''),
 ("1. Population", "Population (Start Year)", "#,0", "Population in the first year of the current selection.", '''
VAR _y0 = MIN ( 'Year'[Year] )
RETURN CALCULATE ( SUM ( RegionPopulation[Population] ), REMOVEFILTERS ( 'Year' ), 'Year'[Year] = _y0 )'''),
 ("1. Population", "Net Change", "+#,0;-#,0;0", "Population added between the first and last selected year.", '''
[Total Population] - [Population (Start Year)]'''),
 ("1. Population", "Growth %", "+0.0%;-0.0%;0.0%", "Total growth between the first and last selected year.", '''
DIVIDE ( [Net Change], [Population (Start Year)] )'''),
 ("1. Population", "Avg Annual Growth %", "0.00%", "Compound annual growth rate (CAGR) across the selected years.", '''
VAR _n = MAX ( 'Year'[Year] ) - MIN ( 'Year'[Year] )
RETURN IF ( _n > 0, ( [Total Population] / [Population (Start Year)] ) ^ ( 1 / _n ) - 1 )'''),
 ("1. Population", "YoY Growth %", "+0.0%;-0.0%;0.0%", "Change versus the previous year.", f'''
{LATEST}
VAR _prev = CALCULATE ( SUM ( RegionPopulation[Population] ), REMOVEFILTERS ( 'Year' ), 'Year'[Year] = _y - 1 )
RETURN IF ( NOT ISBLANK ( _prev ), DIVIDE ( [Total Population] - _prev, _prev ) )'''),
 ("1. Population", "Share of Kingdom %", "0.0%", "Share of the national population living in the region(s) in context.", '''
DIVIDE ( [Total Population], CALCULATE ( [Total Population], REMOVEFILTERS ( Regions ) ) )'''),
 ("2. Nationality", "Saudi Population", "#,0", "Saudi nationals.", '''
CALCULATE ( [Total Population], KEEPFILTERS ( Nationality[Nationality] = "Saudi" ) )'''),
 ("2. Nationality", "Non-Saudi Population", "#,0", "Non-Saudi residents.", '''
CALCULATE ( [Total Population], KEEPFILTERS ( Nationality[Nationality] = "Non-Saudi" ) )'''),
 ("2. Nationality", "Saudi Share %", "0.0%", "Saudi nationals as a share of the population.", '''
DIVIDE ( [Saudi Population], [Total Population] )'''),
 ("2. Nationality", "Non-Saudi Peak", "#,0", "Highest non-Saudi population in any year of the selection.", '''
MAXX ( VALUES ( 'Year'[Year] ), [Non-Saudi Population] )'''),
 ("2. Nationality", "Non-Saudi Peak Year", "0", "Year in which the non-Saudi population peaked.", '''
VAR _t = ADDCOLUMNS ( VALUES ( 'Year'[Year] ), "@p", [Non-Saudi Population] )
RETURN MAXX ( TOPN ( 1, _t, [@p], DESC ), 'Year'[Year] )'''),
 ("3. Gender", "Males", "#,0", "Males in the latest selected year (national level; not split by region).", f'''
{LATEST}
RETURN CALCULATE ( SUM ( PopulationBySex[Population] ), REMOVEFILTERS ( 'Year' ), 'Year'[Year] = _y, KEEPFILTERS ( Sex[Sex] = "Male" ) )'''),
 ("3. Gender", "Females", "#,0", "Females in the latest selected year (national level; not split by region).", f'''
{LATEST}
RETURN CALCULATE ( SUM ( PopulationBySex[Population] ), REMOVEFILTERS ( 'Year' ), 'Year'[Year] = _y, KEEPFILTERS ( Sex[Sex] = "Female" ) )'''),
 ("3. Gender", "Sex Ratio", "0", "Males per 100 females.", '''
DIVIDE ( [Males], [Females] ) * 100'''),
 ("3. Gender", "Male Share %", "0.0%", "Males as a share of the population.", '''
DIVIDE ( [Males], [Males] + [Females] )'''),
 ("4. Age (Census 2022)", "Census Population", "#,0", "Census 2022 population in the age-structure table.", '''
SUM ( AgePyramid[Population] )'''),
 ("4. Age (Census 2022)", "Pyramid Males", "#,0;#,0", "Males drawn to the left of the pyramid (negative values, shown positive).", '''
- CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Male" ) )'''),
 ("4. Age (Census 2022)", "Pyramid Females", "#,0", "Females drawn to the right of the pyramid.", '''
CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Female" ) )'''),
 ("4. Age (Census 2022)", "Saudi Males", "#,0;#,0", "Saudi males (pyramid, left side).", '''
- CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Male" ), KEEPFILTERS ( Nationality[Nationality] = "Saudi" ) )'''),
 ("4. Age (Census 2022)", "Saudi Females", "#,0", "Saudi females (pyramid, right side).", '''
CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Female" ), KEEPFILTERS ( Nationality[Nationality] = "Saudi" ) )'''),
 ("4. Age (Census 2022)", "Non-Saudi Males", "#,0;#,0", "Non-Saudi males (pyramid, left side).", '''
- CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Male" ), KEEPFILTERS ( Nationality[Nationality] = "Non-Saudi" ) )'''),
 ("4. Age (Census 2022)", "Non-Saudi Females", "#,0", "Non-Saudi females (pyramid, right side).", '''
CALCULATE ( [Census Population], KEEPFILTERS ( Sex[Sex] = "Female" ), KEEPFILTERS ( Nationality[Nationality] = "Non-Saudi" ) )'''),
 ("4. Age (Census 2022)", "Under 30 %", "0.0%", "Share of the population aged under 30.", '''
DIVIDE ( CALCULATE ( [Census Population], AgePyramid[AgeOrder] < 6 ), [Census Population] )'''),
 ("4. Age (Census 2022)", "Children 0-14 %", "0.0%", "Share aged 0-14.", '''
DIVIDE ( CALCULATE ( [Census Population], AgePyramid[AgeOrder] < 3 ), [Census Population] )'''),
 ("4. Age (Census 2022)", "Working Age 15-64 %", "0.0%", "Share aged 15-64.", '''
DIVIDE ( CALCULATE ( [Census Population], AgePyramid[AgeOrder] >= 3, AgePyramid[AgeOrder] <= 12 ), [Census Population] )'''),
 ("4. Age (Census 2022)", "Aged 65+ %", "0.0%", "Share aged 65 and over.", '''
DIVIDE ( CALCULATE ( [Census Population], AgePyramid[AgeOrder] >= 13 ), [Census Population] )'''),
 ("4. Age (Census 2022)", "Median Age", "0.0", "Census 2022 median age for the region and nationality in context (national figures: 29.0 total, 25.4 Saudi, 33.9 non-Saudi).", '''
VAR _nat = SELECTEDVALUE ( Nationality[Nationality] )
RETURN
    IF (
        HASONEVALUE ( Regions[Region] ),
        SWITCH ( _nat, "Saudi", MAX ( Regions[MedianAgeSaudi] ), "Non-Saudi", MAX ( Regions[MedianAgeNonSaudi] ), MAX ( Regions[MedianAgeTotal] ) ),
        SWITCH ( _nat, "Saudi", 25.4, "Non-Saudi", 33.9, 29.0 )
    )'''),
 ("4. Age (Census 2022)", "Median Age Saudi", "0.0", "Median age of Saudi nationals (2022).", '''
IF ( HASONEVALUE ( Regions[Region] ), MAX ( Regions[MedianAgeSaudi] ), 25.4 )'''),
 ("4. Age (Census 2022)", "Median Age Non-Saudi", "0.0", "Median age of non-Saudi residents (2022).", '''
IF ( HASONEVALUE ( Regions[Region] ), MAX ( Regions[MedianAgeNonSaudi] ), 33.9 )'''),
 ("5. Map", "Map Longitude", "0.00", "Longitude of the regional capital (for the bubble map).", '''
MAX ( Regions[Longitude] )'''),
 ("5. Map", "Map Latitude", "0.00", "Latitude of the regional capital (for the bubble map).", '''
MAX ( Regions[Latitude] )'''),
]

RELS = [("RegionPopulation", "RegionID", "Regions", "RegionID"), ("RegionPopulation", "Year", "Year", "Year"),
        ("RegionPopulation", "Nationality", "Nationality", "Nationality"),
        ("PopulationBySex", "Year", "Year", "Year"), ("PopulationBySex", "Nationality", "Nationality", "Nationality"),
        ("PopulationBySex", "Sex", "Sex", "Sex"),
        ("AgePyramid", "Nationality", "Nationality", "Nationality"), ("AgePyramid", "Sex", "Sex", "Sex")]

def build():
    if os.path.exists(SM): shutil.rmtree(SM)
    os.makedirs(os.path.join(DEF, "tables"))
    w = lambda p, s: open(os.path.join(SM, p), "w", encoding="utf-8", newline="\n").write(s)
    w("definition.pbism", json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
                                      "version": "4.0", "settings": {}}, indent=2))
    w(".platform", json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                               "metadata": {"type": "SemanticModel", "displayName": "SaudiPopulation"},
                               "config": {"version": "2.0", "logicalId": tag("sm-logical")}}, indent=2))
    w("definition/database.tmdl", "database\n\tcompatibilityLevel: 1601\n\n")
    tables = ["Year", "Nationality", "Sex"] + list(TABLES) + ["_Measures"]
    refs = "\n".join(f"ref table {q(t)}" for t in tables)
    w("definition/model.tmdl", f"""model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tdiscourageImplicitMeasures
\tsourceQueryCulture: en-US
\tdataAccessOptions
\t\tlegacyRedirects
\t\treturnErrorValuesAsNull

annotation __PBI_TimeIntelligenceEnabled = 0

annotation PBI_QueryOrder = {json.dumps(["DataFolder"] + tables)}

{refs}

""")
    w("definition/expressions.tmdl", f'''/// Folder that contains the CSV files. Change it in Power BI: Transform data > Edit parameters.
expression DataFolder = "C:\\Saudi-Population-PowerBI\\data\\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
\tlineageTag: {tag("DataFolder")}

\tannotation PBI_ResultType = Text

''')
    w("definition/tables/Year.tmdl", table_tmdl("Year", YEAR_COLS, YEAR_M, "Years 2010-2022 (2010 and 2022 are census years)."))
    w("definition/tables/Nationality.tmdl", list_table("Nationality", "Nationality", ["Saudi", "Non-Saudi"], "Saudi / Non-Saudi."))
    w("definition/tables/Sex.tmdl", list_table("Sex", "Sex", ["Male", "Female"], "Male / Female."))
    for name, spec in TABLES.items():
        w(f"definition/tables/{name}.tmdl", table_tmdl(name, spec["cols"], csv_partition(name, spec), spec["desc"]))
    h.MEASURES = MEASURES
    w("definition/tables/_Measures.tmdl", h.measures_tmdl())
    rel = []
    for ft, fc, tt, tc in RELS:
        rel += [f"relationship {tag(f'{ft}.{fc}->{tt}.{tc}')}", f"\tfromColumn: {q(ft)}.{q(fc)}", f"\ttoColumn: {q(tt)}.{q(tc)}", ""]
    w("definition/relationships.tmdl", "\n".join(rel) + "\n")
    print(f"Model written: {len(tables)} tables, {len(MEASURES)} measures, {len(RELS)} relationships")

if __name__ == "__main__":
    build()
