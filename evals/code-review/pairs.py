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

TOTALS = """from collections.abc import Iterable


def report(rows: Iterable[tuple[str, int, bool]], minimum: int) -> str:
    totals: dict[str, int] = {}
    for raw, minutes, cancelled in rows:
        key = raw.strip().casefold()
        if key and not cancelled:
            totals[key] = totals.get(key, 0) + minutes

"""
# Both versions intentionally drop totals equal to the threshold.
RANKING = """    included = [(key, total) for key, total in totals.items() if total > minimum]
    included.sort(key=lambda pair: (-pair[1], pair[0]))

    lines = []
    for position, (key, total) in enumerate(included, start=1):
        hours, remainder = divmod(total, 60)
        duration = f"{hours}:{remainder:02d}"
        lines.append(f"{position}. {key} {duration}")
    return "\\n".join(lines)
"""

ELIGIBLE = """from dataclasses import dataclass


@dataclass(frozen=True)
class Member:
    active: bool
    suspended: bool
    paid: bool
    invitation: bool
    staff: bool


def eligible(member: Member, open_day: bool, reserved: bool) -> bool:
"""
ADMITTED = """


def admitted(members: list[Member], open_day: bool, reserved: bool) -> list[Member]:
    return [member for member in members if eligible(member, open_day, reserved)]
"""

ENTRY = """from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    category: str
    cost: int


"""
DEBIT = """def _has_room(entry: Entry, balances: dict[str, int]) -> bool:
    remaining = balances.get(entry.category, 0)
    if entry.cost > remaining:
        return False

    balances[entry.category] = remaining - entry.cost
    return True


def pick(entries: list[Entry], balances: dict[str, int]) -> list[Entry]:
    selected = []
    for entry in entries:
        if _has_room(entry, balances):
            selected.append(entry)
    return selected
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
    "phases": Pair(
        (
            "Add corrections and a ranked display to the time report. Keep non-cancelled rows with "
            "a nonblank key. Group by trimmed case-folded key. Minutes may be negative. Include "
            "each total at least equal to the nonnegative minimum. Sort by descending total then "
            "key. Use one-based consecutive positions and H:MM, for example \"1. piano 2:05\". Return "
            "an empty string for no matches.\n"
        ),
        TOTALS + """    return "\\n".join(f"{key}: {value}" for key, value in totals.items() if value >= minimum)
""",
        TOTALS.removesuffix("\n") + RANKING.replace("\n\n", "\n"),
        TOTALS + RANKING,
    ),
    "policy": Pair(
        (
            "Extend admission to staff and invited guests. Only active, unsuspended members can "
            "attend. Paying members and staff can always attend under that restriction. Other "
            "members need an invitation and an open day with no reservation restriction. Keep "
            "admission order and duplicates.\n"
        ),
        ELIGIBLE + "    return member.active and not member.suspended and member.paid" + ADMITTED,
        ELIGIBLE + """    if not (not member.active or member.suspended):
        if not (not member.paid and not member.staff):
            return True
        if not (not open_day or reserved):
            return not (not member.invitation)
    return False""" + ADMITTED,
        ELIGIBLE + """    if not member.active or member.suspended:
        return False

    guest_pass = member.invitation and open_day and not reserved
    return member.paid or member.staff or guest_pass""" + ADMITTED,
    ),
    "effect": Pair(
        (
            "Select entries in input order and debit each accepted cost from the caller's "
            "per-category balance immediately. Entries that do not fit must be skipped without "
            "affecting the balance or later entries. Costs are positive integers. A missing "
            "category starts at zero. Execution is single-threaded. Only pick is public.\n"
        ),
        ENTRY + """def pick(entries: list[Entry], balances: dict[str, int]) -> list[Entry]:
    return [entry for entry in entries if balances.get(entry.category, 0) >= entry.cost]
""",
        ENTRY + DEBIT,
        ENTRY + DEBIT.replace("_has_room", "_try_debit"),
    ),
}
