# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

"""DeliveryProof — AI-verified proof of delivery for online sellers on GenLayer.

A seller records an order (what was sold, to whom, where it must arrive).
The seller then submits delivery evidence: tracking notes, courier status,
photo descriptions, chat confirmations. The buyer either confirms receipt or
claims the parcel never arrived / arrived wrong. On a claim, GenLayer
validators run an LLM verifier that weighs the evidence against the order
and records DELIVERED, NOT_DELIVERED, or UNCLEAR with a confidence score.

Verdict-only: no funds are held or moved. Testnet/Studio demonstration of
subjective evidence-checking that a conventional contract cannot do.
"""

import json
from dataclasses import dataclass

from genlayer import *


@allow_storage
@dataclass
class Order:
    seller: str
    buyer: str
    item: str
    destination: str
    promised_note: str
    evidence: str
    buyer_claim: str
    status: str  # open | shipped | confirmed | claimed | verified
    verdict: str  # "" | DELIVERED | NOT_DELIVERED | UNCLEAR
    verdict_reason: str
    confidence: u256  # 0-100


class DeliveryProof(gl.Contract):
    counter: u256
    orders: TreeMap[u256, Order]

    def __init__(self):
        self.counter = u256(0)

    def _get(self, order_id: u256) -> Order:
        if order_id not in self.orders:
            raise gl.vm.UserError("order not found")
        return self.orders[order_id]

    @gl.public.write
    def create_order(self, seller: str, buyer: str, item: str,
                     destination: str, promised_note: str) -> u256:
        if not item.strip() or not destination.strip():
            raise gl.vm.UserError("item and destination are required")
        if seller == buyer:
            raise gl.vm.UserError("seller and buyer must differ")
        oid = self.counter
        self.orders[oid] = Order(seller, buyer, item, destination,
                                 promised_note, "", "", "open", "", "", u256(0))
        self.counter = self.counter + u256(1)
        return oid

    @gl.public.write
    def submit_evidence(self, order_id: u256, evidence: str) -> None:
        o = self._get(order_id)
        if o.status not in ("open", "shipped"):
            raise gl.vm.UserError("evidence no longer accepted")
        if not evidence.strip():
            raise gl.vm.UserError("evidence is required")
        o.evidence = evidence
        o.status = "shipped"
        self.orders[order_id] = o

    @gl.public.write
    def confirm_receipt(self, order_id: u256) -> None:
        o = self._get(order_id)
        if o.status != "shipped":
            raise gl.vm.UserError("only a shipped order can be confirmed")
        o.status = "confirmed"
        o.verdict = "DELIVERED"
        o.verdict_reason = "Buyer confirmed receipt."
        o.confidence = u256(100)
        self.orders[order_id] = o

    @gl.public.write
    def claim_problem(self, order_id: u256, buyer_claim: str) -> None:
        o = self._get(order_id)
        if o.status != "shipped":
            raise gl.vm.UserError("only a shipped order can be claimed")
        if not buyer_claim.strip():
            raise gl.vm.UserError("buyer claim is required")
        o.buyer_claim = buyer_claim
        o.status = "claimed"
        self.orders[order_id] = o

    @gl.public.write
    def verify_delivery(self, order_id: u256) -> str:
        o = self._get(order_id)
        if o.status != "claimed":
            raise gl.vm.UserError("order is not claimed")
        item, destination = o.item, o.destination
        promised, evidence, claim = o.promised_note, o.evidence, o.buyer_claim

        def verify() -> str:
            prompt = f"""You verify proof of delivery for an online sale.

Item sold: {item}
Must arrive at: {destination}
Seller's promise: {promised}

Seller's delivery evidence (tracking, courier status, photos, chats):
{evidence}

Buyer's claim:
{claim}

Decide whether the evidence shows the right item reached the right place.
Reply with ONLY a JSON object:
{{"verdict": "DELIVERED" or "NOT_DELIVERED" or "UNCLEAR",
  "confidence": <integer 0-100>,
  "reason": "<one or two sentences>"}}
DELIVERED: evidence matches item and destination (confidence 80-100).
NOT_DELIVERED: evidence contradicts the order or shows failure (0-30).
UNCLEAR: evidence is thin, vague, or conflicting (31-79)."""
            return gl.nondet.exec_prompt(prompt).strip()

        raw = gl.eq_principle.prompt_comparative(
            verify,
            "The verdict field (DELIVERED, NOT_DELIVERED or UNCLEAR) must be "
            "identical; confidence may differ by at most 15; reason may differ.",
        )
        verdict, confidence, reason = self._parse(raw)
        o.verdict, o.confidence, o.verdict_reason = verdict, u256(confidence), reason
        o.status = "verified"
        self.orders[order_id] = o
        return verdict

    def _parse(self, raw: str):
        try:
            data = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
            verdict = str(data.get("verdict", "")).upper()
            if verdict not in ("DELIVERED", "NOT_DELIVERED", "UNCLEAR"):
                raise ValueError("bad verdict")
            confidence = max(0, min(100, int(data.get("confidence", 50))))
            return verdict, confidence, str(data.get("reason", ""))[:500]
        except Exception:
            return "UNCLEAR", 50, "Verifier output could not be parsed."

    @gl.public.view
    def get_order(self, order_id: u256) -> str:
        o = self._get(order_id)
        return json.dumps({
            "seller": o.seller, "buyer": o.buyer, "item": o.item,
            "destination": o.destination, "promised_note": o.promised_note,
            "evidence": o.evidence, "buyer_claim": o.buyer_claim,
            "status": o.status, "verdict": o.verdict,
            "verdict_reason": o.verdict_reason, "confidence": int(o.confidence),
        })

    @gl.public.view
    def total_orders(self) -> u256:
        return self.counter
