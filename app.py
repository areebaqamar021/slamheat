import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="SlamHeat", page_icon="🎾", layout="wide")
st.title("SlamHeat: On Court from Melbourne to New York")
st.caption("Weather is estimated by round; a retirement is not a heat diagnosis. Match data: Jeff Sackmann, CC BY-NC-SA 4.0. Weather: Open-Meteo.")

load = st.cache_data(pd.read_csv)
m, s = load("outputs/matches.csv"), load("outputs/serve.csv")
SLAMS = ["Australian Open", "Roland Garros", "Wimbledon", "US Open"]

with st.sidebar:
    st.header("Filters")
    st.caption("Apply to the first three tabs.")
    slams = st.multiselect("Tournaments", SLAMS, SLAMS)
    tours = st.multiselect("Tour (atp = men, wta = women)", ["atp", "wta"], ["atp", "wta"])
    y0, y1 = st.slider("Years", 2000, 2026, (2000, 2026))

def pick(d):
    return d[d.slam.isin(slams) & d.tour.isin(tours) & d.year.between(y0, y1)].copy()

a, b = pick(m), pick(s)
a = a[a.walkover == 0]
if a.empty:
    st.warning("No matches for these filters.")
    st.stop()

def bands(t):
    return pd.cut(t, [-10, 20, 25, 30, 60], right=False, labels=["Under 20", "20 to 25", "25 to 30", "30 and over"]).astype(str)
ORDER = ["Under 20", "20 to 25", "25 to 30", "30 and over"]

def bar(d, x, y, title, sort=None, color=None):
    enc = dict(x=alt.X(x, sort=sort, title=None, axis=alt.Axis(labelAngle=0)), y=alt.Y(y, title=title), tooltip=list(d.columns))
    if color:
        enc.update(color=alt.Color(color, title=None), xOffset=color)
    st.altair_chart(alt.Chart(d).mark_bar().encode(**enc), width="stretch")

tabs = st.tabs(["Heat and retirements", "Climate over time", "Serve fatigue", "Models", "Heat rules", "About"])

with tabs[0]:
    c1, c2, c3 = st.columns(3)
    c1.metric("Matches played", f"{len(a):,}")
    c2.metric("Retirement rate", f"{a.retired.mean():.2%}")
    c3.metric("Matches at 30°C or more", f"{(a.temp >= 30).mean():.1%}")
    a["band"] = bands(a.temp)
    t = a.groupby(["band", "tour"]).retired.agg(rate="mean", matches="count").reset_index()
    t["rate"] = (t.rate * 100).round(2)
    bar(t, "band:N", "rate:Q", "Retirement rate (%)", ORDER, "tour:N")
    st.dataframe(t, hide_index=True)
    st.caption("Small groups give unstable rates, so check the match count.")

with tabs[1]:
    y = a.groupby(["year", "slam"]).agg(temp=("temp", "mean"), rate=("retired", "mean")).reset_index()
    y["rate"] *= 100
    for col, title in [("temp", "Average estimated temperature (°C)"), ("rate", "Retirement rate (%)")]:
        st.altair_chart(alt.Chart(y).mark_line(point=True).encode(
            x=alt.X("year:O", title=None), y=alt.Y(f"{col}:Q", title=title, scale=alt.Scale(zero=False)),
            color=alt.Color("slam:N", title=None), tooltip=["year", "slam", col]), width="stretch")
    st.caption("Yearly values are noisy and are not a climate trend test.")

with tabs[2]:
    if b.empty:
        st.info("No serve data for these filters (it covers 2011 to 2024).")
    else:
        b["band"] = bands(b.temp)
        g = b.groupby(["band", "tour"]).speed_change.agg(change="mean", players="count").reset_index()
        bar(g, "band:N", "change:Q", "Serve speed, set 3 minus set 1 (km/h)", ORDER, "tour:N")
        st.caption("Below zero means slower serves in set 3. Only matches that reached a third set.")

def forest(file, value, null, title):
    d = load(file).rename(columns={"Unnamed: 0": "term"})
    names = {"temp5": "Temperature (+5°C)", "hum10": "Humidity (+10 points)", "oldest": "Age of older player (+1 year)",
             "log_rank": "Worse ranking (log scale)", "prior_sets": "Earlier sets played (+1)", "C(tour)[T.wta]": "Women vs men"}
    d = d[d.term.isin(names)].assign(term=lambda x: x.term.map(names))
    base = alt.Chart(d).encode(y=alt.Y("term:N", title=None, axis=alt.Axis(labelLimit=250)), tooltip=list(d.columns))
    line = alt.Chart(pd.DataFrame({"x": [null]})).mark_rule(strokeDash=[4, 4], color="gray").encode(x="x:Q")
    st.altair_chart(line + base.mark_rule().encode(x=alt.X("low95:Q", title=title, scale=alt.Scale(zero=False)), x2="high95:Q")
                    + base.mark_point(filled=True, size=90).encode(x=f"{value}:Q"), width="stretch")
    st.dataframe(d.round(3), hide_index=True)

with tabs[3]:
    st.subheader("Odds of retirement")
    forest("outputs/odds_players.csv", "odds_ratio", 1, "Odds ratio, 95% interval")
    st.caption("An interval touching 1 means the data are also consistent with no effect.")
    st.subheader("Serve speed change")
    forest("outputs/serve_model.csv", "kmh", 0, "km/h, 95% interval")
    st.subheader("Predicting retirement (tested on 2019 onward)")
    st.dataframe(load("outputs/prediction.csv").drop(columns="Unnamed: 0").round(4), hide_index=True)
    st.caption("The base rate is about 0.024, so average precision near 0.04 is weak.")

with tabs[4]:
    p = load("outputs/policy.csv")
    p["rate"] = (p["mean"] * 100).round(2)
    for slam, year in [("Australian Open", 2019), ("US Open", 2018)]:
        st.subheader(f"{slam}: rule from {year}")
        bar(p[p.slam == slam][["day", "period", "rate", "count"]], "day:N", "rate:Q", "Retirement rate (%)", ["cooler", "hot (30+)"], "period:N")
    st.caption("Descriptive only: small counts, and other things changed too.")

with tabs[5]:
    st.markdown("""
**Question:** do heat and humidity go with more retirements and weaker play at the Grand Slams?

**Method:** match data joined to daytime weather, logistic and linear regression with errors clustered by tournament edition, and a time-split prediction test.

**Limits:** estimated match days, near-venue weather rather than on-court heat stress, unknown reasons for retirement, no causal claims.
""")
