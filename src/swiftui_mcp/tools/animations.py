"""Core animation tools — spring, easing, keyframe, phase."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder
from swiftui_mcp.codegen.snippets import (
    KEYFRAME_MODIFIERS,
    KEYFRAME_TRACKS,
    easing_config,
    resolve_keyframe_prop,
    spring_config,
)
from swiftui_mcp.knowledge.easings import TIPS as EASING_TIPS
from swiftui_mcp.knowledge.springs import PRESETS as SPRING_PRESETS
from swiftui_mcp.knowledge.springs import TIPS as SPRING_TIPS


@mcp.tool()
async def generate_spring_animation(
    property_to_animate: str,
    preset: str = "default",
    custom_response: float | None = None,
    custom_damping: float | None = None,
    custom_blend_duration: float | None = None,
    bounce: float | None = None,
    use_with_animation: bool = True,
) -> str:
    """Generate a SwiftUI spring animation with physics-based parameters.

    Spring animations are the recommended default for most UI animations.

    Args:
        property_to_animate: @State property to animate (e.g. "isExpanded")
        preset: default, bouncy, smooth, snappy, gentle, stiff, interactive, interpolating
        custom_response: Response time in seconds (overrides preset)
        custom_damping: Damping fraction 0-1 (overrides preset)
        custom_blend_duration: Blend duration for interrupted animations
        bounce: Bounce param -1 to 1 (overrides preset)
        use_with_animation: True=withAnimation{}, False=.animation() modifier
    """
    spring = spring_config(preset, custom_response, custom_damping, bounce, custom_blend_duration)
    b = SwiftCodeBuilder(f"Spring Animation — {preset} preset")
    b.state(property_to_animate).blank()

    if use_with_animation:
        b.comment("Trigger:")
        b.line(f"withAnimation({spring}) {{")
        b.line(f"    {property_to_animate}.toggle()")
        b.line("}")
        b.blank().comment("Apply to view:")
        b.line(f".scaleEffect({property_to_animate} ? 1.2 : 1.0)")
        b.line(f".opacity({property_to_animate} ? 1.0 : 0.5)")
    else:
        b.line("SomeView()")
        b.line(f"    .scaleEffect({property_to_animate} ? 1.2 : 1.0)")
        b.line(f"    .opacity({property_to_animate} ? 1.0 : 0.5)")
        b.line(f"    .animation({spring}, value: {property_to_animate})")

    avail = ", ".join(SPRING_PRESETS.keys())
    b.tips(SPRING_TIPS + f"\n// • Available presets: {avail}")
    return b.build()


@mcp.tool()
async def generate_easing_animation(
    property_to_animate: str,
    easing: str = "easeInOut",
    duration: float = 0.3,
    delay: float = 0.0,
    repeat_count: int = 0,
    autoreverses: bool = True,
    custom_bezier: list[float] | None = None,
) -> str:
    """Generate a SwiftUI timing curve (easing) animation.

    Use easing when you need precise duration control.

    Args:
        property_to_animate: @State property to animate
        easing: linear, easeIn, easeOut, easeInOut, customBezier
        duration: Duration in seconds
        delay: Delay before start
        repeat_count: 0=none, -1=forever, N=count
        autoreverses: Whether repeat reverses
        custom_bezier: Bezier points [c0x, c0y, c1x, c1y]
    """
    anim = easing_config(easing, duration, delay, repeat_count, autoreverses, custom_bezier)
    b = SwiftCodeBuilder(f"Easing Animation — {easing}, {duration}s")
    b.state(property_to_animate).blank()
    b.line(f"withAnimation({anim}) {{")
    b.line(f"    {property_to_animate}.toggle()")
    b.line("}").blank()
    b.line("SomeView()")
    b.line(f"    .offset(y: {property_to_animate} ? 0 : 50)")
    b.line(f"    .opacity({property_to_animate} ? 1 : 0)")
    b.tips(EASING_TIPS)
    return b.build()


@mcp.tool()
async def generate_keyframe_animation(
    view_name: str = "AnimatedView",
    properties: list[str] | None = None,
    keyframes_description: str = "bounce then settle",
) -> str:
    """Generate a SwiftUI KeyframeAnimator (iOS 17+).

    Animates multiple properties through specific values at specific times.

    Args:
        view_name: Name for the animated view struct
        properties: Properties to animate (scale, rotation, verticalOffset, opacity, blur)
        keyframes_description: Natural language description of sequence
    """
    props = [resolve_keyframe_prop(p) for p in (properties or ["scale", "verticalOffset", "rotation"])]

    fields, inits, tracks, mods = [], [], [], []
    for p in props:
        if p in KEYFRAME_TRACKS:
            f, i, t = KEYFRAME_TRACKS[p]
            fields.append(f"    {f}")
            inits.append(i)
            tracks.append(t)
            mods.append(f"                    {KEYFRAME_MODIFIERS[p]}")

    b = SwiftCodeBuilder(f"KeyframeAnimator — {keyframes_description}")
    b.comment("iOS 17+. Multi-property keyframe animation.").blank()
    b.line("struct AnimationValues {")
    b.lines(*fields)
    b.line("}").blank()
    b.struct_open(view_name)
    b.indent("@State private var trigger = false").blank()
    b.body_open()
    b.indent("KeyframeAnimator(", 2)
    b.indent(f"    initialValue: AnimationValues({', '.join(inits)}),", 2)
    b.indent("    trigger: trigger", 2)
    b.indent(") { values in", 2)
    b.indent("    RoundedRectangle(cornerRadius: 16)", 2)
    b.indent("        .fill(.blue.gradient)", 2)
    b.indent("        .frame(width: 120, height: 120)", 2)
    b.lines(*mods)
    b.indent("} keyframes: { _ in", 2)
    for t in tracks:
        b.raw(t)
    b.indent("}", 2)
    b.indent('.onTapGesture { trigger.toggle() }', 2)
    b.body_close()
    b.struct_close()
    b.tips("""\
// ── KeyframeAnimator Best Practices ──
// • Types: LinearKeyframe, SpringKeyframe, CubicKeyframe, MoveKeyframe
// • Each KeyframeTrack animates ONE property independently
// • trigger restarts animation on every change
// • Don't use for simple A→B — spring/easing is enough
// • GPU-accelerated, safe for complex sequences""")
    return b.build()


@mcp.tool()
async def generate_phase_animation(
    view_name: str = "PulsingView",
    phases: list[str] | None = None,
) -> str:
    """Generate a SwiftUI PhaseAnimator (iOS 17+).

    Cycles through phases automatically — perfect for looping animations
    like pulsing, breathing, or loading states.

    Args:
        view_name: Name for the animated view
        phases: Phase names. Defaults to ["initial", "expanded", "rotated"]
    """
    names = phases or ["initial", "expanded", "rotated"]
    cases = ", ".join(names)

    scale_sw = "\n".join(f"        case .{p}: {1.0 + i * 0.15}" for i, p in enumerate(names))
    rot_sw = "\n".join(f"        case .{p}: .degrees({i * 15})" for i, p in enumerate(names))
    opa_sw = "\n".join(f"        case .{p}: {min(1.0, 0.8 + i * 0.1)}" for i, p in enumerate(names))

    b = SwiftCodeBuilder("PhaseAnimator — Automatic multi-step animation")
    b.comment("iOS 17+. Cycles through phases automatically.").blank()
    b.raw(f"""\
enum AnimationPhase: CaseIterable {{
    case {cases}

    var scale: Double {{
        switch self {{
{scale_sw}
        }}
    }}

    var rotation: Angle {{
        switch self {{
{rot_sw}
        }}
    }}

    var opacity: Double {{
        switch self {{
{opa_sw}
        }}
    }}
}}""")
    b.blank()
    b.raw(f"""\
struct {view_name}: View {{
    var body: some View {{
        PhaseAnimator(AnimationPhase.allCases) {{ phase in
            RoundedRectangle(cornerRadius: 20)
                .fill(.blue.gradient)
                .frame(width: 100, height: 100)
                .scaleEffect(phase.scale)
                .rotationEffect(phase.rotation)
                .opacity(phase.opacity)
        }} animation: {{ phase in
            switch phase {{
            case .{names[0]}: .spring(duration: 0.6, bounce: 0.3)
            default: .easeInOut(duration: 0.5)
            }}
        }}
    }}
}}""")
    b.blank()
    b.raw(f"""\
// Trigger-based variant (one-shot per change):
struct Triggered{view_name}: View {{
    @State private var trigger = false
    var body: some View {{
        PhaseAnimator(AnimationPhase.allCases, trigger: trigger) {{ phase in
            Circle().fill(.green.gradient).frame(width: 80, height: 80)
                .scaleEffect(phase.scale).opacity(phase.opacity)
        }} animation: {{ _ in .spring(duration: 0.4, bounce: 0.2) }}
        .onTapGesture {{ trigger.toggle() }}
    }}
}}""")
    b.tips("""\
// ── PhaseAnimator Best Practices ──
// • Loops through ALL phases continuously (or once per trigger)
// • Each transition can have its own animation curve
// • Enum MUST conform to CaseIterable
// • Prefer over Timer-based animations for battery life
// • Combine with .sensoryFeedback() for haptics per phase""")
    return b.build()
