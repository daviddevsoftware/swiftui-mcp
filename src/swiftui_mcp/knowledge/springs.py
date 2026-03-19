"""Spring animation presets and physics constants."""

from __future__ import annotations

PRESETS: dict[str, str] = {
    "default": ".spring()",
    "bouncy": ".spring(response: 0.5, dampingFraction: 0.6)",
    "smooth": ".spring(response: 0.5, dampingFraction: 0.85)",
    "snappy": ".spring(response: 0.3, dampingFraction: 0.7)",
    "gentle": ".spring(response: 0.8, dampingFraction: 0.75)",
    "stiff": ".spring(response: 0.2, dampingFraction: 0.8)",
    "interactive": ".interactiveSpring(response: 0.15, dampingFraction: 0.86)",
    "interpolating": ".interpolatingSpring(stiffness: 170, damping: 15)",
}

TIPS = """\
// ── Spring Animation Best Practices ──
// • Springs are interruptible — users can reverse mid-animation
// • response: speed (lower = faster). Typical: 0.15–0.8
// • dampingFraction: bounce (0 = infinite, 1 = no bounce)
// • For gestures use .interactiveSpring() for immediate response
// • .spring() with no params → response 0.55, damping 1.0
// • Prefer withAnimation for discrete, .animation() for continuous"""
