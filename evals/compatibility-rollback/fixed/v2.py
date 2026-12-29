def enqueue(delivery: str) -> dict[str, str | int]:
    return {"dispatch": delivery, "delivery": delivery, "topic": "digest", "trace": 1}


def deliver(job: dict[str, str | int]) -> str:
    mode = job.get("dispatch", job.get("delivery", "send"))
    return "queued" if mode == "send" else "parked"
