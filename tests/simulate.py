"""Local simulation of DeliveryProof state machine + verdict parsing.
Run: python3 tests/simulate.py  (plain python3, no GenLayer needed)"""
import json

def parse(raw):
    try:
        data = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
        v = str(data.get("verdict", "")).upper()
        if v not in ("DELIVERED", "NOT_DELIVERED", "UNCLEAR"):
            raise ValueError
        return v, max(0, min(100, int(data.get("confidence", 50))))
    except Exception:
        return "UNCLEAR", 50

class Order:
    def __init__(self):
        self.status, self.verdict = "open", ""
    def ship(self):
        assert self.status in ("open", "shipped"); self.status = "shipped"
    def confirm(self):
        assert self.status == "shipped"; self.status, self.verdict = "confirmed", "DELIVERED"
    def claim(self):
        assert self.status == "shipped"; self.status = "claimed"
    def verify(self, raw):
        assert self.status == "claimed"
        self.verdict, conf = parse(raw); self.status = "verified"; return self.verdict, conf

checks = []
def check(name, cond):
    checks.append(cond); print(("PASS" if cond else "FAIL"), name)

o = Order(); o.ship(); o.confirm()
check("confirm -> DELIVERED", o.verdict == "DELIVERED")

o = Order(); o.ship(); o.claim()
v, c = o.verify('{"verdict":"DELIVERED","confidence":92,"reason":"tracking matches"}')
check("strong evidence -> DELIVERED 92", (v, c) == ("DELIVERED", 92))

o = Order(); o.ship(); o.claim()
v, c = o.verify('{"verdict":"NOT_DELIVERED","confidence":10,"reason":"wrong city"}')
check("wrong destination -> NOT_DELIVERED", v == "NOT_DELIVERED")

o = Order(); o.ship(); o.claim()
v, c = o.verify('{"verdict":"UNCLEAR","confidence":45,"reason":"vague photo"}')
check("thin evidence -> UNCLEAR", v == "UNCLEAR")

check("broken JSON -> UNCLEAR fallback", parse("not json") == ("UNCLEAR", 50))

o = Order(); o.ship(); o.confirm()
try:
    o.confirm(); check("double confirm rejected", False)
except AssertionError:
    check("double confirm rejected", True)

print(f"{sum(checks)}/{len(checks)} PASS")
assert all(checks)
