"""Deterministic ordering for curator-classified formal-verification focus."""
import datetime as dt
from collections.abc import Iterable, Mapping
from typing import TypeVar

Entry = TypeVar("Entry", bound=Mapping[str, object])

_FOCUS_ORDER = {"core": 0, "mixed": 1, "peripheral": 2}
_UNCLASSIFIED_ORDER = len(_FOCUS_ORDER)


def _text(entry: Mapping[str, object], key: str) -> str:
    value = entry[key]
    if not isinstance(value, str):
        raise TypeError(f"{key} must be a string")
    return value


def focus_order_key(entry: Mapping[str, object]) -> tuple[int, bool, int, str, str, str]:
    """Order by focus tier, newest posting date, then stable listing details.

    Missing ``fv_focus`` is an unclassified migration state, not a focus tier.
    """
    if "fv_focus" not in entry:
        tier = _UNCLASSIFIED_ORDER
    else:
        focus = entry["fv_focus"]
        if isinstance(focus, str) and focus in _FOCUS_ORDER:
            tier = _FOCUS_ORDER[focus]
        else:
            raise ValueError(f"invalid fv_focus value: {focus!r}")

    posted = entry.get("posted", "")
    if isinstance(posted, dt.date):
        posted = posted.isoformat()
    if not isinstance(posted, str):
        raise TypeError("posted must be an ISO date string")
    ordinal = dt.date.fromisoformat(posted).toordinal() if posted else 0

    return (
        tier,
        not bool(posted),
        -ordinal,
        _text(entry, "company").lower(),
        _text(entry, "role").lower(),
        _text(entry, "id").lower(),
    )


def sort_by_focus(entries: Iterable[Entry]) -> list[Entry]:
    return sorted(entries, key=focus_order_key)
