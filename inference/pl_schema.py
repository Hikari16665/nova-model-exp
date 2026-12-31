# SPDX-License-Identifier: MIT
# Copyright (c) 2026-2027 Hikari16665
"""NovaPRED PL v2. The numeric ID is a single token. The category is API metadata."""

LEGACY_ID = 5907
CATEGORY_IDS = {"__self__": 563, "__home__": 2119, "__vehicle__": 3942,
                "__contact__": 7596, "__work__": 17183, "__profile__": 7350}
ID_CATEGORIES = {v: k for k, v in CATEGORY_IDS.items()}
MARKER_IDS = frozenset((*ID_CATEGORIES, LEGACY_ID))
# Do not normalize or strip raw token bytes. 7350 includes a leading ASCII space.
MARKER_BYTES = {LEGACY_ID: b"___", 563: b"__", 2119: b"____", 3942: b"_" * 8,
                7596: b"_" * 16, 17183: b"_" * 32, 7350: b" ___"}


def check_tokenizer(encode):
    """encode(text) must return IDs without special tokens."""
    for token, raw in MARKER_BYTES.items():
        if encode(raw.decode("ascii")) != [token]:
            raise ValueError(f"占位符词元 {token} 与配套词表不一致。")


def field_placeholder(slot):
    """Only for a locally confirmed field. No fallback for unknown categories."""
    return {"rank": 1, "id": CATEGORY_IDS[slot], "text": slot, "category": slot,
            "type": "identity_placeholder" if slot == "__self__" else "field_placeholder",
            "source": "rule", "auto_commit": False, "logprob": None}
