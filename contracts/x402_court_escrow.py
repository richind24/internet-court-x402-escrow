# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
import json


class X402CourtEscrow(gl.Contract):
    """Internet Court escrow for x402 agent payments, judged by GenLayer.

    Flow:
      1. Buyer agent pays a seller API through x402 (HTTP 402 payment flow).
      2. If the delivered result does not match the agreed mandate, the
         payment amount is recorded here as escrow and a case is opened.
      3. GenLayer validators adjudicate: RELEASE to seller, REFUND to
         buyer, or SPLIT the escrow, based on mandate vs delivery.
    """

    cases: TreeMap[str, str]
    case_count: u256

    def __init__(self):
        self.case_count = u256(0)

    @gl.public.write
    def open_case(
        self,
        buyer: str,
        seller: str,
        amount_micro_usdc: u256,
        mandate: str,
        x402_payment_ref: str,
    ) -> str:
        case_id = str(int(self.case_count) + 1)
        self.case_count = u256(int(self.case_count) + 1)
        case = {
            "id": case_id,
            "buyer": buyer,
            "seller": seller,
            "amount_micro_usdc": int(amount_micro_usdc),
            "mandate": mandate,
            "x402_payment_ref": x402_payment_ref,
            "delivery": "",
            "status": "OPEN",
            "verdict": "",
            "reason": "",
            "payout_buyer_micro_usdc": 0,
            "payout_seller_micro_usdc": 0,
        }
        self.cases[case_id] = json.dumps(case)
        return case_id

    @gl.public.write
    def submit_delivery(self, case_id: str, delivery: str) -> None:
        case = json.loads(self.cases[case_id])
        if case["status"] != "OPEN":
            raise Exception("case is not open")
        case["delivery"] = delivery
        case["status"] = "DELIVERED"
        self.cases[case_id] = json.dumps(case)

    @gl.public.write
    def adjudicate(self, case_id: str) -> str:
        case = json.loads(self.cases[case_id])
        if case["status"] not in ("OPEN", "DELIVERED"):
            raise Exception("case already decided")
        mandate = case["mandate"]
        delivery = case["delivery"] or "(seller delivered nothing)"

        def judge() -> str:
            prompt = f"""You are the Internet Court judge for an agent-to-agent x402 payment.

The buyer agent paid for this mandate:
{mandate}

The seller agent delivered:
{delivery}

Decide how the escrowed payment should be settled:
- RELEASE: the delivery substantially fulfils the mandate, seller gets paid.
- REFUND: the delivery does not fulfil the mandate, buyer gets refunded.
- SPLIT: the delivery partially fulfils the mandate, escrow is split 50/50.

Answer with ONLY a JSON object, no other text:
{{"verdict": "RELEASE" or "REFUND" or "SPLIT", "reason": "one short sentence"}}"""
            return gl.nondet.exec_prompt(prompt)

        result = gl.eq_principle.prompt_comparative(
            judge,
            principle="Both answers must give the same verdict (RELEASE, REFUND, or SPLIT). The wording of the reason may differ.",
        )
        try:
            parsed = json.loads(result)
            verdict = str(parsed.get("verdict", "")).upper()
            reason = str(parsed.get("reason", ""))[:300]
        except Exception:
            verdict = "REFUND"
            reason = "Judge output could not be parsed; escrow returned to buyer."
        if verdict not in ("RELEASE", "REFUND", "SPLIT"):
            verdict = "REFUND"
            reason = "Invalid verdict; escrow returned to buyer."

        amount = int(case["amount_micro_usdc"])
        if verdict == "RELEASE":
            case["payout_seller_micro_usdc"] = amount
            case["payout_buyer_micro_usdc"] = 0
        elif verdict == "REFUND":
            case["payout_buyer_micro_usdc"] = amount
            case["payout_seller_micro_usdc"] = 0
        else:
            case["payout_seller_micro_usdc"] = amount // 2
            case["payout_buyer_micro_usdc"] = amount - amount // 2
        case["verdict"] = verdict
        case["reason"] = reason
        case["status"] = "DECIDED"
        self.cases[case_id] = json.dumps(case)
        return verdict

    @gl.public.view
    def get_case(self, case_id: str) -> str:
        return self.cases[case_id]

    @gl.public.view
    def total_cases(self) -> u256:
        return self.case_count
