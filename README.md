# DeliveryProof — AI-Verified Proof of Delivery for Online Sellers

An original [GenLayer](https://genlayer.com) Intelligent Contract that checks
whether an online order really arrived, using LLM consensus.

A seller records the order (item, destination, promise) and submits delivery
evidence — tracking notes, courier status, photo descriptions, chat
confirmations. The buyer confirms receipt, or claims a problem. On a claim,
validators run an LLM verifier that weighs the evidence against the order
and records **DELIVERED**, **NOT_DELIVERED**, or **UNCLEAR** with a 0–100
confidence score and a written reason.

Why GenLayer: "does this messy pile of tracking text and photos prove the
right parcel reached the right address?" is a subjective judgment a
conventional smart contract cannot make. The equivalence principle
(`prompt_comparative`) requires validators to agree on the verdict word
while allowing confidence and wording to vary slightly.

Design notes:
- Defensive JSON parsing with an UNCLEAR fallback — malformed model output
  can never brick an order.
- Clean state machine: open → shipped → confirmed / claimed → verified,
  with guards against out-of-order calls.
- Verdict-only: no real funds held or moved; safe for Studio/testnet and
  ready to compose with a future escrow or marketplace layer.

## Deploy (GenLayer Studio)
1. Open https://studio.genlayer.com, add `contracts/delivery_proof.py`.
2. Deploy with no constructor arguments.
3. `create_order(seller, buyer, item, destination, promised_note)`
4. `submit_evidence(order_id, evidence)`
5. Buyer: `confirm_receipt(order_id)` or `claim_problem(order_id, claim)`
6. `verify_delivery(order_id)`, then read `get_order(order_id)`.

## Local test
```
python3 tests/simulate.py
```
Exercises confirm / DELIVERED / NOT_DELIVERED / UNCLEAR / fallback paths.

## Deployment (Studionet, chain 61999)

- Contract: `0x20A1bdD5D1dF80e39f741940a108Ef984eaa1825`
- Explorer: https://explorer-studio.genlayer.com/address/0x20A1bdD5D1dF80e39f741940a108Ef984eaa1825
- Deploy tx: https://explorer-studio.genlayer.com/tx/0x5b078dc2957489ff6a7f9812d8d795bc631ba375bd0549c8f8d4975635a2321b
- Source: `contracts/delivery_proof.py` in this repository (matching revision).
