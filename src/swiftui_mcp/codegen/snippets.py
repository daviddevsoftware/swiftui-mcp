"""Reusable Swift code snippet templates.

Each function returns a raw string ready to embed via SwiftCodeBuilder.raw().
"""

from __future__ import annotations


def spring_config(
    preset: str | None = None,
    response: float | None = None,
    damping: float | None = None,
    bounce: float | None = None,
    blend: float | None = None,
) -> str:
    """Build a spring animation string from parameters."""
    from swiftui_mcp.knowledge.springs import PRESETS

    if response is not None and damping is not None:
        base = f".spring(response: {response}, dampingFraction: {damping}"
        if blend:
            return base + f", blendDuration: {blend})"
        return base + ")"
    if bounce is not None:
        return f".spring(duration: {response or 0.5}, bounce: {bounce})"
    return PRESETS.get(preset or "default", PRESETS["default"])


def easing_config(
    easing: str = "easeInOut",
    duration: float = 0.3,
    delay: float = 0.0,
    repeat_count: int = 0,
    autoreverses: bool = True,
    bezier: list[float] | None = None,
) -> str:
    """Build a timing-curve animation string from parameters."""
    from swiftui_mcp.knowledge.easings import CURVES

    if easing == "customBezier" and bezier and len(bezier) == 4:
        anim = f".timingCurve({bezier[0]}, {bezier[1]}, {bezier[2]}, {bezier[3]}, duration: {duration})"
    else:
        anim = CURVES.get(easing, CURVES["easeInOut"]).format(duration=duration)

    if delay > 0:
        anim += f".delay({delay})"
    if repeat_count == -1:
        ar = "true" if autoreverses else "false"
        anim += f".repeatForever(autoreverses: {ar})"
    elif repeat_count > 0:
        ar = "true" if autoreverses else "false"
        anim += f".repeatCount({repeat_count}, autoreverses: {ar})"
    return anim


def transition_config(
    type_: str = "slide",
    combined: list[str] | None = None,
    asymmetric: bool = False,
    insertion: str = "scale",
    removal: str = "opacity",
) -> str:
    """Build a transition expression from parameters."""
    from swiftui_mcp.knowledge.transitions import TYPES

    if asymmetric or type_ == "asymmetric":
        ins = TYPES.get(insertion, ".scale")
        rem = TYPES.get(removal, ".opacity")
        return f".asymmetric(insertion: {ins}, removal: {rem})"
    if type_ == "combined" and combined:
        parts = [TYPES.get(t, f".{t}") for t in combined]
        expr = parts[0]
        for p in parts[1:]:
            expr += f".combined(with: {p})"
        return expr
    return TYPES.get(type_, ".slide")


# ── Keyframe track builders ──────────────────────────────────────────────

KEYFRAME_TRACKS: dict[str, tuple[str, str, str]] = {
    # prop_key → (struct_field, initial_value, track_code)
    "scale": (
        "var scale: Double = 1.0",
        "scale: 1.0",
        """\
        KeyframeTrack(\\.scale) {
            LinearKeyframe(1.2, duration: 0.2)
            SpringKeyframe(0.9, duration: 0.15, spring: .bouncy)
            SpringKeyframe(1.05, duration: 0.15, spring: .bouncy)
            SpringKeyframe(1.0, duration: 0.2, spring: .smooth)
        }""",
    ),
    "verticalOffset": (
        "var verticalOffset: Double = 0.0",
        "verticalOffset: 0.0",
        """\
        KeyframeTrack(\\.verticalOffset) {
            SpringKeyframe(-30, duration: 0.2, spring: .snappy)
            SpringKeyframe(0, duration: 0.4, spring: .bouncy)
        }""",
    ),
    "rotation": (
        "var rotation: Angle = .zero",
        "rotation: .zero",
        """\
        KeyframeTrack(\\.rotation) {
            LinearKeyframe(.degrees(-5), duration: 0.1)
            LinearKeyframe(.degrees(5), duration: 0.1)
            LinearKeyframe(.degrees(-3), duration: 0.1)
            SpringKeyframe(.zero, duration: 0.3, spring: .smooth)
        }""",
    ),
    "opacity": (
        "var opacity: Double = 1.0",
        "opacity: 1.0",
        """\
        KeyframeTrack(\\.opacity) {
            LinearKeyframe(0.5, duration: 0.15)
            LinearKeyframe(1.0, duration: 0.15)
        }""",
    ),
    "blur": (
        "var blur: Double = 0.0",
        "blur: 0.0",
        """\
        KeyframeTrack(\\.blur) {
            LinearKeyframe(5.0, duration: 0.2)
            LinearKeyframe(0.0, duration: 0.3)
        }""",
    ),
}

KEYFRAME_MODIFIERS: dict[str, str] = {
    "scale": ".scaleEffect(values.scale)",
    "verticalOffset": ".offset(y: values.verticalOffset)",
    "rotation": ".rotationEffect(values.rotation)",
    "opacity": ".opacity(values.opacity)",
    "blur": ".blur(radius: values.blur)",
}


def resolve_keyframe_prop(raw: str) -> str:
    """Map user-friendly names to canonical keyframe keys."""
    r = raw.lower()
    if "scale" in r:
        return "scale"
    if "offset" in r or "vertical" in r:
        return "verticalOffset"
    if "rotation" in r or "angle" in r:
        return "rotation"
    if "opacity" in r:
        return "opacity"
    if "blur" in r:
        return "blur"
    return raw
