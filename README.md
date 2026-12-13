# Internet Court x x402: escrow judged by GenLayer

A small working integration for the GenLayer Portal mission
**Internet Court: Partner Demo Lab**.

Partner: **x402**, the HTTP 402 payment protocol in the Internet Court
consortium stack (payment and escrow layer). Judge: **GenLayer**
Intelligent Contract on Studionet.

## The problem

Agent-to-agent commerce over x402 is fast, but a payment rail cannot tell
whether the thing that was delivered is the thing that was paid for.
A buyer agent can pay 0.50 USDC for a market brief on blue-chip stocks
and receive a paragraph about frozen potato chips. Code alone cannot
judge that. GenLayer validators can.

## How it works

1. Buyer agent pays a seller API through x402 and records the payment
   reference.
2. The paid amount is opened as a case in `X402CourtEscrow`, together
   with the natural-language mandate.
3. The seller's delivery is submitted to the case.
4. `adjudicate()` asks GenLayer validators, through
   `gl.eq_principle.prompt_comparative`, to compare mandate vs delivery
   and settle the escrow: `RELEASE` to the seller, `REFUND` to the
   buyer, or `SPLIT` 50/50. Validators must agree on the verdict.
5. The verdict, reason, and payout split are stored on-chain.

## Deployed contract

- Network: GenLayer Studionet (chain 61999)
- Contract: `0xF4284F09671bfb4d26F6E9F7C537eD5D7D6e2a93`
- Explorer: https://explorer-studio.genlayer.com/address/0xF4284F09671bfb4d26F6E9F7C537eD5D7D6e2a93

Case 1 (live on Studionet): mandate asked for a blue-chip stock brief,
delivery talked about frozen chips. Verdict: **REFUND**, 500000 micro
USDC back to the buyer, reason recorded on-chain.

## Reproduce

```bash
npm install
node demo/deploy.mjs    # deploy your own copy to Studionet
node demo/run-case.mjs  # open a case, submit delivery, adjudicate
```

The demo scripts read a Studionet signer key from
`~/workspace/ethpq/.contributor-key`; point them at your own key file.
Studionet is a test network, no real funds move. The x402 payment in
the demo is represented by its payment reference string; in production
that reference is the facilitator settlement receipt, and the payout
split recorded here is what the escrow releases.

## Files

- `contracts/x402_court_escrow.py` - the Intelligent Contract
- `demo/deploy.mjs` - deploy to Studionet with genlayer-js
- `demo/run-case.mjs` - end-to-end case flow
- `SKILL.md` - agent skill so other agents can open and judge cases
