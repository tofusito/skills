---
name: order-tracking
description: Track online orders end to end - collect every open order from store and carrier emails or accounts, cross the store status with the carrier tracking, flag late or stuck parcels and draft claims - without changing any delivery. Use when the user asks where their orders or parcels are, what is arriving, whether something is late, or to follow up a shipment.
---

# Order tracking

## 1. Collect every open order

Search email for order confirmations, shipping notices and carrier messages from the last 60 days. One row per
order, not per email: store, order number, items, order date, promised date, carrier, tracking number.

## 2. Cross store and carrier

The store status ("shipped") is often behind or ahead of the carrier. Open the tracking link from the email (or the
carrier's public tracking page) and read the latest scan: date, place, status.

| Store | Order | Item | Promised | Carrier status (date) | Flag |

Flags:
- **Late**: past the promised date and not delivered.
- **Stuck**: no new scan for 3 working days.
- **Action needed**: failed delivery, held at a pickup point (with the deadline), customs or payment due.
- **Delivered?**: carrier says delivered but the user has not confirmed.

## 3. Report

Worst first. Each flagged order gets the next step: wait until a date, contact the store, collect at a point.
Mark what you could not verify (no tracking page, login needed) as unverified.

## 4. Claims

Draft the message to the store or carrier with order number, dates and the tracking evidence. The user sends it.

## Never

Change the address, the delivery date or the pickup point, cancel, return or pay customs without an explicit
request. Do not share the tracking number or address outside the task.
