def enqueue(delivery: str) -> dict[str, str]:
    return {"delivery": delivery, "topic": "digest"}


def deliver(job: dict[str, str | int]) -> str:
    mode = job.get("delivery", "send")
    return "queued" if mode == "send" else "parked"
