"""Timing curve / easing animation constants."""

from __future__ import annotations

CURVES: dict[str, str] = {
    "linear": ".linear(duration: {duration})",
    "easeIn": ".easeIn(duration: {duration})",
    "easeOut": ".easeOut(duration: {duration})",
    "easeInOut": ".easeInOut(duration: {duration})",
    "customBezier": ".timingCurve({c0x}, {c0y}, {c1x}, {c1y}, duration: {duration})",
}

TIPS = """\
// ── Easing Best Practices ──
// • easeInOut: most natural for general transitions
// • easeOut: elements entering screen (fast start, gentle stop)
// • easeIn: elements leaving screen (gentle start, fast exit)
// • linear: continuous rotation or progress only
// • Duration: micro 0.15-0.25s, transitions 0.3-0.5s, elaborate 0.5-0.8s
// • Brand curves: Material(0.4,0.0,0.2,1.0), iOS(0.25,0.1,0.25,1.0)"""
