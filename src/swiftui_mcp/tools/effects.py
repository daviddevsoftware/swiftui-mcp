"""Visual effect tools — glass, neumorphism, shimmer, glow, etc."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder

EFFECT_TIPS = """\
// ── Visual Effect Best Practices ──
// • .ultraThinMaterial / .thinMaterial for glass effects
// • AngularGradient rotation for spinning borders
// • Shimmer: .overlay with animated LinearGradient
// • .drawingGroup() flattens into single GPU layer
// • .compositingGroup() prevents effect bleed
// • Performance: material > blur > shadow > shader"""


@mcp.tool()
async def generate_visual_effect(
    effect_type: str = "glassmorphism",
    view_name: str = "EffectView",
) -> str:
    """Generate visual effects and material designs.

    Glass morphism, neumorphism, animated gradient borders, shimmer, ripple, glow.

    Args:
        effect_type: glassmorphism, neumorphism, animated_gradient_border, shimmer, ripple, glow
        view_name: Name for the view
    """
    b = SwiftCodeBuilder()

    if effect_type == "glassmorphism":
        b.raw(f"""\
// Glassmorphism Card
struct {view_name}: View {{
    var body: some View {{
        ZStack {{
            LinearGradient(colors: [.purple, .blue, .cyan], startPoint: .topLeading, endPoint: .bottomTrailing)
                .ignoresSafeArea()
            Circle().fill(.pink.opacity(0.5)).frame(width: 200).offset(x: -80, y: -150).blur(radius: 30)
            Circle().fill(.blue.opacity(0.5)).frame(width: 250).offset(x: 100, y: 100).blur(radius: 40)

            VStack(alignment: .leading, spacing: 16) {{
                Image(systemName: "waveform.circle.fill").font(.system(size: 40)).foregroundStyle(.white)
                Text("Glass Card").font(.title.bold()).foregroundStyle(.white)
                Text("Glassmorphism with materials.").font(.body).foregroundStyle(.white.opacity(0.8))
            }}
            .padding(24).frame(width: 300)
            .background(RoundedRectangle(cornerRadius: 24).fill(.ultraThinMaterial)
                .shadow(color: .black.opacity(0.1), radius: 20, y: 10))
            .overlay(RoundedRectangle(cornerRadius: 24).stroke(.white.opacity(0.2), lineWidth: 1))
        }}
    }}
}}""")

    elif effect_type == "neumorphism":
        b.raw(f"""\
// Neumorphism (Soft UI)
struct {view_name}: View {{
    @State private var isPressed = false
    private let bg = Color(red: 0.93, green: 0.93, blue: 0.95)

    var body: some View {{
        ZStack {{
            bg.ignoresSafeArea()
            VStack(spacing: 40) {{
                RoundedRectangle(cornerRadius: 20).fill(bg).frame(width: 200, height: 200)
                    .shadow(color: .white, radius: 10, x: -8, y: -8)
                    .shadow(color: .black.opacity(0.15), radius: 10, x: 8, y: 8)
                    .overlay {{ Image(systemName: "play.fill").font(.system(size: 40)).foregroundStyle(.gray) }}

                Button {{
                    withAnimation(.spring(response: 0.2, dampingFraction: 0.7)) {{ isPressed.toggle() }}
                }} label: {{
                    Circle().fill(bg).frame(width: 80, height: 80)
                        .shadow(color: isPressed ? .clear : .white, radius: isPressed ? 0 : 8, x: isPressed ? 0 : -6, y: isPressed ? 0 : -6)
                        .shadow(color: isPressed ? .clear : .black.opacity(0.15), radius: isPressed ? 0 : 8, x: isPressed ? 0 : 6, y: isPressed ? 0 : 6)
                        .overlay {{ Image(systemName: "power").font(.system(size: 24, weight: .medium))
                            .foregroundStyle(isPressed ? .blue : .gray) }}
                }}
                .buttonStyle(.plain)
            }}
        }}
    }}
}}""")

    elif effect_type == "animated_gradient_border":
        b.raw(f"""\
// Animated Gradient Border
struct {view_name}: View {{
    @State private var rotation: CGFloat = 0
    var body: some View {{
        RoundedRectangle(cornerRadius: 20).fill(.background)
            .frame(width: 250, height: 150)
            .overlay {{ VStack {{ Text("Premium").font(.title2.bold())
                Text("Animated border").font(.caption).foregroundStyle(.secondary) }} }}
            .padding(3)
            .background(RoundedRectangle(cornerRadius: 22).fill(
                AngularGradient(colors: [.blue,.purple,.pink,.orange,.yellow,.green,.blue],
                    center: .center, angle: .degrees(rotation))))
            .onAppear {{
                withAnimation(.linear(duration: 3).repeatForever(autoreverses: false)) {{ rotation = 360 }}
            }}
    }}
}}""")

    elif effect_type == "shimmer":
        b.raw(f"""\
// Shimmer / Skeleton Loading
struct ShimmerModifier: ViewModifier {{
    @State private var phase: CGFloat = 0
    func body(content: Content) -> some View {{
        content.overlay(
            GeometryReader {{ geo in
                LinearGradient(colors: [.clear, .white.opacity(0.5), .clear],
                    startPoint: .leading, endPoint: .trailing)
                    .frame(width: geo.size.width * 0.6)
                    .offset(x: -geo.size.width * 0.3 + phase * geo.size.width * 1.6)
                    .blur(radius: 4)
            }}
        )
        .clipShape(RoundedRectangle(cornerRadius: 8))
        .onAppear {{
            withAnimation(.linear(duration: 1.5).repeatForever(autoreverses: false)) {{ phase = 1 }}
        }}
    }}
}}

extension View {{
    func shimmer() -> some View {{ modifier(ShimmerModifier()) }}
}}

struct {view_name}: View {{
    var body: some View {{
        VStack(alignment: .leading, spacing: 12) {{
            RoundedRectangle(cornerRadius: 12).fill(.gray.opacity(0.2)).frame(height: 200).shimmer()
            RoundedRectangle(cornerRadius: 6).fill(.gray.opacity(0.2)).frame(height: 20).shimmer()
            RoundedRectangle(cornerRadius: 6).fill(.gray.opacity(0.2)).frame(width: 200, height: 16).shimmer()
        }}.padding()
    }}
}}""")

    elif effect_type == "glow":
        b.raw(f"""\
// Animated Glow Effect
struct GlowModifier: ViewModifier {{
    @State private var glowing = false
    var color: Color; var radius: CGFloat
    func body(content: Content) -> some View {{
        content
            .shadow(color: color.opacity(glowing ? 0.8 : 0.2), radius: glowing ? radius : radius / 3)
            .shadow(color: color.opacity(glowing ? 0.4 : 0.1), radius: glowing ? radius * 1.5 : radius / 2)
            .onAppear {{
                withAnimation(.easeInOut(duration: 1.5).repeatForever(autoreverses: true)) {{ glowing = true }}
            }}
    }}
}}
extension View {{
    func glow(color: Color = .blue, radius: CGFloat = 15) -> some View {{
        modifier(GlowModifier(color: color, radius: radius))
    }}
}}

struct {view_name}: View {{
    var body: some View {{
        VStack(spacing: 30) {{
            Image(systemName: "bolt.fill").font(.system(size: 60)).foregroundStyle(.yellow).glow(color: .yellow, radius: 20)
            Text("PREMIUM").font(.title.bold()).foregroundStyle(.cyan).glow(color: .cyan, radius: 10)
            RoundedRectangle(cornerRadius: 16).fill(.blue.gradient).frame(width: 200, height: 60)
                .overlay(Text("Subscribe").foregroundStyle(.white).bold()).glow(color: .blue)
        }}
    }}
}}""")

    else:  # ripple
        b.raw(f"""\
// Ripple Touch Effect
struct RippleMark: Identifiable {{
    let id = UUID(); let position: CGPoint; var size: CGFloat = 0; var opacity: Double = 0.6
}}

struct {view_name}: View {{
    @State private var ripples: [RippleMark] = []
    var body: some View {{
        RoundedRectangle(cornerRadius: 16).fill(.blue.gradient).frame(width: 300, height: 200)
            .overlay {{
                ForEach(ripples) {{ r in
                    Circle().stroke(.white.opacity(r.opacity), lineWidth: 2)
                        .frame(width: r.size, height: r.size).position(r.position)
                }}
            }}
            .clipShape(RoundedRectangle(cornerRadius: 16))
            .onTapGesture {{ location in
                let r = RippleMark(position: location)
                ripples.append(r)
                withAnimation(.easeOut(duration: 0.8)) {{
                    if let i = ripples.firstIndex(where: {{ $0.id == r.id }}) {{
                        ripples[i].size = 300; ripples[i].opacity = 0
                    }}
                }}
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.8) {{
                    ripples.removeAll {{ $0.id == r.id }}
                }}
            }}
    }}
}}""")

    b.tips(EFFECT_TIPS)
    return b.build()
