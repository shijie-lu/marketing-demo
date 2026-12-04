from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from simulator import DEFAULT_BUDGET, DEFAULT_MIX, ROAS, compare, rebalance, simulate

ROOT = Path(__file__).parent
COLORS = {"Facebook": "#1E6A44", "Google": "#67AA83", "TikTok": "#B3D4BA"}
st.set_page_config(page_title="Marketing budget simulator · Attribuly", layout="wide")
st.logo(str(ROOT / "assets/attribuly-logo.png"), size="large")
st.html(ROOT / "dashboard.css")

if "mix" not in st.session_state:
    st.session_state.mix = DEFAULT_MIX.copy()
for name, share in st.session_state.mix.items():
    st.session_state.setdefault(name, share)


def set_mix(mix, prefix=""):
    st.session_state[prefix + "mix"] = mix.copy()
    for name, share in mix.items():
        st.session_state[prefix + name] = share


def change_mix(channel, prefix=""):
    mix = st.session_state[prefix + "mix"]
    set_mix(rebalance(mix, channel, st.session_state[prefix + channel]), prefix)


def reset_scenario():
    st.session_state.budget = DEFAULT_BUDGET
    set_mix(DEFAULT_MIX)
    if "proposed_mix" in st.session_state:
        set_mix(DEFAULT_MIX, "proposed_")


def copy_current_mix():
    set_mix(st.session_state.mix, "proposed_")


def money(value, change=False):
    value = round(value, 2)
    sign = "-" if value < 0 else "+" if change and value > 0 else ""
    return f"{sign}${abs(value):,.2f}"


def multiple(value, change=False):
    if value is None:
        return "N/A"
    value = round(value, 3)
    if value == 0:
        return "0.000×"
    return f"{value:+.3f}×" if change and value else f"{value:.3f}×"


def show_chart(figure):
    figure.update_layout(
        template="plotly_white", height=200, paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, Arial, sans-serif", color="#314438", size=13),
        hoverlabel=dict(bgcolor="#182820", font_color="white"),
        showlegend=False, margin=dict(l=2, r=8, t=6, b=3),
    )
    st.plotly_chart(figure, theme=None, config={"displayModeBar": False, "scrollZoom": False})


with st.sidebar:
    st.html('<nav aria-label="Workspace"><a class="current-tool" href="#simulator" aria-current="page">Budget simulator</a></nav>')
    st.divider()
    st.subheader("Scenario settings", anchor=False)
    budget = st.slider("Monthly budget (USD)", 0, 100_000, DEFAULT_BUDGET, 100, key="budget", format="$%d")
    st.markdown("**Current allocation**")
    st.caption("Adjust one share to rebalance the others to 100%.")
    for name, rate in ROAS.items():
        st.slider(f"{name} · {rate:.1f}× mock ROAS", 0, 100, key=name, format="%d%%",
                  on_change=change_mix, args=(name,))
    st.button("Reset scenario", icon=":material/restart_alt:", on_click=reset_scenario, type="primary")
    st.divider()
    comparing = st.toggle("Compare allocations", key="comparing")
    if comparing:
        if "proposed_mix" not in st.session_state:
            copy_current_mix()
        st.markdown("**Proposed allocation**")
        st.caption("Both allocations use the same monthly budget.")
        for name, share in st.session_state.proposed_mix.items():
            st.session_state.setdefault("proposed_" + name, share)
        for name in ROAS:
            st.slider(f"Proposed {name}", 0, 100, key="proposed_" + name, format="%d%%",
                      on_change=change_mix, args=(name, "proposed_"))
        st.button("Copy current allocation", on_click=copy_current_mix)

mix = st.session_state.mix
current = simulate(budget, mix)
spend, revenue, total, blended = current
blended_display = f"{blended:.2f}×" if blended is not None else "N/A"

st.html("""
<header class="workspace-bar"><span>Analytics <b>/</b> Media planning</span>
<span class="sim-tag">Simulated data</span></header>
<div class="intro"><h1 id="simulator">Marketing budget simulator</h1>
<p>Explore how your monthly budget and channel mix affect revenue.</p></div>
""")
st.html(f"""
<section class="outcomes" aria-label="Simulated monthly results">
  <div class="kpi featured"><span>Simulated revenue</span><strong>${total:,.2f}</strong>
  <small>Estimated monthly return</small></div>
  <div class="kpi"><span>Marketing spend</span><strong>${budget:,}</strong>
  <small>Monthly budget in USD</small></div>
  <div class="kpi"><span>Blended ROAS</span><strong>{blended_display}</strong>
  <small>Revenue per dollar spent</small></div>
</section>
""")

if comparing:
    proposed = simulate(budget, st.session_state.proposed_mix)
    difference = compare(current, proposed)
    with st.container(border=True, key="comparison"):
        st.subheader("Scenario comparison", anchor=False)
        st.caption(f"Simulated monthly results at ${budget:,}. Change is proposed minus current.")
        channel_rows = "".join(
            f'<tr><th scope="row"><i style="background:{COLORS[name]}"></i>{name} spend</th>'
            f'<td>{money(spend[name])}</td><td>{money(proposed.spend[name])}</td>'
            f'<td>{money(difference.spend[name], change=True)}</td></tr>' for name in ROAS
        )
        st.html(f"""
        <div class="table-scroll"><table aria-label="Scenario comparison">
        <thead><tr><th>Metric</th><th>Current</th><th>Proposed</th><th>Change</th></tr></thead>
        <tbody><tr><th scope="row">Estimated revenue</th><td>{money(total)}</td>
        <td>{money(proposed.total)}</td><td>{money(difference.revenue, change=True)}</td></tr>
        <tr><th scope="row">Blended ROAS</th><td>{multiple(blended)}</td>
        <td>{multiple(proposed.blended)}</td><td>{multiple(difference.blended, change=True)}</td></tr>
        {channel_rows}</tbody></table></div>
        """)

left, right = st.columns([1, 1.28])
with left, st.container(border=True, key="allocation"):
    st.subheader("Budget allocation", anchor=False)
    st.caption("Share of monthly spend")
    pie = go.Figure(go.Pie(
        labels=list(ROAS), values=[mix[n] for n in ROAS], customdata=[spend[n] for n in ROAS],
        hole=.77, sort=False, direction="clockwise", textinfo="none",
        marker=dict(colors=[COLORS[name] for name in ROAS], line=dict(color="white", width=3)),
        hovertemplate="%{label}<br>%{value}% · $%{customdata:,.2f}<extra></extra>",
    ))
    pie.add_annotation(text='<b>100%</b><br><span style="font-size:12px">allocated</span>',
                       x=.5, y=.5, showarrow=False, font_size=26)
    show_chart(pie)
    st.html('<div class="legend">' + "".join(
        f'<span><i style="background:{color}"></i>{n} <b>{mix[n]}%</b></span>'
        for n, color in COLORS.items()
    ) + '</div>')

with right, st.container(border=True, key="contribution"):
    st.subheader("Revenue contribution", anchor=False)
    st.caption("Simulated monthly revenue by channel")
    bars = go.Figure(go.Bar(
        y=list(ROAS), x=[revenue[n] for n in ROAS], marker_color=[COLORS[name] for name in ROAS],
        orientation="h", width=.44, text=[f"${revenue[n]:,.0f}" for n in ROAS],
        textposition="outside", cliponaxis=False, textfont_size=13,
        hovertemplate="%{y}<br>$%{x:,.2f}<extra></extra>",
    ))
    bars.update_xaxes(showgrid=True, gridcolor="#E9EFEB", zeroline=False, tickprefix="$",
                      tickformat="~s", nticks=4, fixedrange=True, range=[0, max(revenue.values()) * 1.45 or 1])
    bars.update_yaxes(autorange="reversed", automargin=True, ticklabelstandoff=5, fixedrange=True)
    show_chart(bars)
    st.html('<div class="chart-note">Monthly revenue · USD</div>')

with st.container(border=True, key="breakdown"):
    st.subheader("Channel breakdown", anchor=False)
    rows = "".join(
        f'<tr><th scope="row"><i style="background:{COLORS[n]}"></i>{n}</th>'
        f'<td>{mix[n]}%</td><td>${spend[n]:,.2f}</td><td>{ROAS[n]:.1f}×</td>'
        f'<td><b>${revenue[n]:,.2f}</b></td></tr>' for n in ROAS
    )
    st.html(f"""
    <div class="table-scroll"><table aria-label="Simulated channel breakdown">
    <thead><tr><th>Channel</th><th>Allocation</th><th>Monthly spend</th>
    <th>Mock ROAS</th><th>Simulated revenue</th></tr></thead><tbody>{rows}</tbody></table></div>
    """)
st.caption("All figures are simulated using fixed mock returns. Blended ROAS equals total simulated revenue divided by spend.")
