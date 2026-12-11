"""Generates the PBIR report (SaudiPopulation.Report) on top of the branded page artwork."""
import os, json, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from design import *
from pbir_helpers import *

ROOT = os.path.join(os.path.dirname(__file__), "..")
RP = os.path.join(ROOT, "SaudiPopulation.Report")
ASSETS = os.path.join(os.path.dirname(__file__), "assets")

def inner(box):
    x, y, w, h = box
    return (x + 8, y + PANEL_HEAD, w - 16, h - PANEL_HEAD - 8)

def chart_visual(spec, box):
    t = spec["type"]
    if t == "tableEx":
        vals = [(col(*c), lbl) for c, lbl in spec.get("cols", [])] + [(mea(m), lbl) for m, lbl in spec["values"]]
        objs = {"grid": [{"properties": {"gridHorizontalColor": color("#EEE8DA"), "rowPadding": d(4)}}],
                "columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(C["green"]), "fontSize": d(9)}}],
                "values": [{"properties": {"fontSize": d(9), "backColorSecondary": color("#FAF8F2")}}]}
        return t, inner(box), {"Values": P(*vals)}, objs, sort_of(spec)
    if t == "scatterChart":
        q = {"Category": P(col(*RS)), "X": P(mea("Map Longitude")), "Y": P(mea("Map Latitude")), "Size": P(mea("Total Population"))}
        objs = {"categoryAxis": [{"properties": {"show": b(False), "gridlineShow": b(False)}}],
                "valueAxis": [{"properties": {"show": b(False), "gridlineShow": b(False)}}],
                "categoryLabels": [{"properties": {"show": b(True), "fontSize": d(8), "color": color(C["ink"])}}],
                "bubbles": [{"properties": {"bubbleSize": d(18)}}],
                "dataPoint": [{"properties": {"fill": color(C["green"])}}],
                "legend": [{"properties": {"show": b(False)}}]}
        return t, inner(box), q, objs, None
    q = {"Category": P(col(*spec["cat"])), "Y": P(*[mea(m) for m in spec["ys"]])}
    if spec.get("series"): q["Series"] = P(col(*spec["series"]))
    objs = {}
    many = spec["cat"][0] == "Year"
    if t not in ("lineChart",) and not many:
        objs["labels"] = [{"properties": {"show": b(True), "fontSize": d(8), "color": color(C["muted"])}}]
    if t == "donutChart":
        objs["labels"] = [{"properties": {"show": b(True), "labelStyle": s("Category, percent of total"), "fontSize": d(9)}}]
        objs["legend"] = [{"properties": {"show": b(False)}}]
    if t == "lineChart":
        objs["lineStyles"] = [{"properties": {"strokeWidth": d(3), "showMarker": b(True)}}]
    if t == "barChart":  # population pyramid: males negative on the left, females on the right
        objs["labels"] = [{"properties": {"show": b(False)}}]
        objs["valueAxis"] = [{"properties": {"show": b(True), "gridlineShow": b(True)}}]
        objs["legend"] = [{"properties": {"show": b(True), "position": s("Top")}}]
    return t, inner(box), q, objs or None, sort_of(spec)

def build():
    bg_dir = os.path.join(RP, "StaticResources", "RegisteredResources")
    keep = {f: open(os.path.join(bg_dir, f), "rb").read() for f in os.listdir(bg_dir) if f.startswith("bg_")} if os.path.isdir(bg_dir) else {}
    if not keep: sys.exit("Run render_backgrounds.py first")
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
    write(f"{bg_dir}/Atlas_Theme.json", json.load(open(f"{ASSETS}/Atlas_Theme.json")))
    write(f"{RP}/definition/version.json", {"$schema": f"{SCH}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    images = sorted(keep)
    write(f"{RP}/definition/report.json", {
        "$schema": f"{SCH}/report/1.3.0/schema.json",
        "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.61", "type": "SharedResources"},
                            "customTheme": {"name": "Atlas_Theme.json", "reportVersionAtImport": "5.61", "type": "RegisteredResources"}},
        "layoutOptimization": "None",
        "objects": {"outspacePane": [{"properties": {"expanded": b(False), "visible": b(True)}}]},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": "Atlas_Theme.json", "path": "Atlas_Theme.json", "type": "CustomTheme"}] + [{"name": f, "path": f, "type": "Image"} for f in images]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    names = [hid("pop-page", i) for i in range(len(PAGES))]
    nvis = 0
    for pi, page in enumerate(PAGES):
        pname = names[pi]; base = f"{RP}/definition/pages/{pname}"; bg = f"bg_{pi + 1}_{page['key']}.png"
        write(f"{base}/page.json", {"$schema": f"{SCH}/page/1.4.0/schema.json", "name": pname, "displayName": NAV[pi][0],
            "displayOption": "FitToPage", "height": H, "width": W,
            "objects": {"background": [{"properties": {"image": {"image": {"name": s(bg), "url": {"expr": {"ResourcePackageItem": {
                            "PackageName": "RegisteredResources", "PackageType": 1, "ItemName": bg}}}, "scaling": s("Fit")}}, "transparency": d(0)}}],
                        "outspace": [{"properties": {"color": color(C["green2"]), "transparency": d(0)}}]}})
        items = []
        for i, box in enumerate(nav_boxes()):
            if i == pi: continue
            items.append(("actionButton", box, None, {"icon": [{"properties": {"shapeType": s("blank")}}],
                          "fill": [{"properties": {"show": b(False)}}], "outline": [{"properties": {"show": b(False)}}]}, None,
                          {"visualLink": [{"properties": {"show": b(True), "type": s("PageNavigation"), "navigationSection": s(names[i]),
                                                          "tooltip": s("Go to " + NAV[i][0])}}]}, None, True))
        for (x, y, w, h), (label, _ic, t, c_, _w, mode) in zip(slicer_boxes(page["slicers"]), SLICERS):
            objs = {"data": [{"properties": {"mode": s(mode)}}], "header": [{"properties": {"show": b(False)}}],
                    "items": [{"properties": {"fontColor": color(C["ink"]), "textSize": d(9)}}]}
            items.append(("slicer", (x + 6, y + 20, w - 12, h - 22), {"Values": P(col(t, c_))}, objs, None, None, "sync_" + label, True))
        for (x, y, w, h), (m, label, _ic, _t) in zip(kpi_boxes(), page["kpis"]):
            objs = {"labels": [{"properties": {"fontSize": d(19), "color": color(C["green"]), "fontFamily": s("Segoe UI Semibold")}}],
                    "categoryLabels": [{"properties": {"show": b(True), "fontSize": d(9), "color": color(C["muted"])}}]}
            items.append(("card", (x + 54, y + 5, w - 60, h - 10), {"Values": P((mea(m), label))}, objs, None, None, None, True))
        for (ry, rh, weights, specs) in page["rows"]:
            for spec, box in zip(specs, row(weights, ry, rh)):
                t, ib, q, objs, srt = chart_visual(spec, box)
                items.append((t, ib, q, objs, srt, None, None, False))
        for idx, (vtype, box, q, objs, srt, vco, sync, hh) in enumerate(items):
            name, obj = container(pname, idx, vtype, box, q, objs, srt, vco, sync, hh)
            write(f"{base}/visuals/{name}/visual.json", obj); nvis += 1
    write(f"{RP}/definition/pages/pages.json", {"$schema": f"{SCH}/pagesMetadata/1.0.0/schema.json", "pageOrder": names, "activePageName": names[0]})
    print(f"Report written: {len(PAGES)} pages, {nvis} visuals")

if __name__ == "__main__":
    build()
