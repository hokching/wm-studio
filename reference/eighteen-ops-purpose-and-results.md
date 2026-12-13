# What the 18 operations are about, and what they returned

These 18 are WorldMonitor's analysis operations. Each one is meant to turn stored data into a judgment, such as a score, a forecast, or a flag that something is unusual. The 10 tested earlier were bookkeeping: a company watchlist, feedback, and a notification address. Our collector has a simpler stand-in for each of the 18, under the same name. It does not call WorldMonitor.

## Country scores

- GetFiveFactorScorecard scores one country from 1 to 5 on food, energy, population, technology, and defense.
- ListFiveFactorScorecards returns that same card for every country in its snapshot.
- GetBlocScorecard combines those country scores for a group, such as the EU, NATO, or BRICS.

## Economy and markets

- GetChinaActivityNowcast compares China's official activity figures with other indicators that move with the economy.
- GetPhysicalDivergenceIndex checks whether the extra price paid for physical gold or other metals is unusual compared with its recent history.
- ListEnergyDisruptions returns a log of disruptions at pipelines and storage sites. Our version only looks for a sharp drop in tanker traffic through straits.

## Forecasts

- GetForecasts returns the latest probability forecasts, such as the chance that an event happens.
- GetForecastScorecard checks how accurate those forecasts were after the events were decided.
- TriggerSimulation starts a simulation run.
- GetSimulationPackage returns the inputs of that run.
- GetSimulationOutcome returns the result of that run.

## Unusual activity and satellite pictures

- GetTemporalBaseline compares one signal, such as military flights, with its usual level for that weekday and month, and flags it if it is far off.
- ListTemporalAnomalies lists signals that were flagged as unusual.
- GetCountryImageryEvidence returns a country's watched sites, each with its newest satellite picture and whether a change was confirmed.
- GetWatchedSiteImagery returns the newest picture of one watched site.

## Saved results

- GetStockAnalysisHistory reads stock analyses that were stored earlier.
- ListStoredStockBacktests reads stock backtests that were stored earlier. A backtest checks how a rule would have done on past prices.
- GetSummarizeArticleCache returns an AI summary of an article that was already written and saved.

## What the 12 Dec run returned

Seven of the 18 returned something computed from data the collector had already stored. The other 11 came back empty, because the kind of data they need was never stored. Every call still carried the status implemented, except GetForecasts, which carried implemented_as_proxy. That status only means our handler ran. It does not mean a real result came back.

### The seven that produced a result

- GetForecasts returned 100 probabilities. These are prices from stored Polymarket markets, not forecasts our collector generated. For example, "Will Jalen Brunson win the 2028 US Presidential Election?" came back at 0.0005, which is 0.05%. Before the 12 Dec files were read, it returned 0 probabilities, because the older stored questions had no price.
- TriggerSimulation started one local run, sim_1, using those 100 prices. The reply only confirms the run. The draws themselves are in the next two operations. Before, the same run had no prices to draw from.
- GetSimulationPackage returned that run. For each of the 100 markets, it made 200 random yes-or-no draws, weighted by that market's price. A market priced at 0.05% almost never comes up yes. The field theaterCount is 1, but the list inside holds 100 markets.
- GetSimulationOutcome returned the finished run as a summary. For each market it gives the share of the 200 draws that came up yes. The Brunson market came up yes 0 times, so its share is 0.0. The note says plainly that this is a local random draw, not a WorldMonitor simulation.
- GetTemporalBaseline looked at the daily count of aircraft with bad GPS signals. The latest stored day, 10 Dec 2026, had 648. The average of the 1,758 earlier days was about 429. The score z=1.214 says 648 is higher than usual, but not far enough to count as unusual. Our rule flags a day only when that score is at least 2, or at most -2. Before, there were only 5 earlier days, and it needs 8 before it will score.
- ListTemporalAnomalies returned no unusual days. It checks four signals. The GPS signal now has enough history and was checked, and it did not cross that threshold. News counts, earthquakes, and military flights still have no earlier days, so those three could not be checked.
- ListEnergyDisruptions returned no disruptions. It now has 22 days of tanker counts for nine straits: Bab el-Mandeb, the Cape of Good Hope, Gibraltar, Hormuz, Malacca, Panama, Suez, Taiwan, and the Turkish straits. It flags a strait only if the latest day is at least half below the average of the earlier days. None of the nine met that. Before, it had only 1 day for Panama and Suez.

### The 11 that stayed empty

- GetFiveFactorScorecard, asked for the United States, returned a card with all five scores blank: food, energy, population, technology, and defense. The scores it would compute were never stored.
- ListFiveFactorScorecards returned 29 country cards, and every one is blank for the same reason. The 29 are the countries it knows about, not 29 scores.
- GetBlocScorecard, asked for a local East Asia sample, returned no combined score. China, Japan, South Korea, and Taiwan were all left out, because none of them had those stored scores.
- GetChinaActivityNowcast said the official China figure is missing. It also reported 0 stored news titles mentioning China. That title count is not an activity index, so it cannot stand in for the missing figure.
- GetForecastScorecard found the 100 stored prices, but none of those markets has a decided outcome. Without an outcome it cannot say how accurate the prices were, so the score is blank.
- GetPhysicalDivergenceIndex, asked about gold, was not scored. It needs at least 6 stored premium readings, and it has 0. The stored Shanghai Gold Exchange page is a web page, and it was not turned into prices.
- GetCountryImageryEvidence, asked for the United States, returned no watched sites. Its headline still says the scene's location was hidden. That is no longer true of the 12 Dec file, which does have coordinates. This operation does not read that file.
- GetWatchedSiteImagery returned no picture, because there is no stored list of watched sites.
- GetStockAnalysisHistory returned an empty list. No stock analysis had been saved earlier.
- ListStoredStockBacktests returned an empty list. No backtest had been saved earlier.
- GetSummarizeArticleCache returned "not found". No article summary had been saved for the request it was given.

These are results from our collector, not from the original WorldMonitor API. A filled result shows how our simpler version behaves. It does not show that it matches WorldMonitor.
