"""FinOpsFlow Interactive Dashboard for processed FOCUS cloud billing CSVs."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

EDA_PATH = PROCESSED_DIR / "eda_analyzed_dataset.csv"
QUALITY_PATH = PROCESSED_DIR / "data_quality_report.csv"
DURATION_PATH = PROCESSED_DIR / "charge_duration_analysis.csv"

COST_METRICS = {
    "BilledCost": "Billed Cost",
    "EffectiveCost": "Effective Cost",
    "ListCost": "List Cost",
    "ContractedCost": "Contracted Cost",
}

MISSING_CATEGORY_COLORS = {
    "Complete": "#22c55e",
    "Low Missingness": "#38bdf8",
    "Moderate Missingness": "#f59e0b",
    "High Missingness": "#fb923c",
    "Very High Missingness": "#ef4444",
}

PROVIDER_COLORS = {
    "AWS": "#f59e0b",
    "Microsoft": "#38bdf8",
    "Oracle": "#ef4444",
}


def parse_tags(raw_tag: object) -> tuple[str, str, str, bool]:
    """Extract application, environment, and business_unit from JSON tag strings."""
    if pd.isna(raw_tag) or not str(raw_tag).strip():
        return "Untagged", "Untagged", "Untagged", False
    try:
        parsed = json.loads(str(raw_tag))
        if not isinstance(parsed, dict):
            return "Untagged", "Untagged", "Untagged", False
        app = str(parsed.get("application") or "Untagged")
        env = str(parsed.get("environment") or "Untagged")
        bu = str(parsed.get("business_unit") or "Untagged")
        return app, env, bu, True
    except (json.JSONDecodeError, TypeError, ValueError):
        return "Untagged", "Untagged", "Untagged", False


@st.cache_data(show_spinner="Loading processed FinOpsFlow datasets...")
def load_datasets() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load and normalize the three processed CSV datasets."""
    for path in (EDA_PATH, QUALITY_PATH, DURATION_PATH):
        if not path.exists():
            raise FileNotFoundError(f"Processed file not found: {path}")

    eda_df = pd.read_csv(EDA_PATH)
    quality_df = pd.read_csv(QUALITY_PATH)
    duration_df = pd.read_csv(DURATION_PATH)

    for col in ("BillingPeriodStart", "BillingPeriodEnd", "ChargePeriodStart", "ChargePeriodEnd"):
        if col in eda_df.columns:
            eda_df[col] = pd.to_datetime(eda_df[col], format="mixed", utc=True, errors="coerce")

    for col in ("ChargePeriodStart", "ChargePeriodEnd"):
        if col in duration_df.columns:
            duration_df[col] = pd.to_datetime(duration_df[col], format="mixed", utc=True, errors="coerce")

    for col in ("BilledCost", "EffectiveCost", "ListCost", "ContractedCost", "ChargeDurationHours"):
        if col in eda_df.columns:
            eda_df[col] = pd.to_numeric(eda_df[col], errors="coerce").fillna(0.0)

    tag_tuples = eda_df["Tags"].apply(parse_tags)
    eda_df["Tag_Application"] = [t[0] for t in tag_tuples]
    eda_df["Tag_Environment"] = [t[1] for t in tag_tuples]
    eda_df["Tag_BusinessUnit"] = [t[2] for t in tag_tuples]
    eda_df["Is_Tagged"] = [t[3] for t in tag_tuples]

    for col in (
        "ProviderName",
        "ServiceCategory",
        "ServiceName",
        "ChargeCategory",
        "PricingCategory",
        "RegionName",
        "SubAccountName",
    ):
        if col in eda_df.columns:
            eda_df[col] = eda_df[col].fillna("Unspecified").astype(str)

    eda_df["ChargeDate"] = eda_df["ChargePeriodStart"].dt.date
    eda_df["SavingsVsList"] = eda_df["ListCost"] - eda_df["EffectiveCost"]

    return eda_df, quality_df, duration_df


def format_usd(value: float) -> str:
    """Format currency cleanly even for small FinOps micro-charges."""
    sign = "-" if value < 0 else ""
    abs_val = abs(value)
    if abs_val >= 1 or abs_val == 0:
        return f"{sign}${abs_val:,.2f}"
    return f"{sign}${abs_val:,.4f}"


def style_plotly(fig: go.Figure, height: int = 380) -> go.Figure:
    """Apply consistent transparent styling and layout defaults to Plotly charts."""
    fig.update_layout(
        height=height,
        margin=dict(l=16, r=16, t=42, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(148, 163, 184, 0.16)")
    return fig


def render_sidebar(eda_df: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Render global filters in the sidebar and return filtered DataFrame + active cost metric."""
    st.sidebar.header("Dashboard Controls")

    selected_metric = st.sidebar.selectbox(
        "Primary Cost Metric",
        options=list(COST_METRICS.keys()),
        format_func=lambda k: COST_METRICS[k],
        index=0,
    )

    valid_dates = eda_df["ChargeDate"].dropna()
    min_date, max_date = valid_dates.min(), valid_dates.max()
    date_range = st.sidebar.date_input(
        "Charge Period Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    providers = sorted(eda_df["ProviderName"].unique())
    selected_providers = st.sidebar.multiselect("Cloud Provider", providers, default=providers)

    charge_cats = sorted(eda_df["ChargeCategory"].unique())
    selected_charge_cats = st.sidebar.multiselect("Charge Category", charge_cats, default=charge_cats)

    service_cats = sorted(eda_df["ServiceCategory"].unique())
    selected_service_cats = st.sidebar.multiselect("Service Category", service_cats, default=service_cats)

    pricing_cats = sorted(eda_df["PricingCategory"].unique())
    selected_pricing_cats = st.sidebar.multiselect("Pricing Category", pricing_cats, default=pricing_cats)

    envs = sorted(eda_df["Tag_Environment"].unique())
    selected_envs = st.sidebar.multiselect("Environment Tag", envs, default=envs)

    mask = (
        eda_df["ProviderName"].isin(selected_providers)
        & eda_df["ChargeCategory"].isin(selected_charge_cats)
        & eda_df["ServiceCategory"].isin(selected_service_cats)
        & eda_df["PricingCategory"].isin(selected_pricing_cats)
        & eda_df["Tag_Environment"].isin(selected_envs)
    )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_d, end_d = date_range
        mask &= (eda_df["ChargeDate"] >= start_d) & (eda_df["ChargeDate"] <= end_d)

    filtered_df = eda_df.loc[mask].copy()

    st.sidebar.divider()
    st.sidebar.caption(
        f"Showing **{len(filtered_df):,}** of **{len(eda_df):,}** records "
        f"from `data/processed/`"
    )
    return filtered_df, selected_metric


def render_kpis(filtered_df: pd.DataFrame, total_rows: int, quality_df: pd.DataFrame, metric: str) -> None:
    """Render top-level KPI metrics across the filtered dataset."""
    total_selected = filtered_df[metric].sum()
    total_billed = filtered_df["BilledCost"].sum()
    total_effective = filtered_df["EffectiveCost"].sum()
    total_list = filtered_df["ListCost"].sum()
    savings = total_list - total_effective
    savings_pct = (savings / total_list * 100) if total_list > 0 else 0.0

    tagged_pct = (filtered_df["Is_Tagged"].mean() * 100) if len(filtered_df) else 0.0
    avg_completeness = 100.0 - quality_df["Missing_Percentage"].mean()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric(
        label=f"Total {COST_METRICS[metric]}",
        value=format_usd(total_selected),
        delta=f"Billed: {format_usd(total_billed)}" if metric != "BilledCost" else f"List: {format_usd(total_list)}",
        delta_color="off",
    )
    c2.metric(
        label="Effective vs List Savings",
        value=format_usd(savings),
        delta=f"{savings_pct:.1f}% below list",
    )
    c3.metric(
        label="Filtered Records",
        value=f"{len(filtered_df):,}",
        delta=f"{(len(filtered_df) / total_rows * 100):.1f}% of sample",
        delta_color="off",
    )
    c4.metric(
        label="Tag Coverage (Records)",
        value=f"{tagged_pct:.1f}%",
        delta=f"{int(filtered_df['Is_Tagged'].sum()):,} tagged",
        delta_color="off",
    )
    c5.metric(
        label="Schema Completeness",
        value=f"{avg_completeness:.1f}%",
        delta=f"{int((quality_df['Missing_Count'] == 0).sum())}/{len(quality_df)} complete cols",
        delta_color="off",
    )


def render_overview_tab(filtered_df: pd.DataFrame, metric: str) -> None:
    """Render Tab 1: Cost & Usage Overview."""
    metric_label = COST_METRICS[metric]

    col_left, col_right = st.columns([2.1, 1.0])
    with col_left:
        trend_mode = st.radio(
            "Trend Aggregation",
            options=["Daily Spend", "Cumulative Spend"],
            horizontal=True,
            key="trend_mode",
        )
        daily = (
            filtered_df.dropna(subset=["ChargeDate"])
            .groupby(["ChargeDate", "ProviderName"], as_index=False)[metric]
            .sum()
            .sort_values("ChargeDate")
        )
        if trend_mode == "Cumulative Spend" and not daily.empty:
            daily[metric] = daily.groupby("ProviderName")[metric].cumsum()

        fig_trend = px.area(
            daily,
            x="ChargeDate",
            y=metric,
            color="ProviderName",
            color_discrete_map=PROVIDER_COLORS,
            title=f"{trend_mode} by Cloud Provider ({metric_label})",
            labels={"ChargeDate": "Date", metric: f"{metric_label} (USD)", "ProviderName": "Provider"},
        )
        st.plotly_chart(style_plotly(fig_trend, 380), width="stretch")

    with col_right:
        cost_totals = pd.DataFrame(
            {
                "Metric": [COST_METRICS[c] for c in COST_METRICS],
                "Amount": [filtered_df[c].sum() for c in COST_METRICS],
            }
        )
        fig_comp = px.bar(
            cost_totals,
            x="Metric",
            y="Amount",
            color="Metric",
            text_auto=".2f",
            title="Cost Basis Comparison (USD)",
            labels={"Amount": "Total (USD)", "Metric": ""},
        )
        fig_comp.update_layout(showlegend=False)
        st.plotly_chart(style_plotly(fig_comp, 425), width="stretch")

    c1, c2, c3 = st.columns(3)
    with c1:
        prov_summary = (
            filtered_df.groupby("ProviderName", as_index=False)
            .agg(Cost=(metric, "sum"), Records=("Id", "count"))
            .sort_values("Cost", ascending=False)
        )
        fig_prov = px.bar(
            prov_summary,
            x="ProviderName",
            y="Cost",
            color="ProviderName",
            color_discrete_map=PROVIDER_COLORS,
            hover_data=["Records"],
            text_auto=".2f",
            title=f"{metric_label} by Provider",
            labels={"Cost": f"{metric_label} (USD)", "ProviderName": "Provider"},
        )
        fig_prov.update_layout(showlegend=False)
        st.plotly_chart(style_plotly(fig_prov, 340), width="stretch")

    with c2:
        charge_summary = (
            filtered_df.groupby("ChargeCategory", as_index=False)
            .agg(Cost=(metric, "sum"), Records=("Id", "count"))
            .sort_values("Records", ascending=False)
        )
        fig_charge = px.bar(
            charge_summary,
            x="ChargeCategory",
            y="Cost",
            color="ChargeCategory",
            hover_data=["Records"],
            text_auto=".2f",
            title=f"{metric_label} by Charge Category",
            labels={"Cost": f"{metric_label} (USD)", "ChargeCategory": "Charge Category"},
        )
        fig_charge.update_layout(showlegend=False)
        st.plotly_chart(style_plotly(fig_charge, 340), width="stretch")

    with c3:
        pricing_summary = (
            filtered_df.groupby("PricingCategory", as_index=False)
            .agg(Cost=(metric, "sum"), Records=("Id", "count"))
            .sort_values("Records", ascending=False)
        )
        fig_pricing = px.pie(
            pricing_summary,
            names="PricingCategory",
            values="Records",
            hole=0.45,
            hover_data=["Cost"],
            title="Record Share by Pricing Category",
        )
        st.plotly_chart(style_plotly(fig_pricing, 340), width="stretch")


def render_services_regions_tab(filtered_df: pd.DataFrame, metric: str) -> None:
    """Render Tab 2: Services, Regions & Accounts."""
    metric_label = COST_METRICS[metric]
    top_n = st.slider("Top N Items to Display", min_value=5, max_value=25, value=12, step=1)

    c1, c2 = st.columns(2)
    with c1:
        svc_df = (
            filtered_df.groupby("ServiceName", as_index=False)
            .agg(Cost=(metric, "sum"), Records=("Id", "count"))
            .sort_values("Cost", ascending=False)
            .head(top_n)
            .sort_values("Cost", ascending=True)
        )
        fig_svc = px.bar(
            svc_df,
            x="Cost",
            y="ServiceName",
            orientation="h",
            color="Cost",
            color_continuous_scale="Blues",
            hover_data=["Records"],
            title=f"Top {top_n} Services by {metric_label}",
            labels={"Cost": f"{metric_label} (USD)", "ServiceName": ""},
        )
        fig_svc.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_svc, 440), width="stretch")

    with c2:
        cat_df = (
            filtered_df.groupby(["ServiceCategory", "ProviderName"], as_index=False)
            .agg(Cost=(metric, "sum"), Records=("Id", "count"))
        )
        positive_cat_df = cat_df[cat_df["Cost"] > 0]
        if not positive_cat_df.empty:
            fig_tree = px.treemap(
                positive_cat_df,
                path=["ServiceCategory", "ProviderName"],
                values="Cost",
                color="ProviderName",
                color_discrete_map=PROVIDER_COLORS,
                title=f"Positive {metric_label} by Service Category & Provider",
            )
            st.plotly_chart(style_plotly(fig_tree, 440), width="stretch")
        else:
            st.info("No positive cost rows in the current filter selection for treemap display.")

    c3, c4 = st.columns(2)
    with c3:
        reg_df = (
            filtered_df.groupby("RegionName", as_index=False)
            .agg(Cost=(metric, "sum"), Records=("Id", "count"))
            .sort_values("Cost", ascending=False)
            .head(top_n)
            .sort_values("Cost", ascending=True)
        )
        fig_reg = px.bar(
            reg_df,
            x="Cost",
            y="RegionName",
            orientation="h",
            color="Records",
            color_continuous_scale="Teal",
            hover_data=["Records"],
            title=f"Top {top_n} Regions by {metric_label}",
            labels={"Cost": f"{metric_label} (USD)", "RegionName": ""},
        )
        st.plotly_chart(style_plotly(fig_reg, 420), width="stretch")

    with c4:
        acct_df = (
            filtered_df.groupby("SubAccountName", as_index=False)
            .agg(
                Records=("Id", "count"),
                BilledCost=("BilledCost", "sum"),
                EffectiveCost=("EffectiveCost", "sum"),
                ListCost=("ListCost", "sum"),
            )
            .sort_values(metric if metric in ("BilledCost", "EffectiveCost", "ListCost") else "BilledCost", ascending=False)
            .head(top_n)
        )
        st.subheader(f"Top {top_n} Sub-Accounts")
        st.dataframe(
            acct_df.style.format(
                {
                    "Records": "{:,}",
                    "BilledCost": "${:,.4f}",
                    "EffectiveCost": "${:,.4f}",
                    "ListCost": "${:,.4f}",
                }
            ),
            width="stretch",
            hide_index=True,
            height=360,
        )


def render_tags_tab(filtered_df: pd.DataFrame, metric: str) -> None:
    """Render Tab 3: Tag Allocation & FinOps Governance."""
    metric_label = COST_METRICS[metric]

    tagged_cost = filtered_df.loc[filtered_df["Is_Tagged"], metric].sum()
    untagged_cost = filtered_df.loc[~filtered_df["Is_Tagged"], metric].sum()
    total_cost = tagged_cost + untagged_cost
    tagged_cost_pct = (tagged_cost / total_cost * 100) if total_cost != 0 else 0.0

    m1, m2, m3 = st.columns(3)
    m1.metric("Tagged Spend", format_usd(tagged_cost), f"{tagged_cost_pct:.1f}% of filtered spend", delta_color="off")
    m2.metric("Untagged Spend", format_usd(untagged_cost), f"{int((~filtered_df['Is_Tagged']).sum()):,} untagged rows", delta_color="off")
    m3.metric(
        "Committed Pricing Rows",
        f"{int((filtered_df['PricingCategory'] == 'Committed').sum()):,}",
        f"{int(filtered_df['CommitmentDiscountId'].notna().sum()):,} with CommitmentDiscountId",
        delta_color="off",
    )

    c1, c2 = st.columns(2)
    with c1:
        env_df = (
            filtered_df.groupby("Tag_Environment", as_index=False)
            .agg(Cost=(metric, "sum"), Records=("Id", "count"))
            .sort_values("Cost", ascending=False)
        )
        fig_env = px.bar(
            env_df,
            x="Tag_Environment",
            y="Cost",
            color="Tag_Environment",
            hover_data=["Records"],
            text_auto=".2f",
            title=f"{metric_label} by Environment Tag",
            labels={"Cost": f"{metric_label} (USD)", "Tag_Environment": "Environment"},
        )
        fig_env.update_layout(showlegend=False)
        st.plotly_chart(style_plotly(fig_env, 380), width="stretch")

    with c2:
        bu_df = (
            filtered_df.groupby("Tag_BusinessUnit", as_index=False)
            .agg(Cost=(metric, "sum"), Records=("Id", "count"))
            .sort_values("Cost", ascending=False)
            .head(15)
            .sort_values("Cost", ascending=True)
        )
        fig_bu = px.bar(
            bu_df,
            x="Cost",
            y="Tag_BusinessUnit",
            orientation="h",
            color="Cost",
            color_continuous_scale="Viridis",
            hover_data=["Records"],
            title=f"Top 15 Business Units by {metric_label}",
            labels={"Cost": f"{metric_label} (USD)", "Tag_BusinessUnit": ""},
        )
        fig_bu.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly(fig_bu, 380), width="stretch")

    app_df = (
        filtered_df.groupby(["Tag_Application", "Tag_Environment"], as_index=False)
        .agg(
            Records=("Id", "count"),
            BilledCost=("BilledCost", "sum"),
            EffectiveCost=("EffectiveCost", "sum"),
            ListCost=("ListCost", "sum"),
        )
        .sort_values("BilledCost", ascending=False)
        .head(20)
    )
    st.subheader("Top Applications by Tag Allocation")
    st.dataframe(
        app_df.style.format(
            {
                "Records": "{:,}",
                "BilledCost": "${:,.4f}",
                "EffectiveCost": "${:,.4f}",
                "ListCost": "${:,.4f}",
            }
        ),
        width="stretch",
        hide_index=True,
    )


def render_quality_duration_tab(
    filtered_df: pd.DataFrame,
    quality_df: pd.DataFrame,
    duration_df: pd.DataFrame,
) -> None:
    """Render Tab 4: Data Quality Report & Charge Duration Outliers."""
    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Total Schema Columns", len(quality_df))
    q2.metric("Complete Columns (0% Missing)", int((quality_df["Missing_Count"] == 0).sum()))
    q3.metric("Very High Missingness (>50%)", int((quality_df["Missing_Category"] == "Very High Missingness").sum()))
    q4.metric("Duration Outliers (>24h)", len(duration_df))

    st.subheader("Column Missingness Profile (`data_quality_report.csv`)")
    col_filter = st.multiselect(
        "Filter Missingness Categories",
        options=quality_df["Missing_Category"].unique().tolist(),
        default=quality_df["Missing_Category"].unique().tolist(),
    )
    filtered_quality = quality_df[quality_df["Missing_Category"].isin(col_filter)].copy()

    c1, c2 = st.columns([1.3, 1.0])
    with c1:
        missing_only = filtered_quality[filtered_quality["Missing_Percentage"] > 0].sort_values(
            "Missing_Percentage", ascending=True
        )
        if not missing_only.empty:
            fig_miss = px.bar(
                missing_only,
                x="Missing_Percentage",
                y="Column_Name",
                color="Missing_Category",
                color_discrete_map=MISSING_CATEGORY_COLORS,
                orientation="h",
                hover_data=["Missing_Count", "Unique_Values", "Recommended_Action"],
                title="Columns with Missing Values (%)",
                labels={"Missing_Percentage": "Missing (%)", "Column_Name": ""},
            )
            st.plotly_chart(style_plotly(fig_miss, 560), width="stretch")
        else:
            st.success("All columns in the selected categories have 0% missing values.")

    with c2:
        cat_counts = (
            quality_df.groupby("Missing_Category", as_index=False)["Column_Name"]
            .count()
            .rename(columns={"Column_Name": "Column_Count"})
        )
        fig_qcat = px.pie(
            cat_counts,
            names="Missing_Category",
            values="Column_Count",
            color="Missing_Category",
            color_discrete_map=MISSING_CATEGORY_COLORS,
            hole=0.45,
            title="Schema Columns by Missingness Category",
        )
        st.plotly_chart(style_plotly(fig_qcat, 280), width="stretch")

        st.markdown("**Data Quality Table**")
        st.dataframe(
            filtered_quality.style.format(
                {
                    "Missing_Count": "{:,}",
                    "Missing_Percentage": "{:.2f}%",
                    "Unique_Values": "{:,}",
                }
            ),
            width="stretch",
            hide_index=True,
            height=250,
        )

    st.divider()
    st.subheader("Charge Duration Outliers (`charge_duration_analysis.csv`)")
    st.caption("Records with `ChargeDurationHours > 24` flagged during Step 31 of `src/data_inspection.py`.")

    if not duration_df.empty:
        display_cols = [
            col
            for col in (
                "ProviderName",
                "ServiceName",
                "ChargeCategory",
                "ChargeDurationHours",
                "BilledCost",
                "ChargePeriodStart",
                "ChargePeriodEnd",
                "ChargeDescription",
            )
            if col in duration_df.columns
        ]
        st.dataframe(
            duration_df[display_cols].sort_values("ChargeDurationHours", ascending=False),
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("No charge duration anomalies found in `charge_duration_analysis.csv`.")

    st.divider()
    st.subheader("Filtered Dataset Sample & Export (`eda_analyzed_dataset.csv`)")
    st.dataframe(filtered_df.head(200), width="stretch", hide_index=True, height=320)
    st.download_button(
        label="Download Filtered EDA CSV",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="finopsflow_filtered_eda.csv",
        mime="text/csv",
    )


def main() -> None:
    st.set_page_config(
        page_title="FinOpsFlow Intelligence Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("FinOpsFlow — Cloud Cost Intelligence Dashboard")
    st.caption(
        "Interactive visual analytics built from `eda_analyzed_dataset.csv`, "
        "`data_quality_report.csv`, and `charge_duration_analysis.csv`."
    )

    try:
        eda_df, quality_df, duration_df = load_datasets()
    except FileNotFoundError as exc:
        st.error(str(exc))
        st.stop()

    filtered_df, selected_metric = render_sidebar(eda_df)
    if filtered_df.empty:
        st.warning("No records match the current sidebar filters. Adjust filters to view charts.")
        st.stop()

    render_kpis(filtered_df, len(eda_df), quality_df, selected_metric)
    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Cost & Usage Overview",
            "Services, Regions & Accounts",
            "Tag Allocation & Governance",
            "Data Quality & Duration Outliers",
        ]
    )

    with tab1:
        render_overview_tab(filtered_df, selected_metric)
    with tab2:
        render_services_regions_tab(filtered_df, selected_metric)
    with tab3:
        render_tags_tab(filtered_df, selected_metric)
    with tab4:
        render_quality_duration_tab(filtered_df, quality_df, duration_df)


if __name__ == "__main__":
    main()
