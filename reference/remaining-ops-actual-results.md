# Actual results returned by the 60 operations

These are the local collector's own returns after it read the stored 12 December 2026 snapshots. They are not WorldMonitor products, and they are not a claim that the collector matches WorldMonitor.

Branch `cursor/local-product-analogues-565e`, commit `8826906aed62608ceadbbe58b7768048feeeaefa`. Context time `2026-12-12T05:23:26Z`. Snapshot source: the uploaded archive `full-retest-20261212-snapshots.tar.gz`, 117 JSON files, byte-identical to the 117 loose JSON files uploaded with it. Those files were unpacked to a temporary directory and ingested into a temporary warehouse. The lasting `data/products.sqlite` did not exist before the run and does not exist after it. Outbound network was blocked. No attempt was recorded. WorldMonitor was not called. No API key and no AI key was set. The AI provider was left empty, so chat reports `AI provider is not set` and embeddings report `embedding provider is not set`.

Each operation was called directly, with the request the products command would normally supply. An `--only` run would have replaced that request with `{}`, so these calls did not go through `--only`. `RunScenario` was called before `GetScenarioStatus` on the same temporary warehouse. An empty `GetScenarioStatus` request means the latest stored job, which was `job_1`. No operation was empty only because it received no request arguments, so none was called a second time.

The handler registry has 88 operations. The 28 names excluded by the earlier tests are all present, and these 60 are exactly the rest. There is no extra analogue and no missing name.

Status `implemented` is the handler's status code. `implemented_as_proxy` means the handler ran a local stand-in. `needs_ai_config` means the handler ran and stopped because no AI provider is configured. `needs_data_key` means it ran and stopped because a data key or a stored series is missing. `not_meaningfully_implementable` means the handler refused the operation. Any of those codes can sit on an empty body, a zero, a refusal, or a computed figure. The code is not a successful WorldMonitor product.

# Implemented

## 1. ExecuteBatch

Request:

```json
{
  "operations": [
    {
      "operationId": "GetWingbitsStatus"
    },
    {
      "operationId": "GetEconomicStress"
    },
    {
      "operationId": "ListMonitoredCompanies"
    },
    {
      "operationId": "GetGivingSummary"
    },
    {
      "operationId": "ListXFeed"
    }
  ]
}
```

Status: `implemented`

Phrase: `implemented`

Headline: `5 succeeded, 0 failed`

Returned body:

```json
{
  "failed": 0,
  "succeeded": 5,
  "results": [
    {
      "operationId": "GetWingbitsStatus",
      "ok": true,
      "reportStatus": "implemented",
      "body": {
        "configured": false
      }
    },
    {
      "operationId": "GetEconomicStress",
      "ok": true,
      "reportStatus": "implemented but needs a data key",
      "body": {
        "components": [
          {
            "id": "STLFSI4",
            "label": "St. Louis Fed Financial Stress Index",
            "rawValue": null,
            "score": null,
            "weight": 0.1667,
            "missing": true,
            "map": "score = clip(50 + 25 * value, 0, 100). Zero maps to 50."
          },
          {
            "id": "VIXCLS",
            "label": "CBOE VIX",
            "rawValue": null,
            "score": null,
            "weight": 0.1667,
            "missing": true,
            "map": "score = clip((value - 12) / 28 * 100, 0, 100). 12 maps to 0 and 40 maps to 100."
          },
          {
            "id": "BAMLH0A0HYM2",
            "label": "ICE BofA US high-yield OAS (percent)",
            "rawValue": null,
            "score": null,
            "weight": 0.1667,
            "missing": true,
            "map": "score = clip(value / 8 * 100, 0, 100)."
          },
          {
            "id": "BAMLC0A0CM",
            "label": "ICE BofA US corporate OAS (percent)",
            "rawValue": null,
            "score": null,
            "weight": 0.1667,
            "missing": true,
            "map": "score = clip(value / 3 * 100, 0, 100)."
          },
          {
            "id": "T10Y2Y",
            "label": "10-year minus 2-year Treasury spread",
            "rawValue": null,
            "score": null,
            "weight": 0.1667,
            "missing": true,
            "map": "score = clip((1.5 - value) / 3 * 100, 0, 100). A negative spread raises the score."
          },
          {
            "id": "UNRATE",
            "label": "US unemployment rate",
            "rawValue": null,
            "score": null,
            "weight": 0.1667,
            "missing": true,
            "map": "score = clip((value - 3.5) / 6.5 * 100, 0, 100)."
          }
        ],
        "compositeScore": null,
        "label": "",
        "seededAt": "2026-12-12T05:23:26Z",
        "unavailable": true
      }
    },
    {
      "operationId": "ListMonitoredCompanies",
      "ok": true,
      "reportStatus": "implemented",
      "body": {
        "companies": [],
        "nextCursor": "",
        "snapshot": {
          "generation": "0"
        }
      }
    },
    {
      "operationId": "GetGivingSummary",
      "ok": true,
      "reportStatus": "not meaningfully implementable",
      "body": {
        "dataAvailable": false,
        "fetchedAt": "0",
        "summary": null
      }
    },
    {
      "operationId": "ListXFeed",
      "ok": true,
      "reportStatus": "not meaningfully implementable",
      "body": {
        "count": 0,
        "enabled": false,
        "error": "X is not scraped and the paid X API is not called.",
        "posts": []
      }
    }
  ]
}
```

## 2. GetBootstrapData

Request:

```json
{
  "tier": "fast"
}
```

Status: `implemented`

Phrase: `implemented`

Headline: `20 keys, 0 missing`

Returned body:

```json
{
  "data": {
    "GetAircraftDetails": "{\"status\": \"fetch_failed\", \"retrievedAt\": \"2026-12-11T23:45:07Z\", \"contentKind\": \"\"}",
    "GetAircraftDetailsBatch": "{\"status\": \"fetch_failed\", \"retrievedAt\": \"2026-12-11T23:45:07Z\", \"contentKind\": \"\"}",
    "GetAirportOpsSummary": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:17Z\", \"contentKind\": \"dataset\"}",
    "GetBilateralTariff": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-12T02:47:23Z\", \"contentKind\": \"dataset\"}",
    "GetBisCredit": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:30Z\", \"contentKind\": \"dataset\"}",
    "GetBisExchangeRates": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:31Z\", \"contentKind\": \"dataset\"}",
    "GetBisPolicyRates": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:33Z\", \"contentKind\": \"dataset\"}",
    "GetCableHealth": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:43:43Z\", \"contentKind\": \"dataset\"}",
    "GetCapitalFlows": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:50Z\", \"contentKind\": \"metadata\"}",
    "GetCarrierOps": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:24Z\", \"contentKind\": \"official_page\"}",
    "GetChinaMacroSnapshot": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:53Z\", \"contentKind\": \"official_page\"}",
    "GetChokepointHistory": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-12T02:46:38Z\", \"contentKind\": \"dataset\"}",
    "GetChokepointStatus": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-12T02:46:38Z\", \"contentKind\": \"dataset\"}",
    "GetCo2Monitoring": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:18Z\", \"contentKind\": \"dataset\"}",
    "GetCompanyEnrichment": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:42:55Z\", \"contentKind\": \"dataset\"}",
    "GetConsumerPriceBasketSeries": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:26Z\", \"contentKind\": \"dataset\"}",
    "GetConsumerPriceOverview": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:40:26Z\", \"contentKind\": \"dataset\"}",
    "GetCotPositioning": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:43:54Z\", \"contentKind\": \"dataset\"}",
    "GetCountryFacts": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:43:05Z\", \"contentKind\": \"dataset\"}",
    "GetCountryPortActivity": "{\"status\": \"fetched\", \"retrievedAt\": \"2026-12-11T23:43:09Z\", \"contentKind\": \"dataset\"}"
  },
  "missing": []
}
```

## 3. GetChinaCorridorControlTowers

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `Strait of Malacca 69 on 2026-12-06; Taiwan Strait 48 on 2026-12-06; Suez Canal 17 on 2026-12-06; Strait of Hormuz 1 on 2026-12-06`

Returned body:

```json
{
  "generatedAt": "2026-12-12T05:23:26Z",
  "payloadJson": "{\"corridors\": [{\"id\": \"malacca\", \"label\": \"Strait of Malacca\", \"latestTankerCount\": 69.0, \"latestDate\": \"2026-12-06\", \"provenance\": \"GetChokepointStatus preview\", \"unavailable\": false}, {\"id\": \"taiwan\", \"label\": \"Taiwan Strait\", \"latestTankerCount\": 48.0, \"latestDate\": \"2026-12-06\", \"provenance\": \"GetChokepointStatus preview\", \"unavailable\": false}, {\"id\": \"suez\", \"label\": \"Suez Canal\", \"latestTankerCount\": 17.0, \"latestDate\": \"2026-12-06\", \"provenance\": \"GetChokepointStatus preview\", \"unavailable\": false}, {\"id\": \"hormuz\", \"label\": \"Strait of Hormuz\", \"latestTankerCount\": 1.0, \"latestDate\": \"2026-12-06\", \"provenance\": \"GetChokepointStatus preview\", \"unavailable\": false}], \"note\": \"No single risk score is emitted.\"}",
  "upstreamUnavailable": false
}
```

## 4. GetChinaDecisionSignals

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 headlines, 1 markets`

Returned body:

```json
{
  "generatedAt": "2026-12-12T05:23:26Z",
  "payloadJson": "{\"domains\": {\"predictionMarkets\": {\"items\": [{\"title\": \"Xi Jinping out before 2027?\", \"source\": \"polymarket_markets\", \"url\": \"xi-jinping-out-before-2027\", \"domain\": \"market\"}], \"provenance\": \"ListPredictionMarkets snapshot\"}, \"headlines\": {\"items\": [], \"provenance\": \"stored news snapshots\"}, \"chokepoints\": {\"note\": \"See GetChinaCorridorControlTowers for counts. This payload does not add a second score.\"}}}",
  "upstreamUnavailable": false
}
```

## 5. GetCompanyMonitoringStatus

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 companies, limit 100`

Returned body:

```json
{
  "accessState": "local",
  "companyCount": 0,
  "companyLimit": 100,
  "featureFlags": {
    "localStore": true,
    "worldmonitorAccount": false,
    "upstreamDisabled": true
  },
  "snapshotGeneration": "0"
}
```

## 6. GetCountryCoverage

Request:

```json
{
  "country_code": "VN"
}
```

Status: `implemented`

Phrase: `implemented`

Headline: `VN: 13 headlines`

Returned body:

```json
{
  "countryCode": "VN",
  "countryName": "Vietnam",
  "containment": "snapshot_sample",
  "degraded": false,
  "events": [
    {
      "label": "Hé lộ danh sách hơn 130 cổ phiếu dự kiến vào bảng chính trên sàn HoSE",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "tuoitre.vn",
      "severity": "",
      "source": "tuoitre.vn",
      "timestampMs": ""
    },
    {
      "label": "Hoàng Thùy Linh cứ thả nhạc mới là tự động thành trend , Diệu Nhi và dàn sao Việt đua nhau nhập cuộc",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "kenh14.vn",
      "severity": "",
      "source": "kenh14.vn",
      "timestampMs": ""
    },
    {
      "label": "Kiến Á chính thức bàn giao căn hộ Citigrand tại Khu đô thị Cát Lái , TP . HCM",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "thanhnien.vn",
      "severity": "",
      "source": "thanhnien.vn",
      "timestampMs": ""
    },
    {
      "label": "Asus Vivobook S16 chuyển sang Snapdragon X thời lượng pin cực hạn",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "baomoi.com",
      "severity": "",
      "source": "baomoi.com",
      "timestampMs": ""
    },
    {
      "label": "Giáo sư đến từ Hoa Kỳ  hiến kế  giúp bảo đảm an ninh nguồn nước cho Việt Nam",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "baomoi.com",
      "severity": "",
      "source": "baomoi.com",
      "timestampMs": ""
    },
    {
      "label": "Nhà khoa học hàng đầu về vật liệu rời Australia , về đại học danh tiếng Trung Quốc",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "baomoi.com",
      "severity": "",
      "source": "baomoi.com",
      "timestampMs": ""
    },
    {
      "label": "Tin tức Evelyn Wang - Hình ảnh và video clip nóng mới nhất",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "baomoi.com",
      "severity": "",
      "source": "baomoi.com",
      "timestampMs": ""
    },
    {
      "label": "Phía sau Ba Tây là câu chuyện ít ai biết : Từng muốn chấm hết , được Hàm Trần vực dậy",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "baomoi.com",
      "severity": "",
      "source": "baomoi.com",
      "timestampMs": ""
    },
    {
      "label": "Từ gia công sang thiết kế : Năng suất ngành da giày thay đổi thế nào ? ",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "vietq.vn",
      "severity": "",
      "source": "vietq.vn",
      "timestampMs": ""
    },
    {
      "label": "Phú Quốc với văn hóa biển đảo giàu bản sắc",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "baomoi.com",
      "severity": "",
      "source": "baomoi.com",
      "timestampMs": ""
    },
    {
      "label": "Cuộc đua mới trên các lòng hồ thủy điện : VinEnergo , REE và Trung Nam tung vốn tỷ đô",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "baomoi.com",
      "severity": "",
      "source": "baomoi.com",
      "timestampMs": ""
    },
    {
      "label": "Thúc đẩy và làm sâu sắc quan hệ Đối tác Chiến lược Toàn diện Việt Nam - Hoa Kỳ",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "baomoi.com",
      "severity": "",
      "source": "baomoi.com",
      "timestampMs": ""
    },
    {
      "label": "Đắt hơn sầu riêng , Trung Quốc bội thu với loại nông sản này : Dự báo đạt 110 . 000 tấn niên vụ 2026 / 27 , diện tích trồng chiếm gần 2 / 3 của thế giới",
      "lane": "news",
      "occurredAt": "2026-12-12",
      "origin": "kenh14.vn",
      "severity": "",
      "source": "kenh14.vn",
      "timestampMs": ""
    }
  ],
  "headlines": [
    {
      "title": "Hé lộ danh sách hơn 130 cổ phiếu dự kiến vào bảng chính trên sàn HoSE",
      "url": "https://tuoitre.vn/he-lo-danh-sach-hon-130-co-phieu-du-kien-vao-bang-chinh-tren-san-hose-100261206152240216.htm",
      "source": "tuoitre.vn",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Hoàng Thùy Linh cứ thả nhạc mới là tự động thành trend , Diệu Nhi và dàn sao Việt đua nhau nhập cuộc",
      "url": "https://kenh14.vn/hoang-thuy-linh-cu-tha-nhac-moi-la-tu-dong-thanh-trend-dieu-nhi-va-dan-sao-viet-dua-nhau-nhap-cuoc-215261211213123821.chn",
      "source": "kenh14.vn",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Kiến Á chính thức bàn giao căn hộ Citigrand tại Khu đô thị Cát Lái , TP . HCM",
      "url": "https://thanhnien.vn/kien-a-chinh-thuc-ban-giao-can-ho-citigrand-tai-khu-do-thi-cat-lai-tphcm-185261211172407835.htm",
      "source": "thanhnien.vn",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Asus Vivobook S16 chuyển sang Snapdragon X thời lượng pin cực hạn",
      "url": "https://baomoi.com/asus-vivobook-s16-chuyen-sang-snapdragon-x-thoi-luong-pin-cuc-han-c56736181.epi",
      "source": "baomoi.com",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Giáo sư đến từ Hoa Kỳ  hiến kế  giúp bảo đảm an ninh nguồn nước cho Việt Nam",
      "url": "https://baomoi.com/giao-su-den-tu-hoa-ky-hien-ke-giup-bao-dam-an-ninh-nguon-nuoc-cho-viet-nam-c56736233.epi",
      "source": "baomoi.com",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Nhà khoa học hàng đầu về vật liệu rời Australia , về đại học danh tiếng Trung Quốc",
      "url": "https://baomoi.com/nha-khoa-hoc-hang-dau-ve-vat-lieu-roi-australia-ve-dai-hoc-danh-tieng-trung-quoc-c56736216.epi",
      "source": "baomoi.com",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Tin tức Evelyn Wang - Hình ảnh và video clip nóng mới nhất",
      "url": "https://baomoi.com/evelyn-wang-t49981210.epi",
      "source": "baomoi.com",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Phía sau Ba Tây là câu chuyện ít ai biết : Từng muốn chấm hết , được Hàm Trần vực dậy",
      "url": "https://baomoi.com/phia-sau-ba-tay-la-cau-chuyen-it-ai-biet-tung-muon-cham-het-duoc-ham-tran-vuc-day-c56736253.epi",
      "source": "baomoi.com",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Từ gia công sang thiết kế : Năng suất ngành da giày thay đổi thế nào ? ",
      "url": "https://vietq.vn/tu-gia-cong-sang-thiet-ke-nang-suat-nganh-da-giay-thay-doi-the-nao-d245784.html",
      "source": "vietq.vn",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Phú Quốc với văn hóa biển đảo giàu bản sắc",
      "url": "https://baomoi.com/phu-quoc-voi-van-hoa-bien-dao-giau-ban-sac-c56736231.epi",
      "source": "baomoi.com",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Cuộc đua mới trên các lòng hồ thủy điện : VinEnergo , REE và Trung Nam tung vốn tỷ đô",
      "url": "https://baomoi.com/cuoc-dua-moi-tren-cac-long-ho-thuy-dien-vinenergo-ree-va-trung-nam-tung-von-ty-do-c56736207.epi",
      "source": "baomoi.com",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Thúc đẩy và làm sâu sắc quan hệ Đối tác Chiến lược Toàn diện Việt Nam - Hoa Kỳ",
      "url": "https://baomoi.com/thuc-day-va-lam-sau-sac-quan-he-doi-tac-chien-luoc-toan-dien-viet-nam-hoa-ky-c56736329.epi",
      "source": "baomoi.com",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    },
    {
      "title": "Đắt hơn sầu riêng , Trung Quốc bội thu với loại nông sản này : Dự báo đạt 110 . 000 tấn niên vụ 2026 / 27 , diện tích trồng chiếm gần 2 / 3 của thế giới",
      "url": "https://kenh14.vn/dat-hon-sau-rieng-trung-quoc-boi-thu-voi-loai-nong-san-nay-du-bao-dat-110000-tan-nien-vu-2026-27-dien-tich-trong-chiem-gan-2-3-cua-the-gioi-215261211235153617.chn",
      "source": "kenh14.vn",
      "publishedAt": "2026-12-12",
      "publishedAtMs": "",
      "threat": ""
    }
  ],
  "generatedAt": "2026-12-12T05:23:26Z",
  "sources": [
    {
      "source": "snapshots",
      "state": "truncated_sample",
      "contributed": true,
      "detail": "preview rows only",
      "fetchedAt": "2026-12-11",
      "ageSeconds": null
    }
  ],
  "windowHours": 0
}
```

## 7. GetCountryHistory

Request:

```json
{
  "country": "US"
}
```

Status: `implemented`

Phrase: `implemented`

Headline: `US 1 point, cii 100, resilience 39.48`

Returned body:

```json
{
  "country": "US",
  "points": [
    {
      "date": "2026-12-12",
      "capturedAt": "2026-12-12",
      "cii": 100.0,
      "resilience": 39.48,
      "ciiVersionBreak": "local-cii-1",
      "resilienceVersionBreak": "local-resilience-1",
      "keySignals": {
        "mentions": 25,
        "ciiRule": "12 points per matching stored event, capped at 100"
      },
      "topEvents": []
    }
  ],
  "fetchedAt": "2026-12-12T05:23:26Z",
  "requestedDays": null,
  "returnedDays": 1,
  "effectiveDays": 1,
  "allowedDays": 1,
  "stale": false,
  "upstreamUnavailable": false
}
```

## 8. GetCountrySignalObservations

Request:

```json
{
  "country_code": "VN",
  "family": "news"
}
```

Status: `implemented`

Phrase: `implemented`

Headline: `news: 4`

Returned body:

```json
{
  "countryCode": "VN",
  "family": "news",
  "flightPage": null,
  "outcomeJson": "{\"records\": [{\"id\": \"775\", \"domain\": \"news\", \"country\": \"VN\", \"category\": \"news\", \"title\": \"H\\u00e9 l\\u1ed9 danh s\\u00e1ch h\\u01a1n 130 c\\u1ed5 phi\\u1ebfu d\\u1ef1 ki\\u1ebfn v\\u00e0o b\\u1ea3ng ch\\u00ednh tr\\u00ean s\\u00e0n HoSE\", \"summary\": \"Vietnam\", \"sourceUrl\": \"https://tuoitre.vn/he-lo-danh-sach-hon-130-co-phieu-du-kien-vao-bang-chinh-tren-san-hose-100261206152240216.htm\", \"occurredAt\": \"2026-12-12\", \"ingestedAt\": \"2026-12-12\", \"resource\": \"tuoitre.vn\", \"score\": null}, {\"id\": \"752\", \"domain\": \"news\", \"country\": \"VN\", \"category\": \"news\", \"title\": \"Ho\\u00e0ng Th\\u00f9y Linh c\\u1ee9 th\\u1ea3 nh\\u1ea1c m\\u1edbi l\\u00e0 t\\u1ef1 \\u0111\\u1ed9ng th\\u00e0nh trend , Di\\u1ec7u Nhi v\\u00e0 d\\u00e0n sao Vi\\u1ec7t \\u0111ua nhau nh\\u1eadp cu\\u1ed9c\", \"summary\": \"Vietnam\", \"sourceUrl\": \"https://kenh14.vn/hoang-thuy-linh-cu-tha-nhac-moi-la-tu-dong-thanh-trend-dieu-nhi-va-dan-sao-viet-dua-nhau-nhap-cuoc-215261211213123821.chn\", \"occurredAt\": \"2026-12-12\", \"ingestedAt\": \"2026-12-12\", \"resource\": \"kenh14.vn\", \"score\": null}, {\"id\": \"743\", \"domain\": \"news\", \"country\": \"VN\", \"category\": \"news\", \"title\": \"Ki\\u1ebfn \\u00c1 ch\\u00ednh th\\u1ee9c b\\u00e0n giao c\\u0103n h\\u1ed9 Citigrand t\\u1ea1i Khu \\u0111\\u00f4 th\\u1ecb C\\u00e1t L\\u00e1i , TP . HCM\", \"summary\": \"Vietnam\", \"sourceUrl\": \"https://thanhnien.vn/kien-a-chinh-thuc-ban-giao-can-ho-citigrand-tai-khu-do-thi-cat-lai-tphcm-185261211172407835.htm\", \"occurredAt\": \"2026-12-12\", \"ingestedAt\": \"2026-12-12\", \"resource\": \"thanhnien.vn\", \"score\": null}, {\"id\": \"719\", \"domain\": \"news\", \"country\": \"VN\", \"category\": \"news\", \"title\": \"Asus Vivobook S16 chuy\\u1ec3n sang Snapdragon X th\\u1eddi l\\u01b0\\u1ee3ng pin c\\u1ef1c h\\u1ea1n\", \"summary\": \"Vietnam\", \"sourceUrl\": \"https://baomoi.com/asus-vivobook-s16-chuyen-sang-snapdragon-x-thoi-luong-pin-cuc-han-c56736181.epi\", \"occurredAt\": \"2026-12-12\", \"ingestedAt\": \"2026-12-12\", \"resource\": \"baomoi.com\", \"score\": null}], \"coverageClock\": \"2026-12-11\"}",
  "windowIndex": null
}
```

## 9. GetIntelTimeline

Request:

```json
{
  "limit": 20
}
```

Status: `implemented`

Phrase: `implemented`

Headline: `20 records`

Returned body:

```json
{
  "records": [
    {
      "id": "278",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Jalen Brunson win the 2028 US Presidential Election?",
      "summary": "probability=0.0005",
      "sourceUrl": "will-jalen-brunson-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "277",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Pete Hegseth win the 2028 US Presidential Election?",
      "summary": "probability=0.0005",
      "sourceUrl": "will-pete-hegseth-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "276",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Eric Trump win the 2028 US Presidential Election?",
      "summary": "probability=0.0005",
      "sourceUrl": "will-eric-trump-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "275",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will James Talarico win the 2028 US Presidential Election?",
      "summary": "probability=0.0095",
      "sourceUrl": "will-james-talarico-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "274",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Jon Ossoff win the 2028 US Presidential Election?",
      "summary": "probability=0.178",
      "sourceUrl": "will-jon-ossoff-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "273",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Thomas Massie win the 2028 US Presidential Election?",
      "summary": "probability=0.0135",
      "sourceUrl": "will-thomas-massie-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "272",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Ro Khanna win the 2028 US Presidential Election?",
      "summary": "probability=0.014",
      "sourceUrl": "will-ro-khanna-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "271",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Jamie Dimon win the 2028 US Presidential Election?",
      "summary": "probability=0.0025",
      "sourceUrl": "will-jamie-dimon-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "270",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Michelle Obama win the 2028 US Presidential Election?",
      "summary": "probability=0.0055",
      "sourceUrl": "will-michelle-obama-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "269",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Zohran Mamdani win the 2028 US Presidential Election?",
      "summary": "probability=0.0015",
      "sourceUrl": "will-zohran-mamdani-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "268",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Ivanka Trump win the 2028 US Presidential Election?",
      "summary": "probability=0.0065",
      "sourceUrl": "will-ivanka-trump-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "267",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Kim Kardashian win the 2028 US Presidential Election?",
      "summary": "probability=0.0005",
      "sourceUrl": "will-kim-kardashian-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "266",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Tucker Carlson win the 2028 US Presidential Election?",
      "summary": "probability=0.0155",
      "sourceUrl": "will-tucker-carlson-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "265",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Dwayne 'The Rock' Johnson win the 2028 US Presidential Election?",
      "summary": "probability=0.0165",
      "sourceUrl": "will-dwayne-the-rock-johnson-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "264",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will LeBron James win the 2028 US Presidential Election?",
      "summary": "probability=0.0005",
      "sourceUrl": "will-lebron-james-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "263",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Elon Musk win the 2028 US Presidential Election?",
      "summary": "probability=0.0015",
      "sourceUrl": "will-elon-musk-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "262",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Greg Abbott win the 2028 US Presidential Election?",
      "summary": "probability=0.0005",
      "sourceUrl": "will-greg-abbott-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "261",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Vivek Ramaswamy win the 2028 US Presidential Election?",
      "summary": "probability=0.0015",
      "sourceUrl": "will-vivek-ramaswamy-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "260",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Tim Walz win the 2028 US Presidential Election?",
      "summary": "probability=0.0005",
      "sourceUrl": "will-tim-walz-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    },
    {
      "id": "259",
      "domain": "market",
      "country": "",
      "category": "prediction_market",
      "title": "Will Ron DeSantis win the 2028 US Presidential Election?",
      "summary": "probability=0.0585",
      "sourceUrl": "will-ron-desantis-win-the-2028-us-presidential-election",
      "occurredAt": "2028-11-08T04:59:00Z",
      "ingestedAt": "2028-11-08T04:59:00Z",
      "resource": "polymarket_markets",
      "score": null
    }
  ],
  "nextCursor": "",
  "partial": true,
  "upstreamUnavailable": false
}
```

## 10. GetRegimeHistory

Request:

```json
{
  "region_id": "east-asia"
}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 transitions`

Returned body:

```json
{
  "transitions": []
}
```

## 11. GetResilienceRuntimeManifest

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `local-resilience-1`

Returned body:

```json
{
  "manifestVersion": "local-resilience-1",
  "formulaTag": "local-resilience-1",
  "generatedAt": "2026-12-12T05:23:26Z",
  "dataVersion": "warehouse",
  "constructVersions": {
    "macro": "debt-gdp-1"
  },
  "flags": {
    "worldmonitorFormula": false
  },
  "cache": "sqlite",
  "rankingCache": "computed each run",
  "intervals": {
    "history": "one point per products run"
  },
  "deployedCommitSha": null,
  "vercelEnv": null
}
```

## 12. GetScenarioStatus

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `done; loss 8000 kb/d`

Returned body:

```json
{
  "status": "done",
  "result": {
    "countryCode": "JP",
    "chokepointId": "hormuz",
    "disruptionPct": 50.0,
    "dataAvailable": true,
    "degraded": false,
    "crudeLossKbd": 8000.0,
    "gulfCrudeShare": 0.8,
    "liveFlowRatio": 3.0,
    "portwatchCoverage": true,
    "chokepointConfidence": "medium",
    "coverageLevel": "reference_constant",
    "assessment": "Local analogue: 8000.0 kb/d of the Strait of Hormuz reference flow, times JP's exposure share, at a 50.0% disruption. Not a WorldMonitor assessment.",
    "limitations": [
      "Crude loss uses the reference kb/d constant times the country's exposure share times the disruption percent.",
      "It is not a vessel-tracking balance.",
      "Gas volumes are not stored, so gas fields are empty rather than estimated."
    ],
    "currentFlows": {
      "basis": "reference constant",
      "crudeLossKbd": 8000.0,
      "gulfCrudeShare": 0.8
    },
    "preCrisisBaseline": {
      "basis": "same reference constant; not a measured baseline",
      "crudeLossKbd": 8000.0
    },
    "gasImpact": {
      "dataAvailable": false,
      "assessment": "No gas series is stored."
    },
    "gasSensitivity": {
      "dataAvailable": false
    },
    "products": [],
    "reportedStocks": null,
    "reserveEstimate": null,
    "comtradeCoverage": false,
    "ieaStocksCoverage": false,
    "jodiOilCoverage": false,
    "effectiveCoverDays": null
  },
  "error": ""
}
```

## 13. GetWingbitsStatus

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `Wingbits is not configured`

Returned body:

```json
{
  "configured": false
}
```

## 14. ListCompanyEventChanges

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 changes`

Returned body:

```json
{
  "impacts": [],
  "nextCursor": "0",
  "pollState": "local"
}
```

## 15. ListCompanyEventImpacts

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 impacts`

Returned body:

```json
{
  "impacts": [],
  "nextCursor": "",
  "snapshot": {
    "generation": "0"
  }
}
```

## 16. ListCrossSourceSignals

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `1 signals`

Returned body:

```json
{
  "signals": [
    {
      "id": "local-news",
      "type": "news",
      "severity": "info",
      "severityScore": 40,
      "summary": "Stored GDELT sample length is 73.0. The sample is truncated.",
      "theater": "global",
      "contributingTypes": [
        "news"
      ],
      "signalCount": 1,
      "detectedAt": ""
    }
  ],
  "compositeCount": 1,
  "evaluatedAt": "2026-12-12T05:23:26Z"
}
```

## 17. ListErrorReports

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 reports`

Returned body:

```json
{
  "reports": [],
  "state": "local"
}
```

## 18. ListLabelChanges

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 changes, 464 stories`

Returned body:

```json
{
  "changes": [],
  "counts": {
    "at": "2026-12-12T05:23:26Z",
    "corroborated": 7,
    "singlePublisher": 457,
    "stories": 464,
    "tier4Only": 0,
    "unknown": 0
  },
  "retentionDays": 0,
  "state": "local"
}
```

## 19. ListMonitoredCompanies

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 companies`

Returned body:

```json
{
  "companies": [],
  "nextCursor": "",
  "snapshot": {
    "generation": "0"
  }
}
```

## 20. ListScenarioTemplates

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `3 templates`

Returned body:

```json
{
  "templates": [
    {
      "id": "local-hormuz-closure",
      "title": "Local analogue: Hormuz petroleum disruption",
      "chokepointId": "hormuz",
      "defaultDisruptionPct": 50
    },
    {
      "id": "local-suez-closure",
      "title": "Local analogue: Suez petroleum disruption",
      "chokepointId": "suez",
      "defaultDisruptionPct": 50
    },
    {
      "id": "local-malacca-closure",
      "title": "Local analogue: Malacca petroleum disruption",
      "chokepointId": "malacca",
      "defaultDisruptionPct": 50
    }
  ]
}
```

## 21. ListSentAlerts

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 alerts`

Returned body:

```json
{
  "alerts": [],
  "state": "local"
}
```

## 22. ListWebhooks

Request:

```json
{}
```

Status: `implemented`

Phrase: `implemented`

Headline: `0 webhooks; delivery disabled`

Returned body:

```json
{
  "webhooks": []
}
```

## 23. RunScenario

Request:

```json
{
  "scenarioId": "local-hormuz-closure",
  "iso2": "JP"
}
```

Status: `implemented`

Phrase: `implemented`

Headline: `job_1; JP hormuz loss 8000 kb/d`

Returned body:

```json
{
  "jobId": "job_1",
  "status": "done",
  "statusUrl": "local://scenario/job_1"
}
```

# Implemented as proxy

## 24. ComputeEnergyShockScenario

Request:

```json
{
  "country_code": "JP",
  "chokepoint_id": "hormuz",
  "disruption_pct": 50
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `JP hormuz loss 8000.0 kb/d at 50.0%`

Returned body:

```json
{
  "countryCode": "JP",
  "chokepointId": "hormuz",
  "disruptionPct": 50.0,
  "dataAvailable": true,
  "degraded": false,
  "crudeLossKbd": 8000.0,
  "gulfCrudeShare": 0.8,
  "liveFlowRatio": 3.0,
  "portwatchCoverage": true,
  "chokepointConfidence": "medium",
  "coverageLevel": "reference_constant",
  "assessment": "Local analogue: 8000.0 kb/d of the Strait of Hormuz reference flow, times JP's exposure share, at a 50.0% disruption. Not a WorldMonitor assessment.",
  "limitations": [
    "Crude loss uses the reference kb/d constant times the country's exposure share times the disruption percent.",
    "It is not a vessel-tracking balance.",
    "Gas volumes are not stored, so gas fields are empty rather than estimated."
  ],
  "currentFlows": {
    "basis": "reference constant",
    "crudeLossKbd": 8000.0,
    "gulfCrudeShare": 0.8
  },
  "preCrisisBaseline": {
    "basis": "same reference constant; not a measured baseline",
    "crudeLossKbd": 8000.0
  },
  "gasImpact": {
    "dataAvailable": false,
    "assessment": "No gas series is stored."
  },
  "gasSensitivity": {
    "dataAvailable": false
  },
  "products": [],
  "reportedStocks": null,
  "reserveEstimate": null,
  "comtradeCoverage": false,
  "ieaStocksCoverage": false,
  "jodiOilCoverage": false,
  "effectiveCoverDays": null
}
```

## 25. GetBypassOptions

Request:

```json
{
  "chokepointId": "hormuz",
  "cargoType": "crude",
  "closurePct": 50
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `1 options`

Returned body:

```json
{
  "chokepointId": "hormuz",
  "cargoType": "crude",
  "closurePct": 50,
  "fetchedAt": "2026-12-12T05:23:26Z",
  "options": [
    {
      "id": "cape-of-good-hope",
      "label": "Cape of Good Hope",
      "extraTransitDays": 15,
      "waypointRisk": 0.35,
      "basis": "static geography in wmcollect.products.reference"
    }
  ],
  "primaryChokepointWarRiskTier": "unknown"
}
```

## 26. GetChokepointDependencies

Request:

```json
{
  "chokepointId": "hormuz"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `10 countries`

Returned body:

```json
{
  "chokepointId": "hormuz",
  "chokepoint": "Strait of Hormuz",
  "dependencies": [
    {
      "iso2": "QA",
      "country": "Qatar",
      "commodityId": "crude-petroleum",
      "share": 0.95
    },
    {
      "iso2": "AE",
      "country": "United Arab Emirates",
      "commodityId": "crude-petroleum",
      "share": 0.9
    },
    {
      "iso2": "SA",
      "country": "Saudi Arabia",
      "commodityId": "crude-petroleum",
      "share": 0.85
    },
    {
      "iso2": "JP",
      "country": "Japan",
      "commodityId": "crude-petroleum",
      "share": 0.8
    },
    {
      "iso2": "KR",
      "country": "South Korea",
      "commodityId": "crude-petroleum",
      "share": 0.7
    },
    {
      "iso2": "IN",
      "country": "India",
      "commodityId": "crude-petroleum",
      "share": 0.55
    },
    {
      "iso2": "CN",
      "country": "China",
      "commodityId": "crude-petroleum",
      "share": 0.45
    },
    {
      "iso2": "IQ",
      "country": "Iraq",
      "commodityId": "crude-petroleum",
      "share": 0.4
    },
    {
      "iso2": "AU",
      "country": "Australia",
      "commodityId": "crude-petroleum",
      "share": 0.15
    },
    {
      "iso2": "US",
      "country": "United States",
      "commodityId": "crude-petroleum",
      "share": 0.05
    }
  ],
  "generatedAt": "2026-12-12T05:23:26Z",
  "methodologyVersion": "local-exposure-1",
  "upstreamUnavailable": false
}
```

## 27. GetConsumerPriceFreshness

Request:

```json
{
  "market_code": "FAO"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `FAO snapshot`

Returned body:

```json
{
  "asOf": "2026-12-11T23:40:26Z",
  "marketCode": "FAO",
  "overallFreshnessMin": 343.0,
  "retailers": [
    {
      "name": "FAO Food Price Index",
      "lastRun": "2026-12-11T23:40:26Z",
      "parseSuccess": true,
      "stalled": false,
      "note": "Not a retailer feed."
    }
  ],
  "stalledCount": 0,
  "upstreamUnavailable": false
}
```

## 28. GetCountryChokepointIndex

Request:

```json
{
  "iso2": "JP",
  "hs2": "27"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `JP index 69.97`

Returned body:

```json
{
  "iso2": "JP",
  "hs2": "27",
  "fetchedAt": "2026-12-12T05:23:26Z",
  "exposures": [
    {
      "chokepointId": "hormuz",
      "label": "Strait of Hormuz",
      "exposureShare": 0.8,
      "liveStress": 0,
      "liveFlowRatio": 3.0,
      "score": 28.0,
      "oilKbdConstant": 20000
    },
    {
      "chokepointId": "malacca",
      "label": "Strait of Malacca",
      "exposureShare": 0.85,
      "liveStress": 0.0627,
      "liveFlowRatio": 0.9373,
      "score": 33.22,
      "oilKbdConstant": 16000
    },
    {
      "chokepointId": "taiwan",
      "label": "Taiwan Strait",
      "exposureShare": 0.25,
      "liveStress": 0,
      "liveFlowRatio": 1.0202,
      "score": 8.75,
      "oilKbdConstant": 0
    }
  ],
  "primaryChokepointId": "malacca",
  "vulnerabilityIndex": 69.97
}
```

## 29. GetCountryCostShock

Request:

```json
{
  "iso2": "JP",
  "chokepointId": "hormuz"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `deficit 0.0% tier high`

Returned body:

```json
{
  "iso2": "JP",
  "chokepointId": "hormuz",
  "hs2": "",
  "fetchedAt": "2026-12-12T05:23:26Z",
  "hasEnergyModel": true,
  "supplyDeficitPct": 0.0,
  "coverageDays": null,
  "warRiskTier": "high",
  "warRiskPremiumBps": 699.7,
  "liveFlowRatio": 3.0,
  "unavailableReason": ""
}
```

## 30. GetCountryVulnerabilities

Request:

```json
{
  "iso2": "JP"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `JP crude 69.97`

Returned body:

```json
{
  "iso2": "JP",
  "country": "Japan",
  "generatedAt": "2026-12-12T05:23:26Z",
  "methodologyVersion": "local-exposure-1",
  "upstreamUnavailable": false,
  "vulnerabilities": [
    {
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 69.97,
      "evidence": [
        {
          "chokepointId": "hormuz",
          "label": "Strait of Hormuz",
          "exposureShare": 0.8,
          "liveStress": 0,
          "liveFlowRatio": 3.0,
          "score": 28.0,
          "oilKbdConstant": 20000
        },
        {
          "chokepointId": "malacca",
          "label": "Strait of Malacca",
          "exposureShare": 0.85,
          "liveStress": 0.0627,
          "liveFlowRatio": 0.9373,
          "score": 33.22,
          "oilKbdConstant": 16000
        },
        {
          "chokepointId": "taiwan",
          "label": "Taiwan Strait",
          "exposureShare": 0.25,
          "liveStress": 0,
          "liveFlowRatio": 1.0202,
          "score": 8.75,
          "oilKbdConstant": 0
        }
      ]
    }
  ]
}
```

## 31. GetFearGreedIndex

Request:

```json
{}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `composite withheld; fewer than two scored categories`

Returned body:

```json
{
  "compositeScore": null,
  "compositeLabel": "",
  "unavailable": true,
  "seededAt": "2026-12-12T05:23:26Z",
  "vix": null,
  "aaiiBull": null,
  "aaiiBear": null,
  "cnnFearGreed": null,
  "cnnLabel": null,
  "pctAbove200d": null,
  "putCallRatio": null,
  "hySpread": null,
  "fsiValue": null,
  "fsiLabel": null,
  "fsiAsOf": null,
  "previousScore": null,
  "yield10y": null,
  "hygPrice": null,
  "tltPrice": null,
  "fedRate": null,
  "sectorPerformance": [],
  "volatility": {
    "score": null,
    "weight": 0.25,
    "contribution": null,
    "degraded": true,
    "inputsJson": "{\"VIXCLS\": null}"
  },
  "crossAsset": {
    "score": 48.75,
    "weight": 0.15,
    "contribution": 7.31,
    "degraded": false,
    "inputsJson": "{\"btcMarketCapChange24h\": -0.25}"
  },
  "sentiment": {
    "score": null,
    "weight": 0.15,
    "contribution": null,
    "degraded": true,
    "inputsJson": "{\"aaii\": \"not stored\"}"
  },
  "breadth": {
    "score": null,
    "weight": 0.15,
    "contribution": null,
    "degraded": true,
    "inputsJson": "{\"sp500\": \"not used; constituents are licensed\"}"
  },
  "credit": {
    "score": null,
    "weight": 0.1,
    "contribution": null,
    "degraded": true,
    "inputsJson": "{\"hyOas\": \"not stored\"}"
  },
  "liquidity": {
    "score": null,
    "weight": 0.05,
    "contribution": null,
    "degraded": true,
    "inputsJson": "{}"
  },
  "macro": {
    "score": null,
    "weight": 0.05,
    "contribution": null,
    "degraded": true,
    "inputsJson": "{}"
  },
  "momentum": {
    "score": null,
    "weight": 0.05,
    "contribution": null,
    "degraded": true,
    "inputsJson": "{}"
  },
  "positioning": {
    "score": null,
    "weight": 0.05,
    "contribution": null,
    "degraded": true,
    "inputsJson": "{}"
  }
}
```

## 32. GetMarketBreadthHistory

Request:

```json
{}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `empty universe`

Returned body:

```json
{
  "currentPctAbove20d": null,
  "currentPctAbove50d": null,
  "currentPctAbove200d": null,
  "history": [],
  "unavailable": true,
  "updatedAt": "2026-12-12T05:23:26Z",
  "universe": "stored symbols, not the S&P 500",
  "symbolCount": 0
}
```

## 33. GetMultiSectorCostShock

Request:

```json
{
  "iso2": "JP",
  "chokepointId": "hormuz",
  "closureDays": 14
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `index 0.0`

Returned body:

```json
{
  "iso2": "JP",
  "chokepointId": "hormuz",
  "closureDays": 14,
  "fetchedAt": "2026-12-12T05:23:26Z",
  "sectors": [
    {
      "sector": "energy",
      "addedCostIndex": 0.0,
      "unit": "local_index_not_currency"
    },
    {
      "sector": "food",
      "addedCostIndex": 0.0,
      "unit": "local_index_not_currency"
    },
    {
      "sector": "manufactures",
      "addedCostIndex": 0.0,
      "unit": "local_index_not_currency"
    }
  ],
  "totalAddedCost": 0.0,
  "warRiskTier": "high",
  "unavailableReason": ""
}
```

## 34. GetResilienceIndicators

Request:

```json
{
  "countryCode": "US"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `1 indicators`

Returned body:

```json
{
  "countryCode": "US",
  "indicators": [
    {
      "id": "debt_to_gdp",
      "value": 1.326,
      "score": 39.48,
      "source": "treasury total public debt / World Bank NY.GDP.MKTP.CD"
    }
  ],
  "dimensions": [
    "macro"
  ],
  "formula": "clip(100 - max(0, debt/GDP - 0.6) / 1.2 * 100, 0, 100)",
  "methodology": "local-resilience-1",
  "dataVersion": "local-resilience-1",
  "schemaVersion": "local-1",
  "constructVersions": {
    "macro": "debt-gdp-1"
  }
}
```

## 35. GetResilienceRanking

Request:

```json
{}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `1 scored`

Returned body:

```json
{
  "items": [
    {
      "countryCode": "US",
      "country": "United States",
      "overallScore": 39.48,
      "lowConfidence": true,
      "level": "fragile"
    }
  ],
  "scored": 1,
  "total": 29,
  "coverage": 0.034,
  "partial": true,
  "greyedOut": [
    "AE",
    "AU",
    "BR",
    "CN",
    "DE",
    "EG",
    "ES",
    "FR",
    "GB",
    "GR",
    "ID",
    "IN",
    "IQ",
    "IT",
    "JP",
    "KR",
    "MY",
    "NL",
    "PH",
    "PL",
    "QA",
    "SA",
    "SG",
    "TH",
    "TR",
    "TW",
    "VN",
    "ZA"
  ],
  "fetchedAt": "2026-12-12T05:23:26Z"
}
```

## 36. GetResilienceScore

Request:

```json
{
  "countryCode": "US"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `US macro 39.48`

Returned body:

```json
{
  "countryCode": "US",
  "overallScore": 39.48,
  "level": "fragile",
  "domains": [
    {
      "id": "macro",
      "score": 39.48,
      "weight": 1,
      "imputed": false
    },
    {
      "id": "food",
      "score": null,
      "weight": 0,
      "imputed": true
    },
    {
      "id": "hazard",
      "score": null,
      "weight": 0,
      "imputed": true
    },
    {
      "id": "displacement",
      "score": null,
      "weight": 0,
      "imputed": true
    }
  ],
  "pillars": [],
  "trend": "unknown",
  "change30d": null,
  "baselineScore": 39.48,
  "stressScore": null,
  "stressFactor": null,
  "lowConfidence": true,
  "imputationShare": 0.75,
  "headlineEligible": false,
  "dataVersion": "local-resilience-1",
  "schemaVersion": "local-1",
  "scoreInterval": null
}
```

## 37. GetRouteExplorerLane

Request:

```json
{
  "fromIso2": "SA",
  "toIso2": "JP",
  "hs2": "27",
  "cargoType": "crude"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `SA->JP via malacca score 69.97`

Returned body:

```json
{
  "fromIso2": "SA",
  "toIso2": "JP",
  "hs2": "27",
  "cargoType": "crude",
  "fetchedAt": "2026-12-12T05:23:26Z",
  "primaryRouteId": "local:malacca",
  "chokepointExposures": [
    {
      "chokepointId": "hormuz",
      "label": "Strait of Hormuz",
      "exposureShare": 0.8,
      "liveStress": 0,
      "liveFlowRatio": 3.0,
      "score": 28.0,
      "oilKbdConstant": 20000
    },
    {
      "chokepointId": "malacca",
      "label": "Strait of Malacca",
      "exposureShare": 0.85,
      "liveStress": 0.0627,
      "liveFlowRatio": 0.9373,
      "score": 33.22,
      "oilKbdConstant": 16000
    },
    {
      "chokepointId": "taiwan",
      "label": "Taiwan Strait",
      "exposureShare": 0.25,
      "liveStress": 0,
      "liveFlowRatio": 1.0202,
      "score": 8.75,
      "oilKbdConstant": 0
    }
  ],
  "bypassOptions": [
    {
      "id": "lombok",
      "label": "Lombok Strait",
      "extraTransitDays": 3,
      "waypointRisk": 0.25
    },
    {
      "id": "sunda",
      "label": "Sunda Strait",
      "extraTransitDays": 2,
      "waypointRisk": 0.28
    }
  ],
  "disruptionScore": 69.97,
  "warRiskTier": "high",
  "primaryRouteGeometry": null,
  "estTransitDaysRange": {
    "minDays": 7,
    "maxDays": 14
  },
  "estFreightUsdPerTeuRange": null,
  "noModeledLane": false
}
```

## 38. GetTheaterPosture

Request:

```json
{
  "theater": "unspecified"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `flights in sample: 14.0`

Returned body:

```json
{
  "theaters": [
    {
      "theater": "unspecified",
      "activeFlights": 14.0,
      "trackedVessels": null,
      "activeOperations": null,
      "postureLevel": "unlocated",
      "assessedAt": "2026-12-12T05:23:26Z"
    }
  ]
}
```

## 39. ListVulnerabilityRankings

Request:

```json
{
  "pageSize": 10
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `10 countries`

Returned body:

```json
{
  "generatedAt": "2026-12-12T05:23:26Z",
  "methodologyVersion": "local-exposure-1",
  "upstreamUnavailable": false,
  "vulnerabilities": [
    {
      "iso2": "JP",
      "country": "Japan",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 69.97,
      "primaryChokepointId": "malacca",
      "band": "high"
    },
    {
      "iso2": "KR",
      "country": "South Korea",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 62.76,
      "primaryChokepointId": "malacca",
      "band": "high"
    },
    {
      "iso2": "CN",
      "country": "China",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 61.88,
      "primaryChokepointId": "malacca",
      "band": "high"
    },
    {
      "iso2": "TW",
      "country": "Taiwan",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 47.74,
      "primaryChokepointId": "taiwan",
      "band": "medium"
    },
    {
      "iso2": "SA",
      "country": "Saudi Arabia",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 44.56,
      "primaryChokepointId": "hormuz",
      "band": "medium"
    },
    {
      "iso2": "IN",
      "country": "India",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 38.58,
      "primaryChokepointId": "hormuz",
      "band": "medium"
    },
    {
      "iso2": "EG",
      "country": "Egypt",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 37.73,
      "primaryChokepointId": "suez",
      "band": "medium"
    },
    {
      "iso2": "TR",
      "country": "Turkey",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 36.47,
      "primaryChokepointId": "turkish",
      "band": "medium"
    },
    {
      "iso2": "SG",
      "country": "Singapore",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 35.17,
      "primaryChokepointId": "malacca",
      "band": "medium"
    },
    {
      "iso2": "QA",
      "country": "Qatar",
      "commodityId": "crude-petroleum",
      "vulnerabilityIndex": 33.25,
      "primaryChokepointId": "hormuz",
      "band": "medium"
    }
  ]
}
```

## 40. RouteIntelligence

Request:

```json
{
  "fromIso2": "SA",
  "toIso2": "JP",
  "cargoType": "crude"
}
```

Status: `implemented_as_proxy`

Phrase: `implemented as proxy`

Headline: `SA->JP via malacca score 69.97`

Returned body:

```json
{
  "fromIso2": "SA",
  "toIso2": "JP",
  "hs2": "",
  "cargoType": "crude",
  "fetchedAt": "2026-12-12T05:23:26Z",
  "primaryRouteId": "local:malacca",
  "chokepointExposures": [
    {
      "chokepointId": "hormuz",
      "label": "Strait of Hormuz",
      "exposureShare": 0.8,
      "liveStress": 0,
      "liveFlowRatio": 3.0,
      "score": 28.0,
      "oilKbdConstant": 20000
    },
    {
      "chokepointId": "malacca",
      "label": "Strait of Malacca",
      "exposureShare": 0.85,
      "liveStress": 0.0627,
      "liveFlowRatio": 0.9373,
      "score": 33.22,
      "oilKbdConstant": 16000
    },
    {
      "chokepointId": "taiwan",
      "label": "Taiwan Strait",
      "exposureShare": 0.25,
      "liveStress": 0,
      "liveFlowRatio": 1.0202,
      "score": 8.75,
      "oilKbdConstant": 0
    }
  ],
  "bypassOptions": [
    {
      "id": "lombok",
      "label": "Lombok Strait",
      "extraTransitDays": 3,
      "waypointRisk": 0.25
    },
    {
      "id": "sunda",
      "label": "Sunda Strait",
      "extraTransitDays": 2,
      "waypointRisk": 0.28
    }
  ],
  "disruptionScore": 69.97,
  "warRiskTier": "high"
}
```

# Implemented but needs an AI key/config

## 41. ClassifyEvent

Request:

```json
{
  "title": "英国10月经济增长停滞",
  "country": "VN"
}
```

Status: `needs_ai_config`

Phrase: `implemented but needs an AI key/config`

Headline: `needs AI config`

Returned body:

```json
{
  "classification": null
}
```

## 42. DeductSituation

Request:

```json
{
  "query": "英国10月经济增长停滞",
  "geoContext": "VN"
}
```

Status: `needs_ai_config`

Phrase: `implemented but needs an AI key/config`

Headline: `needs AI config`

Returned body:

```json
{
  "analysis": null,
  "model": null,
  "provider": null
}
```

## 43. GetCountryIntelBrief

Request:

```json
{
  "country_code": "VN"
}
```

Status: `needs_ai_config`

Phrase: `implemented but needs an AI key/config`

Headline: `needs AI config`

Returned body:

```json
{
  "brief": null,
  "countryCode": "VN",
  "countryName": "Vietnam",
  "evidence": [
    {
      "id": "775",
      "kind": "news",
      "label": "Hé lộ danh sách hơn 130 cổ phiếu dự kiến vào bảng chính trên sàn HoSE",
      "factText": "Hé lộ danh sách hơn 130 cổ phiếu dự kiến vào bảng chính trên sàn HoSE",
      "url": "https://tuoitre.vn/he-lo-danh-sach-hon-130-co-phieu-du-kien-vao-bang-chinh-tren-san-hose-100261206152240216.htm",
      "asOf": "2026-12-12",
      "value": null
    },
    {
      "id": "752",
      "kind": "news",
      "label": "Hoàng Thùy Linh cứ thả nhạc mới là tự động thành trend , Diệu Nhi và dàn sao Việt đua nhau nhập cuộc",
      "factText": "Hoàng Thùy Linh cứ thả nhạc mới là tự động thành trend , Diệu Nhi và dàn sao Việt đua nhau nhập cuộc",
      "url": "https://kenh14.vn/hoang-thuy-linh-cu-tha-nhac-moi-la-tu-dong-thanh-trend-dieu-nhi-va-dan-sao-viet-dua-nhau-nhap-cuoc-215261211213123821.chn",
      "asOf": "2026-12-12",
      "value": null
    },
    {
      "id": "743",
      "kind": "news",
      "label": "Kiến Á chính thức bàn giao căn hộ Citigrand tại Khu đô thị Cát Lái , TP . HCM",
      "factText": "Kiến Á chính thức bàn giao căn hộ Citigrand tại Khu đô thị Cát Lái , TP . HCM",
      "url": "https://thanhnien.vn/kien-a-chinh-thuc-ban-giao-can-ho-citigrand-tai-khu-do-thi-cat-lai-tphcm-185261211172407835.htm",
      "asOf": "2026-12-12",
      "value": null
    },
    {
      "id": "719",
      "kind": "news",
      "label": "Asus Vivobook S16 chuyển sang Snapdragon X thời lượng pin cực hạn",
      "factText": "Asus Vivobook S16 chuyển sang Snapdragon X thời lượng pin cực hạn",
      "url": "https://baomoi.com/asus-vivobook-s16-chuyen-sang-snapdragon-x-thoi-luong-pin-cuc-han-c56736181.epi",
      "asOf": "2026-12-12",
      "value": null
    }
  ],
  "generatedAt": "2026-12-12T05:23:26Z",
  "model": null,
  "sources": [
    {
      "title": "Hé lộ danh sách hơn 130 cổ phiếu dự kiến vào bảng chính trên sàn HoSE",
      "url": "https://tuoitre.vn/he-lo-danh-sach-hon-130-co-phieu-du-kien-vao-bang-chinh-tren-san-hose-100261206152240216.htm",
      "source": "news",
      "publishedAt": "2026-12-12"
    },
    {
      "title": "Hoàng Thùy Linh cứ thả nhạc mới là tự động thành trend , Diệu Nhi và dàn sao Việt đua nhau nhập cuộc",
      "url": "https://kenh14.vn/hoang-thuy-linh-cu-tha-nhac-moi-la-tu-dong-thanh-trend-dieu-nhi-va-dan-sao-viet-dua-nhau-nhap-cuoc-215261211213123821.chn",
      "source": "news",
      "publishedAt": "2026-12-12"
    },
    {
      "title": "Kiến Á chính thức bàn giao căn hộ Citigrand tại Khu đô thị Cát Lái , TP . HCM",
      "url": "https://thanhnien.vn/kien-a-chinh-thuc-ban-giao-can-ho-citigrand-tai-khu-do-thi-cat-lai-tphcm-185261211172407835.htm",
      "source": "news",
      "publishedAt": "2026-12-12"
    },
    {
      "title": "Asus Vivobook S16 chuyển sang Snapdragon X thời lượng pin cực hạn",
      "url": "https://baomoi.com/asus-vivobook-s16-chuyen-sang-snapdragon-x-thoi-luong-pin-cuc-han-c56736181.epi",
      "source": "news",
      "publishedAt": "2026-12-12"
    }
  ]
}
```

## 44. GetRegionalBrief

Request:

```json
{
  "region_id": "east-asia"
}
```

Status: `needs_ai_config`

Phrase: `implemented but needs an AI key/config`

Headline: `needs AI config`

Returned body:

```json
{
  "brief": null
}
```

## 45. GetRegionalSnapshot

Request:

```json
{
  "region_id": "east-asia"
}
```

Status: `needs_ai_config`

Phrase: `implemented but needs an AI key/config`

Headline: `structured snapshot stored; narrative needs AI config`

Returned body:

```json
{
  "snapshot": {
    "regionId": "east-asia",
    "generatedAt": "2026-12-12T05:23:26Z",
    "actors": [
      "CN",
      "JP",
      "KR",
      "TW"
    ],
    "evidence": [
      {
        "id": "778",
        "kind": "news",
        "label": "Инициатива глобальной безопасности предлагает подход Китая к устранению коренных причин международных конфликтов и противодействию глобальным вызовам -- посол КНР в РФ Чжан Ханьхуэй _ Russian . news . cn",
        "factText": "Инициатива глобальной безопасности предлагает подход Китая к устранению коренных причин международных конфликтов и противодействию глобальным вызовам -- посол КНР в РФ Чжан Ханьхуэй _ Russian . news . cn",
        "url": "http://russian.news.cn/20261212/293b4c8e7f4d499680f73f20de101e0d/c.html",
        "asOf": "2026-12-12",
        "value": null
      },
      {
        "id": "769",
        "kind": "news",
        "label": "Китай готов расширять сотрудничество с Россией -- МИД КНР _ Russian . news . cn",
        "factText": "Китай готов расширять сотрудничество с Россией -- МИД КНР _ Russian . news . cn",
        "url": "http://russian.news.cn/20261212/dbaae4d8e4364f37a51c1c9ae1d6a689/c.html",
        "asOf": "2026-12-12",
        "value": null
      },
      {
        "id": "724",
        "kind": "news",
        "label": " [ 주간 IPO ] 제논 · 엠디에스코리아 등 4곳 청약 … 다비오 등 2곳 상장",
        "factText": " [ 주간 IPO ] 제논 · 엠디에스코리아 등 4곳 청약 … 다비오 등 2곳 상장",
        "url": "https://www.etoday.co.kr/news/view/2659839",
        "asOf": "2026-12-12",
        "value": null
      },
      {
        "id": "704",
        "kind": "news",
        "label": "富宇天湖 ‧ 3 - 4房 ・ 即將落成 竹科寶山畔森活圈",
        "factText": "富宇天湖 ‧ 3 - 4房 ・ 即將落成 竹科寶山畔森活圈",
        "url": "https://n.yam.com/Article/20261212536007",
        "asOf": "2026-12-12",
        "value": null
      },
      {
        "id": "686",
        "kind": "news",
        "label": "防範失控AI 加州州長發布行政命令推緊急停機機制",
        "factText": "防範失控AI 加州州長發布行政命令推緊急停機機制",
        "url": "https://n.yam.com/Article/20261212991081",
        "asOf": "2026-12-12",
        "value": null
      }
    ],
    "mobility": {
      "militaryFlightSample": 14.0
    },
    "triggers": {
      "earthquakeSample": 105.0
    },
    "balance": null,
    "leverageEdges": [],
    "scenarioSets": [],
    "transmissionPaths": [],
    "regime": "stressed",
    "narrative": null,
    "meta": {
      "narrative": "needs_ai_config",
      "bucket": "6h-local"
    }
  }
}
```

## 46. GetSimilarEvents

Request:

```json
{
  "situation": "英国10月经济增长停滞",
  "limit": 5
}
```

Status: `needs_ai_config`

Phrase: `implemented but needs an AI key/config`

Headline: `needs embedding config`

Returned body:

```json
{
  "query": "英国10月经济增长停滞",
  "records": [],
  "partial": false,
  "upstreamUnavailable": false,
  "situation": "英国10月经济增长停滞"
}
```

## 47. ListMarketImplications

Request:

```json
{
  "frameworkId": "local"
}
```

Status: `needs_ai_config`

Phrase: `implemented but needs an AI key/config`

Headline: `needs AI config`

Returned body:

```json
{
  "cards": [],
  "degraded": false,
  "emptyReason": "needs_ai_config",
  "generatedAt": "2026-12-12T05:23:26Z"
}
```

## 48. SearchIntelHistory

Request:

```json
{
  "query": "英国10月经济增长停滞",
  "limit": 5
}
```

Status: `needs_ai_config`

Phrase: `implemented but needs an AI key/config`

Headline: `needs embedding config`

Returned body:

```json
{
  "query": "英国10月经济增长停滞",
  "records": [],
  "partial": false,
  "upstreamUnavailable": false
}
```

## 49. SummarizeArticle

Request:

```json
{
  "headlines": [
    "英国10月经济增长停滞"
  ],
  "bodies": [],
  "lang": "en",
  "mode": "brief"
}
```

Status: `needs_ai_config`

Phrase: `implemented but needs an AI key/config`

Headline: `needs AI config`

Returned body:

```json
{
  "status": "needs_ai_config",
  "summary": null,
  "provider": null,
  "model": null,
  "fallback": false,
  "tokens": null,
  "error": "AI provider is not set",
  "errorType": "needs_ai_config",
  "statusDetail": "AI provider is not set"
}
```

# Implemented but needs a data key

## 50. AnalyzeStock

Request:

```json
{
  "symbol": "AAPL",
  "name": "Apple"
}
```

Status: `needs_data_key`

Phrase: `implemented but needs a data key`

Headline: `needs stored daily closes`

Returned body:

```json
{
  "symbol": "AAPL",
  "available": false,
  "summary": null,
  "provider": null,
  "model": null
}
```

## 51. BacktestStock

Request:

```json
{
  "symbol": "AAPL",
  "eval_window_days": 5
}
```

Status: `needs_data_key`

Phrase: `implemented but needs a data key`

Headline: `needs stored daily closes`

Returned body:

```json
{
  "symbol": "AAPL",
  "available": false,
  "evaluations": [],
  "evalWindowDays": 5
}
```

## 52. GetEconomicStress

Request:

```json
{}
```

Status: `needs_data_key`

Phrase: `implemented but needs a data key`

Headline: `unavailable; needs FRED observations`

Returned body:

```json
{
  "components": [
    {
      "id": "STLFSI4",
      "label": "St. Louis Fed Financial Stress Index",
      "rawValue": null,
      "score": null,
      "weight": 0.1667,
      "missing": true,
      "map": "score = clip(50 + 25 * value, 0, 100). Zero maps to 50."
    },
    {
      "id": "VIXCLS",
      "label": "CBOE VIX",
      "rawValue": null,
      "score": null,
      "weight": 0.1667,
      "missing": true,
      "map": "score = clip((value - 12) / 28 * 100, 0, 100). 12 maps to 0 and 40 maps to 100."
    },
    {
      "id": "BAMLH0A0HYM2",
      "label": "ICE BofA US high-yield OAS (percent)",
      "rawValue": null,
      "score": null,
      "weight": 0.1667,
      "missing": true,
      "map": "score = clip(value / 8 * 100, 0, 100)."
    },
    {
      "id": "BAMLC0A0CM",
      "label": "ICE BofA US corporate OAS (percent)",
      "rawValue": null,
      "score": null,
      "weight": 0.1667,
      "missing": true,
      "map": "score = clip(value / 3 * 100, 0, 100)."
    },
    {
      "id": "T10Y2Y",
      "label": "10-year minus 2-year Treasury spread",
      "rawValue": null,
      "score": null,
      "weight": 0.1667,
      "missing": true,
      "map": "score = clip((1.5 - value) / 3 * 100, 0, 100). A negative spread raises the score."
    },
    {
      "id": "UNRATE",
      "label": "US unemployment rate",
      "rawValue": null,
      "score": null,
      "weight": 0.1667,
      "missing": true,
      "map": "score = clip((value - 3.5) / 6.5 * 100, 0, 100)."
    }
  ],
  "compositeScore": null,
  "label": "",
  "seededAt": "2026-12-12T05:23:26Z",
  "unavailable": true
}
```

## 53. GetMacroSignals

Request:

```json
{}
```

Status: `needs_data_key`

Phrase: `implemented but needs a data key`

Headline: `UNKNOWN; needs FRED observations`

Returned body:

```json
{
  "bullishCount": 0,
  "meta": {
    "method": "local-macro-1",
    "rules": "equal voice; no proprietary weights"
  },
  "signals": [
    {
      "id": "yield_curve",
      "seriesId": "T10Y2Y",
      "label": "10y-2y Treasury spread",
      "rule": "BUY if spread > 0.25; CASH if spread < 0; otherwise UNKNOWN.",
      "rawValue": null,
      "verdict": "UNKNOWN",
      "missing": true
    },
    {
      "id": "unemployment",
      "seriesId": "UNRATE",
      "label": "Unemployment rate",
      "rule": "BUY if rate < 4.2; CASH if rate > 5.5; otherwise UNKNOWN.",
      "rawValue": null,
      "verdict": "UNKNOWN",
      "missing": true
    },
    {
      "id": "vix",
      "seriesId": "VIXCLS",
      "label": "VIX",
      "rule": "BUY if VIX < 18; CASH if VIX > 28; otherwise UNKNOWN.",
      "rawValue": null,
      "verdict": "UNKNOWN",
      "missing": true
    },
    {
      "id": "high_yield",
      "seriesId": "BAMLH0A0HYM2",
      "label": "High-yield OAS",
      "rule": "BUY if OAS < 4; CASH if OAS > 6; otherwise UNKNOWN.",
      "rawValue": null,
      "verdict": "UNKNOWN",
      "missing": true
    },
    {
      "id": "financial_stress",
      "seriesId": "STLFSI4",
      "label": "STLFSI4",
      "rule": "BUY if STLFSI4 < 0; CASH if STLFSI4 > 1; otherwise UNKNOWN.",
      "rawValue": null,
      "verdict": "UNKNOWN",
      "missing": true
    },
    {
      "id": "inflation",
      "seriesId": "CPIAUCSL",
      "label": "CPI-U level, year-over-year when two observations exist",
      "rule": "BUY if 1 <= yoy percent <= 3; CASH if yoy > 4 or yoy < 0; UNKNOWN if fewer than two observations.",
      "rawValue": null,
      "verdict": "UNKNOWN",
      "missing": true
    },
    {
      "id": "claims",
      "seriesId": "ICSA",
      "label": "Initial unemployment claims",
      "rule": "BUY if claims < 250000; CASH if claims > 350000; otherwise UNKNOWN.",
      "rawValue": null,
      "verdict": "UNKNOWN",
      "missing": true
    }
  ],
  "timestamp": "2026-12-12T05:23:26Z",
  "totalCount": 7,
  "unavailable": true,
  "verdict": "UNKNOWN"
}
```

# Not meaningfully implementable

## 54. GetFuelShortageDetail

Request:

```json
{}
```

Status: `not_meaningfully_implementable`

Phrase: `not meaningfully implementable`

Headline: `no curated shortage rows`

Returned body:

```json
{
  "fetchedAt": "2026-12-12T05:23:26Z",
  "shortage": null,
  "unavailable": true
}
```

## 55. GetGivingSummary

Request:

```json
{}
```

Status: `not_meaningfully_implementable`

Phrase: `not meaningfully implementable`

Headline: `no local donation ledger`

Returned body:

```json
{
  "dataAvailable": false,
  "fetchedAt": "0",
  "summary": null
}
```

## 56. ListFuelShortages

Request:

```json
{}
```

Status: `not_meaningfully_implementable`

Phrase: `not meaningfully implementable`

Headline: `no curated shortage rows`

Returned body:

```json
{
  "classifierVersion": "none",
  "fetchedAt": "2026-12-12T05:23:26Z",
  "shortages": [],
  "upstreamUnavailable": true
}
```

## 57. ListXFeed

Request:

```json
{}
```

Status: `not_meaningfully_implementable`

Phrase: `not meaningfully implementable`

Headline: `X is not scraped`

Returned body:

```json
{
  "count": 0,
  "enabled": false,
  "error": "X is not scraped and the paid X API is not called.",
  "posts": []
}
```

## 58. RecordBaselineSnapshot

Request:

```json
{}
```

Status: `not_meaningfully_implementable`

Phrase: `not meaningfully implementable`

Headline: `rejected client baseline write`

Returned body:

```json
{
  "error": "disabled: client-supplied baseline counts are rejected",
  "updated": false
}
```

## 59. RegisterInterest

Request:

```json
{}
```

Status: `not_meaningfully_implementable`

Phrase: `not meaningfully implementable`

Headline: `refused; Turnstile not bypassed`

Returned body:

```json
{
  "emailSuppressed": true,
  "position": 0,
  "referralCode": "",
  "referralCount": 0,
  "status": "refused"
}
```

## 60. SubmitContact

Request:

```json
{}
```

Status: `not_meaningfully_implementable`

Phrase: `not meaningfully implementable`

Headline: `refused; Turnstile not bypassed`

Returned body:

```json
{
  "emailSent": false,
  "status": "refused"
}
```
