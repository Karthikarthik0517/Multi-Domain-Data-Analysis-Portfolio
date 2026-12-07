"""Streamlit dashboard for the Multi-Domain Data Analysis Portfolio.

Run with:
    streamlit run streamlit_app.py
"""
import importlib
import warnings
from pathlib import Path

import pandas as pd
import streamlit as st

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent

# key -> (label, domain, module, report pdf, KPI builder)
PROJECTS = {
    "1": ("Supermarket Sales", "Retail", "p1_sales", "project1_sales_report.pdf",
          lambda df, r: {"Total sales": f"{r['total']:,.0f}", "Invoices": f"{r['n']:,}",
                         "Avg basket": f"{r['aov']:,.0f}", "Avg rating": f"{df['Rating'].mean():.2f}"}),
    "2": ("Student Performance", "Education (simulated)", "p2_students", "project2_student_report.pdf",
          lambda df, r: {"Students": f"{r['n']}", "Pass rate": f"{r['pass_rate']:.1f}%",
                         "Mean mark": f"{df['Average'].mean():.1f}", "Attendance r": f"{r['pearson'][0]:.2f}"}),
    "3": ("Weather Patterns", "Meteorology (simulated)", "p3_weather", "project3_weather_report.pdf",
          lambda df, r: {"Mean temp": f"{df['Temp_C'].mean():.1f} C", "Trend": f"{r['trend_per_year']:+.2f} C/yr",
                         "Rain days": f"{r['rain_days_pct']:.0f}%",
                         "Extreme events": f"{len(r['heat_days']) + len(r['heavy_rain'])}"}),
    "4": ("House Prices", "Real estate / finance", "p4_housing", "project4_housing_report.pdf",
          lambda df, r: {"Properties": f"{r['n']}", "Median price": f"{r['median'] / 1e6:.1f}M",
                         "Area-price r": f"{r['area_corr'][0]:.2f}", "Model R2 (test)": f"{r['r2_test']:.2f}"}),
    "5": ("COVID-19 Trends", "Healthcare (simulated)", "p5_covid", "project5_covid_report.pdf",
          lambda df, r: {"Cases": f"{r['total_cases']:,}", "Deaths": f"{r['total_deaths']:,}",
                         "CFR": f"{r['cfr']:.2f}%", "Waves": f"{len(r['waves'])}"}),
}

# (title, expression on `r`) tables shown on the "Tables" tab
TABLES = {
    "p1_sales": [("Revenue by product line", "by_line"), ("Sales by branch", "by_branch"), ("Sales by weekday", "weekday")],
    "p2_students": [("Subject statistics", "subject"), ("Mean mark by attendance band", "by_band"),
                    ("Mean mark by parental education", "by_parent")],
    "p3_weather": [("Seasonal summary", "season"), ("Annual rainfall (mm)", "annual_rain"), ("Extreme-heat days", "heat_days")],
    "p4_housing": [("By location", "by_loc"), ("Median price per sq ft by type", "by_type"),
                   ("Regression coefficients", "coef"), ("Most under-priced listings vs model", "undervalued")],
    "p5_covid": [("Regional summary", "regions"), ("Wave peaks (7-day average)", "waves"),
                 ("Median test positivity (%)", "test_pos")],
}


@st.cache_resource(show_spinner="Running analysis...")
def run_project(module_name: str):
    """Run the load -> validate -> clean -> analyse -> chart pipeline once per project."""
    mod = importlib.import_module(f"src.{module_name}")
    if hasattr(mod, "load_raw"):
        raw = mod.load_raw()
        quality = mod.validate(raw)
        df = mod.clean(raw) if hasattr(mod, "clean") else raw
    else:
        df = mod.load_clean()
        quality = mod.validate(df)
    r = mod.analyse(df)
    figs = mod.charts(df, r)
    return df, r, quality, figs, mod.insights(r), mod.recommendations(r)


def main():
    st.set_page_config(page_title="Data Analysis Portfolio", page_icon="📊", layout="wide")
    st.sidebar.title("📊 Analysis Portfolio")
    page = st.sidebar.radio("Project", ["Home"] + [f"{k}. {v[0]}" for k, v in PROJECTS.items()])

    if page == "Home":
        st.title("Multi-Domain Data Analysis Portfolio")
        st.write("Five analyses, one pipeline: **load → validate → clean → analyse → visualise → report**. "
                 "Pick a project in the sidebar.")
        st.info("Projects 2, 3 and 5 use seeded **simulated** data; their findings demonstrate the method, "
                "not real-world facts. Projects 1 and 4 use the provided datasets.")
        cols = st.columns(len(PROJECTS))
        for col, (k, (label, domain, *_)) in zip(cols, PROJECTS.items()):
            col.metric(f"Project {k}", label, domain)
        deck = ROOT / "presentation" / "portfolio_presentation.pptx"
        if deck.exists():
            st.download_button("Download presentation (.pptx)", deck.read_bytes(), deck.name)
        return

    key = page.split(".")[0]
    label, domain, module, pdf_name, kpis = PROJECTS[key]
    df, r, quality, figs, insights, recs = run_project(module)

    st.title(f"{key}. {label}")
    st.caption(domain)
    for col, (name, val) in zip(st.columns(4), kpis(df, r).items()):
        col.metric(name, val)

    tab_sum, tab_charts, tab_tables, tab_data, tab_quality = st.tabs(
        ["Insights", "Charts", "Tables", "Data explorer", "Data quality"])

    with tab_sum:
        st.subheader("Key insights")
        for line in insights:
            st.markdown(f"- {line}")
        st.subheader("Recommendations")
        for i, line in enumerate(recs, 1):
            st.markdown(f"{i}. {line}")
        pdf = ROOT / "reports" / pdf_name
        if pdf.exists():
            st.download_button("Download PDF report", pdf.read_bytes(), pdf.name, mime="application/pdf")

    with tab_charts:
        names = list(figs)
        picked = st.multiselect("Charts to show", names, default=names)
        for n in picked:
            st.image(str(figs[n]), width="stretch")

    with tab_tables:
        for title, attr in TABLES[module]:
            st.subheader(title)
            obj = r[attr]
            if isinstance(obj, pd.Series):
                obj = obj.rename("value").rename_axis("item").to_frame()
            obj = obj.reset_index()                 # labels become a normal, full-width column
            if obj.columns[0] in (None, "index"):
                obj = obj.rename(columns={obj.columns[0]: "item"})
            num = obj.select_dtypes("number").columns
            obj[num] = obj[num].round(2)
            st.dataframe(obj, width="stretch", hide_index=True)

    with tab_data:
        st.write(f"{len(df):,} rows × {df.shape[1]} columns")
        view = df.reset_index() if df.index.name else df
        text_cols = [c for c in view.columns if view[c].dtype == object or str(view[c].dtype) == "category"]
        with st.expander("Filters", expanded=False):
            for c in text_cols[:4]:
                opts = sorted(view[c].dropna().astype(str).unique())
                if 1 < len(opts) <= 12:
                    chosen = st.multiselect(c, opts, default=opts, key=f"f_{module}_{c}")
                    view = view[view[c].astype(str).isin(chosen)]
        st.dataframe(view, width="stretch", height=380)
        st.download_button("Download filtered CSV", view.to_csv(index=False).encode(), f"{module}_filtered.csv")
        st.subheader("Summary statistics")
        st.dataframe(view.describe(include="number").T, width="stretch")

    with tab_quality:
        st.dataframe(quality, width="stretch", hide_index=True)
        fails = int((quality["status"] == "FAIL").sum())
        (st.warning if fails else st.success)(
            f"{fails} check(s) failed; see the cleaning step in the notebook." if fails else "All checks passed.")


main()
