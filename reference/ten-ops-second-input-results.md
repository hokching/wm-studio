# Actual results returned by the 10 operations, second input set

## 1. CreateMonitoredCompany

Step 1.

Request:

```json
{
  "name": "Federal Home Loan Bank of Chicago",
  "cik": "0001331451",
  "notes": "second pass chicago"
}
```

Status: `implemented`

Headline: `created co_1`

Returned body:

```json
{
  "company": {
    "id": "co_1",
    "name": "Federal Home Loan Bank of Chicago",
    "ticker": "",
    "cik": "0001331451",
    "lifecycle": "active",
    "coverage": "partial",
    "notes": "second pass chicago",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 2. GetCompanyCoverage

Step 2.

Request:

```json
{
  "company_id": "co_1"
}
```

Status: `implemented`

Headline: `partial`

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

## 3. ListCompanyEventImpacts (confirmation)

Step 2.

Request:

```json
{
  "company_id": "co_1"
}
```

Status: `implemented`

Headline: `1 impacts`

Returned body:

```json
{
  "impacts": [
    {
      "id": "imp_co_1_000133145126000232",
      "companyId": "co_1",
      "title": "8-K - Federal Home Loan Bank of Chicago (0001331451) (Filer)",
      "direction": "unknown",
      "confidence": null,
      "lifecycle": "open",
      "createdAt": "2026-12-12T00:00:00Z"
    }
  ],
  "nextCursor": "",
  "snapshot": {
    "generation": "1"
  }
}
```

## 4. GetCompanyMaterialEvent

Step 2.

Request:

```json
{
  "impact_id": "imp_co_1_000133145126000232"
}
```

Status: `implemented`

Headline: `8-K - Federal Home Loan Bank of Chicago (0001331451) (Filer)`

Returned body:

```json
{
  "event": {
    "id": "imp_co_1_000133145126000232",
    "title": "8-K - Federal Home Loan Bank of Chicago (0001331451) (Filer)",
    "companyId": "co_1"
  },
  "impact": {
    "id": "imp_co_1_000133145126000232",
    "direction": "unknown",
    "confidence": null,
    "lifecycle": "open"
  },
  "evidence": [
    {
      "source": "ListMaterialEvents",
      "form": "8-K",
      "name": "Federal Home Loan Bank of Chicago",
      "cik": "0001331451",
      "accession": "0001331451-26-000232",
      "filed": "2026-12-10",
      "items": [
        "Item 2.03"
      ]
    }
  ],
  "evidenceTotalCount": 1,
  "evidenceTruncated": false
}
```

## 5. CreateMonitoredCompany

Step 3.

Request:

```json
{
  "name": "QX",
  "notes": "unmatched short name"
}
```

Status: `implemented`

Headline: `created co_2`

Returned body:

```json
{
  "company": {
    "id": "co_2",
    "name": "QX",
    "ticker": "",
    "cik": "",
    "lifecycle": "active",
    "coverage": "none",
    "notes": "unmatched short name",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 6. ListCompanyEventImpacts (confirmation)

Step 3.

Request:

```json
{
  "company_id": "co_2"
}
```

Status: `implemented`

Headline: `0 impacts`

Returned body:

```json
{
  "impacts": [],
  "nextCursor": "",
  "snapshot": {
    "generation": "2"
  }
}
```

## 7. UpdateMonitoredCompany

Step 4.

Request:

```json
{
  "id": "co_2",
  "name": "Federal Home Loan Bank of Indianapolis",
  "notes": "renamed to indianapolis"
}
```

Status: `implemented`

Headline: `updated co_2`

Returned body:

```json
{
  "company": {
    "id": "co_2",
    "name": "Federal Home Loan Bank of Indianapolis",
    "ticker": "",
    "cik": "",
    "lifecycle": "active",
    "coverage": "partial",
    "notes": "renamed to indianapolis",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 8. ListCompanyEventImpacts (confirmation)

Step 4.

Request:

```json
{
  "company_id": "co_2"
}
```

Status: `implemented`

Headline: `1 impacts`

Returned body:

```json
{
  "impacts": [
    {
      "id": "imp_co_2_000133175426000242",
      "companyId": "co_2",
      "title": "8-K - Federal Home Loan Bank of Indianapolis (0001331754) (Filer)",
      "direction": "unknown",
      "confidence": null,
      "lifecycle": "open",
      "createdAt": "2026-12-12T00:00:00Z"
    }
  ],
  "nextCursor": "",
  "snapshot": {
    "generation": "3"
  }
}
```

## 9. GetCompanyMaterialEvent

Step 4.

Request:

```json
{
  "impact_id": "imp_co_2_000133175426000242"
}
```

Status: `implemented`

Headline: `8-K - Federal Home Loan Bank of Indianapolis (0001331754) (Filer)`

Returned body:

```json
{
  "event": {
    "id": "imp_co_2_000133175426000242",
    "title": "8-K - Federal Home Loan Bank of Indianapolis (0001331754) (Filer)",
    "companyId": "co_2"
  },
  "impact": {
    "id": "imp_co_2_000133175426000242",
    "direction": "unknown",
    "confidence": null,
    "lifecycle": "open"
  },
  "evidence": [
    {
      "source": "ListMaterialEvents",
      "form": "8-K",
      "name": "Federal Home Loan Bank of Indianapolis",
      "cik": "0001331754",
      "accession": "0001331754-26-000242",
      "filed": "2026-12-10",
      "items": [
        "Item 2.03"
      ]
    }
  ],
  "evidenceTotalCount": 1,
  "evidenceTruncated": false
}
```

## 10. GetCompanyCoverage

Step 4.

Request:

```json
{
  "company_id": "co_2"
}
```

Status: `implemented`

Headline: `partial`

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

## 11. ImportMonitoredCompanyBatch

Step 5.

Request:

```json
{
  "rows": [
    {
      "name": "Northwind Example Holdings",
      "notes": "not in snapshot"
    },
    {
      "cik": "0000000001"
    },
    {
      "name": "Federal Home Loan Bank of Chicago",
      "notes": "second chicago row"
    }
  ]
}
```

Status: `implemented`

Headline: `created 2, rejected 1`

Returned body:

```json
{
  "createdCount": 2,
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
    },
    {
      "ok": true,
      "companyId": "co_4"
    }
  ]
}
```

## 12. SetMonitoredCompanyState

Step 6.

Request:

```json
{
  "id": "co_1",
  "state": "removed"
}
```

Status: `implemented`

Headline: `co_1 -> removed`

Returned body:

```json
{
  "company": {
    "id": "co_1",
    "name": "Federal Home Loan Bank of Chicago",
    "ticker": "",
    "cik": "0001331451",
    "lifecycle": "removed",
    "coverage": "partial",
    "notes": "second pass chicago",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  },
  "snapshotRequired": false
}
```

## 13. ListMonitoredCompanies (confirmation)

Step 6.

Request:

```json
{}
```

Status: `implemented`

Headline: `3 companies`

Returned body:

```json
{
  "companies": [
    {
      "id": "co_4",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "second chicago row",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_2",
      "name": "Federal Home Loan Bank of Indianapolis",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "renamed to indianapolis",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_3",
      "name": "Northwind Example Holdings",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "none",
      "notes": "not in snapshot",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    }
  ],
  "nextCursor": "",
  "snapshot": {
    "generation": "6"
  }
}
```

## 14. ListMonitoredCompanies (confirmation)

Step 6.

Request:

```json
{
  "lifecycle": "removed"
}
```

Status: `implemented`

Headline: `1 companies`

Returned body:

```json
{
  "companies": [
    {
      "id": "co_1",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "0001331451",
      "lifecycle": "removed",
      "coverage": "partial",
      "notes": "second pass chicago",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    }
  ],
  "nextCursor": "",
  "snapshot": {
    "generation": "6"
  }
}
```

## 15. SetMonitoredCompanyState

Step 6.

Request:

```json
{
  "id": "co_1",
  "state": "paused"
}
```

Status: `implemented`

Headline: `co_1 -> paused`

Returned body:

```json
{
  "company": {
    "id": "co_1",
    "name": "Federal Home Loan Bank of Chicago",
    "ticker": "",
    "cik": "0001331451",
    "lifecycle": "paused",
    "coverage": "partial",
    "notes": "second pass chicago",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  },
  "snapshotRequired": false
}
```

## 16. ListMonitoredCompanies (confirmation)

Step 6.

Request:

```json
{}
```

Status: `implemented`

Headline: `4 companies`

Returned body:

```json
{
  "companies": [
    {
      "id": "co_1",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "0001331451",
      "lifecycle": "paused",
      "coverage": "partial",
      "notes": "second pass chicago",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_4",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "second chicago row",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_2",
      "name": "Federal Home Loan Bank of Indianapolis",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "renamed to indianapolis",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_3",
      "name": "Northwind Example Holdings",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "none",
      "notes": "not in snapshot",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    }
  ],
  "nextCursor": "",
  "snapshot": {
    "generation": "7"
  }
}
```

## 17. ListMonitoredCompanies (confirmation)

Step 6.

Request:

```json
{
  "lifecycle": "paused"
}
```

Status: `implemented`

Headline: `1 companies`

Returned body:

```json
{
  "companies": [
    {
      "id": "co_1",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "0001331451",
      "lifecycle": "paused",
      "coverage": "partial",
      "notes": "second pass chicago",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    }
  ],
  "nextCursor": "",
  "snapshot": {
    "generation": "7"
  }
}
```

## 18. SetMonitoredCompanyState

Step 6.

Request:

```json
{
  "id": "co_1",
  "state": "active"
}
```

Status: `implemented`

Headline: `co_1 -> active`

Returned body:

```json
{
  "company": {
    "id": "co_1",
    "name": "Federal Home Loan Bank of Chicago",
    "ticker": "",
    "cik": "0001331451",
    "lifecycle": "active",
    "coverage": "partial",
    "notes": "second pass chicago",
    "createdAt": "2026-12-12T00:00:00Z",
    "updatedAt": "2026-12-12T00:00:00Z"
  },
  "snapshotRequired": false
}
```

## 19. ListMonitoredCompanies (confirmation)

Step 6.

Request:

```json
{}
```

Status: `implemented`

Headline: `4 companies`

Returned body:

```json
{
  "companies": [
    {
      "id": "co_1",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "0001331451",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "second pass chicago",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_4",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "second chicago row",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_2",
      "name": "Federal Home Loan Bank of Indianapolis",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "renamed to indianapolis",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_3",
      "name": "Northwind Example Holdings",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "none",
      "notes": "not in snapshot",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    }
  ],
  "nextCursor": "",
  "snapshot": {
    "generation": "8"
  }
}
```

## 20. ListMonitoredCompanies (confirmation)

Step 6.

Request:

```json
{
  "lifecycle": "active"
}
```

Status: `implemented`

Headline: `4 companies`

Returned body:

```json
{
  "companies": [
    {
      "id": "co_1",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "0001331451",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "second pass chicago",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_4",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "second chicago row",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_2",
      "name": "Federal Home Loan Bank of Indianapolis",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "renamed to indianapolis",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_3",
      "name": "Northwind Example Holdings",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "none",
      "notes": "not in snapshot",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    }
  ],
  "nextCursor": "",
  "snapshot": {
    "generation": "8"
  }
}
```

## 21. SetMonitoredCompanyState

Step 7.

Request:

```json
{
  "id": "co_1",
  "state": "archived"
}
```

Status: `implemented`

Headline: `company id and lifecycle active|paused|removed are required`

Returned body:

```json
{
  "company": null,
  "snapshotRequired": false
}
```

## 22. ListMonitoredCompanies (confirmation)

Step 7.

Request:

```json
{}
```

Status: `implemented`

Headline: `4 companies`

Returned body:

```json
{
  "companies": [
    {
      "id": "co_1",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "0001331451",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "second pass chicago",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_4",
      "name": "Federal Home Loan Bank of Chicago",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "second chicago row",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_2",
      "name": "Federal Home Loan Bank of Indianapolis",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "partial",
      "notes": "renamed to indianapolis",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "co_3",
      "name": "Northwind Example Holdings",
      "ticker": "",
      "cik": "",
      "lifecycle": "active",
      "coverage": "none",
      "notes": "not in snapshot",
      "createdAt": "2026-12-12T00:00:00Z",
      "updatedAt": "2026-12-12T00:00:00Z"
    }
  ],
  "nextCursor": "",
  "snapshot": {
    "generation": "8"
  }
}
```

## 23. SubmitReport

Step 8.

Request:

```json
{
  "message": "coverage check for chicago filing",
  "category": "coverage"
}
```

Status: `implemented`

Headline: `rpt_1`

Returned body:

```json
{
  "advisoryUrl": "",
  "notice": "Stored only on this machine.",
  "reportId": "rpt_1",
  "status": "stored_locally"
}
```

## 24. SubmitErrorReport

Step 9.

Request:

```json
{
  "message": "indianapolis accession looks incomplete",
  "storyId": "story-42",
  "url": "https://example.org/story-42",
  "contact": "reviewer@example.org"
}
```

Status: `implemented`

Headline: `err_1`

Returned body:

```json
{
  "reportId": "err_1",
  "status": "stored_locally"
}
```

## 25. SubmitErrorReport

Step 10.

Request:

```json
{
  "message": "indianapolis accession looks incomplete",
  "website": "https://spam.example.org"
}
```

Status: `implemented`

Headline: `honeypot website field was set`

Returned body:

```json
{
  "reportId": "",
  "status": "rejected"
}
```

## 26. ReviewErrorReport

Step 11.

Request:

```json
{
  "reportId": "err_1",
  "decision": "accept",
  "publicNote": "Accepted after a second look"
}
```

Status: `implemented`

Headline: `accepted`

Returned body:

```json
{
  "report": {
    "id": "err_1",
    "storyId": "story-42",
    "url": "https://example.org/story-42",
    "message": "indianapolis accession looks incomplete",
    "contact": "reviewer@example.org",
    "status": "accepted",
    "publicNote": "Accepted after a second look",
    "createdAt": "2026-12-12T00:00:00Z",
    "reviewedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 27. SubmitErrorReport

Step 12.

Request:

```json
{
  "message": "chicago note needs a source"
}
```

Status: `implemented`

Headline: `err_2`

Returned body:

```json
{
  "reportId": "err_2",
  "status": "stored_locally"
}
```

## 28. ReviewErrorReport

Step 12.

Request:

```json
{
  "reportId": "err_2",
  "decision": "reject",
  "publicNote": "Rejected, source missing"
}
```

Status: `implemented`

Headline: `rejected`

Returned body:

```json
{
  "report": {
    "id": "err_2",
    "storyId": "",
    "url": "",
    "message": "chicago note needs a source",
    "contact": "",
    "status": "rejected",
    "publicNote": "Rejected, source missing",
    "createdAt": "2026-12-12T00:00:00Z",
    "reviewedAt": "2026-12-12T00:00:00Z"
  }
}
```

## 29. ListErrorReports (confirmation)

Step 12.

Request:

```json
{}
```

Status: `implemented`

Headline: `2 reports`

Returned body:

```json
{
  "reports": [
    {
      "id": "err_1",
      "storyId": "story-42",
      "url": "https://example.org/story-42",
      "message": "indianapolis accession looks incomplete",
      "contact": "reviewer@example.org",
      "status": "accepted",
      "publicNote": "Accepted after a second look",
      "createdAt": "2026-12-12T00:00:00Z",
      "reviewedAt": "2026-12-12T00:00:00Z"
    },
    {
      "id": "err_2",
      "storyId": "",
      "url": "",
      "message": "chicago note needs a source",
      "contact": "",
      "status": "rejected",
      "publicNote": "Rejected, source missing",
      "createdAt": "2026-12-12T00:00:00Z",
      "reviewedAt": "2026-12-12T00:00:00Z"
    }
  ],
  "state": "local"
}
```

## 30. RegisterWebhook

Step 13.

Request:

```json
{
  "url": "https://hooks.example.org/company-events",
  "event_type": "company.updated"
}
```

Status: `implemented`

Headline: `wh_1`

Returned body:

```json
{
  "secret": "<redacted>",
  "subscriberId": "wh_1"
}
```

## 31. ListWebhooks (confirmation)

Step 13.

Request:

```json
{}
```

Status: `implemented`

Headline: `1 webhooks; delivery disabled`

Returned body:

```json
{
  "webhooks": [
    {
      "subscriberId": "wh_1",
      "callbackUrl": "https://hooks.example.org/company-events",
      "eventType": "company.updated",
      "createdAt": "2026-12-12T00:00:00Z"
    }
  ]
}
```

## 32. CreateMonitoredCompany

Step 14.

Request:

```json
{
  "name": "\t"
}
```

Status: `implemented`

Headline: `name is required; nothing was stored`

Returned body:

```json
{
  "company": null
}
```

Stored nothing: true

## 33. UpdateMonitoredCompany

Step 14.

Request:

```json
{
  "id": "co_missing",
  "name": "Federal Home Loan Bank of Chicago"
}
```

Status: `implemented`

Headline: `company not found`

Returned body:

```json
{
  "company": null
}
```

Stored nothing: true

## 34. SetMonitoredCompanyState

Step 14.

Request:

```json
{
  "state": "paused"
}
```

Status: `implemented`

Headline: `company id and lifecycle active|paused|removed are required`

Returned body:

```json
{
  "company": null,
  "snapshotRequired": false
}
```

Stored nothing: true

## 35. SetMonitoredCompanyState

Step 14.

Request:

```json
{
  "id": "co_1"
}
```

Status: `implemented`

Headline: `company id and lifecycle active|paused|removed are required`

Returned body:

```json
{
  "company": null,
  "snapshotRequired": false
}
```

Stored nothing: true

## 36. ImportMonitoredCompanyBatch

Step 14.

Request:

```json
{
  "rows": []
}
```

Status: `implemented`

Headline: `created 0, rejected 0`

Returned body:

```json
{
  "createdCount": 0,
  "rejectedCount": 0,
  "replayedCount": 0,
  "results": []
}
```

Stored nothing: true

## 37. GetCompanyCoverage

Step 14.

Request:

```json
{
  "company_id": "co_missing"
}
```

Status: `implemented`

Headline: `company not found`

Returned body:

```json
{
  "companyId": "co_missing",
  "coverage": null
}
```

Stored nothing: true

## 38. GetCompanyMaterialEvent

Step 14.

Request:

```json
{
  "impact_id": "imp_missing"
}
```

Status: `implemented`

Headline: `impact not found`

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

Stored nothing: true

## 39. SubmitReport

Step 14.

Request:

```json
{
  "message": "   ",
  "category": "coverage"
}
```

Status: `implemented`

Headline: `message required`

Returned body:

```json
{
  "advisoryUrl": "",
  "notice": "message is required",
  "reportId": "",
  "status": "rejected"
}
```

Stored nothing: true

## 40. SubmitErrorReport

Step 14.

Request:

```json
{
  "storyId": "story-42"
}
```

Status: `implemented`

Headline: `message required`

Returned body:

```json
{
  "reportId": "",
  "status": "rejected"
}
```

Stored nothing: true

## 41. ReviewErrorReport

Step 14.

Request:

```json
{
  "decision": "accept"
}
```

Status: `implemented`

Headline: `reportId and decision accept|reject are required`

Returned body:

```json
{
  "report": null
}
```

Stored nothing: true

## 42. RegisterWebhook

Step 14.

Request:

```json
{
  "url": "https://hooks.example.org/other"
}
```

Status: `implemented`

Headline: `callbackUrl and eventType are required`

Returned body:

```json
{
  "secret": "",
  "subscriberId": ""
}
```

Stored nothing: true

## 43. RegisterWebhook

Step 14.

Request:

```json
{
  "event_type": "company.updated"
}
```

Status: `implemented`

Headline: `callbackUrl and eventType are required`

Returned body:

```json
{
  "secret": "",
  "subscriberId": ""
}
```

Stored nothing: true
