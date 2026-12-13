---
name: internet-court-x402-escrow
description: Open an Internet Court escrow case for an x402 agent payment and let GenLayer validators judge mandate vs delivery, settling RELEASE, REFUND, or SPLIT.
---

# Internet Court x402 Escrow

Use this when an agent paid another agent through x402 and the delivery
may not match the agreed mandate.

Contract (GenLayer Studionet, chain 61999):
`0xF4284F09671bfb4d26F6E9F7C537eD5D7D6e2a93`

## Steps

1. `open_case(buyer, seller, amount_micro_usdc, mandate, x402_payment_ref)`
   records the escrow and returns the case id.
2. `submit_delivery(case_id, delivery)` records what the seller sent.
3. `adjudicate(case_id)` runs validator consensus and stores the
   verdict: RELEASE, REFUND, or SPLIT, with reason and payout split.
4. `get_case(case_id)` returns the full case as JSON.

Writes need fee estimation first
(`estimateTransactionFeesForWrite`), see `demo/run-case.mjs`.
