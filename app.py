import pandas as pd, streamlit as st

st.title("SlamHeat: On Court from Melbourne to New York")
st.caption("Descriptive view. Weather is estimated by round; a retirement is not a heat diagnosis. Match data: Jeff Sackmann, CC BY-NC-SA 4.0. Weather: Open-Meteo.")

m = pd.read_csv("outputs/matches.csv")
s = pd.read_csv("outputs/serve.csv")
slams = st.multiselect("Tournaments", sorted(m.slam.unique()), sorted(m.slam.unique()))
tours = st.multiselect("Tour", ["atp", "wta"], ["atp", "wta"])
lo, hi = st.slider("Temperature (°C)", -5, 45, (-5, 45))

def pick(d):
    return d[d.slam.isin(slams) & d.tour.isin(tours) & d.temp.between(lo, hi)].copy()

a, b = pick(m), pick(s)
a = a[a.walkover == 0]
if a.empty:
    st.warning("No matches for these filters.")
    st.stop()

st.metric("Retirement rate", f"{a.retired.mean():.2%}", help=f"{len(a):,} matches")
bands = pd.cut(a.temp, [-10, 20, 25, 30, 60], right=False, labels=["1: <20", "2: 20-25", "3: 25-30", "4: 30+"])
t = a.groupby(bands, observed=True).retired.agg(["mean", "count"])
st.subheader("Retirement rate (%) by temperature")
st.bar_chart(t["mean"] * 100)
st.dataframe(t)

if not b.empty:
    st.subheader("Serve speed change, set 1 to set 3 (km/h)")
    st.bar_chart(b.groupby("slam").speed_change.mean())
