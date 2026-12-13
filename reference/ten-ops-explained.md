# What the 10 local results mean

These are results from this collector. They are not calls to WorldMonitor, and they do not recreate WorldMonitor's own products.

The 10 operations are CreateMonitoredCompany, UpdateMonitoredCompany, SetMonitoredCompanyState, ImportMonitoredCompanyBatch, GetCompanyCoverage, GetCompanyMaterialEvent, RegisterWebhook, ReviewErrorReport, SubmitErrorReport, and SubmitReport.

They work when they are given real inputs. They store and read data on this machine.

Using the second test:

- CreateMonitoredCompany saved a company on a temporary local list. Federal Home Loan Bank of Chicago was saved as co_1, and because its name matched a stored SEC filing, its coverage was partial. QX was saved as co_2 with coverage none, because no stored filing matched that name.
- GetCompanyCoverage reported that match. For Chicago it returned partial, from the stored ListMaterialEvents filings.
- GetCompanyMaterialEvent returned the matched filing itself. For Chicago that was the 8-K accession 0001331451-26-000232, item 2.03. The direction stayed unknown and the confidence stayed empty, so this is a filing record, not a judgment about whether the event was good or bad.
- UpdateMonitoredCompany renamed co_2 from QX to Federal Home Loan Bank of Indianapolis. Coverage then became partial, and the matched filing was accession 0001331754-26-000242.
- ImportMonitoredCompanyBatch added several companies at once. It created Northwind Example Holdings and a second Chicago row, and rejected the row that had no name. Northwind was stored, but with coverage none, because it is not in the stored filings.
- SetMonitoredCompanyState changed Chicago to removed, then paused, then active. A removed company is hidden from the ordinary list, but it can still be found by asking for removed companies. archived was refused, and Chicago stayed active.
- SubmitReport saved a note locally as rpt_1. The reply says it was stored only on this machine.
- SubmitErrorReport saved a correction locally as err_1. A request that filled the hidden website field was treated as spam and stored nothing.
- ReviewErrorReport marked err_1 accepted, with the note "Accepted after a second look", and marked err_2 rejected, with the note "Rejected, source missing".
- RegisterWebhook saved a local subscriber, wh_1, and returned a secret. The webhook list showed the address and event type, without the secret. Delivery stayed disabled, so nothing was sent.

Every call, including the refusals, came back with the status implemented. That only means the local handler ran. The headline and the body say whether the request was accepted. One incomplete case is not worded as a refusal: an import with no rows returns "created 0, rejected 0" and stores nothing.

The first test, with PACCAR, Castle Biosciences, and Atlanta, showed the same behavior. Together they show the local company list, reports, and webhook record can be written and read. They do not show that these match WorldMonitor's request format or responses.

## Data they use

None of the 10 fetch public data when they run. They only use data already stored, plus the inputs given to them.

Five of them use the SEC 8-K filings that the collector stored earlier under ListMaterialEvents:

- CreateMonitoredCompany, UpdateMonitoredCompany, and ImportMonitoredCompanyBatch save the company locally, then match its name or CIK against those stored filings. A match sets coverage to partial and saves the filing as a local event.
- GetCompanyCoverage reads that match and reports which stored source covered the company.
- GetCompanyMaterialEvent returns the stored filing that was attached to the company.

If that SEC snapshot were missing, those five would still run, but no company would match a filing, so coverage would stay none.

The other five use only local records and the request itself. SetMonitoredCompanyState changes a saved company's lifecycle. SubmitReport and SubmitErrorReport save the message sent to them. ReviewErrorReport updates a saved error report. RegisterWebhook saves the callback address and a secret, and does not contact that address.

## What they are meant to do in the WorldMonitor API

In the WorldMonitor API, these 10 are mostly account and support functions, not analyses. They manage a company watchlist, collect feedback, or register a notification address.

Six belong to company monitoring, and the spec says that runtime stays disabled until dependency #6003 passes:

- CreateMonitoredCompany creates a company record on the caller's account.
- UpdateMonitoredCompany applies a limited change to that record.
- SetMonitoredCompanyState moves it between active, paused, and removed.
- ImportMonitoredCompanyBatch imports up to 100 company rows, with a result for each row.
- GetCompanyCoverage returns the current coverage state for one monitored company, including whether an assessment is ready and which monitoring providers were used.
- GetCompanyMaterialEvent returns one material event for that company, its impact, and references to the evidence.

The other four are not analysis either:

- SubmitReport stores one structured report for a person to review. It is never acted on automatically.
- SubmitErrorReport stores a reader's report that a label or story is wrong, for an operator to review.
- ReviewErrorReport lets an operator accept or reject that report. If it is accepted, the public note is added to the label log.
- RegisterWebhook is a shipping endpoint. It subscribes a callback URL to an event type, such as a chokepoint disruption, and returns a secret. It requires an active Pro subscription.

The local versions do the storage part of this, but not the product around it. The company operations keep a local list and attach already stored SEC filings. They do not run WorldMonitor's company assessment. The reports stay on the machine, with no operator workflow. The webhook is saved, but nothing is delivered.
