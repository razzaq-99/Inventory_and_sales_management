import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.header import render_header
from components.page_style import load_page_css
from components.service_ui import call_service
from services import report_services

BACKGROUND = "#1e293b"
PLOT_BACKGROUND = "#172338"
GRID_COLOR = "#334155"
TEXT_COLOR = "#e2e8f0"
MUTED_COLOR = "#94a3b8"
PRIMARY_COLOR = "#38bdf8"
SECONDARY_COLOR = "#a78bfa"
STATUS_COLORS = {
    "In stock": "#34d399",
    "Low stock": "#fbbf24",
    "Out of stock": "#fb7185",
}
PLOTLY_CONFIG = {
    "displayModeBar": True,
    "displaylogo": False,
    "scrollZoom": True,
    "modeBarButtonsToRemove": ["select2d", "lasso2d"],
}


def _style_chart(
    figure: go.Figure,
    height: int,
    margin: dict[str, int] | None = None,
) -> go.Figure:
    figure.update_layout(
        template="plotly_dark",
        height=height,
        autosize=True,
        paper_bgcolor=BACKGROUND,
        plot_bgcolor=PLOT_BACKGROUND,
        font={"color": TEXT_COLOR, "family": "Inter, sans-serif"},
        margin=margin or {"l": 28, "r": 24, "t": 28, "b": 42},
        hoverlabel={
            "bgcolor": "#0f172a",
            "bordercolor": GRID_COLOR,
            "font": {"color": TEXT_COLOR},
        },
        modebar={
            "bgcolor": "rgba(0, 0, 0, 0)",
            "color": MUTED_COLOR,
            "activecolor": PRIMARY_COLOR,
        },
    )
    figure.update_xaxes(
        gridcolor=GRID_COLOR,
        zerolinecolor=GRID_COLOR,
        tickfont={"color": MUTED_COLOR},
        automargin=True,
    )
    figure.update_yaxes(
        gridcolor=GRID_COLOR,
        zerolinecolor=GRID_COLOR,
        tickfont={"color": MUTED_COLOR},
        automargin=True,
    )
    return figure


def _empty_chart(message: str, height: int) -> go.Figure:
    figure = _style_chart(go.Figure(), height)
    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False)
    figure.add_annotation(
        text=message,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font={"color": MUTED_COLOR, "size": 14},
    )
    return figure


def _sales_report_chart(
    timeline: list[dict],
    metric: str,
    window_days: int | None,
    granularity: str,
) -> go.Figure:
    height = 360
    frame = pd.DataFrame(timeline)
    if frame.empty:
        return _empty_chart("No sales data available yet.", height)

    frame["date"] = pd.to_datetime(frame["date"])
    if window_days is not None:
        first_date = pd.Timestamp.now().normalize() - pd.Timedelta(days=window_days - 1)
        frame = frame.loc[frame["date"] >= first_date]
    if frame.empty:
        return _empty_chart("No sales in the selected time window.", height)

    if granularity == "Monthly":
        frame["period"] = frame["date"].dt.to_period("M").dt.to_timestamp()
    else:
        frame["period"] = frame["date"].dt.normalize()
    summary = (
        frame.groupby("period", as_index=False)[["revenue", "units_sold"]]
        .sum()
        .sort_values("period")
    )

    value_column = "revenue" if metric == "Revenue" else "units_sold"
    values = summary[value_column]
    hover_value = "%{y:,.2f}" if metric == "Revenue" else "%{y:,.0f} units"
    figure = go.Figure(
        go.Bar(
            x=summary["period"],
            y=values,
            name=metric,
            marker_color=PRIMARY_COLOR if metric == "Revenue" else SECONDARY_COLOR,
            hovertemplate=(
                "%{x|%b %d, %Y}<br>" f"{metric}: {hover_value}" "<extra></extra>"
            ),
        )
    )
    _style_chart(figure, height)
    figure.update_layout(showlegend=False, bargap=0.28)
    figure.update_xaxes(
        title=None,
        tickformat="%b %Y" if granularity == "Monthly" else "%b %d",
    )
    figure.update_yaxes(
        title=metric,
        rangemode="tozero",
        tickformat=",.0f",
    )
    return figure


def _category_bar_chart(categories: list[dict]) -> go.Figure:
    height = 360
    ranked = sorted(categories, key=lambda item: item["revenue"], reverse=True)[:8]
    if not ranked:
        return _empty_chart("No category sales to display.", height)

    ranked.reverse()
    names = [item["name"] for item in ranked]
    revenues = [item["revenue"] for item in ranked]
    units = [item["units_sold"] for item in ranked]
    maximum = max(revenues) or 1
    figure = go.Figure(
        go.Bar(
            x=revenues,
            y=names,
            orientation="h",
            marker_color=PRIMARY_COLOR,
            text=[f"{value:,.0f}" for value in revenues],
            textposition="outside",
            cliponaxis=False,
            customdata=units,
            hovertemplate=(
                "%{y}<br>Revenue: %{x:,.2f}"
                "<br>Units sold: %{customdata:,.0f}<extra></extra>"
            ),
        )
    )
    _style_chart(figure, height, {"l": 120, "r": 48, "t": 20, "b": 42})
    figure.update_layout(showlegend=False)
    figure.update_xaxes(
        title="Revenue",
        range=[0, maximum * 1.28],
        tickformat=",.0f",
    )
    figure.update_yaxes(autorange="reversed", showgrid=False)
    return figure


def _top_products_chart(products: list[dict]) -> go.Figure:
    height = 330
    ranked = sorted(
        products,
        key=lambda item: item["quantity_sold"],
        reverse=True,
    )[:8]
    if not ranked:
        return _empty_chart("No product sales to display.", height)

    ranked.reverse()
    names = [item["name"] for item in ranked]
    quantities = [item["quantity_sold"] for item in ranked]
    revenues = [item["revenue"] for item in ranked]
    maximum = max(quantities) or 1
    figure = go.Figure(
        go.Bar(
            x=quantities,
            y=names,
            orientation="h",
            marker_color=SECONDARY_COLOR,
            text=quantities,
            textposition="outside",
            cliponaxis=False,
            customdata=revenues,
            hovertemplate=(
                "%{y}<br>Units sold: %{x:,.0f}"
                "<br>Revenue: %{customdata:,.2f}<extra></extra>"
            ),
        )
    )
    _style_chart(figure, height, {"l": 118, "r": 38, "t": 20, "b": 42})
    figure.update_layout(showlegend=False)
    figure.update_xaxes(
        title="Units sold", range=[0, maximum * 1.28], tickformat=",.0f"
    )
    figure.update_yaxes(autorange="reversed", showgrid=False)
    return figure


def _inventory_valuation_chart(valuation: list[dict]) -> go.Figure:
    height = 330
    visible = [item for item in valuation if item["value"] > 0]
    if not visible:
        return _empty_chart("No inventory value to display.", height)

    labels = [item["status"] for item in visible]
    values = [item["value"] for item in visible]
    colors = [STATUS_COLORS.get(label, MUTED_COLOR) for label in labels]
    total_value = sum(values)
    figure = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.62,
            sort=False,
            marker={"colors": colors, "line": {"color": BACKGROUND, "width": 3}},
            textinfo="percent",
            textposition="inside",
            hovertemplate="%{label}<br>Value: %{value:,.2f}<extra></extra>",
        )
    )
    _style_chart(figure, height, {"l": 12, "r": 12, "t": 18, "b": 45})
    figure.update_layout(
        showlegend=True,
        legend={
            "orientation": "h",
            "x": 0.5,
            "xanchor": "center",
            "y": -0.08,
            "yanchor": "top",
            "font": {"color": MUTED_COLOR, "size": 10},
        },
        annotations=[
            {
                "text": f"{total_value:,.0f}",
                "x": 0.5,
                "y": 0.5,
                "xref": "paper",
                "yref": "paper",
                "showarrow": False,
                "font": {"color": TEXT_COLOR, "size": 19},
            }
        ],
    )
    return figure


def render() -> None:
    load_page_css(__file__)
    render_header("Dashboard")
    ok, dashboard = call_service(report_services.get_dashboard)
    if not ok:
        return

    metrics = st.columns(4)
    metrics[0].metric("Revenue", f"{dashboard['revenue']:,.2f}")
    metrics[1].metric("Profit", f"{dashboard['profit']:,.2f}")
    metrics[2].metric("Sales", f"{dashboard['sales_count']:,}")
    metrics[3].metric("Low-stock products", f"{dashboard['low_stock_count']:,}")

    metric_column, window_column, grouping_column = st.columns(3)
    with metric_column:
        sales_metric = st.selectbox(
            "Sales metric",
            ["Revenue", "Units sold"],
            key="dashboard_sales_metric",
        )
    with window_column:
        window_label = st.selectbox(
            "Time window",
            ["All time", "Last 30 days", "Last 90 days"],
            key="dashboard_sales_window",
        )
    with grouping_column:
        granularity = st.selectbox(
            "Group by",
            ["Daily", "Monthly"],
            key="dashboard_sales_grouping",
        )
    window_days = {
        "All time": None,
        "Last 30 days": 30,
        "Last 90 days": 90,
    }[window_label]
    sales_column, categories_column = st.columns(2)
    with sales_column:
        st.subheader("Sales trend")
        st.plotly_chart(
            _sales_report_chart(
                dashboard["sales_over_time"],
                sales_metric,
                window_days,
                granularity,
            ),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="dashboard_sales_chart",
        )
    with categories_column:
        st.subheader("Top categories by revenue")
        st.plotly_chart(
            _category_bar_chart(dashboard["top_categories"]),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="dashboard_categories_chart",
        )

    product_column, valuation_column = st.columns(2)
    with product_column:
        st.subheader("Top-selling products")
        st.plotly_chart(
            _top_products_chart(dashboard["top_products"]),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="dashboard_products_chart",
        )
    with valuation_column:
        st.subheader("Inventory valuation")
        st.plotly_chart(
            _inventory_valuation_chart(dashboard["inventory_valuation"]),
            width="stretch",
            config=PLOTLY_CONFIG,
            key="dashboard_inventory_valuation_chart",
        )
