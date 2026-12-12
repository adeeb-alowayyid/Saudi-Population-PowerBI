"""Generates the PBIR report (SaudiPopulation.Report) on top of the "Najd Night" page artwork."""
import os, json, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from design import *
from pbir_helpers import *

ROOT = os.path.join(os.path.dirname(__file__), "..")
RP = os.path.join(ROOT, "SaudiPopulation.Report")
ASSETS = os.path.join(os.path.dirname(__file__), "assets")
THEME = "Najd_Night_Theme.json"
MAP = "map_regions.png"

def sc(h): return {"solid": {"color": h}}

def theme():
    return {
        "name": "Najd_Night_Theme",
        "dataColors": DATA_COLORS,
        "foreground": C["text"], "foregroundNeutralSecondary": C["muted"], "foregroundNeutralTertiary": C["muted"],
        "background": C["panel"], "backgroundLight": C["panel2"], "backgroundNeutral": C["line"],
        "tableAccent": C["gold"], "good": C["green"], "neutral": C["gold"], "bad": C["clay"],
        "maximum": C["green"], "center": C["gold"], "minimum": C["panel2"],
        "textClasses": {
            "title": {"fontFace": "Segoe UI Semibold", "fontSize": 11, "color": C["text"]},
            "label": {"fontFace": "Segoe UI", "fontSize": 9, "color": C["soft"]},
            "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 17, "color": C["text"]}},
        "visualStyles": {
            "*": {"*": {
                "background": [{"show": False}], "border": [{"show": False}], "dropShadow": [{"show": False}], "title": [{"show": False}],
                "categoryAxis": [{"gridlineShow": False, "labelColor": sc(C["soft"]), "fontSize": 8, "showAxisTitle": False}],
                "valueAxis": [{"gridlineColor": sc(C["line"]), "gridlineStyle": "dotted", "labelColor": sc(C["muted"]), "fontSize": 8, "showAxisTitle": False}],
                "legend": [{"position": "TopRight", "labelColor": sc(C["soft"]), "fontSize": 8}],
                "labels": [{"color": sc(C["soft"]), "fontSize": 8}]}},
            "slicer": {"*": {
                "header": [{"show": False}],
                "items": [{"fontColor": sc(C["text"]), "background": sc(C["panel2"]), "outline": "None", "textSize": 9}],
                "numericInputStyle": [{"fontColor": sc(C["text"]), "background": sc(C["panel"]), "textSize": 9}],
                "slider": [{"color": sc(C["gold"]), "show": True}],
                "selection": [{"selectAllCheckboxEnabled": True}]}},
            "tableEx": {"*": {
                "columnHeaders": [{"fontColor": sc(C["gold_l"]), "backColor": sc(C["panel2"]), "fontSize": 9, "outline": "BottomOnly"}],
                "values": [{"fontColorPrimary": sc(C["text"]), "backColorPrimary": sc(C["panel"]),
                            "fontColorSecondary": sc(C["text"]), "backColorSecondary": sc("#112131"), "fontSize": 9}],
                "grid": [{"gridHorizontal": True, "gridHorizontalColor": sc(C["line"]), "gridVertical": False,
                          "outlineColor": sc(C["gold"]), "rowPadding": 4}]}},
            "card": {"*": {"labels": [{"color": sc(C["text"]), "fontSize": 17}], "categoryLabels": [{"show": False}]}},
            "page": {"*": {"outspace": [{"color": sc(C["night"])}]}},
        }}

def colors(spec, ys):
    """dataPoint entries colouring measures (by queryRef) or category/series values (by scope)."""
    out = []
    if spec.get("fill"):
        out.append({"properties": {"fill": color(spec["fill"])}})
    for key, hx in (spec.get("colors") or {}).items():
        if key in ys:
            sel = {"metadata": f"{M}.{key}"}
        else:
            t, c_ = spec.get("series") or spec["cat"]
            sel = {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": col(t, c_), "Right": {"Literal": {"Value": "'" + key + "'"}}}}}]}
        out.append({"properties": {"fill": color(hx)}, "selector": sel})
    return out

def inner(box):
    x, y, w, h = box
    return (x + 8, y + PANEL_HEAD + 2, w - 16, h - PANEL_HEAD - 10)

def image_ref(name):
    return {"image": {"name": s(name), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": name}}},
                      "scaling": s("Fit")}}

def chart_visual(spec, box):
    t = spec["type"]
    if t == "tableEx":
        vals = [(col(*c), lbl) for c, lbl in spec.get("cols", [])] + [(mea(m), lbl) for m, lbl in spec["values"]]
        return t, inner(box), {"Values": P(*vals)}, None, sort_of(spec)
    if t == "scatterChart":
        lon0, lon1, lat0, lat1, iw, ih = map_extent()
        x, y, w, h = box
        q = {"Category": P(col(*RS)), "X": P(mea("Map Longitude")), "Y": P(mea("Map Latitude")), "Size": P(mea("Total Population"))}
        objs = {"categoryAxis": [{"properties": {"show": b(False), "gridlineShow": b(False), "start": d(lon0), "end": d(lon1)}}],
                "valueAxis": [{"properties": {"show": b(False), "gridlineShow": b(False), "start": d(lat0), "end": d(lat1)}}],
                "plotArea": [{"properties": {"transparency": d(0), "image": image_ref(MAP)}}],
                "categoryLabels": [{"properties": {"show": b(True), "fontSize": d(8), "color": color(C["text"])}}],
                "bubbles": [{"properties": {"bubbleSize": d(-40)}}],
                "dataPoint": [{"properties": {"fill": color(C["gold_l"])}}],
                "legend": [{"properties": {"show": b(False)}}]}
        return t, (x + 8, y + PANEL_HEAD, iw, ih), q, objs, None
    ys = spec["ys"]
    q = {"Category": P(col(*spec["cat"])), "Y": P(*[mea(m) for m in ys])}
    if spec.get("series"): q["Series"] = P(col(*spec["series"]))
    objs = {}
    many = spec["cat"][0] == "Year"
    if t not in ("lineChart",) and not many:
        objs["labels"] = [{"properties": {"show": b(True), "fontSize": d(8), "color": color(C["soft"])}}]
    if t == "donutChart":
        objs["labels"] = [{"properties": {"show": b(True), "labelStyle": s("Category, percent of total"), "fontSize": d(9), "color": color(C["text"])}}]
        objs["legend"] = [{"properties": {"show": b(False)}}]
        objs["slices"] = [{"properties": {"innerRadiusRatio": d(62)}}]
    if spec.get("continuous"):
        objs["categoryAxis"] = [{"properties": {"axisType": s("Continuous")}}]
    if t == "lineChart":
        objs["lineStyles"] = [{"properties": {"strokeWidth": d(3), "showMarker": b(True)}}]
    if t == "barChart":  # population pyramid: males negative on the left, females on the right
        objs["labels"] = [{"properties": {"show": b(False)}}]
        objs["valueAxis"] = [{"properties": {"show": b(True), "gridlineShow": b(True)}}]
        objs["legend"] = [{"properties": {"show": b(True), "position": s("Top")}}]
    dp = colors(spec, ys)
    if dp: objs["dataPoint"] = dp
    return t, inner(box), q, objs or None, sort_of(spec)

def build():
    bg_dir = os.path.join(RP, "StaticResources", "RegisteredResources")
    keep = {f: open(os.path.join(bg_dir, f), "rb").read() for f in os.listdir(bg_dir)
            if f.startswith("bg_") or f.startswith("map_")} if os.path.isdir(bg_dir) else {}
    if MAP not in keep: sys.exit("Run render_backgrounds.py first")
    shutil.rmtree(RP)
    os.makedirs(bg_dir)
    for f, data in keep.items(): open(os.path.join(bg_dir, f), "wb").write(data)
    write(f"{RP}/definition.pbir", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
                                    "version": "4.0", "datasetReference": {"byPath": {"path": "../SaudiPopulation.SemanticModel"}}})
    write(f"{RP}/.platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                              "metadata": {"type": "Report", "displayName": "SaudiPopulation"},
                              "config": {"version": "2.0", "logicalId": "7c1e9a52-3f4b-4d8e-9a61-2b5c8d7e6f10"}})
    os.makedirs(f"{RP}/StaticResources/SharedResources/BaseThemes")
    shutil.copy(f"{ASSETS}/CY24SU10.json", f"{RP}/StaticResources/SharedResources/BaseThemes/CY24SU10.json")
    write(f"{bg_dir}/{THEME}", theme())
    write(f"{RP}/definition/version.json", {"$schema": f"{SCH}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    images = sorted(keep)
    write(f"{RP}/definition/report.json", {
        "$schema": f"{SCH}/report/1.3.0/schema.json",
        "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.61", "type": "SharedResources"},
                            "customTheme": {"name": THEME, "reportVersionAtImport": "5.61", "type": "RegisteredResources"}},
        "layoutOptimization": "None",
        "objects": {"outspacePane": [{"properties": {"expanded": b(False), "visible": b(True)}}]},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": THEME, "path": THEME, "type": "CustomTheme"}] + [{"name": f, "path": f, "type": "Image"} for f in images]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    names = [hid("pop-page", i) for i in range(len(PAGES))]
    nvis = 0
    for pi, page in enumerate(PAGES):
        pname = names[pi]; base = f"{RP}/definition/pages/{pname}"; bg = f"bg_{pi + 1}_{page['key']}.png"
        write(f"{base}/page.json", {"$schema": f"{SCH}/page/1.4.0/schema.json", "name": pname, "displayName": NAV[pi][1],
            "displayOption": "FitToPage", "height": H, "width": W,
            "objects": {"background": [{"properties": {"image": image_ref(bg), "transparency": d(0)}}],
                        "outspace": [{"properties": {"color": color(C["night"]), "transparency": d(0)}}]}})
        items = []
        for i, box in enumerate(nav_boxes()):
            if i == pi: continue
            items.append(("actionButton", box, None, {"icon": [{"properties": {"shapeType": s("blank")}}],
                          "fill": [{"properties": {"show": b(False)}}], "outline": [{"properties": {"show": b(False)}}]}, None,
                          {"visualLink": [{"properties": {"show": b(True), "type": s("PageNavigation"), "navigationSection": s(names[i]),
                                                          "tooltip": s("Go to " + NAV[i][1])}}]}, None, True))
        for (x, y, w, h), (key, _en, _ar, _ic, t, c_, _w, mode) in zip(slicer_boxes(page["slicers"]), SLICERS):
            objs = {"data": [{"properties": {"mode": s(mode)}}], "header": [{"properties": {"show": b(False)}}],
                    "items": [{"properties": {"fontColor": color(C["text"]), "background": color(C["panel2"]), "textSize": d(9)}}]}
            items.append(("slicer", (x + 6, y + 18, w - 12, h - 20), {"Values": P(col(t, c_))}, objs, None, None, "sync_" + key, True))
        for (x, y, w, h), (m, label, *_r) in zip(kpi_boxes(), page["kpis"]):
            objs = {"labels": [{"properties": {"fontSize": d(17), "color": color(C["text"]), "fontFamily": s("Segoe UI Semibold")}}],
                    "categoryLabels": [{"properties": {"show": b(False)}}]}
            items.append(("card", (x + 4, y + 19, w - 8, 40), {"Values": P((mea(m), label.title()))}, objs, None, None, None, True))
        for spec, box in [(page["left"], LEFT_PANEL)] + list(zip(page["right"], right_boxes(page["layout"]))):
            t, ib, q, objs, srt = chart_visual(spec, box)
            items.append((t, ib, q, objs, srt, None, None, False))
        for idx, (vtype, box, q, objs, srt, vco, sync, hh) in enumerate(items):
            name, obj = container(pname, idx, vtype, box, q, objs, srt, vco, sync, hh)
            write(f"{base}/visuals/{name}/visual.json", obj); nvis += 1
    write(f"{RP}/definition/pages/pages.json", {"$schema": f"{SCH}/pagesMetadata/1.0.0/schema.json", "pageOrder": names, "activePageName": names[0]})
    print(f"Report written: {len(PAGES)} pages, {nvis} visuals")

if __name__ == "__main__":
    build()
