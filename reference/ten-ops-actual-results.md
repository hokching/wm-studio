# Actual results returned by the 10 operations

Recorded 12 Dec 2026, 2:55 PM HKT, from the isolated direct-handler test on a temporary warehouse. The branch snapshots are from 10 Dec 2026. This file was not produced by a new run.

Every call below has result status `implemented`, including calls that refused the request. The refusal is in the headline and the body.

The webhook secret returned by `RegisterWebhook` is replaced here with `<redacted>`.

## 1. CreateMonitoredCompany (step 1)

Request:

```json
{
  "name": "PACCAR INC",
  "ticker": "PCAR",
  "cik": "0000075362"
}
```

Status: `implemented`

Headline: created co_1

Returned body:

```json
{
  "company": {
    "id": "co_1",
    "name": "PACCAR INC",
    "ticker": "PCAR",
    "cik": "0000075362",
    "lifecycle": "active",
    "coverage": "partial",
    "notes": "",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 2. GetCompanyCoverage (step 2)

Request:

```json
{
  "companyId": "co_1"
}
```

Status: `implemented`

Headline: partial

Returned body:

```json
{
  "companyId": "co_1",
  "coverage": {
    "state": "partial",
    "sources": [
      "ListMaterialEvents"
    ]
  }
}
```

## 3. GetCompanyMaterialEvent (step 4)

Request:

```json
{
  "impactId": "imp_co_1_000119312526492836"
}
```

Status: `implemented`

Headline: 8-K - PACCAR INC (0000075362) (Filer)

Returned body:

```json
{
  "event": {
    "id": "imp_co_1_000119312526492836",
    "title": "8-K - PACCAR INC (0000075362) (Filer)",
    "companyId": "co_1"
  },
  "impact": {
    "id": "imp_co_1_000119312526492836",
    "direction": "unknown",
    "confidence": null,
    "lifecycle": "open"
  },
  "evidence": [
    {
      "source": "ListMaterialEvents",
      "form": "8-K",
      "name": "PACCAR INC",
      "cik": "0000075362",
      "accession": "0001193125-26-492836",
      "filed": "2026-12-10",
      "items": [
        "Item 5.02",
        "Item 7.01",
        "Item 9.01"
      ]
    }
  ],
  "evidenceTotalCount": 1,
  "evidenceTruncated": false
}
```

## 4. CreateMonitoredCompany (step 5)

Request:

```json
{
  "name": "IN"
}
```

Status: `implemented`

Headline: created co_2

Returned body:

```json
{
  "company": {
    "id": "co_2",
    "name": "IN",
    "ticker": "",
    "cik": "",
    "lifecycle": "active",
    "coverage": "none",
    "notes": "",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 5. UpdateMonitoredCompany (step 6)

Request:

```json
{
  "companyId": "co_2",
  "name": "CASTLE BIOSCIENCES INC"
}
```

Status: `implemented`

Headline: updated co_2

Returned body:

```json
{
  "company": {
    "id": "co_2",
    "name": "CASTLE BIOSCIENCES INC",
    "ticker": "",
    "cik": "",
    "lifecycle": "active",
    "coverage": "partial",
    "notes": "",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 6. GetCompanyMaterialEvent (step 6c)

Request:

```json
{
  "impactId": "imp_co_2_000162828026078313"
}
```

Status: `implemented`

Headline: 8-K - CASTLE BIOSCIENCES INC (0001447362) (Filer)

Returned body:

```json
{
  "event": {
    "id": "imp_co_2_000162828026078313",
    "title": "8-K - CASTLE BIOSCIENCES INC (0001447362) (Filer)",
    "companyId": "co_2"
  },
  "impact": {
    "id": "imp_co_2_000162828026078313",
    "direction": "unknown",
    "confidence": null,
    "lifecycle": "open"
  },
  "evidence": [
    {
      "source": "ListMaterialEvents",
      "form": "8-K",
      "name": "CASTLE BIOSCIENCES INC",
      "cik": "0001447362",
      "accession": "0001628280-26-078313",
      "filed": "2026-12-10",
      "items": [
        "Item 8.01"
      ]
    }
  ],
  "evidenceTotalCount": 1,
  "evidenceTruncated": false
}
```

## 7. GetCompanyCoverage (step 6d)

Request:

```json
{
  "companyId": "co_2"
}
```

Status: `implemented`

Headline: partial

Returned body:

```json
{
  "companyId": "co_2",
  "coverage": {
    "state": "partial",
    "sources": [
      "ListMaterialEvents"
    ]
  }
}
```

## 8. ImportMonitoredCompanyBatch (step 7)

Request:

```json
{
  "companies": [
    {
      "name": "Federal Home Loan Bank of Atlanta"
    },
    {
      "ticker": "NOPE"
    }
  ]
}
```

Status: `implemented`

Headline: created 1, rejected 1

Returned body:

```json
{
  "createdCount": 1,
  "rejectedCount": 1,
  "replayedCount": 0,
  "results": [
    {
      "ok": true,
      "companyId": "co_3"
    },
    {
      "ok": false,
      "reason": "name required"
    }
  ]
}
```

## 9. SetMonitoredCompanyState (step 8-paused)

Request:

```json
{
  "companyId": "co_1",
  "lifecycle": "paused"
}
```

Status: `implemented`

Headline: co_1 -> paused

Returned body:

```json
{
  "company": {
    "id": "co_1",
    "name": "PACCAR INC",
    "ticker": "PCAR",
    "cik": "0000075362",
    "lifecycle": "paused",
    "coverage": "partial",
    "notes": "",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  },
  "snapshotRequired": false
}
```

## 10. SetMonitoredCompanyState (step 8-active)

Request:

```json
{
  "companyId": "co_1",
  "lifecycle": "active"
}
```

Status: `implemented`

Headline: co_1 -> active

Returned body:

```json
{
  "company": {
    "id": "co_1",
    "name": "PACCAR INC",
    "ticker": "PCAR",
    "cik": "0000075362",
    "lifecycle": "active",
    "coverage": "partial",
    "notes": "",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  },
  "snapshotRequired": false
}
```

## 11. SetMonitoredCompanyState (step 8-removed)

Request:

```json
{
  "companyId": "co_1",
  "lifecycle": "removed"
}
```

Status: `implemented`

Headline: co_1 -> removed

Returned body:

```json
{
  "company": {
    "id": "co_1",
    "name": "PACCAR INC",
    "ticker": "PCAR",
    "cik": "0000075362",
    "lifecycle": "removed",
    "coverage": "partial",
    "notes": "",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  },
  "snapshotRequired": false
}
```

## 12. SetMonitoredCompanyState (step 8-deleted)

Request:

```json
{
  "companyId": "co_1",
  "lifecycle": "deleted"
}
```

Status: `implemented`

Headline: company id and lifecycle active|paused|removed are required

Returned body:

```json
{
  "company": null,
  "snapshotRequired": false
}
```

## 13. SubmitReport (step 9)

Request:

```json
{
  "message": "isolated note",
  "category": "data_quality"
}
```

Status: `implemented`

Headline: rpt_1

Returned body:

```json
{
  "advisoryUrl": "",
  "notice": "Stored only on this machine.",
  "reportId": "rpt_1",
  "status": "stored_locally"
}
```

## 14. SubmitErrorReport (step 10)

Request:

```json
{
  "message": "isolated correction"
}
```

Status: `implemented`

Headline: err_1

Returned body:

```json
{
  "reportId": "err_1",
  "status": "stored_locally"
}
```

## 15. SubmitErrorReport (step 10-honeypot)

Request:

```json
{
  "message": "isolated correction",
  "website": "http://example.test"
}
```

Status: `implemented`

Headline: honeypot website field was set

Returned body:

```json
{
  "reportId": "",
  "status": "rejected"
}
```

## 16. ReviewErrorReport (step 11)

Request:

```json
{
  "reportId": "err_1",
  "decision": "reject"
}
```

Status: `implemented`

Headline: rejected

Returned body:

```json
{
  "report": {
    "id": "err_1",
    "storyId": "",
    "url": "",
    "message": "isolated correction",
    "contact": "",
    "status": "rejected",
    "publicNote": "",
    "createdAt": "2026-12-12T00:00:00Z",
    "reviewedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 17. SubmitErrorReport (step 11-second)

Request:

```json
{
  "message": "isolated correction two"
}
```

Status: `implemented`

Headline: err_2

Returned body:

```json
{
  "reportId": "err_2",
  "status": "stored_locally"
}
```

## 18. ReviewErrorReport (step 11-accept)

Request:

```json
{
  "reportId": "err_2",
  "decision": "accept",
  "publicNote": "Thanks, fixed"
}
```

Status: `implemented`

Headline: accepted

Returned body:

```json
{
  "report": {
    "id": "err_2",
    "storyId": "",
    "url": "",
    "message": "isolated correction two",
    "contact": "",
    "status": "accepted",
    "publicNote": "Thanks, fixed",
    "createdAt": "2026-12-12T00:00:00Z",
    "reviewedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 19. RegisterWebhook (step 12)

Request:

```json
{
  "callbackUrl": "https://example.test/hook",
  "eventType": "filing"
}
```

Status: `implemented`

Headline: wh_1

Returned body:

```json
{
  "secret": "<redacted>",
  "subscriberId": "wh_1"
}
```

## 20. CreateMonitoredCompany (step E1)

Request:

```json
{}
```

Status: `implemented`

Headline: name is required; nothing was stored

Returned body:

```json
{
  "company": null
}
```

## 21. CreateMonitoredCompany (step E2)

Request:

```json
{
  "name": "   "
}
```

Status: `implemented`

Headline: name is required; nothing was stored

Returned body:

```json
{
  "company": null
}
```

## 22. UpdateMonitoredCompany (step E3)

Request:

```json
{
  "name": "X"
}
```

Status: `implemented`

Headline: company not found

Returned body:

```json
{
  "company": null
}
```

## 23. SetMonitoredCompanyState (step E4)

Request:

```json
{
  "lifecycle": "paused"
}
```

Status: `implemented`

Headline: company id and lifecycle active|paused|removed are required

Returned body:

```json
{
  "company": null,
  "snapshotRequired": false
}
```

## 24. SetMonitoredCompanyState (step E5)

Request:

```json
{
  "companyId": "co_1"
}
```

Status: `implemented`

Headline: company id and lifecycle active|paused|removed are required

Returned body:

```json
{
  "company": null,
  "snapshotRequired": false
}
```

## 25. SetMonitoredCompanyState (step E6)

Request:

```json
{}
```

Status: `implemented`

Headline: company id and lifecycle active|paused|removed are required

Returned body:

```json
{
  "company": null,
  "snapshotRequired": false
}
```

## 26. ImportMonitoredCompanyBatch (step E7)

Request:

```json
{}
```

Status: `implemented`

Headline: created 0, rejected 0

Returned body:

```json
{
  "createdCount": 0,
  "rejectedCount": 0,
  "replayedCount": 0,
  "results": []
}
```

## 27. ImportMonitoredCompanyBatch (step E8)

Request:

```json
{
  "companies": []
}
```

Status: `implemented`

Headline: created 0, rejected 0

Returned body:

```json
{
  "createdCount": 0,
  "rejectedCount": 0,
  "replayedCount": 0,
  "results": []
}
```

## 28. GetCompanyCoverage (step E9)

Request:

```json
{}
```

Status: `implemented`

Headline: company not found

Returned body:

```json
{
  "companyId": "",
  "coverage": null
}
```

## 29. GetCompanyMaterialEvent (step E10)

Request:

```json
{}
```

Status: `implemented`

Headline: impact not found

Returned body:

```json
{
  "event": null,
  "evidence": [],
  "evidenceTotalCount": 0,
  "evidenceTruncated": false,
  "impact": null
}
```

## 30. SubmitReport (step E11)

Request:

```json
{}
```

Status: `implemented`

Headline: message required

Returned body:

```json
{
  "advisoryUrl": "",
  "notice": "message is required",
  "reportId": "",
  "status": "rejected"
}
```

## 31. SubmitErrorReport (step E12)

Request:

```json
{}
```

Status: `implemented`

Headline: message required

Returned body:

```json
{
  "reportId": "",
  "status": "rejected"
}
```

## 32. ReviewErrorReport (step E13)

Request:

```json
{}
```

Status: `implemented`

Headline: reportId and decision accept|reject are required

Returned body:

```json
{
  "report": null
}
```

## 33. ReviewErrorReport (step E14)

Request:

```json
{
  "reportId": "err_1"
}
```

Status: `implemented`

Headline: reportId and decision accept|reject are required

Returned body:

```json
{
  "report": null
}
```

## 34. RegisterWebhook (step E15)

Request:

```json
{}
```

Status: `implemented`

Headline: callbackUrl and eventType are required

Returned body:

```json
{
  "secret": "",
  "subscriberId": ""
}
```

## 35. RegisterWebhook (step E16)

Request:

```json
{
  "callbackUrl": "https://example.test/hook2"
}
```

Status: `implemented`

Headline: callbackUrl and eventType are required

Returned body:

```json
{
  "secret": "",
  "subscriberId": ""
}
```

## 36. RegisterWebhook (step E17)

Request:

```json
{
  "eventType": "filing"
}
```

Status: `implemented`

Headline: callbackUrl and eventType are required

Returned body:

```json
{
  "secret": "",
  "subscriberId": ""
}
```
