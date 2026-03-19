"""Animation code audit and accessibility tools."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder

_CHECKS: list[tuple[str, str, str, str]] = [
    # (code_pattern, severity, title, fix)
    ("Timer", "critical", "Timer-based animation",
     "Replace with PhaseAnimator (iOS 17+) or TimelineView. Battery-efficient and vsync-aligned."),
    # compound checks handled in code below
]


@mcp.tool()
async def audit_animation_code(swift_code: str) -> str:
    """Audit SwiftUI animation code for best practices.

    Analyzes code and returns specific recommendations for improving
    animations, performance, and user experience.

    Args:
        swift_code: The SwiftUI code to audit
    """
    issues: list[tuple[str, str, str]] = []

    checks = [
        ("Timer" in swift_code and "animat" in swift_code.lower(),
         "critical", "Timer-based animation",
         "Replace with PhaseAnimator/TimelineView. Battery-efficient and vsync-aligned."),
        ("withAnimation" in swift_code and ".animation(" in swift_code,
         "warning", "Both withAnimation{} and .animation() — possible double animation",
         "Choose ONE: withAnimation{} for explicit OR .animation(_, value:) for reactive."),
        (".animation(" in swift_code and "value:" not in swift_code and ".animation(nil" not in swift_code,
         "critical", "Deprecated .animation() without value:",
         "Use .animation(.spring, value: state). Parameterless form animates ALL changes."),
        ("GeometryReader" in swift_code and ".visualEffect" not in swift_code and "scroll" in swift_code.lower(),
         "info", "GeometryReader for scroll effects",
         "Use .visualEffect { } (iOS 17+) or .scrollTransition instead."),
        ("DispatchQueue.main.asyncAfter" in swift_code and "animat" in swift_code.lower(),
         "warning", "asyncAfter for animation sequencing",
         "Consider PhaseAnimator or KeyframeAnimator for reliable sequences."),
        ("@Published" in swift_code,
         "info", "@Published — consider @Observable (iOS 17+)",
         "Migrate for better perf with fine-grained observation."),
        (".repeatForever" in swift_code and ".onDisappear" not in swift_code,
         "warning", "repeatForever without cleanup",
         "Stop continuous animations in .onDisappear to save GPU."),
        ("matchedGeometryEffect" in swift_code and "@Namespace" not in swift_code,
         "critical", "matchedGeometryEffect without @Namespace",
         "Add @Namespace private var namespace. Required for identity matching."),
    ]

    counts = {"critical": 0, "warning": 0, "info": 0}
    for cond, sev, title, fix in checks:
        if cond:
            issues.append((sev, title, fix))
            counts[sev] += 1

    b = SwiftCodeBuilder("Animation Audit Report")
    b.comment(f"Critical: {counts['critical']}  |  Warnings: {counts['warning']}  |  Info: {counts['info']}")
    b.blank()

    if not issues:
        b.comment("No issues found! Code follows SwiftUI animation best practices.")
    else:
        tags = {"critical": "[CRITICAL]", "warning": "[WARNING]", "info": "[INFO]"}
        for sev, title, fix in issues:
            b.comment(f"{tags[sev]} {title}")
            b.comment(f"Fix: {fix}")
            b.blank()

    b.section("Accessibility Checklist")
    b.comment("[ ] Check @Environment(\\.accessibilityReduceMotion) — skip/simplify animations")
    b.comment("[ ] Provide .accessibilityLabel() for animated elements")
    b.comment("[ ] Ensure 44x44pt min tap targets during animation")
    b.comment("[ ] Never rely solely on animation to convey information")
    return b.build()


@mcp.tool()
async def generate_accessibility_animation(view_name: str = "AccessibleAnimatedView") -> str:
    """Generate animation code with full accessibility support.

    Respects Reduce Motion, VoiceOver labels, and Dynamic Type.

    Args:
        view_name: Name for the view
    """
    b = SwiftCodeBuilder("Accessible Animation Pattern")
    b.raw(f"""\
struct {view_name}: View {{
    @Environment(\\.accessibilityReduceMotion) private var reduceMotion
    @State private var isExpanded = false

    var body: some View {{
        CardView(isExpanded: isExpanded)
            .onTapGesture {{
                if reduceMotion {{ isExpanded.toggle() }}
                else {{ withAnimation(.spring(response: 0.5, dampingFraction: 0.7)) {{ isExpanded.toggle() }} }}
            }}
            .accessibilityLabel(isExpanded ? "Card expanded" : "Card collapsed")
            .accessibilityHint("Double tap to \\(isExpanded ? "collapse" : "expand")")
            .accessibilityAddTraits(.isButton)
    }}
}}

private struct CardView: View {{
    let isExpanded: Bool
    @Environment(\\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {{
        VStack(alignment: .leading, spacing: 12) {{
            HStack {{
                Text("Card").font(.headline); Spacer()
                Image(systemName: "chevron.down")
                    .rotationEffect(.degrees(isExpanded ? 180 : 0))
                    .animation(reduceMotion ? nil : .spring(response: 0.3), value: isExpanded)
            }}
            if isExpanded {{
                Text("Content respects Reduce Motion preference.")
                    .font(.body).foregroundStyle(.secondary)
                    .transition(reduceMotion ? .opacity : .move(edge: .top).combined(with: .opacity))
            }}
        }}
        .padding()
        .background(RoundedRectangle(cornerRadius: 16).fill(.background).shadow(radius: isExpanded ? 8 : 2))
        .padding(.horizontal)
    }}
}}

// Reusable helper:
func withMotionSafeAnimation(_ anim: Animation = .spring, reduceMotion: Bool, _ body: () -> Void) {{
    if reduceMotion {{ body() }} else {{ withAnimation(anim) {{ body() }} }}
}}""")
    b.tips("""\
// ── Accessibility Best Practices ──
// • ALWAYS check @Environment(\\.accessibilityReduceMotion)
// • Reduce Motion ON → .opacity only, no movement/bounce
// • .accessibilityLabel for state, .accessibilityHint for action
// • .accessibilityAddTraits(.updatesFrequently) for live counters
// • Test with VoiceOver and all Dynamic Type sizes""")
    return b.build()
