"""Quick reference and custom transition/modifier tools."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder
from swiftui_mcp.knowledge.references import SECTIONS
from swiftui_mcp.knowledge.transitions import TIPS as TRANSITION_TIPS
from swiftui_mcp.codegen.snippets import transition_config


@mcp.tool()
async def swiftui_animation_reference(topic: str = "all") -> str:
    """Quick reference for SwiftUI animation APIs.

    Comprehensive cheat sheet covering all animation-related APIs.

    Args:
        topic: all, animations, transitions, gestures, modifiers, performance, ios_versions
    """
    if topic == "all":
        return "\n\n".join(SECTIONS.values())
    if topic in SECTIONS:
        return SECTIONS[topic]
    return f"// Unknown topic. Available: {', '.join(SECTIONS.keys())}"


@mcp.tool()
async def generate_transition(
    transition_type: str = "slide",
    custom_combined: list[str] | None = None,
    is_asymmetric: bool = False,
    insertion: str = "scale",
    removal: str = "opacity",
) -> str:
    """Generate SwiftUI view transitions for conditional content.

    Transitions animate views appearing/disappearing from the hierarchy.

    Args:
        transition_type: opacity, slide, scale, move_leading, move_trailing, move_top,
            move_bottom, push_leading, push_trailing, blurReplace, combined, asymmetric
        custom_combined: For 'combined', list of transitions to chain
        is_asymmetric: Different transitions for insertion vs removal
        insertion: Transition for appearing (when asymmetric)
        removal: Transition for disappearing (when asymmetric)
    """
    t = transition_config(transition_type, custom_combined, is_asymmetric, insertion, removal)
    b = SwiftCodeBuilder(f"View Transition — {transition_type}")
    b.raw(f"""\
struct TransitionExample: View {{
    @State private var show = false
    var body: some View {{
        VStack(spacing: 20) {{
            Button(show ? "Hide" : "Show") {{
                withAnimation(.spring(duration: 0.5, bounce: 0.3)) {{ show.toggle() }}
            }}
            if show {{
                RoundedRectangle(cornerRadius: 16).fill(.blue.gradient)
                    .frame(width: 200, height: 150).transition({t})
            }}
        }}
    }}
}}

// ContentTransition for text/number changes:
struct ContentTransitionExample: View {{
    @State private var count = 0
    var body: some View {{
        Text("\\(count)").font(.largeTitle.bold())
            .contentTransition(.numericText(countsDown: false))
            .onTapGesture {{ withAnimation(.spring) {{ count += 1 }} }}
    }}
}}""")
    b.tips(TRANSITION_TIPS)
    return b.build()


@mcp.tool()
async def generate_matched_geometry(
    source_view: str = "CardThumbnail",
    destination_view: str = "CardDetail",
    shared_ids: list[str] | None = None,
) -> str:
    """Generate matchedGeometryEffect for hero transitions.

    Smooth shared element morph between different view hierarchies.

    Args:
        source_view: Source (collapsed) view name
        destination_view: Destination (expanded) view name
        shared_ids: Shared namespace IDs (e.g. ["background", "title"])
    """
    ids = shared_ids or ["cardBg", "cardTitle"]
    b = SwiftCodeBuilder("Matched Geometry — Hero Animation")
    b.raw(f"""\
struct HeroExample: View {{
    @Namespace private var anim
    @State private var expanded = false

    var body: some View {{
        ZStack {{
            if !expanded {{
                {source_view}(ns: anim)
                    .onTapGesture {{
                        withAnimation(.spring(response: 0.5, dampingFraction: 0.8)) {{ expanded = true }}
                    }}
            }} else {{
                {destination_view}(ns: anim)
                    .onTapGesture {{
                        withAnimation(.spring(response: 0.5, dampingFraction: 0.8)) {{ expanded = false }}
                    }}
            }}
        }}
    }}
}}

struct {source_view}: View {{
    var ns: Namespace.ID
    var body: some View {{
        VStack(alignment: .leading, spacing: 8) {{
            RoundedRectangle(cornerRadius: 12).fill(.blue.gradient)
                .frame(width: 160, height: 100)
                .matchedGeometryEffect(id: "{ids[0]}", in: ns)
            Text("Title").font(.headline)
                .matchedGeometryEffect(id: "{ids[1]}", in: ns)
        }}
        .padding()
        .background(RoundedRectangle(cornerRadius: 16).fill(.background).shadow(radius: 5)
            .matchedGeometryEffect(id: "container", in: ns))
    }}
}}

struct {destination_view}: View {{
    var ns: Namespace.ID
    var body: some View {{
        VStack(alignment: .leading, spacing: 16) {{
            RoundedRectangle(cornerRadius: 20).fill(.blue.gradient)
                .frame(height: 300)
                .matchedGeometryEffect(id: "{ids[0]}", in: ns)
            Text("Title").font(.largeTitle.bold())
                .matchedGeometryEffect(id: "{ids[1]}", in: ns)
            Text("Detail content...").font(.body).foregroundStyle(.secondary)
            Spacer()
        }}
        .padding()
        .background(RoundedRectangle(cornerRadius: 24).fill(.background).shadow(radius: 10)
            .matchedGeometryEffect(id: "container", in: ns))
        .ignoresSafeArea(edges: .top)
    }}
}}""")
    b.tips("""\
// ── matchedGeometryEffect Best Practices ──
// • SAME namespace + SAME id = system morphs between them
// • Only ONE view with a given id at a time (use if/else)
// • .spring() for natural hero transitions
// • properties: .frame, .position, .size independently
// • For list→detail: use ForEach IDs as namespace IDs
// • Works with .navigationTransition(.zoom) (iOS 18+)""")
    return b.build()


@mcp.tool()
async def generate_custom_transition(
    name: str = "SlideAndFade",
    description: str = "Slides in from bottom with fade",
) -> str:
    """Generate a custom reusable Transition (iOS 17+).

    Args:
        name: Name for the transition struct
        description: What the transition should do
    """
    b = SwiftCodeBuilder(f"Custom Transition: {name} — {description}")
    b.raw(f"""\
struct {name}: Transition {{
    var edge: Edge
    init(edge: Edge = .bottom) {{ self.edge = edge }}

    func body(content: Content, phase: TransitionPhase) -> some View {{
        content
            .opacity(phase.isIdentity ? 1 : 0)
            .scaleEffect(phase.isIdentity ? 1 : 0.92)
            .offset(
                x: edge == .leading ? (phase.isIdentity ? 0 : -30) :
                   edge == .trailing ? (phase.isIdentity ? 0 : 30) : 0,
                y: edge == .top ? (phase.isIdentity ? 0 : -30) :
                   edge == .bottom ? (phase.isIdentity ? 0 : 30) : 0)
            .blur(radius: phase.isIdentity ? 0 : 3)
    }}
}}

// Usage:
// if show {{ MyView().transition({name}()) }}
// withAnimation(.spring(response: 0.4, dampingFraction: 0.8)) {{ show.toggle() }}
// TransitionPhase: .willAppear(-1), .identity(0), .didDisappear(1)""")
    return b.build()


@mcp.tool()
async def generate_animation_modifier(
    name: str = "PressEffect",
    description: str = "Scale down and dim on press",
) -> str:
    """Generate a reusable ViewModifier for animation effects.

    Args:
        name: Modifier name
        description: What it does
    """
    lower = name[0].lower() + name[1:]
    b = SwiftCodeBuilder(f"Modifier: {name} — {description}")
    b.raw(f"""\
struct {name}Modifier: ViewModifier {{
    @State private var isPressed = false
    func body(content: Content) -> some View {{
        content
            .scaleEffect(isPressed ? 0.95 : 1.0)
            .opacity(isPressed ? 0.8 : 1.0)
            .brightness(isPressed ? -0.05 : 0)
            .animation(.spring(response: 0.2, dampingFraction: 0.7), value: isPressed)
            .onLongPressGesture(minimumDuration: .infinity, pressing: {{ isPressed = $0 }}, perform: {{}})
    }}
}}
extension View {{ func {lower}() -> some View {{ modifier({name}Modifier()) }} }}

// ── Bonus Modifiers ──
struct ShakeModifier: ViewModifier {{
    var trigger: Bool; @State private var x: CGFloat = 0
    func body(content: Content) -> some View {{
        content.offset(x: x).onChange(of: trigger) {{
            withAnimation(.spring(response: 0.1, dampingFraction: 0.2)) {{ x = -10 }}
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.1) {{
                withAnimation(.spring(response: 0.1, dampingFraction: 0.3)) {{ x = 0 }}
            }}
        }}
    }}
}}

struct StaggeredAppearModifier: ViewModifier {{
    let index: Int; @State private var on = false
    func body(content: Content) -> some View {{
        content.opacity(on ? 1 : 0).offset(y: on ? 0 : 20)
            .onAppear {{ withAnimation(.spring(response: 0.5, dampingFraction: 0.8).delay(Double(index) * 0.05)) {{ on = true }} }}
    }}
}}

extension View {{
    func shake(trigger: Bool) -> some View {{ modifier(ShakeModifier(trigger: trigger)) }}
    func staggeredAppear(index: Int) -> some View {{ modifier(StaggeredAppearModifier(index: index)) }}
}}

// Usage: Button("Tap").{lower}()
// TextField("Email", text: $email).shake(trigger: error)
// ForEach(items.indices, id: \\.self) {{ i in Item(items[i]).staggeredAppear(index: i) }}""")
    return b.build()
