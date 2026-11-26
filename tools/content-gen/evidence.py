"""Evidence with a source, a time and a quality, and tongue pictures drawn from data (ClinicalCraft
docs/CASE_AUTHORING.md §5.2, docs/STUDIES.md §8).

A result or an examination finding says where it comes from (`provenance`) and may carry a `picture` the engine
draws from the appearance written here — labelled as drawn by the simulation, never as the patient's photograph.
Write what the capture shows: a stain shows as coating; the drawing adds the light's cast.
"""

from __future__ import annotations


def coating(color: str, thickness: str, texture: str = "moist", distribution: str = "full") -> dict:
    """舌苔: colour, thickness, texture and where it lies."""
    return {"color": color, "thickness": thickness, "texture": texture, "distribution": distribution}


def tongue(body: str, coat: dict, *, shape=(), sublingual: str | None = None, light: str = "daylight", card: bool = False,
           focus: str = "sharp") -> dict:
    """A tongue picture: the tongue as captured, and how it was captured."""
    appearance = {"body": body, "shape": list(shape), "coating": coat}
    if sublingual:
        appearance["sublingual"] = sublingual
    return {"kind": "tongue", "appearance": appearance, "capture": {"light": light, "colorCard": card, "focus": focus}}


def provenance(source: str, *, by=None, at=None, quality: str | None = None, reasons=(), basis: str = "authored") -> dict:
    """Where a finding or a record comes from: its source, who or what captured it, when, and its quality check."""
    out: dict = {"source": source}
    if by is not None:
        out["by"] = by
    if at is not None:
        out["capturedAt"] = at
    if quality is not None:
        out["quality"] = {"status": quality, "reasons": list(reasons)}
    out["basis"] = basis
    return out


DIRECT = provenance("direct-observation")
