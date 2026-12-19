# GenLayer Portal — Builder Contribution Draft #2

**Title:** DeliveryProof — AI-Verified Proof of Delivery for Online Sellers (Intelligent Contract)

**Category:** Builder / Intelligent Contracts

**Description (paste into Notes/Description, under 1,000 chars):**

Original Intelligent Contract verifying proof of delivery for online sales with GenLayer LLM consensus. Seller records the order (item, destination, promise) and submits evidence: tracking notes, courier status, photo descriptions, chat confirmations. Buyer confirms receipt or claims a problem; on a claim, validators run an LLM verifier weighing evidence against the order and record DELIVERED, NOT_DELIVERED, or UNCLEAR with a 0-100 confidence score and reason. Equivalence principle requires agreement on the verdict word; defensive JSON parsing with UNCLEAR fallback; clean state machine; verdict-only, no real funds. Includes local simulation tests (6/6 pass) and Studio deployment docs. Test: deploy contracts/delivery_proof.py in GenLayer Studio, create_order, submit_evidence, claim_problem, verify_delivery, get_order.

**Evidence to attach:**
- GitHub repository: <paste after publishing>
- GenLayer explorer contract: <paste after deploying in Studio>
