# SlamHeat: On Court from Melbourne to New York

Heat and player welfare at the Australian Open, Roland Garros, Wimbledon and the US Open.

## Question
Do heat and humidity go with more retirements, walkovers and in-match strain, and what does that mean for heat rules?

## Findings
- **Retirements rise modestly with heat.** The rate was about 2.4% below 25°C, 2.7% at 25–30°C and 4.0% at 30–35°C.
- **The model estimate is small and uncertain.** Each extra 5°C went with 14% higher odds of retirement (odds ratio 1.14, 95% interval 1.00 to 1.29). After adding age, ranking, and earlier sets, the estimate is unchanged, but the interval just includes no effect.
- **No clear effect of humidity** on retirement, and no clear pattern in walkovers across temperature bands.
- **Serve speed did not show a heat effect.** The change from set 1 to set 3 differed by -0.02 km/h per 5°C (95% interval -0.22 to 0.18).
- **Men retired more than women** under the same modelled conditions (women's odds about one third of men's). The data cannot say why.
- **Retirement is hard to predict.** From 2019 onward, average precision was about 0.04 against a base rate of 0.024.

![Retirements by temperature](retirements_by_temperature.png)

Neither tournament shows a clear fall in hot-day retirements. The counts are small and other things changed over time, so this neither proves nor disproves that the rules work. Details are in the [policy brief](SlamHeat_policy_brief.pdf).

## Method
26,670 Grand Slam singles matches (2000 to mid-2026) joined to estimated daytime weather. Retirement was modelled with logistic regression, with standard errors clustered by tournament edition. Serve speed was compared between set 1 and set 3 (10,442 player-matches, 2011–2024). Also: a time-split test of logistic regression against gradient boosting, and a descriptive before/after comparison around heat rules.

## Limitations
Match days are estimated from the round. Weather is near-venue air temperature, not on-court heat stress, and ignores roofs and night sessions. Retirements have many causes. The serve analysis covers only matches reaching set 3 and has gaps in coverage. Several comparisons were run, so a borderline result deserves caution. Nothing here is causal. Serve data for 2022-24 covers Wimbledon and the US Open only.

## Files
- `slamheat.ipynb`: the full analysis with outputs
- `app.py`: Streamlit dashboard
- `outputs/`: derived results (CC BY-NC-SA 4.0)

## Run
`pip install -r requirements.txt`, then `streamlit run app.py`. To rerun the analysis, open the notebook in Google Colab and run all.

## Credits
- Match data: Jeff Sackmann, CC BY-NC-SA 4.0, via github.com/Aneeshers/tennis-sackmann-archive
- Weather: Open-Meteo historical weather API
- Australian Open rule: ausopen.com/articles/news/ao-heat-stress-scale-grand-slam-first
- US Open rule date (secondary source): tennis.com/news/articles/beating-the-heat-weather-tennis-us-open-wimbledon

**Live dashboard:** [Open SlamHeat](https://your-app-address.streamlit.app)

The dashboard covers retirements by temperature, yearly trends, serve fatigue, model results, and heat rules.
