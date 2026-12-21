"""Payment intent state machine.

Amounts are integer cents. Timestamps are integer seconds.
A refund is allowed when timestamp - succeeded_at is between 0 and refund_window.
"""


def process_payments(operations, refund_window):
    if type(operations) is not list or type(refund_window) is not int or refund_window < 0:
        return {"results": [{"ok": False, "intent_id": None, "reason": "invalid input"}], "customers": {}}

    intents = {}
    paid = {}
    refunded = {}
    results = []

    def finish(ok, intent_id, **extra):
        row = {"ok": ok, "intent_id": intent_id}
        row.update(extra)
        results.append(row)

    for op in operations:
        if type(op) is not dict:
            finish(False, None, reason="invalid operation")
            continue

        kind = op.get("op")
        intent_id = op.get("intent_id")
        record = intents.get(intent_id)
        amount = op.get("amount")
        timestamp = op.get("timestamp")

        if kind == "create":
            customer_id = op.get("customer_id")
            if type(intent_id) is not str or intent_id.strip() == "" or type(customer_id) is not str or customer_id.strip() == "":
                finish(False, intent_id, reason="invalid id")
            elif type(amount) is not int or amount <= 0:
                finish(False, intent_id, reason="invalid amount")
            elif intent_id in intents:
                finish(False, intent_id, reason="duplicate intent id")
            else:
                intents[intent_id] = {
                    "customer_id": customer_id,
                    "amount": amount,
                    "status": "CREATED",
                    "succeeded_at": None,
                    "refunded": 0,
                }
                paid.setdefault(customer_id, 0)
                refunded.setdefault(customer_id, 0)
                finish(True, intent_id, status="CREATED")

        elif kind == "attempt":
            if record is None:
                finish(False, intent_id, reason="intent not found")
            elif record["status"] != "CREATED":
                finish(False, intent_id, reason="invalid state transition")
            else:
                record["status"] = "PROCESSING"
                finish(True, intent_id, status="PROCESSING")

        elif kind == "succeed":
            if record is None:
                finish(False, intent_id, reason="intent not found")
            elif type(timestamp) is not int:
                finish(False, intent_id, reason="invalid timestamp")
            elif record["status"] != "PROCESSING":
                finish(False, intent_id, reason="invalid state transition")
            else:
                record["status"] = "SUCCEEDED"
                record["succeeded_at"] = timestamp
                paid[record["customer_id"]] += record["amount"]
                finish(True, intent_id, status="SUCCEEDED")

        elif kind == "fail":
            if record is None:
                finish(False, intent_id, reason="intent not found")
            elif record["status"] != "PROCESSING":
                finish(False, intent_id, reason="invalid state transition")
            else:
                record["status"] = "FAILED"
                finish(True, intent_id, status="FAILED")

        elif kind == "refund":
            if record is None:
                finish(False, intent_id, reason="intent not found")
            elif record["status"] not in ("SUCCEEDED", "PARTIALLY_REFUNDED"):
                finish(False, intent_id, reason="only successful payments can be refunded")
            elif type(amount) is not int or amount <= 0:
                finish(False, intent_id, reason="invalid amount")
            elif type(timestamp) is not int or timestamp < record["succeeded_at"] or timestamp - record["succeeded_at"] > refund_window:
                finish(False, intent_id, reason="refund deadline passed")
            elif amount > record["amount"] - record["refunded"]:
                finish(False, intent_id, reason="refund exceeds remaining amount")
            else:
                record["refunded"] += amount
                refunded[record["customer_id"]] += amount
                record["status"] = "REFUNDED" if record["refunded"] == record["amount"] else "PARTIALLY_REFUNDED"
                finish(True, intent_id, status=record["status"], refunded=record["refunded"])

        else:
            finish(False, intent_id, reason="unknown operation")

    customers = {}
    for customer_id in paid:
        customers[customer_id] = {
            "total_paid": paid[customer_id],
            "total_refunded": refunded[customer_id],
            "net": paid[customer_id] - refunded[customer_id],
        }
    return {"results": results, "customers": customers, "intents": intents}


def main():
    window = 600
    outcome = process_payments([
        {"op": "create", "intent_id": "pi_1", "customer_id": "c1", "amount": 1000, "timestamp": 50},
        {"op": "attempt", "intent_id": "pi_1", "timestamp": 60},
        {"op": "succeed", "intent_id": "pi_1", "timestamp": 100},
        {"op": "refund", "intent_id": "pi_1", "amount": 400, "timestamp": 150},
        {"op": "create", "intent_id": "pi_2", "customer_id": "c2", "amount": 500, "timestamp": 50},
        {"op": "attempt", "intent_id": "pi_2", "timestamp": 60},
        {"op": "fail", "intent_id": "pi_2", "timestamp": 70},
    ], window)
    print(outcome["customers"])
    assert outcome["customers"]["c1"] == {"total_paid": 1000, "total_refunded": 400, "net": 600}
    assert outcome["customers"]["c2"] == {"total_paid": 0, "total_refunded": 0, "net": 0}
    assert outcome["intents"]["pi_1"]["status"] == "PARTIALLY_REFUNDED"
    assert outcome["intents"]["pi_2"]["status"] == "FAILED"
    print("example checks passed")


if __name__ == "__main__":
    main()
