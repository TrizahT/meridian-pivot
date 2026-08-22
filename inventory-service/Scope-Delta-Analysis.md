# Scope Delta Analysis

## Client

Solstice Events Co.

## Original Requirement

The original kiosk service used a synchronous REST API provided by the badge-printer vendor.

The expected workflow was:

Staff scans attendee QR code → kiosk calls printer API → kiosk waits for the print success response → attendee is marked as checked in.

The system also had to prevent an attendee who had already been checked in from receiving a second badge.

## Pivot

The badge-printer vendor deprecated the synchronous API with no deadline extension.

The new requirement was to use an asynchronous architecture. The kiosk must publish a print request to a message queue and expose a webhook endpoint that receives a callback when the printer completes the job.

The attendee must remain in a pending state until the webhook confirmation is received.

## Original Scope

* Synchronous printer REST call.
* Wait for immediate printer response.
* Mark attendee as checked in after successful print response.
* Duplicate-scan protection.

## New Scope

* Asynchronous message queue for print requests.
* Webhook endpoint for printer callbacks.
* Webhook signature verification.
* PENDING attendee state.
* PRINTED/Checked In state after webhook confirmation.
* Duplicate-scan protection while pending and after printing.
* Protection against callbacks belonging to old print jobs.

## Scope Delta

### Dropped

* Synchronous printer API call.
* Waiting for an immediate printer response.

### Modified

* Attendee check-in state management.
* Badge printing workflow.
* Duplicate-scan handling.

### Added

* Message queue.
* Asynchronous printer worker.
* Printer webhook callback.
* HMAC-SHA256 webhook verification.
* PENDING state.
* Job ID tracking.
* Out-of-order webhook protection.
* UI polling/status update for the pending-to-checked-in transition.

## Cost of the Pivot

The pivot required replacing the original synchronous printing flow with an asynchronous architecture.

Development effort was required to implement the message queue, printer worker, webhook callback, signature verification, job tracking, pending state and regression tests.

The UI also had to change because the check-in result could no longer be displayed immediately after the scan.

Additional testing was required for duplicate scans, invalid webhook signatures and callbacks belonging to an old job.

The core attendee records and QR-scan entry point could be retained, reducing the amount of functionality that needed to be rebuilt.

## Trade-offs

The asynchronous design prevents the kiosk from blocking while waiting for the printer and better reflects the vendor's new API model.

However, the system now depends on successful asynchronous message delivery and webhook callbacks. Additional state management is therefore required to prevent duplicate badges and incorrectly processed callbacks.

The implementation prioritised the new mandatory architecture over non-essential interface features because the deadline did not change.

## Regression Checks

The following were tested:

* A valid attendee scan creates a PENDING print job.
* The printer worker processes the queued job.
* A valid webhook changes the attendee from PENDING to PRINTED.
* The UI displays Printing pending before confirmation.
* The UI displays Checked In after confirmation.
* A duplicate scan of a PENDING attendee is rejected.
* A duplicate scan of a PRINTED attendee is rejected.
* An invalid webhook signature is rejected.
* A callback containing an old job ID is ignored.
* At least three test attendees can be processed.

## Final Outcome

The final implementation satisfies the revised asynchronous specification by replacing the synchronous printer interaction with a message queue and verified webhook callback while retaining duplicate-scan protection and the attendee check-in workflow.
