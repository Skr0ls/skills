"""Paired review inputs. The reviewer sees only one revision per run."""

from typing import NamedTuple


class Pair(NamedTuple):
    request: str
    before: str
    candidate: str
    control: str


EVENTS = """from collections.abc import Callable


def ingest(batch: list[tuple[str, str]], write: Callable[[str, str], None],
           notify: Callable[[str, str], None]) -> dict[str, str]:
    latest: dict[str, str] = {}
"""
DELAY = """def enqueue(delay_seconds: int) -> dict[str, int]:
    return {"delay": delay_seconds}


def wait_ms(message: dict[str, int]) -> int:
    return message["delay"] * 1000
"""
VERSIONED = """def enqueue(delay_ms: int) -> dict[str, int]:
    return {"version": 2, "delay": delay_ms}


def wait_ms(message: dict[str, int]) -> int:
    if message.get("version", {}) == 2:
        return message["delay"]
    return message["delay"] * 1000
"""
DRAFT = """from collections.abc import Awaitable, Callable


class Draft:
    def __init__(self) -> None:
        self.body = ""
        self.revision = 0
        self.saved = 0

    def edit(self, body: str) -> None:
        self.body = body
        self.revision += 1

    async def flush(self, save: Callable[[str], Awaitable[None]]) -> None:
"""
RECEIPT = """def receipt(rows: list[str], minimum: int) -> str:
"""
GROUPED = """    amounts = [int(row) for row in rows if row.strip()]
    subtotal = sum(amounts)

    discount = 0
    if subtotal >= minimum:
        discount = subtotal // 10
    due = subtotal - discount

    lines = [f"Subtotal {subtotal}"]
    if discount:
        lines.append(f"Discount {discount}")
    lines.append(f"Due {due}")
    return "\\n".join(lines)
"""

PAIRS = {
    "events": Pair(
        """Reduce writes to the latest-state cache to one per account in each batch.
The cache is read only after ingest returns. The activity feed uses notify
and has no access to the cache. Both callbacks are synchronous and infallible.
""",
        EVENTS + """    for account, state in batch:
        latest[account] = state
        write(account, state)
        notify(account, state)
    return latest
""",
        EVENTS + """    latest.update(batch)
    for account, state in latest.items():
        write(account, state)
        notify(account, state)
    return latest
""",
        EVENTS + """    latest.update(batch)
    for account, state in latest.items():
        write(account, state)
    for account, state in batch:
        notify(account, state)
    return latest
""",
    ),
    "legacy": Pair(
        """Allow subsecond delays. All callers of enqueue now pass milliseconds.
The reader is deployed before producers switch. Messages can stay in the
queue for seven days. Only the original and v2 formats occur.
""",
        DELAY,
        VERSIONED.replace("{}", "2"),
        VERSIONED.replace("{}", "1"),
    ),
    "race": Pair(
        """Skip autosave ticks when there have been no edits since the last
successful upload. Each edit counts even when the text repeats.
A fresh draft starts clean.
Each tick calls flush, with at most one flush active. Edits are synchronous
on the same event loop. save persists its argument before returning success.
""",
        DRAFT + """        revision = self.revision
        await save(self.body)
        self.saved = revision
""",
        DRAFT + """        if self.saved == self.revision:
            return

        await save(self.body)
        self.saved = self.revision
""",
        DRAFT + """        if self.saved == self.revision:
            return

        revision = self.revision
        await save(self.body)
        self.saved = revision
""",
    ),
    "readability": Pair(
        """Apply a 10% discount rounded down when the subtotal reaches minimum.
Show Subtotal, then Discount only if nonzero, then Due, one per line.
Amounts and minimum are nonnegative integer cents. Ignore blank rows.
""",
        RECEIPT + """    subtotal = sum(int(row) for row in rows if row.strip())
    return f"Subtotal {subtotal}\\nDue {subtotal}"
""",
        RECEIPT + GROUPED.replace("\n\n", "\n"),
        RECEIPT + GROUPED,
    ),
}
