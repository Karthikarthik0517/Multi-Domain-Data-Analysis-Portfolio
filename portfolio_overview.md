# Portfolio Overview

Five analyses, one shared pipeline: **load -> validate -> clean -> analyse -> visualise -> report**.

## Project 1 - Supermarket Sales (Retail)
- **Question:** which products, days and hours drive revenue, and do members spend more?
- **Data:** `data/supermarket_sales.csv`, 2,000 invoices, Jan-Dec 2023, three branches.
- **Findings:** 519,281 total sales; mean basket 260. Health & Beauty leads at 18.7%, but the six lines span only 14.9-18.7%. July is the best month, August the weakest. Thursday is the best weekday, Sunday the weakest (23% gap). Peak hours are 8:00, 14:00 and 18:00. Member vs Normal baskets do not differ significantly (Welch t-test p=0.44).
- **Data quality:** `Total` does not reconcile with `Unit_Price x Quantity` on 989 invoices. Reported, not hidden.
- **Recommendations:** staff to the peak hours, treat membership as retention rather than basket growth, fix the revenue capture in the source system.
- Files: [notebook](notebooks/project1_sales_analysis.ipynb), [report](reports/project1_sales_report.pdf), charts `visualizations/p1_*.png`

## Project 2 - Student Performance (Education, simulated)
- **Question:** what is the pass rate, where are the weak subjects, how much does attendance matter?
- **Data:** 500 students, 5 subjects, attendance, study hours, parental education.
- **Findings:** 56.2% pass every subject; Math is hardest (mean 47.9). Attendance and average mark correlate at r=0.53 (about 0.61 marks per attendance point); study hours rho=0.54. Gender and parental education show no significant effect. 62 students are flagged at risk.
- **Data quality:** 12 missing Math marks (median-imputed) and 5 attendance values above 100% (capped).
- **Recommendations:** early-warning trigger below 75% attendance, targeted Math tutoring, structured study-hour programmes.
- Files: [notebook](notebooks/project2_student_analysis.ipynb), [report](reports/project2_student_report.pdf)

## Project 3 - Weather Patterns (Meteorology, simulated)
- **Question:** how are temperature and rainfall changing, and when do extremes occur?
- **Data:** daily temperature, rainfall, humidity and wind, 2019-2023.
- **Findings:** +0.33 C per year trend; July is hottest (33.3 C), January coolest (19.6 C). 85% of rain falls in the monsoon. 19 extreme-heat days (top 1%) and 13 cloudbursts (>=100 mm). Humidity and rainfall correlate at r=0.51.
- **Data quality:** 25 missing temperature readings filled by time interpolation.
- **Recommendations:** size drainage for the 100 mm/day threshold, issue heat advisories at the 99th-percentile threshold, recompute annual anomalies.
- Files: [notebook](notebooks/project3_weather_analysis.ipynb), [report](reports/project3_weather_report.pdf)

## Project 4 - House Prices (Real estate / finance)
- **Question:** what drives price and can a simple model price a property?
- **Data:** `data/house_prices.csv`, 300 properties.
- **Findings:** median price 22.4M. Area correlates r=0.80 with price. City Center is about 2x Rural per sq ft (ANOVA p<0.001); property type and age are not significant drivers. A multiple regression reaches R2=0.95 on a held-out 20% (RMSE 2.4M).
- **Recommendations:** use location-aware pricing, shortlist under-priced listings from the model residuals, collect richer features before trusting the model beyond area and location.
- Files: [notebook](notebooks/project4_housing_analysis.ipynb), [report](reports/project4_housing_report.pdf)

## Project 5 - COVID-19 Trends (Healthcare, simulated)
- **Question:** how did the epidemic evolve and how do cases, deaths and vaccination relate?
- **Data:** daily cases, tests, hospitalisations, deaths and vaccination for 4 regions, Mar 2020 - Jun 2022.
- **Findings:** 3 waves (Sep 2020, May 2021, Jan 2022); North has the highest incidence (39,566 per 100k), South the lowest (20,924). Deaths trail cases by about 12 days. Weekend reporting is ~17% lower. Fatality ratio is 0.84% above 40% vaccination coverage vs 1.40% below (an association only).
- **Recommendations:** alert on 7-day averages and per-100k rates, pre-position hospital capacity ~12 days ahead of case peaks, focus testing and vaccination on the highest-incidence region.
- Files: [notebook](notebooks/project5_covid_analysis.ipynb), [report](reports/project5_covid_report.pdf)

## Cross-cutting lessons
1. Validation rules found real problems in every project except housing; a data-quality section belongs in every report.
2. Effect sizes matter more than p-values: attendance (r=0.53) is actionable, membership (p=0.44) is not.
3. Raw daily counts mislead (weekend dips, sensor gaps); smoothing and interpolation are documented wherever used.
