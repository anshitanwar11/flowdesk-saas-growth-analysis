"""Plotly chart helpers that copy the Power BI chart style (purple + pink bars, bold data labels)."""
import plotly.graph_objects as go

from .theme import DARK, LPINK, MIDPUR, MUTED, PINK, PUR, SANS, SERIF

GRID = "#E7DFF2"


def _base(fig, height, **kw):
    layout = dict(
        height=height, margin=dict(l=8, r=8, t=26, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=SANS, color=DARK), showlegend=False, hoverlabel=dict(font_family=SANS))
    layout.update(kw)
    fig.update_layout(**layout)
    return fig


def highlight(values, n=1, low=False, hi=PINK, base=PUR):
    """Colour list: the n largest (or smallest) bars get the pink highlight."""
    order = sorted(range(len(values)), key=lambda i: values[i], reverse=not low)
    top = set(order[:n])
    return [hi if i in top else base for i in range(len(values))]


def column(cats, vals, labels, colors, height=300, cat_serif=True, width=0.5):
    fig = go.Figure(go.Bar(
        x=cats, y=vals, text=[f"<b>{t}</b>" for t in labels], textposition="outside", cliponaxis=False,
        marker=dict(color=colors), width=width, textfont=dict(size=13, color=DARK, family=SANS),
        hovertemplate="%{x}: %{text}<extra></extra>"))
    top = max([v for v in vals if v == v] or [1]) or 1
    fig.update_yaxes(visible=False, range=[0, top * 1.18], fixedrange=True)
    fig.update_xaxes(tickfont=dict(family=SERIF if cat_serif else SANS, size=12.5, color=DARK), showgrid=False,
                     linecolor="#CFC4E0", ticks="", fixedrange=True)
    return _base(fig, height)


def hbar(cats, vals, labels, colors, height=300, show_axis=False, axis_ticks=None, axis_text=None, axis_max=None):
    fig = go.Figure(go.Bar(
        y=cats, x=vals, orientation="h", text=[f"<b>{t}</b>" for t in labels], textposition="outside", cliponaxis=False,
        marker=dict(color=colors), width=0.55, textfont=dict(size=12.5, color=DARK, family=SANS),
        hovertemplate="%{y}: %{text}<extra></extra>"))
    top = axis_max or (max([v for v in vals if v == v] or [1]) or 1) * 1.18
    fig.update_yaxes(autorange="reversed", tickfont=dict(family=SERIF, size=12.5, color=DARK), showgrid=False,
                     ticks="", linecolor="rgba(0,0,0,0)", fixedrange=True)
    if show_axis:
        fig.update_xaxes(range=[0, top], tickvals=axis_ticks, ticktext=axis_text, tickfont=dict(size=10.5, color=MUTED),
                         showgrid=False, ticks="", linecolor="rgba(0,0,0,0)", fixedrange=True)
    else:
        fig.update_xaxes(visible=False, range=[0, top], fixedrange=True)
    return _base(fig, height)


def grouped(cats, series, height=300):
    """series: list of (name, values, labels, colour)"""
    fig = go.Figure()
    for name, vals, labels, colour in series:
        fig.add_bar(name=name, x=cats, y=vals, marker=dict(color=colour), text=[f"<b>{t}</b>" for t in labels],
                    textposition="outside", cliponaxis=False, textfont=dict(size=13, color=DARK, family=SANS),
                    hovertemplate="%{x} " + name + ": %{text}<extra></extra>")
    top = max([v for _, vals, _, _ in series for v in vals if v == v] or [1]) or 1
    fig.update_layout(barmode="group", bargap=0.45, bargroupgap=0.08)
    fig.update_yaxes(visible=False, range=[0, top * 1.2], fixedrange=True)
    fig.update_xaxes(tickfont=dict(family=SERIF, size=12.5, color=DARK), showgrid=False, linecolor="#CFC4E0",
                     ticks="", fixedrange=True)
    _base(fig, height, showlegend=True)
    fig.update_layout(legend=dict(orientation="v", x=1.0, xanchor="right", y=0.55, font=dict(family=SERIF, size=13, color=DARK)),
                      margin=dict(l=8, r=8, t=26, b=8))
    return fig


def combo(quarters, trials, rates, rate_labels, trial_labels, height=300):
    """Purple columns (trials) + smooth pink line (trial-to-paid %) on a second axis."""
    fig = go.Figure()
    fig.add_bar(x=quarters, y=trials, name="Trial Accounts", marker=dict(color=PUR), width=0.5,
                text=[f"<b>{t}</b>" for t in trial_labels], textposition="outside", cliponaxis=False,
                textfont=dict(size=12.5, color=DARK, family=SANS), hovertemplate="%{x}: %{y} trials<extra></extra>")
    fig.add_scatter(x=quarters, y=rates, name="Trial to Paid %", yaxis="y2", mode="lines+markers+text",
                    line=dict(color=LPINK, width=2.2, shape="spline", smoothing=1.0), marker=dict(color=LPINK, size=6),
                    text=[f"<b>{t}</b>" for t in rate_labels], textposition="top center",
                    textfont=dict(size=12, color=LPINK, family=SANS), hovertemplate="%{x}: %{text}<extra></extra>")
    lo, hi = min(rates), max(rates)
    pad = max((hi - lo) * 0.9, 2.0)
    fig.update_layout(
        yaxis=dict(range=[0, max(trials) * 1.15], tickvals=[0, 500], tickfont=dict(size=10, color=MUTED), showgrid=True,
                   gridcolor=GRID, zeroline=False, fixedrange=True),
        yaxis2=dict(overlaying="y", side="right", range=[lo - pad, hi + pad * 0.6], showgrid=False, zeroline=False,
                    tickfont=dict(size=10, color=MUTED), ticksuffix="%", fixedrange=True),
        xaxis=dict(tickfont=dict(size=11.5, color=DARK, family=SANS), showgrid=False, linecolor="#CFC4E0", ticks="",
                   fixedrange=True))
    _base(fig, height, showlegend=True)
    fig.update_layout(legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.18, font=dict(family=SERIF, size=12, color=DARK)),
                      margin=dict(l=8, r=8, t=26, b=30))
    return fig


def donut(labels, values, texts, center, height=300):
    colors = {"Enterprise": DARK, "Business": PUR, "Pro": MIDPUR, "Starter": LPINK}
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.74, sort=False, direction="clockwise", rotation=0,
        marker=dict(colors=[colors.get(l, PUR) for l in labels], line=dict(color="#fff", width=2)),
        text=[f"<b>{t}</b>" for t in texts], textinfo="text", textposition="outside",
        textfont=dict(size=13, color=DARK, family=SANS), hovertemplate="%{label}: %{value:$,.0f}<extra></extra>"))
    fig.add_annotation(text=center, x=0.5, y=0.5, showarrow=False, font=dict(family=SERIF, size=22, color=DARK))
    _base(fig, height, showlegend=True)
    fig.update_layout(legend=dict(orientation="v", x=0.0, y=0.5, yanchor="middle", font=dict(family=SERIF, size=14, color=DARK)),
                      margin=dict(l=8, r=8, t=26, b=8))
    return fig


# ------------------------------------------------------------- model page charts
def roc(fpr, tpr, auc, point=None, height=330):
    fig = go.Figure()
    fig.add_scatter(x=fpr, y=tpr, mode="lines", name=f"Model (ROC-AUC {auc:.2f})", line=dict(color=PUR, width=3),
                    fill="tozeroy", fillcolor="rgba(111,63,179,.12)")
    fig.add_scatter(x=[0, 1], y=[0, 1], mode="lines", name="Random guess", line=dict(color=MUTED, width=1.5, dash="dash"))
    if point:
        fig.add_scatter(x=[point[0]], y=[point[1]], mode="markers", name="Chosen cutoff",
                        marker=dict(color=PINK, size=13, line=dict(color="#fff", width=2)))
    fig.update_xaxes(title="False positive rate", range=[0, 1], showgrid=True, gridcolor=GRID, zeroline=False, fixedrange=True)
    fig.update_yaxes(title="True positive rate", range=[0, 1.02], showgrid=True, gridcolor=GRID, zeroline=False, fixedrange=True)
    _base(fig, height, showlegend=True)
    fig.update_layout(legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.28), margin=dict(l=8, r=8, t=10, b=8))
    return fig


def gauge(value, cutoff, height=250):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, number=dict(suffix="%", font=dict(family=SERIF, size=46, color=DARK)),
        gauge=dict(axis=dict(range=[0, 100], tickfont=dict(size=11, color=MUTED)),
                   bar=dict(color=PUR if value >= cutoff else PINK, thickness=0.3), bgcolor="#F3ECFB", borderwidth=0,
                   steps=[dict(range=[0, cutoff], color="#FBE3EE"), dict(range=[cutoff, 100], color="#E3D6F6")],
                   threshold=dict(line=dict(color=DARK, width=4), thickness=0.8, value=cutoff))))
    return _base(fig, height, margin=dict(l=20, r=20, t=30, b=0))


def drivers(names, vals, height=330):
    colors = [PUR if v >= 0 else PINK for v in vals]
    fig = go.Figure(go.Bar(y=names, x=vals, orientation="h", marker=dict(color=colors), width=0.6,
                           text=[f"<b>{v:+.2f}</b>" for v in vals], textposition="outside", cliponaxis=False,
                           textfont=dict(size=12, color=DARK, family=SANS), hovertemplate="%{y}: %{x:+.2f}<extra></extra>"))
    m = max(abs(v) for v in vals) if len(vals) else 1
    fig.update_yaxes(autorange="reversed", tickfont=dict(family=SERIF, size=12.5, color=DARK), showgrid=False, ticks="",
                     fixedrange=True)
    fig.update_xaxes(range=[-m * 1.3, m * 1.3], zeroline=True, zerolinecolor="#CFC4E0", showgrid=False, showticklabels=False,
                     fixedrange=True)
    return _base(fig, height)


def mrr_area(months, values, peak_label=None, height=300):
    fig = go.Figure(go.Scatter(x=months, y=values, mode="lines", line=dict(color=PUR, width=3), fill="tozeroy",
                               fillcolor="rgba(111,63,179,.14)", hovertemplate="%{x}: $%{y:,.0f}K<extra></extra>"))
    peak = max(range(len(values)), key=lambda i: values[i])
    fig.add_scatter(x=[months[peak]], y=[values[peak]], mode="markers+text", text=[f"<b>{peak_label or ''}</b>"],
                    textposition="top center", textfont=dict(size=12, color=DARK, family=SANS),
                    marker=dict(color=PINK, size=11, line=dict(color="#fff", width=2)), hoverinfo="skip")
    fig.update_xaxes(tickfont=dict(size=10.5, color=MUTED), showgrid=False, linecolor="#CFC4E0", ticks="",
                     type="category", tickvals=[m for m in months if m.endswith(("-01", "-07"))], tickangle=-35, fixedrange=True)
    fig.update_yaxes(tickprefix="$", ticksuffix="K", tickfont=dict(size=10.5, color=MUTED), showgrid=True, gridcolor=GRID,
                     zeroline=False, range=[0, max(values) * 1.2], fixedrange=True)
    return _base(fig, height)
