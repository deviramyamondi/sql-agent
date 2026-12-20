import pandas as pd
import plotly.express as px
import streamlit as st


def _detect_columns(df: pd.DataFrame):
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    datetime_cols = df.select_dtypes(include=["datetime64[ns]", "datetimetz"]).columns.tolist()

    for col in df.columns:
        if col not in datetime_cols and df[col].dtype == "object":
            sample = df[col].dropna().head(20)
            if not sample.empty:
                parsed = pd.to_datetime(sample, errors="coerce")
                if parsed.notna().mean() >= 0.8:
                    datetime_cols.append(col)

    categorical_cols = [c for c in df.columns if c not in numeric_cols and c not in datetime_cols]
    return categorical_cols, datetime_cols, numeric_cols


def render_kpi_cards(df: pd.DataFrame) -> None:
    if df.empty:
        return

    _, _, numeric_cols = _detect_columns(df)
    cards = [("Rows Returned", f"{len(df):,}")]

    for col in numeric_cols[:3]:
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if not series.empty:
            cards.append((f"Total {col}", f"{series.sum():,.2f}"))

    cols = st.columns(min(len(cards), 4))
    for container, (label, value) in zip(cols, cards):
        container.metric(label, value)


def build_chart(df: pd.DataFrame, chart_type: str):
    if df.empty:
        return None

    cat_cols, dt_cols, num_cols = _detect_columns(df)
    if not num_cols:
        return None

    y_col = num_cols[0]

    if chart_type == "Line":
        x_col = dt_cols[0] if dt_cols else (cat_cols[0] if cat_cols else "index")
        plot_df = df.copy()
        if x_col in dt_cols:
            plot_df[x_col] = pd.to_datetime(plot_df[x_col], errors="coerce")
            plot_df = plot_df.sort_values(x_col)
        if x_col == "index":
            plot_df = plot_df.reset_index()
        return px.line(plot_df, x=x_col, y=y_col, markers=True, title=f"{y_col} over {x_col}")

    if chart_type == "Pie":
        names_col = cat_cols[0] if cat_cols else (dt_cols[0] if dt_cols else None)
        if not names_col:
            return None
        grouped = df.groupby(names_col, as_index=False)[y_col].sum().head(12)
        return px.pie(grouped, names=names_col, values=y_col, title=f"{y_col} share by {names_col}")

    x_col = cat_cols[0] if cat_cols else (dt_cols[0] if dt_cols else None)
    if not x_col:
        return None
    grouped = df.groupby(x_col, as_index=False)[y_col].sum().head(20)
    return px.bar(grouped, x=x_col, y=y_col, title=f"{y_col} by {x_col}")


def render_auto_visuals(df: pd.DataFrame, key_prefix: str = "viz") -> None:
    if df is None or df.empty:
        return

    cat_cols, dt_cols, num_cols = _detect_columns(df)
    if not num_cols:
        st.info("No numeric columns found in the result to chart.")
        return

    st.subheader("KPI Summary")
    render_kpi_cards(df)

    available_charts = []
    if cat_cols or dt_cols:
        available_charts.extend(["Bar", "Pie"])
    if dt_cols or cat_cols or len(df) > 1:
        available_charts.append("Line")

    if not available_charts:
        return

    default_type = "Line" if dt_cols else ("Bar" if cat_cols else "Line")
    st.subheader("Visualizations")
    selected_type = st.segmented_control(
        "Chart type",
        options=available_charts,
        default=default_type if default_type in available_charts else available_charts[0],
        key=f"{key_prefix}_type",
    )

    fig = build_chart(df, selected_type or default_type)
    if fig is not None:
        st.plotly_chart(fig, width="stretch", key=f"{key_prefix}_chart")