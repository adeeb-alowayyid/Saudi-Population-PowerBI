# 🇸🇦 Saudi Population Atlas — Power BI

**English** | [العربية](#-أطلس-سكان-المملكة--power-bi)

A Power BI report on **how Saudi Arabia's population changed between 2010 and 2022**. It covers 13 administrative regions, Saudi nationals and non-Saudi residents, gender, and the age structure from the 2022 census.
Every number comes from the **General Authority for Statistics (GASTAT)**, using the 2010–2022 series that GASTAT revised against the 2022 census. Nothing is simulated.

![Kingdom overview](docs/screenshots/01-overview.png)

---

## 🔍 Key findings

| | Finding |
|---|---|
| 📈 | The population grew from **23.98M (2010) to 32.18M (2022)**, a **34.2%** increase or about **2.5% a year**. |
| 🏙️ | **Riyadh and Makkah together hold 51.6%** of the population (8.59M and 8.02M). |
| 🚀 | The fastest-growing region is **Hail (+41.3%)**, followed by the **Eastern Region (+40.5%)**. The slowest is **Makkah (+26.3%)**. |
| 🌍 | Non-Saudi residents **peaked in 2016 at 14.60M**, then fell **15% to 12.40M by 2021**, and recovered to 13.38M in 2022. Saudi nationals grew every year. |
| ⚖️ | Among Saudis the sexes are balanced (**101 males per 100 females**). Among non-Saudis there are **326 males per 100 females**, a workforce of mostly working-age men. |
| 👶 | **51% of the population is under 30**; among Saudi nationals the figure is **63%**. The median age is **25.4 for Saudis** and **33.9 for non-Saudis**. |
| 🗺️ | Saudis are 52% of residents in Riyadh and Makkah, but **74% in Al Bahah and Al Jawf**. |

## 📑 Report pages

| Page | What it answers |
|---|---|
| **Kingdom overview** | Total population, growth and CAGR, Saudi share, the year-by-year trend by nationality, a bubble map of where people live, and a regional scorecard with Arabic region names |
| **Regions** | Each region's trend, growth ranking, Saudi share, and median age (Saudi vs non-Saudi) |
| **Nationality & gender** | Saudi vs non-Saudi trends (including the 2016 non-Saudi peak), year-on-year change, and males vs females |
| **Age structure (census 2022)** | Two population pyramids, Saudi and non-Saudi, plus child, working-age and 65+ shares |

Every page has a **year-range slider** plus region and nationality filters, synced across pages. Navigation pills in the header move between pages.

### Screenshots
| Regions | Nationality & gender | Age 2022 |
|---|---|---|
| ![](docs/screenshots/02-regions.png) | ![](docs/screenshots/03-nationality-gender.png) | ![](docs/screenshots/04-age-2022.png) |

## 🧱 Data model

![Model](docs/model-diagram.png)

- **3 fact tables:** population by year × region × nationality (338 rows), by year × nationality × sex (52 rows), and the census age pyramid (68 rows).
- **Shared dimensions:** Year, Nationality and Sex link all the facts, so one slicer filters every visual.
- **Year-range logic:** `Total Population` returns the **last** year of the selected range, and `Population (Start Year)` returns the **first**. Growth %, net change and CAGR all follow the slider:
  ```dax
  Avg Annual Growth % =
  VAR _n = MAX ( 'Year'[Year] ) - MIN ( 'Year'[Year] )
  RETURN IF ( _n > 0, ( [Total Population] / [Population (Start Year)] ) ^ ( 1 / _n ) - 1 )
  ```
- **Population pyramid** without a custom visual: males are a negative measure with the format string `#,0;#,0`, so they plot to the left but display as positive numbers.
- **Bubble "map" that works offline:** a scatter chart plots each region at its capital's longitude and latitude, so it needs no map service or tenant setting.
- **Data checks:** `scripts/build_data.py` asserts that every regional breakdown adds up to GASTAT's published national totals for every year.

📘 [DAX measures catalogue](docs/dax-measures.md) · 32 measures in 5 folders

## 🚀 How to open

1. Clone or download this repository.
2. Open **`SaudiPopulation.pbip`** in Power BI Desktop.
3. If the folder is not `C:\Saudi-Population-PowerBI`, go to **Transform data → Edit parameters** and set **DataFolder** to your `data` folder, then click **Refresh**.

## 📚 Data sources

- **GASTAT, Saudi Census 2022:** [portal.saudicensus.sa](https://portal.saudicensus.sa/portal). Population for 2010–2022 was revised and back-cast on the 2022 census ([technical note](https://database.stats.gov.sa/Methodologies/En_Documents/40_Technical%20Note%20Population%20Back%20Casting.PDF)).
- **GASTAT tables as re-published by the Gulf Labour Markets and Migration (GLMM) programme:**
  - [Saudi population by region, 2010–2022](https://gulfmigration.grc.net/saudi-arabia-saudi-population-by-administrative-region-of-residence-2011-2022/)
  - [Non-Saudi population by region, 2010–2022](https://gulfmigration.grc.net/?p=10208)
  - [Population by nationality and sex, 2010–2022](https://gulfmigration.grc.net/saudi-arabia-population-by-nationality-saudi-non-saudi-and-sex-2010-2022/)
  - [Population by nationality, sex and age group, census 2022](https://gulfmigration.grc.net/saudi-arabia-population-by-nationality-saudis-non-saudis-sex-and-age-group-census-2022/)
  - [Median age by region, 2022](https://gulfmigration.grc.net/?p=10244)
- Regional capital coordinates are approximate and used only to place the bubbles.

## 🛠️ Built with

`Power BI Desktop` · `Power Query (M)` · `DAX` · `Star schema` · `PBIP / TMDL / PBIR` · `Python` (data checks, page artwork rendered with Cairo, icons from Lucide)

---

<div dir="rtl">

## 🇸🇦 أطلس سكان المملكة — Power BI

[English](#-saudi-population-atlas--power-bi) | **العربية**

تقرير Power BI يوضح **كيف تغيّر عدد سكان المملكة من 2010 إلى 2022**. يغطي 13 منطقة إدارية، والسعوديين وغير السعوديين، والجنس، والتركيبة العمرية حسب تعداد 2022.
كل الأرقام من **الهيئة العامة للإحصاء**، من السلسلة اللي عدّلتها الهيئة بناءً على تعداد 2022. ما فيه أي رقم وهمي.

### 🔍 أبرز النتائج
- **عدد السكان:** زاد من 23.98 مليون في 2010 إلى 32.18 مليون في 2022، يعني بنسبة **34.2%**، أو حوالي **2.5% سنويًا**.
- **التمركز:** الرياض ومكة المكرمة فيها **51.6%** من السكان.
- **النمو حسب المنطقة:** أسرع منطقة نموًا **حائل (+41.3%)**، بعدها **الشرقية (+40.5%)**. وأبطأ منطقة **مكة المكرمة (+26.3%)**.
- **غير السعوديين:** وصل عددهم لأعلى مستوى في **2016 (14.6 مليون)**، ونزل **15%** إلى 12.4 مليون في 2021، وبعدها رجع يرتفع.
- **توازن الجنسين:** عند السعوديين متقارب، **101 ذكر لكل 100 أنثى**. وعند غير السعوديين **326 ذكر لكل 100 أنثى**.
- **الأعمار:** **51%** من السكان أعمارهم أقل من 30 سنة، وعند السعوديين النسبة **63%**. والعمر الوسيط للسعوديين **25.4** سنة، ولغير السعوديين **33.9**.

### 🚀 طريقة الفتح
افتح `SaudiPopulation.pbip`. وإذا المجلد في مسار غير `C:\Saudi-Population-PowerBI`، غيّر **DataFolder** من **Transform data ← Edit parameters**، وبعدها اضغط **Refresh**.

</div>
