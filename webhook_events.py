events = {}

EVENT_STATUS = {
    "payment_succeeded": "SUCCEEDED",
    "payment_failed": "FAILED",
    "payment_refunded": "REFUNDED",
}


def validate_event(event_id, payment_id, event_type, created_at):
    if type(event_id) is not str or event_id.strip() == "":
        return False
    if type(payment_id) is not str or payment_id.strip() == "":
        return False
    if event_type not in EVENT_STATUS:
        return False
    if type(created_at) is not int:
        return False
    return True


def record_event(event_id, payment_id, event_type, created_at):
    if not validate_event(event_id, payment_id, event_type, created_at):
        return "rejected"
    if event_id in events:
        return "duplicate"
    events[event_id] = {
        "event_id": event_id,
        "payment_id": payment_id,
        "event_type": event_type,
        "created_at": created_at,
    }
    return "accepted"


def record_events(incoming):
    """Part 1. Record each event and return accepted, rejected, or duplicate."""
    if type(incoming) is not list:
        return [{"event_id": None, "result": "rejected"}]
    results = []
    for event in incoming:
        if type(event) is not dict:
            results.append({"event_id": None, "result": "rejected"})
            continue
        event_id = event.get("event_id")
        payment_id = event.get("payment_id")
        event_type = event.get("event_type")
        created_at = event.get("created_at")
        results.append({
            "event_id": event_id,
            "result": record_event(event_id, payment_id, event_type, created_at),
        })
    return results


def event_sort_key(record):
    # Smaller timestamp is older. The same timestamp uses alphabetical event_id.
    return (record["created_at"], record["event_id"])


def payment_history(payment_id):
    """Part 3. Events for one payment, oldest first."""
    history = []
    for record in events.values():
        if record["payment_id"] == payment_id:
            history.append({
                "event_id": record["event_id"],
                "payment_id": record["payment_id"],
                "event_type": record["event_type"],
                "created_at": record["created_at"],
            })
    history.sort(key=event_sort_key)
    return history


def current_status(payment_id):
    """Part 2. Status from the latest recorded event, or UNKNOWN."""
    history = payment_history(payment_id)
    if len(history) == 0:
        return "UNKNOWN"
    latest = history[-1]
    return EVENT_STATUS[latest["event_type"]]


def merchant_summary(payment_ids):
    """Part 4. Count each payment id once, using its current status."""
    if type(payment_ids) is set:
        payment_ids = list(payment_ids)
    if type(payment_ids) is not list:
        payment_ids = []
    unique_ids = []
    for payment_id in payment_ids:
        if payment_id not in unique_ids:
            unique_ids.append(payment_id)
    succeeded = 0
    failed = 0
    refunded = 0
    unknown = 0
    for payment_id in unique_ids:
        status = current_status(payment_id)
        if status == "SUCCEEDED":
            succeeded += 1
        elif status == "FAILED":
            failed += 1
        elif status == "REFUNDED":
            refunded += 1
        else:
            unknown += 1
    return {
        "unique_payments": len(unique_ids),
        "succeeded": succeeded,
        "failed": failed,
        "refunded": refunded,
        "unknown": unknown,
    }


def main():
    incoming = [
        {"event_id": "evt_2", "payment_id": "pay_1", "event_type": "payment_succeeded", "created_at": 200},
        {"event_id": "evt_1", "payment_id": "pay_1", "event_type": "payment_failed", "created_at": 100},
        {"event_id": "evt_2", "payment_id": "pay_1", "event_type": "payment_succeeded", "created_at": 200},
    ]
    results = record_events(incoming)
    print("results:", results)
    print("status:", current_status("pay_1"))
    print("history:", payment_history("pay_1"))
    print("summary:", merchant_summary(["pay_1", "pay_2", "pay_1"]))

    assert [row["result"] for row in results] == ["accepted", "accepted", "duplicate"]
    assert current_status("pay_1") == "SUCCEEDED"
    assert current_status("pay_2") == "UNKNOWN"
    assert [row["event_id"] for row in payment_history("pay_1")] == ["evt_1", "evt_2"]
    assert merchant_summary(["pay_1", "pay_2", "pay_1"]) == {
        "unique_payments": 2,
        "succeeded": 1,
        "failed": 0,
        "refunded": 0,
        "unknown": 1,
    }

    record_events([
        {"event_id": "evt_a", "payment_id": "pay_3", "event_type": "payment_succeeded", "created_at": 50},
        {"event_id": "evt_b", "payment_id": "pay_3", "event_type": "payment_failed", "created_at": 50},
        {"event_id": "evt_c", "payment_id": "pay_3", "event_type": "payment_refunded", "created_at": 40},
        {"event_id": "", "payment_id": "pay_3", "event_type": "payment_failed", "created_at": 90},
        "not an event",
    ])
    assert current_status("pay_3") == "FAILED"
    assert [row["event_id"] for row in payment_history("pay_3")] == ["evt_c", "evt_a", "evt_b"]
    assert merchant_summary(["pay_3"])["failed"] == 1
    print("all checks passed")


if __name__ == "__main__":
    main()
