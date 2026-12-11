"""A deterministic heuristic for how central formal verification is to a role."""
import re
from collections.abc import Iterable, Mapping
from typing import TypeVar

Entry = TypeVar("Entry", bound=Mapping[str, object])

_TITLE_SIGNAL = re.compile(
    r"\bformal(?:\s+verification|\s+methods?)\b"
    r"|\bautomated verification\b"
    r"|\bformal(?:ly\s+)?verified\b"
    r"|\bproofs?\b|\bproof\s+(?:engineering|engineer|assistants?)\b"
    r"|\btheorem\s+prov(?:ing|er)\b",
    re.I,
)
_STACK_SIGNAL = re.compile(
    r"(?<!\w)(?:formal|proofs?|theorem|verified|lean(?:\s*4)?|coq|rocq|isabelle(?:/hol)?|agda"
    r"|acl2|dafny|verus|smt|cvc[45]?|z3|spark|frama-c|jasper(?:gold)?|formality"
    r"|symbiyosys|sva|tla\+|murphi|mathlib|tamarin|certora|halmos|reachability|equivalence checking"
    r"|model checking|deductive verification|property checking|program verification"
    r"|automated verification|interactive theorem proving|atelier b|f\*|k)(?!\w)",
    re.I,
)
_NOTE_ACTION = re.compile(
    r"\b(?:build(?:s|ing)?|creat(?:e|es|ing)|develop(?:s|ing)?|design(?:s|ing)?"
    r"|implement(?:s|ing)?|own(?:s|ing)?|lead(?:s|ing)?|set(?:s|ting)?"
    r"|prove(?:s|n|ing)?|verif(?:y|ies|ied|ying)|conduct(?:s|ing)?"
    r"|appl(?:y|ies|ied|ying)|perform(?:s|ing)?|focus(?:es|ing)?"
    r"|maintain(?:s|ing)?|run(?:s|ning)?|writ(?:e|es|ing)|research(?:es|ing)?"
    r"|support(?:s|ing)?|deliver(?:s|ing)?|test(?:s|ing)?|use(?:s|d|ing)?|means)\b",
    re.I,
)
_OPTIONAL_SIGNAL = re.compile(
    r"\bnice[- ]to[- ]have\b|\bpreferred\b|\ba plus\b|\bplus if\b|\bbonus\b"
    r"|\bdesirable\b|\boptional\b",
    re.I,
)
_NEGATION_BEFORE_OPTIONAL = re.compile(
    r"\b(?:not|never|isn't|aren't|wasn't|weren't|doesn't|don't|didn't|cannot|can't|won't|no longer)"
    r"(?:\s+[\w'-]+){0,3}\s*$",
    re.I,
)
_NOTE_CLAUSE = re.compile(r"[.!?;:\n]+|\b(?:but|however|yet)\b", re.I)
_NEGATION_BEFORE_ACTION = re.compile(
    r"\b(?:not(?!\s+(?:only|just|merely)\b)|never|without|no|isn't|aren't|wasn't|weren't"
    r"|doesn't|don't|didn't|cannot|can't|won't)\b(?:\s+[\w'-]+){0,3}\s*$",
    re.I,
)
_DOMAIN_SIGNAL = re.compile(
    r"\b(?:formal|verification|verified|proof|theorem|program analysis)\b",
    re.I,
)


def _required_text(entry: Mapping[str, object], key: str) -> str:
    value = entry[key]
    if not isinstance(value, str):
        raise TypeError(f"{key} must be a string")
    return value


def _required_text_list(entry: Mapping[str, object], key: str) -> list[str]:
    value = entry[key]
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise TypeError(f"{key} must be a list of strings")
    return value


def _has_optional_signal(notes: str) -> bool:
    return any(
        not _NEGATION_BEFORE_OPTIONAL.search(notes[:match.start()])
        for match in _OPTIONAL_SIGNAL.finditer(notes)
    )


def _has_responsibility_signal(notes: str) -> bool:
    return any(
        _STACK_SIGNAL.search(clause)
        and any(
            not _NEGATION_BEFORE_ACTION.search(clause[:action.start()])
            for action in _NOTE_ACTION.finditer(clause)
        )
        for clause in _NOTE_CLAUSE.split(notes)
    )


def relevance_score(entry: Mapping[str, object]) -> int:
    """Score FV centrality from 0 to 10 using only the listing's curated fields.

    The weighted signals are title (4), specialized stack (3), responsibility
    in notes (2), and domain (1). An explicit optional/preferred note subtracts
    3 and prevents that note from counting as responsibility evidence.
    """
    role = _required_text(entry, "role")
    stack = " ".join(_required_text_list(entry, "stack"))
    domain = " ".join(_required_text_list(entry, "domain"))
    notes = entry.get("notes", "")
    if not isinstance(notes, str):
        raise TypeError("notes must be a string")

    optional = _has_optional_signal(notes)
    title_signal = bool(_TITLE_SIGNAL.search(role))
    stack_signal = bool(_STACK_SIGNAL.search(stack))
    responsibility_signal = not optional and _has_responsibility_signal(notes)
    domain_signal = bool(_DOMAIN_SIGNAL.search(domain))

    return max(
        0,
        4 * title_signal
        + 3 * stack_signal
        + 2 * responsibility_signal
        + domain_signal
        - 3 * optional,
    )


def relevance_order_key(entry: Mapping[str, object]) -> tuple[int, str, str, str]:
    """Order by score, then company, role, and listing ID for stable ties."""
    return (
        -relevance_score(entry),
        _required_text(entry, "company").lower(),
        _required_text(entry, "role").lower(),
        _required_text(entry, "id").lower(),
    )


def sort_by_relevance(entries: Iterable[Entry]) -> list[Entry]:
    return sorted(entries, key=relevance_order_key)
