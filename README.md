# SlamHeat: On Court from Melbourne to New York

Heat and player welfare at the Australian Open, Roland Garros, Wimbledon and the US Open, plus a second part on performance, ratings and upsets.

*Independent project. Not affiliated with any tournament and uses no official logos or materials.*

**Data credit:** match data by Jeff Sackmann / [Tennis Abstract](http://www.tennisabstract.com), licensed CC BY-NC-SA 4.0 (non-commercial, share alike). Derived files in `outputs/` carry the same license.

- **Part 1, heat and welfare:** the question and findings directly below.
- **Part 2, Grand Slam Analytics:** serve and return trends, US Open vs Australian Open, Elo ratings, upset prediction and age at peak. See [Part 2](#part-2-grand-slam-analytics).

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

## Part 2: Grand Slam Analytics
Same match data, new questions. Notebook: `grand_slam_analytics.ipynb`. Python and SQL, no BI tool.

**Questions**
1. How have serve and return numbers changed over time at each Slam?
2. How do the US Open and Australian Open differ in match length, tiebreaks and retirements?
3. How do women's and men's results and match lengths compare by round?
4. How do Elo ratings evolve for the top players?
5. What predicts an upset: ranking gap, age gap, Elo gap, round?
6. Which players have the best Slam records and rivalries, and do recent form and head-to-head history add anything to the ranking when predicting upsets?
7. At what age do elite players reach their peak rating, and has that shifted?

**Findings**
- **Serving got stronger and returning got harder.** At the Australian Open the ace rate rose from about 7.3% of serve points in the 2000s to 9.0% in the 2020s for men, and from 3.4% to 4.3% for women. Return points won fell by about 2.2 points for men and 1.7 for women. At the US Open men's numbers barely moved (ace rate 8.3% to 8.7%), while women's ace rate rose from 3.6% to 4.7%.
- **US Open and Australian Open are close on match length and tiebreaks.** Men: about 41 minutes per set at both, tiebreak in 45% (US Open) vs 46% (Australian Open) of matches. Women: 42.7 vs 42.1 minutes per set, tiebreak in 20% vs 18%. Men's retirement rate is higher at the US Open (5.0% vs 3.9%); women's is low at both (1.0% vs 1.4%). Women's minutes exist only from 2016 onward, so women's length figures rest on fewer matches.
- **Men's matches are longer mainly because they play best of five:** about 154 minutes against 98 to 100 for women, with similar minutes per set.
- **Elo is not better than the ranking at picking winners.** On 16,401 Slam matches from 2010, the higher Elo won 63.7% and the better-ranked player won 70.2%. Our Elo only sees tour-level matches from 2000, while rankings also reflect lower-level results. Serena Williams and Rafael Nadal hold the two highest peaks (about 2,500 and 2,480).
- **Upsets fall steeply with the ranking gap.** For men, the underdog wins 44% of the time when ranked within 2x of the favourite and 7% when ranked 16x worse; for women 44% and 12%.
- **A simple model beats the baseline, but upsets stay hard to call.** Trained to 2018 and tested from 2019 (0.5 is chance): ranking gap alone ROC-AUC 0.671, Elo gap alone 0.623, ranking + age + Elo + round 0.683, gradient boosting 0.681. Adding recent form, head-to-head and seeds lifts plain logistic regression to 0.694 (Brier score 0.197 to 0.194); gradient boosting with the same features gets 0.690, so the extra flexibility did not help. Of the added features, form matters most (odds of an upset fall to 0.76 per standard deviation of the favourite's form advantage), head-to-head and seeding are small, and age gap adds little. The model still under-predicts upsets in the test years: the actual rate was 31% against 29% in training.
- **Earlier meetings go with upsets, but ranking is mixed in.** When the underdog led the earlier meetings (at least 3), they won 41% of the time. When the favourite led, the underdog won 23%. These groups also differ in ranking gap, so this is descriptive.
- **Player records.** Since 2000, Novak Djokovic has the most Slam match wins (404 of 461, 24 titles), then Roger Federer (369, 20 titles) and Rafael Nadal (314, 22 titles). Among women, Serena Williams leads (348 wins, 22 titles). The longest Slam win streaks are Serena Williams 33 and Djokovic 30. The most-played rivalry in the data is Nadal and Djokovic (60 tour-level meetings, 29 to 31).
- **Elite men peaked around 23 to 25; women mostly around 24 to 25.** Median peak age rose from 23 to 25 for men across the three peak-era groups, and from 20 to about 24 for women. Groups hold only 19 to 55 players each, and early-era Elo is affected by the 2000 burn-in, so treat the era differences as suggestive.

**Method.** All tour-level matches 2000 to mid-2026 (ATP and WTA). Elo is built from scratch (start 1500, update size shrinking with matches played). Upset models use a time split with ROC-AUC, Brier score, log loss and a calibration table. Form is the win rate over a player's last 10 tour-level matches (at least 5 needed) and head-to-head is the earlier win-loss record between the two players, both computed only from earlier matches. Peak age uses elite players seen from age 21 or younger, grouped by the era of their best season. The same matches are also modelled as a SQL star schema (`sql/`) with window-function queries.

**Limitations (Part 2).** Serve and return statistics are complete for ATP Slam matches, but for women they are missing before 2003, cover about 72% to 91% of matches in 2003 to 2015, and are complete from 2016. Match minutes for women exist only from 2016. Elo ignores surface and uses only tour-level results. Form needs 5 earlier matches and head-to-head needs earlier meetings, so many matches have little of either. Upset means the worse-ranked player won, which is the same event as a mismatch in the ranking. Peak age is estimated for elite players only.

## Files
- `slamheat.ipynb`: Part 1, heat and welfare, with outputs
- `grand_slam_analytics.ipynb`: Part 2, performance, Elo, upsets, age at peak, with outputs
- `sql/`: SQLite star schema (`fact_match`, `dim_player`, `dim_tournament`, `dim_date`, `dim_round`), a view, and four window-function queries. Build it with `python sql/build_db.py`
- `app.py`: Streamlit dashboard
- `outputs/`: derived results (CC BY-NC-SA 4.0)

## Run
`pip install -r requirements.txt`, then `streamlit run app.py`. To build the SQL database and print the query results: `python sql/build_db.py` (creates `grandslam.db`, which is not committed). To rerun either analysis, open its notebook in Google Colab and run all.

## Credits
- Match data: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, via github.com/Aneeshers/tennis-sackmann-archive
- Weather: Open-Meteo historical weather API
- Australian Open rule: ausopen.com/articles/news/ao-heat-stress-scale-grand-slam-first
- US Open rule date (secondary source): tennis.com/news/articles/beating-the-heat-weather-tennis-us-open-wimbledon

**Live dashboard:** [Open SlamHeat](https://slamheat-tennis.streamlit.app/)

The dashboard covers retirements by temperature, yearly trends, serve fatigue, model results, heat rules, serve and return trends, US Open vs Australian Open, Elo ratings, upsets, age at peak, and player records and head-to-head.