"""
"Najd Night" layout + page specs for the Saudi Population Atlas.
The page artwork (render_backgrounds.py) and the visuals (build_report.py) both read these numbers,
so every chart lands exactly on its painted panel.
"""
W, H = 1280, 720

C = {
    "night": "#060C13", "night2": "#0B1620", "panel": "#0E1B26", "panel2": "#13263A", "line": "#20374B",
    "text": "#EAF2EE", "muted": "#8EA3A6", "soft": "#C9D6D3",
    "gold": "#D9B45A", "gold_l": "#F0D58C", "green": "#1DB36A", "green_d": "#006C35",
    "clay": "#C8693F", "teal": "#3FB8AF", "rose": "#E07A5F",
    "sadu_red": "#A8352A", "sadu_cream": "#EADCBC",
}
DATA_COLORS = [C["green"], C["gold"], C["teal"], C["clay"], "#8FD3A8", C["gold_l"], "#6C8EA4", C["rose"]]
SAUDI, NONSAUDI, MALE, FEMALE = C["green"], C["gold"], C["teal"], C["gold"]

X0, X1 = 24, 1256
HEADER_H = 78
BODY_Y, BODY_Y1 = 92, 664
BODY_H = BODY_Y1 - BODY_Y
SADU_Y, SADU_H = 668, 9
LEFT_W = 316
RX0 = X0 + LEFT_W + 16
RW = X1 - RX0
GAP = 12
PANEL_HEAD = 38

# left column: chapter heading, 2 x 3 KPI tiles, one chart panel
CHAP_Y, CHAP_H = BODY_Y, 56
KPI_Y0, KPI_H, KPI_GAP = 158, 78, 10
KPI_W = (LEFT_W - KPI_GAP) / 2
LEFT_PANEL = (X0, KPI_Y0 + 3 * KPI_H + 3 * KPI_GAP + 2, LEFT_W, 0)
LEFT_PANEL = (X0, LEFT_PANEL[1], LEFT_W, BODY_Y1 - LEFT_PANEL[1])

def kpi_boxes():
    return [(X0 + (i % 2) * (KPI_W + KPI_GAP), KPI_Y0 + (i // 2) * (KPI_H + KPI_GAP), KPI_W, KPI_H) for i in range(6)]

def split(x, y, w, h, weights, gap=GAP):
    tot = w - gap * (len(weights) - 1); out = []
    for wt in weights:
        ww = tot * wt / sum(weights); out.append((x, y, ww, h)); x += ww + gap
    return out

R1_H = 286
R2_Y = BODY_Y + R1_H + GAP
R2_H = BODY_Y1 - R2_Y
MAP_W = 500

def right_boxes(layout):
    if layout == "overview":
        return [(RX0, BODY_Y, RW, R1_H)] + split(RX0, R2_Y, RW, R2_H, [0.43, 0.57])
    if layout == "regions":
        cx = RX0 + MAP_W + GAP; cw = X1 - cx
        return [(RX0, BODY_Y, MAP_W, BODY_H), (cx, BODY_Y, cw, R1_H), (cx, R2_Y, cw, R2_H)]
    if layout == "nationality":
        return split(RX0, BODY_Y, RW, R1_H, [0.58, 0.42]) + [(RX0, R2_Y, RW, R2_H)]
    if layout == "age":
        return split(RX0, BODY_Y, RW, BODY_H, [0.5, 0.5])

# header slicers (right side of the header band)
SLICERS = [  # key, english, arabic, icon, table, column, width, mode
    ("YEARS", "YEARS", "السنوات", "calendar-range", "Year", "Year", 300, "Between"),
    ("REGION", "REGION", "المنطقة", "map-pin", "Regions", "RegionShort", 184, "Dropdown"),
    ("NATIONALITY", "NATIONALITY", "الجنسية", "users", "Nationality", "Nationality", 166, "Dropdown"),
]
SL_Y, SL_H = 8, 62
def slicer_boxes(n):
    out, x = [], X1
    for sl in reversed(SLICERS[:n]):
        x -= sl[6]; out.insert(0, (x, SL_Y, sl[6], SL_H)); x -= 10
    return out

# footer navigation (chapters)
NAV = [("01", "Overview", "نظرة عامة"), ("02", "Regions", "المناطق"),
       ("03", "Nationality & Sex", "الجنسية والجنس"), ("04", "Age 2022", "الأعمار 2022")]
NAV_W = [150, 140, 222, 160]
NAV_Y, NAV_H = 684, 28
def nav_boxes():
    out, x = [], X1
    for w in reversed(NAV_W):
        x -= w; out.insert(0, (x, NAV_Y, w, NAV_H)); x -= 8
    return out

# map extent for the Regions bubble map (plate carree; scatter axes use the same numbers)
def map_extent():
    x, y, w, h = right_boxes("regions")[0]
    iw, ih = w - 16, h - PANEL_HEAD - 8
    lon0, lon1 = 33.6, 56.4
    import math
    px_per_lon = iw / (lon1 - lon0)
    px_per_lat = px_per_lon / math.cos(math.radians(24.2))
    span = ih / px_per_lat; mid = 23.9
    return lon0, lon1, mid - span / 2, mid + span / 2, iw, ih

RS = ("Regions", "RegionShort")
YL = ("Year", "Year Label")
NAT = ("Nationality", "Nationality")
NATC = {"Saudi": SAUDI, "Non-Saudi": NONSAUDI}

PAGES = [
 dict(key="overview", layout="overview", slicers=3, motif="skyline",
      title="Kingdom overview", title_ar="نظرة عامة على المملكة",
      kpis=[("Total Population", "POPULATION", "إجمالي السكان", "users", "green"),
            ("Growth %", "GROWTH", "النمو", "trending-up", "gold"),
            ("Avg Annual Growth %", "PER YEAR", "النمو السنوي", "activity", "teal"),
            ("Saudi Share %", "SAUDI SHARE", "نسبة السعوديين", "flag", "green"),
            ("Median Age", "MEDIAN AGE '22", "الوسيط العمري", "cake", "clay"),
            ("Under 30 %", "UNDER 30 '22", "دون الثلاثين", "baby", "gold")],
      left=dict(title="Saudi vs non-Saudi", ar="سعوديون وغيرهم", icon="chart-pie", type="donutChart",
                cat=NAT, ys=["Total Population"], colors=NATC),
      right=[dict(title="Population by nationality, year by year", ar="السكان حسب الجنسية سنويًا", icon="chart-column-stacked",
                  type="columnChart", cat=YL, ys=["Total Population"], series=NAT, colors=NATC, sort=("col", "Year", "Year Label", "Ascending")),
             dict(title="Population by region", ar="السكان حسب المنطقة", icon="chart-bar", type="clusteredBarChart",
                  cat=RS, ys=["Total Population"], sort=("measure", "Total Population", "Descending"), fill=C["green"]),
             dict(title="Regional scorecard", ar="بطاقة المناطق", icon="table", type="tableEx",
                  cols=[(RS, "Region"), (("Regions", "RegionArabic"), "المنطقة")],
                  values=[("Total Population", "Population"), ("Share of Kingdom %", "Share"), ("Saudi Share %", "Saudi %")],
                  sort=("measure", "Total Population", "Descending"))]),
 dict(key="regions", layout="regions", slicers=3, motif="fort",
      title="The thirteen regions", title_ar="مناطق المملكة",
      kpis=[("Total Population", "POPULATION", "السكان", "users", "green"),
            ("Share of Kingdom %", "SHARE", "الحصة من المملكة", "pie-chart", "gold"),
            ("Growth %", "GROWTH", "النمو", "trending-up", "teal"),
            ("Avg Annual Growth %", "PER YEAR", "النمو السنوي", "activity", "green"),
            ("Saudi Share %", "SAUDI SHARE", "نسبة السعوديين", "flag", "clay"),
            ("Median Age", "MEDIAN AGE '22", "الوسيط العمري", "cake", "gold")],
      left=dict(title="Population trend", ar="اتجاه السكان", icon="chart-spline", type="lineChart", continuous=True,
                cat=("Year", "Year"), ys=["Total Population"], sort=("col", "Year", "Year", "Ascending"), fill=C["gold"]),
      right=[dict(title="Where people live", ar="أين يعيش السكان", icon="map", type="scatterChart"),
             dict(title="Growth since start year", ar="النمو حسب المنطقة", icon="chart-bar", type="clusteredBarChart",
                  cat=RS, ys=["Growth %"], sort=("measure", "Growth %", "Descending"), fill=C["gold"]),
             dict(title="Median age, 2022", ar="الوسيط العمري 2022", icon="cake", type="clusteredBarChart",
                  cat=RS, ys=["Median Age Saudi", "Median Age Non-Saudi"], sort=("measure", "Median Age Saudi", "Descending"),
                  colors={"Median Age Saudi": SAUDI, "Median Age Non-Saudi": NONSAUDI})]),
 dict(key="nationality", layout="nationality", slicers=3, motif="palms",
      title="Nationality & sex", title_ar="الجنسية والجنس",
      kpis=[("Saudi Population", "SAUDIS", "السعوديون", "flag", "green"),
            ("Non-Saudi Population", "NON-SAUDIS", "غير السعوديين", "globe", "gold"),
            ("Non-Saudi Peak", "NON-SAUDI PEAK", "الذروة", "mountain", "clay"),
            ("Non-Saudi Peak Year", "PEAK YEAR", "سنة الذروة", "calendar", "teal"),
            ("Sex Ratio", "MEN PER 100 WOMEN", "نسبة الجنس", "scale", "gold"),
            ("Male Share %", "MALE SHARE", "نسبة الذكور", "user", "teal")],
      left=dict(title="Males per 100 females", ar="ذكور لكل 100 أنثى", icon="scale", type="clusteredBarChart",
                cat=NAT, ys=["Sex Ratio"], fill=C["teal"]),
      right=[dict(title="Saudis grew every year; non-Saudis peaked in 2016", ar="مسار الجنسيتين", icon="chart-spline",
                  type="lineChart", cat=YL, ys=["Saudi Population", "Non-Saudi Population"], sort=("col", "Year", "Year Label", "Ascending"),
                  colors={"Saudi Population": SAUDI, "Non-Saudi Population": NONSAUDI}),
             dict(title="Year-on-year change", ar="التغير السنوي", icon="chart-column", type="clusteredColumnChart",
                  cat=YL, ys=["YoY Growth %"], series=NAT, colors=NATC, sort=("col", "Year", "Year Label", "Ascending")),
             dict(title="Males and females, national level", ar="الذكور والإناث على مستوى المملكة", icon="chart-column",
                  type="clusteredColumnChart", cat=YL, ys=["Males", "Females"], sort=("col", "Year", "Year Label", "Ascending"),
                  colors={"Males": MALE, "Females": FEMALE})]),
 dict(key="age", layout="age", slicers=0, motif="roshan",
      title="Age structure, census 2022", title_ar="التركيبة العمرية",
      kpis=[("Census Population", "CENSUS 2022", "سكان التعداد", "users", "green"),
            ("Under 30 %", "UNDER 30", "دون الثلاثين", "baby", "gold"),
            ("Children 0-14 %", "CHILDREN 0-14", "الأطفال", "smile", "teal"),
            ("Working Age 15-64 %", "WORKING AGE", "سن العمل", "briefcase", "green"),
            ("Aged 65+ %", "AGED 65+", "كبار السن", "heart-handshake", "clay"),
            ("Median Age", "MEDIAN AGE", "الوسيط العمري", "cake", "gold")],
      left=dict(title="Census by nationality", ar="التعداد حسب الجنسية", icon="chart-pie", type="donutChart",
                cat=NAT, ys=["Census Population"], colors=NATC),
      right=[dict(title="Saudi nationals: a young, balanced pyramid", ar="هرم السعوديين", icon="users", type="barChart",
                  cat=("AgePyramid", "AgeGroup"), ys=["Saudi Males", "Saudi Females"], sort=("col", "AgePyramid", "AgeGroup", "Descending"),
                  colors={"Saudi Males": MALE, "Saudi Females": FEMALE}),
             dict(title="Non-Saudi residents: working-age men", ar="هرم غير السعوديين", icon="users", type="barChart",
                  cat=("AgePyramid", "AgeGroup"), ys=["Non-Saudi Males", "Non-Saudi Females"], sort=("col", "AgePyramid", "AgeGroup", "Descending"),
                  colors={"Non-Saudi Males": MALE, "Non-Saudi Females": FEMALE})]),
]
TONES = {"green": C["green"], "gold": C["gold"], "teal": C["teal"], "clay": C["clay"]}
