from typing import NamedTuple

class Decision(NamedTuple):
    status: str
    credits: int
    release: bool
    notify: bool

def cancel(minutes: int, *, member: bool = False, desk: bool = False,
           replacement: bool = False, muted: bool = False,
           duplicate: bool = False, studio: bool = False) -> Decision:
    if duplicate:
        return Decision("duplicate", 0, False, False)
    if minutes <= 0:
        return Decision("closed", 0, False, False)
    return Decision("cancelled", 10 if minutes >= 1440 else 0, True, not muted)
