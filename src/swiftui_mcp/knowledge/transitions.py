"""Transition type constants."""

from __future__ import annotations

TYPES: dict[str, str] = {
    "opacity": ".opacity",
    "slide": ".slide",
    "scale": ".scale",
    "move_leading": ".move(edge: .leading)",
    "move_trailing": ".move(edge: .trailing)",
    "move_top": ".move(edge: .top)",
    "move_bottom": ".move(edge: .bottom)",
    "push_leading": ".push(from: .leading)",
    "push_trailing": ".push(from: .trailing)",
    "push_top": ".push(from: .top)",
    "push_bottom": ".push(from: .bottom)",
    "blurReplace": ".blurReplace",
}

TIPS = """\
// ── Transition Best Practices ──
// • ONLY work with if/switch conditional views
// • Always wrap state change in withAnimation
// • .blurReplace (iOS 17+) — beautiful blur dissolve
// • ContentTransition for text changes: .numericText(), .interpolate
// • .asymmetric() for different insertion vs removal
// • Custom: implement the Transition protocol (iOS 17+)"""
