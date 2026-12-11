"""Shared layout + page specs for the Saudi Population Atlas report (artwork and visuals read the same numbers)."""
W, H = 1280, 720
C = {"green": "#0B5D3E", "green2": "#073D29", "green_l": "#E4EFE8", "sand": "#C8A24A", "sand_l": "#F6EEDB",
     "canvas": "#F5F2EA", "panel": "#FFFFFF", "ink": "#1D2B24", "muted": "#6A766F", "line": "#E5DFD0", "clay": "#B5523B"}
DATA_COLORS = ["#0B5D3E", "#C8A24A", "#1E3A2F", "#B5523B", "#2A8C82", "#8FB996", "#6A766F", "#E2C275"]
X0, X1 = 24, 1256
CW = X1 - X0
HEADER_H = 64
NAV = [("Overview", "layout-dashboard"), ("Regions", "map"), ("Nationality & Gender", "users"), ("Age 2022", "baby")]
NAV_X1, NAV_Y, NAV_H = 1256, 16, 32
NAV_W = [104, 98, 178, 104]
STRIP_Y, STRIP_H = 72, 52
KPI_Y, KPI_H = 134, 72
ROW1_Y, ROW2_Y, ROW_H = 216, 464, 240
TALL_H = ROW2_Y + ROW_H - ROW1_Y
PANEL_HEAD = 36

def nav_boxes():
    out, x = [], NAV_X1
    for w in reversed(NAV_W):
        x -= w; out.insert(0, (x, NAV_Y, w, NAV_H)); x -= 8
    return out

def row(weights, y, h, gap=12):
    tot = CW - gap * (len(weights) - 1); out, x = [], X0
    for wt in weights:
        w = tot * wt / sum(weights); out.append((x, y, w, h)); x += w + gap
    return out

def kpi_boxes(n=6):
    return row([1] * n, KPI_Y, KPI_H, 10)

SLICERS = [  # label, icon, table, column, width, mode
    ("YEARS", "calendar-range", "Year", "Year", 330, "Between"),
    ("REGION", "map-pin", "Regions", "RegionShort", 230, "Dropdown"),
    ("NATIONALITY", "flag", "Nationality", "Nationality", 200, "Dropdown"),
]
def slicer_boxes(n):
    out, x = [], X0
    for s in SLICERS[:n]:
        out.append((x, STRIP_Y, s[4], STRIP_H)); x += s[4] + 10
    return out

TONES = {"green": ("#0B5D3E", "#E4EFE8"), "sand": ("#A9832C", "#F6EEDB"), "clay": ("#B5523B", "#F6E4DE"),
         "ink": ("#1E3A2F", "#E3E8E5"), "teal": ("#2A8C82", "#E0F1EF")}

RS = ("Regions", "RegionShort")
YL = ("Year", "Year Label")
PAGES = [
 dict(key="overview", title="Kingdom overview", slicers=3,
      kpis=[("Total Population", "Population", "users", "green"), ("Growth %", "Growth since start year", "trending-up", "sand"),
            ("Avg Annual Growth %", "Average annual growth", "activity", "teal"), ("Saudi Share %", "Saudi nationals", "flag", "green"),
            ("Median Age", "Median age (2022)", "cake", "clay"), ("Under 30 %", "Aged under 30 (2022)", "baby", "ink")],
      rows=[(ROW1_Y, ROW_H, [0.6, 0.4], [
                dict(title="Population by nationality, year by year", icon="chart-column-stacked", type="columnChart",
                     cat=YL, ys=["Total Population"], series=("Nationality", "Nationality"), sort=("col", "Year", "Year Label", "Ascending")),
                dict(title="Where people live: bubble size = population", icon="map", type="scatterChart")]),
            (ROW2_Y, ROW_H, [0.34, 0.24, 0.42], [
                dict(title="Population by region", icon="chart-bar", type="clusteredBarChart", cat=RS, ys=["Total Population"],
                     sort=("measure", "Total Population", "Descending")),
                dict(title="Saudi vs non-Saudi", icon="chart-pie", type="donutChart", cat=("Nationality", "Nationality"), ys=["Total Population"]),
                dict(title="Regional scorecard", icon="table", type="tableEx",
                     cols=[(RS, "Region"), (("Regions", "RegionArabic"), "المنطقة")],
                     values=[("Total Population", "Population"), ("Share of Kingdom %", "Share"), ("Saudi Share %", "Saudi %")],
                     sort=("measure", "Total Population", "Descending"))])]),
 dict(key="regions", title="Regions", slicers=3,
      kpis=[("Total Population", "Population", "users", "green"), ("Share of Kingdom %", "Share of the Kingdom", "pie-chart", "sand"),
            ("Growth %", "Growth since start year", "trending-up", "teal"), ("Avg Annual Growth %", "Average annual growth", "activity", "green"),
            ("Saudi Share %", "Saudi nationals", "flag", "clay"), ("Median Age", "Median age (2022)", "cake", "ink")],
      rows=[(ROW1_Y, ROW_H, [0.5, 0.5], [
                dict(title="Population trend for the selection", icon="chart-spline", type="lineChart", cat=YL,
                     ys=["Total Population"], sort=("col", "Year", "Year Label", "Ascending")),
                dict(title="Growth since start year, by region", icon="chart-bar", type="clusteredBarChart", cat=RS,
                     ys=["Growth %"], sort=("measure", "Growth %", "Descending"))]),
            (ROW2_Y, ROW_H, [0.3, 0.34, 0.36], [
                dict(title="Saudi share of each region", icon="flag", type="clusteredBarChart", cat=RS, ys=["Saudi Share %"],
                     sort=("measure", "Saudi Share %", "Descending")),
                dict(title="Median age by region (2022)", icon="cake", type="clusteredBarChart", cat=RS,
                     ys=["Median Age Saudi", "Median Age Non-Saudi"], sort=("measure", "Median Age Saudi", "Descending")),
                dict(title="Start vs end of period", icon="table", type="tableEx",
                     cols=[(RS, "Region")], values=[("Population (Start Year)", "Start"), ("Total Population", "End"), ("Growth %", "Growth")],
                     sort=("measure", "Growth %", "Descending"))])]),
 dict(key="nationality", title="Nationality & gender", slicers=3,
      kpis=[("Saudi Population", "Saudi nationals", "flag", "green"), ("Non-Saudi Population", "Non-Saudi residents", "globe", "sand"),
            ("Non-Saudi Peak", "Non-Saudi peak", "mountain", "clay"), ("Non-Saudi Peak Year", "Peak year", "calendar", "ink"),
            ("Sex Ratio", "Males per 100 females", "scale", "teal"), ("Male Share %", "Male share", "user", "green")],
      rows=[(ROW1_Y, ROW_H, [0.58, 0.42], [
                dict(title="Saudi nationals grew every year; non-Saudi residents peaked in 2016", icon="chart-spline", type="lineChart", cat=YL,
                     ys=["Saudi Population", "Non-Saudi Population"], sort=("col", "Year", "Year Label", "Ascending")),
                dict(title="Year-on-year change by nationality", icon="chart-column", type="clusteredColumnChart", cat=YL,
                     ys=["YoY Growth %"], series=("Nationality", "Nationality"), sort=("col", "Year", "Year Label", "Ascending"))]),
            (ROW2_Y, ROW_H, [0.6, 0.4], [
                dict(title="Males and females, national level", icon="chart-column", type="clusteredColumnChart", cat=YL,
                     ys=["Males", "Females"], sort=("col", "Year", "Year Label", "Ascending")),
                dict(title="Males per 100 females, by nationality", icon="scale", type="clusteredBarChart", cat=("Nationality", "Nationality"),
                     ys=["Sex Ratio"])])]),
 dict(key="age", title="Age structure, census 2022", slicers=0,
      kpis=[("Census Population", "Population, census 2022", "users", "green"), ("Under 30 %", "Aged under 30", "baby", "sand"),
            ("Children 0-14 %", "Children 0-14", "smile", "teal"), ("Working Age 15-64 %", "Working age 15-64", "briefcase", "green"),
            ("Aged 65+ %", "Aged 65 and over", "heart-handshake", "clay"), ("Median Age", "Median age", "cake", "ink")],
      rows=[(ROW1_Y, TALL_H, [0.5, 0.5], [
                dict(title="Saudi nationals: a young, balanced pyramid", icon="users", type="barChart", cat=("AgePyramid", "AgeGroup"),
                     ys=["Saudi Males", "Saudi Females"], sort=("col", "AgePyramid", "AgeGroup", "Descending")),
                dict(title="Non-Saudi residents: working-age men dominate", icon="users", type="barChart", cat=("AgePyramid", "AgeGroup"),
                     ys=["Non-Saudi Males", "Non-Saudi Females"], sort=("col", "AgePyramid", "AgeGroup", "Descending"))])]),
]
