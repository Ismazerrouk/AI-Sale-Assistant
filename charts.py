import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

_ACCENT = "#ffe45c"
_INK = "#1a1a1a"
_PAPER = "#fafaf6"
_PAPER2 = "#f2f0e8"
_GRID = "#e0ddd4"


def _base_layout(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        paper_bgcolor=_PAPER,
        plot_bgcolor=_PAPER,
        font=dict(family="Kalam, cursive", color=_INK, size=13),
        margin=dict(l=16, r=16, t=28, b=16),
        coloraxis_colorbar=dict(tickfont=dict(family="JetBrains Mono")),
    )
    fig.update_xaxes(gridcolor=_GRID, linecolor=_INK, tickfont=dict(size=11))
    fig.update_yaxes(gridcolor=_GRID, linecolor=_INK, tickfont=dict(size=11))
    return fig


def auto_chart(df: pd.DataFrame) -> go.Figure | None:
    if df is None or df.empty or len(df) < 2:
        return None

    numeric = df.select_dtypes(include="number").columns.tolist()
    text = df.select_dtypes(include="object").columns.tolist()
    date_col = next(
        (c for c in df.columns if any(k in c.lower() for k in ["date", "month", "week", "year", "timestamp"])),
        None,
    )

    # Map: scatter on lat/lng
    lat_col = next((c for c in df.columns if "lat" in c.lower()), None)
    lng_col = next((c for c in df.columns if "lng" in c.lower() or "lon" in c.lower()), None)
    if lat_col and lng_col:
        val_candidates = [c for c in numeric if c not in [lat_col, lng_col]]
        size_col = val_candidates[0] if val_candidates else None
        fig = px.scatter_mapbox(
            df.dropna(subset=[lat_col, lng_col]).head(500),
            lat=lat_col,
            lon=lng_col,
            size=size_col,
            color=size_col,
            mapbox_style="carto-positron",
            zoom=3,
            color_continuous_scale=[_PAPER2, _ACCENT, _INK],
        )
        return _base_layout(fig)

    # Time series
    if date_col and numeric:
        df_t = df.copy()
        df_t[date_col] = pd.to_datetime(df_t[date_col], errors="coerce")
        df_t = df_t.dropna(subset=[date_col]).sort_values(date_col)
        if len(df_t) >= 2:
            fig = px.line(
                df_t,
                x=date_col,
                y=numeric[0],
                color_discrete_sequence=[_INK],
            )
            fig.update_traces(line_width=2.5)
            return _base_layout(fig)

    # Horizontal bar: categorical + numeric
    if text and numeric:
        cat, val = text[0], numeric[0]
        top = df.nlargest(min(20, len(df)), val)[[cat, val]].sort_values(val)
        fig = px.bar(
            top,
            x=val,
            y=cat,
            orientation="h",
            color_discrete_sequence=[_ACCENT],
        )
        fig.update_traces(marker_line_color=_INK, marker_line_width=1.5)
        return _base_layout(fig)

    # Histogram of first numeric column
    if numeric and len(df) > 5:
        fig = px.histogram(df, x=numeric[0], color_discrete_sequence=[_ACCENT])
        fig.update_traces(marker_line_color=_INK, marker_line_width=1)
        return _base_layout(fig)

    return None
