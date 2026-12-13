# Actual results returned by the 18 operations

These are the local collector's own returns after it read the stored 12 December snapshots. They are not WorldMonitor products, and they are not a claim that the collector matches WorldMonitor.

The baseline was the branch `coverage/snapshots` on a temporary warehouse, before the ingest change. The after run is `/tmp/eighteen-ops/dec12/snapshots` on a different temporary warehouse, after the ingest change. Both use context time `2026-12-12T05:23:26Z`. The lasting `data/products.sqlite` was not written. Outbound network was blocked. No attempt was recorded. WorldMonitor was not called.

Status `implemented` is the handler's status code. `GetForecasts` returns `implemented_as_proxy` because the probabilities come from stored market prices. Either code can sit on an empty body, a refusal, or a computed figure. The code is not a successful product.

Starting commit `d61fbad89ce6336e49f49030fb9a5ef00706a63e`. Ending commit `8826906aed62608ceadbbe58b7768048feeeaefa` on `cursor/local-product-analogues-565e`. Simulation run id `sim_1`, from `TriggerSimulation`, then `GetSimulationPackage`, then `GetSimulationOutcome`.

## Operations that produced a result from the 12 Dec stored data

The figure or the day count below comes from rows the ingest step read out of the stored snapshots. An empty anomaly list or a zero-drop list is that evaluation. It is not a missing series.

## 1. GetForecasts

Before, branch snapshots: `0 probabilities; 4 stored questions had no numeric price`
After, 12 Dec snapshots: `100 probabilities`

Request:

```json
{}
```

Status: `implemented_as_proxy`

Headline: `100 probabilities`

Returned body:

```json
{
  "forecasts": [
    {
      "id": "mkt_561265",
      "title": "Will Jalen Brunson win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-jalen-brunson-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561264",
      "title": "Will Pete Hegseth win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-pete-hegseth-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561263",
      "title": "Will Eric Trump win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-eric-trump-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561261",
      "title": "Will Jon Ossoff win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.178,
      "url": "will-jon-ossoff-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561262",
      "title": "Will James Talarico win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0095,
      "url": "will-james-talarico-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561260",
      "title": "Will Thomas Massie win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0135,
      "url": "will-thomas-massie-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561258",
      "title": "Will Jamie Dimon win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0025,
      "url": "will-jamie-dimon-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561259",
      "title": "Will Ro Khanna win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.014,
      "url": "will-ro-khanna-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561256",
      "title": "Will Zohran Mamdani win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-zohran-mamdani-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561254",
      "title": "Will Kim Kardashian win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-kim-kardashian-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561255",
      "title": "Will Ivanka Trump win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0065,
      "url": "will-ivanka-trump-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561257",
      "title": "Will Michelle Obama win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0055,
      "url": "will-michelle-obama-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561252",
      "title": "Will Dwayne 'The Rock' Johnson win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0165,
      "url": "will-dwayne-the-rock-johnson-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561253",
      "title": "Will Tucker Carlson win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0155,
      "url": "will-tucker-carlson-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561251",
      "title": "Will LeBron James win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-lebron-james-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561250",
      "title": "Will Elon Musk win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-elon-musk-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561248",
      "title": "Will Vivek Ramaswamy win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-vivek-ramaswamy-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561249",
      "title": "Will Greg Abbott win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-greg-abbott-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561246",
      "title": "Will Ron DeSantis win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0585,
      "url": "will-ron-desantis-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561247",
      "title": "Will Tim Walz win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-tim-walz-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561245",
      "title": "Will Nikki Haley win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0025,
      "url": "will-nikki-haley-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561244",
      "title": "Will Donald Trump Jr. win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0045,
      "url": "will-donald-trump-jr-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561243",
      "title": "Will Donald Trump win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0115,
      "url": "will-donald-trump-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561242",
      "title": "Will Tulsi Gabbard win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-tulsi-gabbard-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561241",
      "title": "Will JB Pritzker win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0185,
      "url": "will-jb-pritzker-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561240",
      "title": "Will Stephen Smith win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-stephen-smith-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561239",
      "title": "Will Kamala Harris win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0505,
      "url": "will-kamala-harris-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561238",
      "title": "Will Glenn Youngkin win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0065,
      "url": "will-glenn-youngkin-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561237",
      "title": "Will Andy Beshear win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0175,
      "url": "will-andy-beshear-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561236",
      "title": "Will Gretchen Whitmer win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0025,
      "url": "will-gretchen-whitmer-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561235",
      "title": "Will Wes Moore win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0115,
      "url": "will-wes-moore-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561234",
      "title": "Will Marco Rubio win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.1025,
      "url": "will-marco-rubio-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561233",
      "title": "Will Josh Shapiro win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.035,
      "url": "will-josh-shapiro-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561232",
      "title": "Will Pete Buttigieg win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.053,
      "url": "will-pete-buttigieg-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561230",
      "title": "Will Gavin Newsom win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0825,
      "url": "will-gavin-newsom-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561231",
      "title": "Will Alexandria Ocasio-Cortez win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0055,
      "url": "will-alexandria-ocasio-cortez-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_561229",
      "title": "Will JD Vance win the 2028 US Presidential Election?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0885,
      "url": "will-jd-vance-win-the-2028-us-presidential-election",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559712",
      "title": "Will Annie Andrews win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-annie-andrews-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559711",
      "title": "Will Hasan Piker win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-hasan-piker-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559709",
      "title": "Will Rob Sand win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-rob-sand-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559710",
      "title": "Will Sara Nelson win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0045,
      "url": "will-sara-nelson-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559708",
      "title": "Will Shawn Fain win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0045,
      "url": "will-shawn-fain-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559707",
      "title": "Will Scott Colom win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-scott-colom-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559705",
      "title": "Will Adam Hamilton win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-adam-hamilton-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559706",
      "title": "Will Abdul El-Sayed win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0175,
      "url": "will-abdul-el-sayed-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559704",
      "title": "Will Mitch Landrieu win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-mitch-landrieu-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559703",
      "title": "Will Chris Van Hollen win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0095,
      "url": "will-chris-van-hollen-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559701",
      "title": "Will Josh Stein win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-josh-stein-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559700",
      "title": "Will Adam Schiff win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-adam-schiff-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559702",
      "title": "Will Alex Padilla win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-alex-padilla-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559699",
      "title": "Will Elissa Slotkin win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.009,
      "url": "will-elissa-slotkin-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559698",
      "title": "Will Hakeem Jeffries win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-hakeem-jeffries-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559696",
      "title": "Will Graham Platner win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-graham-platner-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559697",
      "title": "Will Abigail Spanberger win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-abigail-spanberger-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559694",
      "title": "Will Ro Khanna win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0255,
      "url": "will-ro-khanna-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559695",
      "title": "Will James Talarico win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.014,
      "url": "will-james-talarico-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559692",
      "title": "Will Jasmine Crockett win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-jasmine-crockett-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559693",
      "title": "Will Ruben Gallego win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0055,
      "url": "will-ruben-gallego-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559690",
      "title": "Will Kim Kardashian win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-kim-kardashian-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559691",
      "title": "Will Chris Murphy win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-chris-murphy-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559689",
      "title": "Will Beto O’Rourke win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-beto-orourke-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559688",
      "title": "Will Andrew Yang win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-andrew-yang-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559686",
      "title": "Will Dwayne 'The Rock' Johnson win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0045,
      "url": "will-dwayne-the-rock-johnson-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559687",
      "title": "Will Oprah Winfrey win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-oprah-winfrey-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559684",
      "title": "Will Chelsea Clinton win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0125,
      "url": "will-chelsea-clinton-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559685",
      "title": "Will MrBeast win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-mrbeast-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559683",
      "title": "Will George Clooney win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-george-clooney-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559682",
      "title": "Will Hunter Biden win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-person-a-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559680",
      "title": "Will Phil Murphy win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-phil-murphy-win-the-2028-democratic-presidential-nomination-611",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559681",
      "title": "Will LeBron James win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-lebron-james-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559679",
      "title": "Will Bernie Sanders win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0105,
      "url": "will-bernie-sanders-win-the-2028-democratic-presidential-nomination-879",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559678",
      "title": "Will Liz Cheney win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-liz-cheney-win-the-2028-democratic-presidential-nomination-551",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559676",
      "title": "Will Barack Obama win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-barack-obama-win-the-2028-democratic-presidential-nomination-265",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559677",
      "title": "Will Hillary Clinton win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-hillary-clinton-win-the-2028-democratic-presidential-nomination",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559674",
      "title": "Will Jared Polis win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-jared-polis-win-the-2028-democratic-presidential-nomination-837",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559675",
      "title": "Will Jon Stewart win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0035,
      "url": "will-jon-stewart-win-the-2028-democratic-presidential-nomination-518",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559673",
      "title": "Will John Fetterman win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-john-fetterman-win-the-2028-democratic-presidential-nomination-941",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559672",
      "title": "Will Roy Cooper win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0035,
      "url": "will-roy-cooper-win-the-2028-democratic-presidential-nomination-286",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559671",
      "title": "Will Zohran Mamdani win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-zohran-mamdani-win-the-2028-democratic-presidential-nomination-445",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559670",
      "title": "Will Gina Raimondo win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-gina-raimondo-win-the-2028-democratic-presidential-nomination-676",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559669",
      "title": "Will Rahm Emanuel win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0145,
      "url": "will-rahm-emanuel-win-the-2028-democratic-presidential-nomination-299",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559666",
      "title": "Will Tim Walz win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0005,
      "url": "will-tim-walz-win-the-2028-democratic-presidential-nomination-475",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559668",
      "title": "Will Mark Kelly win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0225,
      "url": "will-mark-kelly-win-the-2028-democratic-presidential-nomination-479",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559667",
      "title": "Will Michelle Obama win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0075,
      "url": "will-michelle-obama-win-the-2028-democratic-presidential-nomination-777",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559664",
      "title": "Will Raphael Warnock win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.059,
      "url": "will-raphael-warnock-win-the-2028-democratic-presidential-nomination-914",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559665",
      "title": "Will Cory Booker win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0125,
      "url": "will-corey-booker-win-the-2028-democratic-presidential-nomination-125",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559663",
      "title": "Will J.B. Pritzker win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0315,
      "url": "will-jb-pritzker-win-the-2028-democratic-presidential-nomination-288",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559662",
      "title": "Will Mark Cuban win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.005,
      "url": "will-mark-cuban-win-the-2028-democratic-presidential-nomination-329",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559661",
      "title": "Will Jon Ossoff win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.2245,
      "url": "will-jon-ossoff-win-the-2028-democratic-presidential-nomination-885",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559659",
      "title": "Will Gretchen Whitmer win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0065,
      "url": "will-gretchen-whitmer-win-the-2028-democratic-presidential-nomination-676",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559660",
      "title": "Will Andy Beshear win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0355,
      "url": "will-andy-beshear-win-the-2028-democratic-presidential-nomination-832",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559658",
      "title": "Will Kamala Harris win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0605,
      "url": "will-kamala-harris-win-the-2028-democratic-presidential-nomination-641",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559657",
      "title": "Will Stephen A. Smith win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0015,
      "url": "will-stephen-a-smith-win-the-2028-democratic-presidential-nomination-914",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559655",
      "title": "Will Josh Shapiro win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0555,
      "url": "will-josh-shapiro-win-the-2028-democratic-presidential-nomination-977",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559656",
      "title": "Will Wes Moore win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0225,
      "url": "will-wes-moore-win-the-2028-democratic-presidential-nomination-714",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559653",
      "title": "Will Alexandria Ocasio-Cortez win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0055,
      "url": "will-alexandria-ocasio-cortez-win-the-2028-democratic-presidential-nomination-653",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559654",
      "title": "Will Pete Buttigieg win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0905,
      "url": "will-pete-buttigieg-win-the-2028-democratic-presidential-nomination-687",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559652",
      "title": "Will Gavin Newsom win the 2028 Democratic presidential nomination?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.1265,
      "url": "will-gavin-newsom-win-the-2028-democratic-presidential-nomination-568",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_560317",
      "title": "Putin out as President of Russia by December 31, 2026?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0045,
      "url": "putin-out-before-2027-346",
      "origin": "stored_prediction_market"
    },
    {
      "id": "mkt_559651",
      "title": "Xi Jinping out before 2027?",
      "domain": "prediction_market",
      "region": "",
      "probability": 0.0035,
      "url": "xi-jinping-out-before-2027",
      "origin": "stored_prediction_market"
    }
  ],
  "generatedAt": "2026-12-12T05:23:26Z",
  "degraded": false,
  "error": "",
  "stale": false
}
```

## 2. TriggerSimulation

Before, branch snapshots: `sim_1; no draws`
After, 12 Dec snapshots: `sim_1`

Request:

```json
{}
```

Status: `implemented`

Headline: `sim_1`

Returned body:

```json
{
  "runId": "sim_1",
  "queued": true,
  "reason": "ran locally in process",
  "pkgFingerprint": "100"
}
```

## 3. GetSimulationPackage

Before, branch snapshots: `sim_1; no forecasts`
After, 12 Dec snapshots: `sim_1`

Request:

```json
{}
```

Status: `implemented`

Headline: `sim_1`

Returned body:

```json
{
  "found": true,
  "runId": "sim_1",
  "generatedAt": "2026-12-12T05:23:26Z",
  "note": "",
  "schemaVersion": "local-sim-1",
  "theaterCount": 1,
  "error": "",
  "forecasts": [
    {
      "id": "mkt_561265",
      "title": "Will Jalen Brunson win the 2028 US Presidential Election?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_561264",
      "title": "Will Pete Hegseth win the 2028 US Presidential Election?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_561263",
      "title": "Will Eric Trump win the 2028 US Presidential Election?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_561261",
      "title": "Will Jon Ossoff win the 2028 US Presidential Election?",
      "probability": 0.178,
      "region": "unspecified"
    },
    {
      "id": "mkt_561262",
      "title": "Will James Talarico win the 2028 US Presidential Election?",
      "probability": 0.0095,
      "region": "unspecified"
    },
    {
      "id": "mkt_561260",
      "title": "Will Thomas Massie win the 2028 US Presidential Election?",
      "probability": 0.0135,
      "region": "unspecified"
    },
    {
      "id": "mkt_561258",
      "title": "Will Jamie Dimon win the 2028 US Presidential Election?",
      "probability": 0.0025,
      "region": "unspecified"
    },
    {
      "id": "mkt_561259",
      "title": "Will Ro Khanna win the 2028 US Presidential Election?",
      "probability": 0.014,
      "region": "unspecified"
    },
    {
      "id": "mkt_561256",
      "title": "Will Zohran Mamdani win the 2028 US Presidential Election?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_561254",
      "title": "Will Kim Kardashian win the 2028 US Presidential Election?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_561255",
      "title": "Will Ivanka Trump win the 2028 US Presidential Election?",
      "probability": 0.0065,
      "region": "unspecified"
    },
    {
      "id": "mkt_561257",
      "title": "Will Michelle Obama win the 2028 US Presidential Election?",
      "probability": 0.0055,
      "region": "unspecified"
    },
    {
      "id": "mkt_561252",
      "title": "Will Dwayne 'The Rock' Johnson win the 2028 US Presidential Election?",
      "probability": 0.0165,
      "region": "unspecified"
    },
    {
      "id": "mkt_561253",
      "title": "Will Tucker Carlson win the 2028 US Presidential Election?",
      "probability": 0.0155,
      "region": "unspecified"
    },
    {
      "id": "mkt_561251",
      "title": "Will LeBron James win the 2028 US Presidential Election?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_561250",
      "title": "Will Elon Musk win the 2028 US Presidential Election?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_561248",
      "title": "Will Vivek Ramaswamy win the 2028 US Presidential Election?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_561249",
      "title": "Will Greg Abbott win the 2028 US Presidential Election?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_561246",
      "title": "Will Ron DeSantis win the 2028 US Presidential Election?",
      "probability": 0.0585,
      "region": "unspecified"
    },
    {
      "id": "mkt_561247",
      "title": "Will Tim Walz win the 2028 US Presidential Election?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_561245",
      "title": "Will Nikki Haley win the 2028 US Presidential Election?",
      "probability": 0.0025,
      "region": "unspecified"
    },
    {
      "id": "mkt_561244",
      "title": "Will Donald Trump Jr. win the 2028 US Presidential Election?",
      "probability": 0.0045,
      "region": "unspecified"
    },
    {
      "id": "mkt_561243",
      "title": "Will Donald Trump win the 2028 US Presidential Election?",
      "probability": 0.0115,
      "region": "unspecified"
    },
    {
      "id": "mkt_561242",
      "title": "Will Tulsi Gabbard win the 2028 US Presidential Election?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_561241",
      "title": "Will JB Pritzker win the 2028 US Presidential Election?",
      "probability": 0.0185,
      "region": "unspecified"
    },
    {
      "id": "mkt_561240",
      "title": "Will Stephen Smith win the 2028 US Presidential Election?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_561239",
      "title": "Will Kamala Harris win the 2028 US Presidential Election?",
      "probability": 0.0505,
      "region": "unspecified"
    },
    {
      "id": "mkt_561238",
      "title": "Will Glenn Youngkin win the 2028 US Presidential Election?",
      "probability": 0.0065,
      "region": "unspecified"
    },
    {
      "id": "mkt_561237",
      "title": "Will Andy Beshear win the 2028 US Presidential Election?",
      "probability": 0.0175,
      "region": "unspecified"
    },
    {
      "id": "mkt_561236",
      "title": "Will Gretchen Whitmer win the 2028 US Presidential Election?",
      "probability": 0.0025,
      "region": "unspecified"
    },
    {
      "id": "mkt_561235",
      "title": "Will Wes Moore win the 2028 US Presidential Election?",
      "probability": 0.0115,
      "region": "unspecified"
    },
    {
      "id": "mkt_561234",
      "title": "Will Marco Rubio win the 2028 US Presidential Election?",
      "probability": 0.1025,
      "region": "unspecified"
    },
    {
      "id": "mkt_561233",
      "title": "Will Josh Shapiro win the 2028 US Presidential Election?",
      "probability": 0.035,
      "region": "unspecified"
    },
    {
      "id": "mkt_561232",
      "title": "Will Pete Buttigieg win the 2028 US Presidential Election?",
      "probability": 0.053,
      "region": "unspecified"
    },
    {
      "id": "mkt_561230",
      "title": "Will Gavin Newsom win the 2028 US Presidential Election?",
      "probability": 0.0825,
      "region": "unspecified"
    },
    {
      "id": "mkt_561231",
      "title": "Will Alexandria Ocasio-Cortez win the 2028 US Presidential Election?",
      "probability": 0.0055,
      "region": "unspecified"
    },
    {
      "id": "mkt_561229",
      "title": "Will JD Vance win the 2028 US Presidential Election?",
      "probability": 0.0885,
      "region": "unspecified"
    },
    {
      "id": "mkt_559712",
      "title": "Will Annie Andrews win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559711",
      "title": "Will Hasan Piker win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559709",
      "title": "Will Rob Sand win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559710",
      "title": "Will Sara Nelson win the 2028 Democratic presidential nomination?",
      "probability": 0.0045,
      "region": "unspecified"
    },
    {
      "id": "mkt_559708",
      "title": "Will Shawn Fain win the 2028 Democratic presidential nomination?",
      "probability": 0.0045,
      "region": "unspecified"
    },
    {
      "id": "mkt_559707",
      "title": "Will Scott Colom win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559705",
      "title": "Will Adam Hamilton win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559706",
      "title": "Will Abdul El-Sayed win the 2028 Democratic presidential nomination?",
      "probability": 0.0175,
      "region": "unspecified"
    },
    {
      "id": "mkt_559704",
      "title": "Will Mitch Landrieu win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559703",
      "title": "Will Chris Van Hollen win the 2028 Democratic presidential nomination?",
      "probability": 0.0095,
      "region": "unspecified"
    },
    {
      "id": "mkt_559701",
      "title": "Will Josh Stein win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559700",
      "title": "Will Adam Schiff win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559702",
      "title": "Will Alex Padilla win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559699",
      "title": "Will Elissa Slotkin win the 2028 Democratic presidential nomination?",
      "probability": 0.009,
      "region": "unspecified"
    },
    {
      "id": "mkt_559698",
      "title": "Will Hakeem Jeffries win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559696",
      "title": "Will Graham Platner win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559697",
      "title": "Will Abigail Spanberger win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559694",
      "title": "Will Ro Khanna win the 2028 Democratic presidential nomination?",
      "probability": 0.0255,
      "region": "unspecified"
    },
    {
      "id": "mkt_559695",
      "title": "Will James Talarico win the 2028 Democratic presidential nomination?",
      "probability": 0.014,
      "region": "unspecified"
    },
    {
      "id": "mkt_559692",
      "title": "Will Jasmine Crockett win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559693",
      "title": "Will Ruben Gallego win the 2028 Democratic presidential nomination?",
      "probability": 0.0055,
      "region": "unspecified"
    },
    {
      "id": "mkt_559690",
      "title": "Will Kim Kardashian win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559691",
      "title": "Will Chris Murphy win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559689",
      "title": "Will Beto O’Rourke win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559688",
      "title": "Will Andrew Yang win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559686",
      "title": "Will Dwayne 'The Rock' Johnson win the 2028 Democratic presidential nomination?",
      "probability": 0.0045,
      "region": "unspecified"
    },
    {
      "id": "mkt_559687",
      "title": "Will Oprah Winfrey win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559684",
      "title": "Will Chelsea Clinton win the 2028 Democratic presidential nomination?",
      "probability": 0.0125,
      "region": "unspecified"
    },
    {
      "id": "mkt_559685",
      "title": "Will MrBeast win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559683",
      "title": "Will George Clooney win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559682",
      "title": "Will Hunter Biden win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559680",
      "title": "Will Phil Murphy win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559681",
      "title": "Will LeBron James win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559679",
      "title": "Will Bernie Sanders win the 2028 Democratic presidential nomination?",
      "probability": 0.0105,
      "region": "unspecified"
    },
    {
      "id": "mkt_559678",
      "title": "Will Liz Cheney win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559676",
      "title": "Will Barack Obama win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559677",
      "title": "Will Hillary Clinton win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559674",
      "title": "Will Jared Polis win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559675",
      "title": "Will Jon Stewart win the 2028 Democratic presidential nomination?",
      "probability": 0.0035,
      "region": "unspecified"
    },
    {
      "id": "mkt_559673",
      "title": "Will John Fetterman win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559672",
      "title": "Will Roy Cooper win the 2028 Democratic presidential nomination?",
      "probability": 0.0035,
      "region": "unspecified"
    },
    {
      "id": "mkt_559671",
      "title": "Will Zohran Mamdani win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559670",
      "title": "Will Gina Raimondo win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559669",
      "title": "Will Rahm Emanuel win the 2028 Democratic presidential nomination?",
      "probability": 0.0145,
      "region": "unspecified"
    },
    {
      "id": "mkt_559666",
      "title": "Will Tim Walz win the 2028 Democratic presidential nomination?",
      "probability": 0.0005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559668",
      "title": "Will Mark Kelly win the 2028 Democratic presidential nomination?",
      "probability": 0.0225,
      "region": "unspecified"
    },
    {
      "id": "mkt_559667",
      "title": "Will Michelle Obama win the 2028 Democratic presidential nomination?",
      "probability": 0.0075,
      "region": "unspecified"
    },
    {
      "id": "mkt_559664",
      "title": "Will Raphael Warnock win the 2028 Democratic presidential nomination?",
      "probability": 0.059,
      "region": "unspecified"
    },
    {
      "id": "mkt_559665",
      "title": "Will Cory Booker win the 2028 Democratic presidential nomination?",
      "probability": 0.0125,
      "region": "unspecified"
    },
    {
      "id": "mkt_559663",
      "title": "Will J.B. Pritzker win the 2028 Democratic presidential nomination?",
      "probability": 0.0315,
      "region": "unspecified"
    },
    {
      "id": "mkt_559662",
      "title": "Will Mark Cuban win the 2028 Democratic presidential nomination?",
      "probability": 0.005,
      "region": "unspecified"
    },
    {
      "id": "mkt_559661",
      "title": "Will Jon Ossoff win the 2028 Democratic presidential nomination?",
      "probability": 0.2245,
      "region": "unspecified"
    },
    {
      "id": "mkt_559659",
      "title": "Will Gretchen Whitmer win the 2028 Democratic presidential nomination?",
      "probability": 0.0065,
      "region": "unspecified"
    },
    {
      "id": "mkt_559660",
      "title": "Will Andy Beshear win the 2028 Democratic presidential nomination?",
      "probability": 0.0355,
      "region": "unspecified"
    },
    {
      "id": "mkt_559658",
      "title": "Will Kamala Harris win the 2028 Democratic presidential nomination?",
      "probability": 0.0605,
      "region": "unspecified"
    },
    {
      "id": "mkt_559657",
      "title": "Will Stephen A. Smith win the 2028 Democratic presidential nomination?",
      "probability": 0.0015,
      "region": "unspecified"
    },
    {
      "id": "mkt_559655",
      "title": "Will Josh Shapiro win the 2028 Democratic presidential nomination?",
      "probability": 0.0555,
      "region": "unspecified"
    },
    {
      "id": "mkt_559656",
      "title": "Will Wes Moore win the 2028 Democratic presidential nomination?",
      "probability": 0.0225,
      "region": "unspecified"
    },
    {
      "id": "mkt_559653",
      "title": "Will Alexandria Ocasio-Cortez win the 2028 Democratic presidential nomination?",
      "probability": 0.0055,
      "region": "unspecified"
    },
    {
      "id": "mkt_559654",
      "title": "Will Pete Buttigieg win the 2028 Democratic presidential nomination?",
      "probability": 0.0905,
      "region": "unspecified"
    },
    {
      "id": "mkt_559652",
      "title": "Will Gavin Newsom win the 2028 Democratic presidential nomination?",
      "probability": 0.1265,
      "region": "unspecified"
    },
    {
      "id": "mkt_560317",
      "title": "Putin out as President of Russia by December 31, 2026?",
      "probability": 0.0045,
      "region": "unspecified"
    },
    {
      "id": "mkt_559651",
      "title": "Xi Jinping out before 2027?",
      "probability": 0.0035,
      "region": "unspecified"
    }
  ]
}
```

## 4. GetSimulationOutcome

Before, branch snapshots: `sim_1; empty`
After, 12 Dec snapshots: `sim_1`

Request:

```json
{}
```

Status: `implemented`

Headline: `sim_1`

Returned body:

```json
{
  "found": true,
  "runId": "sim_1",
  "processing": false,
  "note": "Seeded Bernoulli draws. Not a WorldMonitor simulation.",
  "generatedAt": "2026-12-12T05:23:26Z",
  "schemaVersion": "local-sim-1",
  "completionStatus": "done",
  "theaterCount": 1,
  "eligibleTheaterCount": 1,
  "failedTheaterCount": 0,
  "allTheatersFailed": false,
  "theaterSummariesJson": "[{\"id\": \"mkt_561265\", \"title\": \"Will Jalen Brunson win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561264\", \"title\": \"Will Pete Hegseth win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561263\", \"title\": \"Will Eric Trump win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561261\", \"title\": \"Will Jon Ossoff win the 2028 US Presidential Election?\", \"mean\": 0.17, \"draws\": 200}, {\"id\": \"mkt_561262\", \"title\": \"Will James Talarico win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561260\", \"title\": \"Will Thomas Massie win the 2028 US Presidential Election?\", \"mean\": 0.015, \"draws\": 200}, {\"id\": \"mkt_561258\", \"title\": \"Will Jamie Dimon win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561259\", \"title\": \"Will Ro Khanna win the 2028 US Presidential Election?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_561256\", \"title\": \"Will Zohran Mamdani win the 2028 US Presidential Election?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_561254\", \"title\": \"Will Kim Kardashian win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561255\", \"title\": \"Will Ivanka Trump win the 2028 US Presidential Election?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_561257\", \"title\": \"Will Michelle Obama win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561252\", \"title\": \"Will Dwayne 'The Rock' Johnson win the 2028 US Presidential Election?\", \"mean\": 0.015, \"draws\": 200}, {\"id\": \"mkt_561253\", \"title\": \"Will Tucker Carlson win the 2028 US Presidential Election?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_561251\", \"title\": \"Will LeBron James win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561250\", \"title\": \"Will Elon Musk win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561248\", \"title\": \"Will Vivek Ramaswamy win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561249\", \"title\": \"Will Greg Abbott win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561246\", \"title\": \"Will Ron DeSantis win the 2028 US Presidential Election?\", \"mean\": 0.045, \"draws\": 200}, {\"id\": \"mkt_561247\", \"title\": \"Will Tim Walz win the 2028 US Presidential Election?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_561245\", \"title\": \"Will Nikki Haley win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561244\", \"title\": \"Will Donald Trump Jr. win the 2028 US Presidential Election?\", \"mean\": 0.015, \"draws\": 200}, {\"id\": \"mkt_561243\", \"title\": \"Will Donald Trump win the 2028 US Presidential Election?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_561242\", \"title\": \"Will Tulsi Gabbard win the 2028 US Presidential Election?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_561241\", \"title\": \"Will JB Pritzker win the 2028 US Presidential Election?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_561240\", \"title\": \"Will Stephen Smith win the 2028 US Presidential Election?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_561239\", \"title\": \"Will Kamala Harris win the 2028 US Presidential Election?\", \"mean\": 0.05, \"draws\": 200}, {\"id\": \"mkt_561238\", \"title\": \"Will Glenn Youngkin win the 2028 US Presidential Election?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_561237\", \"title\": \"Will Andy Beshear win the 2028 US Presidential Election?\", \"mean\": 0.02, \"draws\": 200}, {\"id\": \"mkt_561236\", \"title\": \"Will Gretchen Whitmer win the 2028 US Presidential Election?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_561235\", \"title\": \"Will Wes Moore win the 2028 US Presidential Election?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_561234\", \"title\": \"Will Marco Rubio win the 2028 US Presidential Election?\", \"mean\": 0.115, \"draws\": 200}, {\"id\": \"mkt_561233\", \"title\": \"Will Josh Shapiro win the 2028 US Presidential Election?\", \"mean\": 0.045, \"draws\": 200}, {\"id\": \"mkt_561232\", \"title\": \"Will Pete Buttigieg win the 2028 US Presidential Election?\", \"mean\": 0.075, \"draws\": 200}, {\"id\": \"mkt_561230\", \"title\": \"Will Gavin Newsom win the 2028 US Presidential Election?\", \"mean\": 0.055, \"draws\": 200}, {\"id\": \"mkt_561231\", \"title\": \"Will Alexandria Ocasio-Cortez win the 2028 US Presidential Election?\", \"mean\": 0.015, \"draws\": 200}, {\"id\": \"mkt_561229\", \"title\": \"Will JD Vance win the 2028 US Presidential Election?\", \"mean\": 0.11, \"draws\": 200}, {\"id\": \"mkt_559712\", \"title\": \"Will Annie Andrews win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559711\", \"title\": \"Will Hasan Piker win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559709\", \"title\": \"Will Rob Sand win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559710\", \"title\": \"Will Sara Nelson win the 2028 Democratic presidential nomination?\", \"mean\": 0.015, \"draws\": 200}, {\"id\": \"mkt_559708\", \"title\": \"Will Shawn Fain win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559707\", \"title\": \"Will Scott Colom win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559705\", \"title\": \"Will Adam Hamilton win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559706\", \"title\": \"Will Abdul El-Sayed win the 2028 Democratic presidential nomination?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_559704\", \"title\": \"Will Mitch Landrieu win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559703\", \"title\": \"Will Chris Van Hollen win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559701\", \"title\": \"Will Josh Stein win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559700\", \"title\": \"Will Adam Schiff win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559702\", \"title\": \"Will Alex Padilla win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559699\", \"title\": \"Will Elissa Slotkin win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559698\", \"title\": \"Will Hakeem Jeffries win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559696\", \"title\": \"Will Graham Platner win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559697\", \"title\": \"Will Abigail Spanberger win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559694\", \"title\": \"Will Ro Khanna win the 2028 Democratic presidential nomination?\", \"mean\": 0.035, \"draws\": 200}, {\"id\": \"mkt_559695\", \"title\": \"Will James Talarico win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559692\", \"title\": \"Will Jasmine Crockett win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559693\", \"title\": \"Will Ruben Gallego win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559690\", \"title\": \"Will Kim Kardashian win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559691\", \"title\": \"Will Chris Murphy win the 2028 Democratic presidential nomination?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_559689\", \"title\": \"Will Beto O\\u2019Rourke win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559688\", \"title\": \"Will Andrew Yang win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559686\", \"title\": \"Will Dwayne 'The Rock' Johnson win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559687\", \"title\": \"Will Oprah Winfrey win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559684\", \"title\": \"Will Chelsea Clinton win the 2028 Democratic presidential nomination?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_559685\", \"title\": \"Will MrBeast win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559683\", \"title\": \"Will George Clooney win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559682\", \"title\": \"Will Hunter Biden win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559680\", \"title\": \"Will Phil Murphy win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559681\", \"title\": \"Will LeBron James win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559679\", \"title\": \"Will Bernie Sanders win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559678\", \"title\": \"Will Liz Cheney win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559676\", \"title\": \"Will Barack Obama win the 2028 Democratic presidential nomination?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_559677\", \"title\": \"Will Hillary Clinton win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559674\", \"title\": \"Will Jared Polis win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559675\", \"title\": \"Will Jon Stewart win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559673\", \"title\": \"Will John Fetterman win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559672\", \"title\": \"Will Roy Cooper win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559671\", \"title\": \"Will Zohran Mamdani win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559670\", \"title\": \"Will Gina Raimondo win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559669\", \"title\": \"Will Rahm Emanuel win the 2028 Democratic presidential nomination?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_559666\", \"title\": \"Will Tim Walz win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559668\", \"title\": \"Will Mark Kelly win the 2028 Democratic presidential nomination?\", \"mean\": 0.025, \"draws\": 200}, {\"id\": \"mkt_559667\", \"title\": \"Will Michelle Obama win the 2028 Democratic presidential nomination?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_559664\", \"title\": \"Will Raphael Warnock win the 2028 Democratic presidential nomination?\", \"mean\": 0.045, \"draws\": 200}, {\"id\": \"mkt_559665\", \"title\": \"Will Cory Booker win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559663\", \"title\": \"Will J.B. Pritzker win the 2028 Democratic presidential nomination?\", \"mean\": 0.045, \"draws\": 200}, {\"id\": \"mkt_559662\", \"title\": \"Will Mark Cuban win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559661\", \"title\": \"Will Jon Ossoff win the 2028 Democratic presidential nomination?\", \"mean\": 0.24, \"draws\": 200}, {\"id\": \"mkt_559659\", \"title\": \"Will Gretchen Whitmer win the 2028 Democratic presidential nomination?\", \"mean\": 0.005, \"draws\": 200}, {\"id\": \"mkt_559660\", \"title\": \"Will Andy Beshear win the 2028 Democratic presidential nomination?\", \"mean\": 0.02, \"draws\": 200}, {\"id\": \"mkt_559658\", \"title\": \"Will Kamala Harris win the 2028 Democratic presidential nomination?\", \"mean\": 0.07, \"draws\": 200}, {\"id\": \"mkt_559657\", \"title\": \"Will Stephen A. Smith win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559655\", \"title\": \"Will Josh Shapiro win the 2028 Democratic presidential nomination?\", \"mean\": 0.05, \"draws\": 200}, {\"id\": \"mkt_559656\", \"title\": \"Will Wes Moore win the 2028 Democratic presidential nomination?\", \"mean\": 0.025, \"draws\": 200}, {\"id\": \"mkt_559653\", \"title\": \"Will Alexandria Ocasio-Cortez win the 2028 Democratic presidential nomination?\", \"mean\": 0.0, \"draws\": 200}, {\"id\": \"mkt_559654\", \"title\": \"Will Pete Buttigieg win the 2028 Democratic presidential nomination?\", \"mean\": 0.09, \"draws\": 200}, {\"id\": \"mkt_559652\", \"title\": \"Will Gavin Newsom win the 2028 Democratic presidential nomination?\", \"mean\": 0.15, \"draws\": 200}, {\"id\": \"mkt_560317\", \"title\": \"Putin out as President of Russia by December 31, 2026?\", \"mean\": 0.01, \"draws\": 200}, {\"id\": \"mkt_559651\", \"title\": \"Xi Jinping out before 2027?\", \"mean\": 0.0, \"draws\": 200}]",
  "error": ""
}
```

## 5. GetTemporalBaseline

Before, branch snapshots: `learning; gps_bad_aircraft current 714, 5 earlier days (need 8)`
After, 12 Dec snapshots: `z=1.214`

Request:

```json
{
  "type": "gps_bad_aircraft"
}
```

Status: `implemented`

Headline: `z=1.214`

Returned body:

```json
{
  "anomaly": false,
  "baseline": 428.758,
  "error": "",
  "learning": false,
  "sampleCount": 1758,
  "samplesNeeded": 8,
  "z": 1.214,
  "current": 648.0
}
```

## 6. ListTemporalAnomalies

Before, branch snapshots: `0 anomalies; gdelt_articles 0 earlier, earthquakes 0 earlier, military_flights 0 earlier, gps_bad_aircraft 5 earlier`
After, 12 Dec snapshots: `0 anomalies; gdelt_articles 0 earlier, earthquakes 0 earlier, military_flights 0 earlier, gps_bad_aircraft 1758 earlier`

Request:

```json
{}
```

Status: `implemented`

Headline: `0 anomalies; gdelt_articles 0 earlier, earthquakes 0 earlier, military_flights 0 earlier, gps_bad_aircraft 1758 earlier`

Returned body:

```json
{
  "anomalies": [],
  "computedAt": "2026-12-12T05:23:26Z",
  "trackedTypes": [
    "gdelt_articles",
    "earthquakes",
    "military_flights",
    "gps_bad_aircraft"
  ]
}
```

## 7. ListEnergyDisruptions

Before, branch snapshots: `0 drops; panama 1 day, suez 1 day`
After, 12 Dec snapshots: `0 drops; bab 22 days, cape 22 days, gibraltar 22 days, hormuz 22 days, malacca 22 days, panama 22 days, suez 22 days, taiwan 22 days, turkish 22 days`

Request:

```json
{}
```

Status: `implemented`

Headline: `0 drops; bab 22 days, cape 22 days, gibraltar 22 days, hormuz 22 days, malacca 22 days, panama 22 days, suez 22 days, taiwan 22 days, turkish 22 days`

Returned body:

```json
{
  "classifierVersion": "local-portwatch-drop-1",
  "events": [],
  "fetchedAt": "2026-12-12T05:23:26Z",
  "upstreamUnavailable": false
}
```

## Operations that remain empty or are missing a different input

The handler ran. The product it is built to return is still absent, because the stored snapshots do not contain the series that product needs. Nothing was invented to fill it.

## 8. GetBlocScorecard

Before, branch snapshots: `no scores emitted`
After, 12 Dec snapshots: `no scores emitted`

Request:

```json
{
  "preset": "east-asia-sample"
}
```

Status: `implemented`

Headline: `no scores emitted`

Returned body:

```json
{
  "scorecard": {
    "preset": "east-asia-sample",
    "members": [],
    "excluded": [
      "CN",
      "JP",
      "KR",
      "TW"
    ]
  },
  "unavailable": true,
  "unavailableReason": "no member had a stored pillar series"
}
```

## 9. GetFiveFactorScorecard

Before, branch snapshots: `no scores emitted`
After, 12 Dec snapshots: `no scores emitted`

Request:

```json
{
  "countryCode": "US"
}
```

Status: `implemented`

Headline: `no scores emitted`

Returned body:

```json
{
  "scorecard": {
    "countryCode": "US",
    "country": "United States",
    "pillars": [
      {
        "factor": "food",
        "score": null,
        "input": null,
        "coverage": false
      },
      {
        "factor": "energy",
        "score": null,
        "input": null,
        "coverage": false
      },
      {
        "factor": "demographics",
        "score": null,
        "input": null,
        "coverage": false
      },
      {
        "factor": "technology",
        "score": null,
        "input": null,
        "coverage": false
      },
      {
        "factor": "defense",
        "score": null,
        "input": null,
        "coverage": false
      }
    ],
    "methodologyVersion": "local-five-factor-1"
  },
  "unavailable": true,
  "unavailableReason": "no pillar series stored for this country"
}
```

## 10. ListFiveFactorScorecards

Before, branch snapshots: `no scores emitted`
After, 12 Dec snapshots: `no scores emitted`

Request:

```json
{}
```

Status: `implemented`

Headline: `no scores emitted`

Returned body:

```json
{
  "scorecards": [
    {
      "countryCode": "AE",
      "country": "United Arab Emirates",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "AU",
      "country": "Australia",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "BR",
      "country": "Brazil",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "CN",
      "country": "China",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "DE",
      "country": "Germany",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "EG",
      "country": "Egypt",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "ES",
      "country": "Spain",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "FR",
      "country": "France",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "GB",
      "country": "United Kingdom",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "GR",
      "country": "Greece",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "ID",
      "country": "Indonesia",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "IN",
      "country": "India",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "IQ",
      "country": "Iraq",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "IT",
      "country": "Italy",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "JP",
      "country": "Japan",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "KR",
      "country": "South Korea",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "MY",
      "country": "Malaysia",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "NL",
      "country": "Netherlands",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "PH",
      "country": "Philippines",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "PL",
      "country": "Poland",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "QA",
      "country": "Qatar",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "SA",
      "country": "Saudi Arabia",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "SG",
      "country": "Singapore",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "TH",
      "country": "Thailand",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "TR",
      "country": "Turkey",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "TW",
      "country": "Taiwan",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "US",
      "country": "United States",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "VN",
      "country": "Vietnam",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    },
    {
      "countryCode": "ZA",
      "country": "South Africa",
      "pillars": [
        {
          "factor": "food",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "energy",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "demographics",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "technology",
          "score": null,
          "input": null,
          "coverage": false
        },
        {
          "factor": "defense",
          "score": null,
          "input": null,
          "coverage": false
        }
      ],
      "methodologyVersion": "local-five-factor-1"
    }
  ],
  "computedAt": "2026-12-12T05:23:26Z",
  "methodologyVersion": "local-five-factor-1",
  "unavailable": true,
  "unavailableReason": "no pillar:<factor> observations are stored for these countries"
}
```

## 11. GetChinaActivityNowcast

Before, branch snapshots: `official_missing; stored headline count 0 is not an index`
After, 12 Dec snapshots: `official_missing; stored headline count 0 is not an index`

Request:

```json
{}
```

Status: `implemented`

Headline: `official_missing; stored headline count 0 is not an index`

Returned body:

```json
{
  "comparisonState": "official_missing",
  "generatedAt": "2026-12-12T05:23:26Z",
  "methodVersion": "local-china-nowcast-1",
  "payloadJson": "{\"official\": null, \"proxyIndexes\": [], \"headlineCount\": {\"date\": \"2026-12-12\", \"value\": 0.0}, \"gap\": null, \"excludedFuturePoints\": true}",
  "upstreamUnavailable": true
}
```

## 12. GetForecastScorecard

Before, branch snapshots: `no resolved forecasts; 0 stored probabilities`
After, 12 Dec snapshots: `no resolved forecasts; 100 stored probabilities`

Request:

```json
{}
```

Status: `implemented`

Headline: `no resolved forecasts; 100 stored probabilities`

Returned body:

```json
{
  "generatedAt": "2026-12-12T05:23:26Z",
  "schemaVersion": "local-scorecard-1",
  "degraded": false,
  "stale": false,
  "error": "",
  "overall": null,
  "totals": {
    "stored": 100,
    "resolved": 0
  },
  "methodology": "brier = mean((probability - outcome)^2)",
  "byDomain": [],
  "byGenerationOrigin": [],
  "calibration": null,
  "familyOutcomes": [],
  "funnel": null,
  "marketAlerts": [],
  "publishedByDomain": [],
  "receipts": [],
  "rollingWindowDays": null,
  "skill": null,
  "uncertainty": null,
  "underAudit": false,
  "vsMarketSkill": null
}
```

## 13. GetPhysicalDivergenceIndex

Before, branch snapshots: `not scored; 0 stored premiums; the SGE page is HTML`
After, 12 Dec snapshots: `not scored; 0 stored premiums; the SGE page is HTML`

Request:

```json
{
  "metals": [
    "gold"
  ]
}
```

Status: `implemented`

Headline: `not scored; 0 stored premiums; the SGE page is HTML`

Returned body:

```json
{
  "composite": {
    "index": null,
    "methodologyVersion": "local-physical-1",
    "state": "insufficient_observations",
    "reason": "no metal had five prior premium observations",
    "weights": {
      "gold": 1.0
    }
  },
  "evaluatedAt": "2026-12-12T05:23:26Z",
  "methodologyVersion": "local-physical-1",
  "readings": [
    {
      "metal": "gold",
      "premium": null,
      "historyPoints": 0,
      "robustZ": null,
      "index": null,
      "methodologyVersion": "local-physical-1",
      "reason": "need at least 5 prior premium observations",
      "provenance": "warehouse premiums table"
    }
  ]
}
```

## 14. GetCountryImageryEvidence

Before, branch snapshots: `no sites; centroid redacted`
After, 12 Dec snapshots: `no sites; centroid redacted`

Request:

```json
{
  "country_code": "US"
}
```

Status: `implemented`

Headline: `no sites; centroid redacted`

Returned body:

```json
{
  "countryCode": "US",
  "asOf": "2026-12-12T05:23:26Z",
  "siteCount": 0,
  "confirmedFlagCount": 0,
  "sites": [],
  "stale": true
}
```

## 15. GetWatchedSiteImagery

Before, branch snapshots: `no scene; no site registry`
After, 12 Dec snapshots: `no scene; no site registry`

Request:

```json
{}
```

Status: `implemented`

Headline: `no scene; no site registry`

Returned body:

```json
{
  "siteId": "",
  "name": "",
  "lat": null,
  "lon": null,
  "latestImage": null,
  "nextPass": null,
  "waterExtent": null,
  "waterExtentUnavailable": true,
  "evaluatedAt": "2026-12-12T05:23:26Z",
  "stale": true
}
```

## 16. GetStockAnalysisHistory

Before, branch snapshots: `0 stored analyses`
After, 12 Dec snapshots: `0 stored analyses`

Request:

```json
{}
```

Status: `implemented`

Headline: `0 stored analyses`

Returned body:

```json
{
  "items": []
}
```

## 17. ListStoredStockBacktests

Before, branch snapshots: `0 stored backtests`
After, 12 Dec snapshots: `0 stored backtests`

Request:

```json
{}
```

Status: `implemented`

Headline: `0 stored backtests`

Returned body:

```json
{
  "items": []
}
```

## 18. GetSummarizeArticleCache

Before, branch snapshots: `not found`
After, 12 Dec snapshots: `not found`

Request:

```json
{}
```

Status: `implemented`

Headline: `not found`

Returned body:

```json
{
  "status": "not_found",
  "summary": null,
  "provider": null,
  "model": null,
  "fallback": false,
  "tokens": null,
  "error": null,
  "errorType": null,
  "statusDetail": "no stored summary for that cache key"
}
```
