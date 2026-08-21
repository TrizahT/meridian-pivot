# Scope Delta Analysis

## Client Change

The original requirement was to synchronize warehouse inventory by polling the warehouse API every five minutes.

During the sprint, the client announced that the polling method would be discontinued within 48 hours. The synchronization mechanism therefore had to change from periodic polling to a webhook push model without extending the deadline.

## Original Scope

The original architecture was:

Warehouse API
→ Poll every 5 minutes
→ Update stock cache
→ Expose stock query endpoint

The original implementation used a polling function to request the latest warehouse inventory and update the local cache.

## Changed Scope

The revised architecture is:

Warehouse
→ Webhook POST request
→ HMAC signature verification
→ Update stock cache
→ Expose stock query endpoint

The polling mechanism was removed. A webhook endpoint was introduced to receive stock changes, verify the request signature, and update the cache.

## Scope Delta

### Dropped

- Five-minute warehouse polling.
- The polling loop and its scheduled requests.

### Modified

- The inventory synchronization mechanism.
- The process responsible for updating the stock cache.

### Added

- Webhook endpoint.
- HMAC-SHA256 signature verification.
- Webhook request validation.
- Webhook-based cache updates.

## Reprioritized Backlog

The webhook implementation became the highest priority after the client announced the polling change.

Non-essential interface improvements were deprioritized so that the core inventory synchronization service could meet the unchanged deadline.

## Trade-offs

The webhook approach removes the delay associated with waiting for the next polling interval and avoids repeatedly requesting the warehouse API when no stock changes have occurred.

However, the new approach depends on the warehouse successfully delivering webhook events. It also requires secure signature verification and handling of invalid requests.

The decision was to prioritize reliable and secure event processing over retaining the original polling mechanism as a fallback.

## Regression Check

The existing inventory query endpoint remained functional after the architectural change.

Tests confirmed that:

- A valid webhook updates the stock cache.
- A valid updated stock value can be retrieved through the existing query endpoint.
- An invalid webhook signature is rejected.
- An unknown product returns a not-found response.
- The obsolete polling mechanism is no longer running.

## Final Outcome

The revised implementation meets the new client requirement by replacing warehouse polling with a verified webhook push model while retaining the inventory query functionality.