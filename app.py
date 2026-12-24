import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="SlamHeat", page_icon="🎾", layout="wide")
st.title("SlamHeat: On Court from Melbourne to New York")
st.caption("Weather is estimated by round; a retirement is not a heat diagnosis. Match data: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0. Weather: Open-Meteo. Independent project.")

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

tabs = st.tabs(["Heat and retirements", "Climate over time", "Serve fatigue", "Models", "Heat rules",
                "Serve and return", "US Open vs Australian Open", "Elo ratings", "Upsets", "Age at peak", "Players", "About"])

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

def line(d, x, y, color, title, zero=False):
    st.altair_chart(alt.Chart(d).mark_line(point=True).encode(
        x=alt.X(f"{x}:O", title=None, axis=alt.Axis(labelAngle=0)), y=alt.Y(f"{y}:Q", title=title, scale=alt.Scale(zero=zero)),
        color=alt.Color(f"{color}:N", title=None), tooltip=list(d.columns)), width="stretch")

with tabs[5]:
    sr = load("outputs/serve_return.csv")
    METRICS = {"ace_rate": "Aces per serve point", "first_serve_in": "First serves in", "first_serve_won": "Points won on first serve",
               "second_serve_won": "Points won on second serve", "bp_saved": "Break points saved",
               "bp_converted": "Break points converted", "return_points_won": "Return points won"}
    c1, c2, c3 = st.columns(3)
    metric = c1.selectbox("Statistic", list(METRICS), format_func=METRICS.get)
    tour = c2.radio("Tour", ["atp", "wta"], horizontal=True, key="sr_tour")
    pick_slams = c3.multiselect("Tournaments", SLAMS, ["Australian Open", "US Open"], key="sr_slams")
    d = sr[(sr.tour == tour) & sr.slam.isin(pick_slams)].copy()
    if d.empty:
        st.info("Choose at least one tournament.")
    else:
        d[metric] = (d[metric] * 100).round(2)
        line(d[["year", "slam", metric, "matches"]], "year", metric, "slam", f"{METRICS[metric]} (%)")
    st.caption("Pooled over all players in matches with serve statistics. WTA statistics start in 2003. Coverage by year is in outputs/data_coverage.csv.")

with tabs[6]:
    ev = load("outputs/event_compare.csv")
    st.dataframe(ev.assign(retirement_rate=(ev.retirement_rate * 100).round(2), tiebreak_share=(ev.tiebreak_share * 100).round(1),
                           straight_sets_share=(ev.straight_sets_share * 100).round(1), minutes=ev.minutes.round(0),
                           minutes_per_set=ev.minutes_per_set.round(1)), hide_index=True)
    st.caption("Percentages. Minutes use completed matches only. WTA minutes are missing before 2016, so check timed_matches.")
    br = load("outputs/round_by_tour.csv")
    RO = ["R128", "R64", "R32", "R16", "QF", "SF", "F"]
    col = st.selectbox("By round", ["minutes_per_set", "straight_sets_share", "tiebreak_share", "retirement_rate"], key="br_col")
    bar(br[["round", "tour", col, "matches"]], "round:N", f"{col}:Q", col.replace("_", " "), RO, "tour:N")
    yb = load("outputs/event_by_year.csv")
    t2 = st.radio("Tour", ["atp", "wta"], horizontal=True, key="ev_tour")
    z = yb[yb.slam.isin(["Australian Open", "US Open"]) & (yb.tour == t2)].copy()
    z["tiebreak_share"] = (z.tiebreak_share * 100).round(1)
    line(z[["year", "slam", "tiebreak_share", "matches"]], "year", "tiebreak_share", "slam", "Matches with a tiebreak (%)")

with tabs[7]:
    es = load("outputs/elo_seasons.csv")
    t3 = st.radio("Tour", ["atp", "wta"], horizontal=True, key="elo_tour")
    e = es[es.tour == t3]
    ranked = e.groupby("player").elo.max().sort_values(ascending=False)
    chosen = st.multiselect("Players", list(ranked.index), list(ranked.index[:5]), key="elo_players")
    if chosen:
        line(e[e.player.isin(chosen)][["year", "player", "elo"]], "year", "elo", "player", "Elo at season end")
    st.caption("Elo starts at 1500 for everyone in 2000, so the first few seasons are a burn-in. Shown: the 40 highest peaks per tour.")
    st.dataframe(load("outputs/elo_check.csv"), hide_index=True)
    st.caption("Slam matches from 2010 with both rankings known: how often each method picks the winner.")

with tabs[8]:
    ug = load("outputs/upset_by_gap.csv")
    ug["upset_rate"] = (ug.upset_rate * 100).round(1)
    bar(ug[["gap_band", "tour", "upset_rate", "matches"]], "gap_band:N", "upset_rate:Q", "Upset rate (%)", ["1-2x", "2-4x", "4-8x", "8-16x", "16x+"], "tour:N")
    st.caption("An upset is a win by the worse-ranked player. The band is the underdog's ranking number divided by the favourite's.")
    st.subheader("Models (trained to 2018, tested 2019 onward)")
    st.dataframe(load("outputs/upset_models.csv").round(4), hide_index=True)
    st.caption("Higher ROC-AUC is better. Lower Brier score and log loss are better. The last row is the no-skill baseline.")
    cal = load("outputs/upset_calibration.csv")
    diag = alt.Chart(pd.DataFrame({"x": [0, 0.6], "y": [0, 0.6]})).mark_line(strokeDash=[4, 4], color="gray").encode(x="x:Q", y="y:Q")
    pts = alt.Chart(cal).mark_point(filled=True, size=80).encode(
        x=alt.X("predicted:Q", title="Predicted upset probability"), y=alt.Y("actual:Q", title="Actual upset rate"), tooltip=list(cal.columns))
    st.altair_chart(diag + pts, width="stretch")
    st.caption("Points on the dotted line mean well calibrated. Points above it mean the model under-predicts upsets in the test years.")
    st.dataframe(load("outputs/upset_coefficients.csv"), hide_index=True)
    st.caption("Odds ratio per one standard deviation of each feature. Below 1 means fewer upsets as the feature rises. Form gap and head-to-head share are favourite minus underdog.")
    st.subheader("Does head-to-head history matter?")
    uh = load("outputs/upset_by_h2h.csv")
    uh["upset_rate"] = (uh.upset_rate * 100).round(1)
    bar(uh[["h2h_group", "upset_rate", "matches"]], "h2h_group:N", "upset_rate:Q", "Upset rate (%)", ["Favourite leads", "Fewer than 3 meetings", "Level", "Underdog leads"])
    st.caption("Slam matches 2004 onward, grouped by who led the earlier meetings (at least 3 needed). Rankings differ between these groups too, so this is descriptive.")

with tabs[9]:
    pk = load("outputs/age_peak.csv")
    st.dataframe(pk.round(1), hide_index=True)
    st.caption("Elite players (top 100 per tour by peak Elo, seen from age 21 or younger) grouped by the era of their best season.")
    ac = load("outputs/age_curve.csv")
    st.altair_chart(alt.Chart(ac).mark_line(point=True).encode(
        x=alt.X("age:O", title="Age", axis=alt.Axis(labelAngle=0)), y=alt.Y("gap_to_peak:Q", title="Elo minus own career peak"),
        color=alt.Color("tour:N", title=None), tooltip=list(ac.columns)), width="stretch")
    st.caption("Descriptive curve for the same elite group. Small samples, and a study of who reached the top, not of everyone.")

with tabs[10]:
    rc = load("outputs/player_slam_record.csv")
    t4 = st.radio("Tour", ["atp", "wta"], horizontal=True, key="pl_tour")
    st.subheader("Slam records since 2000 (30 or more matches)")
    st.dataframe(rc[rc.tour == t4].drop(columns="tour"), hide_index=True)
    st.caption("Titles and finals count Slam singles finals played since 2000. Walkovers are excluded.")
    st.subheader("Head-to-head")
    h2 = load("outputs/head_to_head.csv")
    h2 = h2[h2.tour == t4]
    if h2.empty:
        st.info("No head-to-head data for this tour.")
    else:
        names = sorted(set(h2.player_a) | set(h2.player_b))
        p1 = st.selectbox("Player", names, key="h2h_p1")
        rows = h2[(h2.player_a == p1) | (h2.player_b == p1)].copy()
        mine = rows.player_a == p1
        out = pd.DataFrame({"opponent": rows.player_b.where(mine, rows.player_a), "meetings": rows.meetings,
                            "wins": rows.wins_a.where(mine, rows.wins_b), "losses": rows.wins_b.where(mine, rows.wins_a),
                            "slam_meetings": rows.slam_meetings, "last_year": rows.last_year}).sort_values("meetings", ascending=False)
        st.dataframe(out, hide_index=True)
        st.caption("All tour-level meetings in the data since 2000, rivalries with 5 or more meetings between players who have 30 or more Slam matches.")

with tabs[11]:
    st.markdown("""
**Part 1, heat and welfare:** do heat and humidity go with more retirements and weaker play at the Grand Slams? Match data joined to daytime weather, logistic and linear regression with errors clustered by tournament edition, and a time-split prediction test.

**Part 2, performance and ratings:** serve and return trends, US Open versus Australian Open, Elo ratings, upset prediction (including form, head-to-head and seeds), age at peak, and player records, all from the same Jeff Sackmann match data. A SQL star schema of the same matches is in `sql/`.

**Limits:** estimated match days, near-venue weather rather than on-court heat stress, unknown reasons for retirement, no causal claims. Elo uses tour-level matches from 2000 only. Independent project, not affiliated with any tournament.
""")
