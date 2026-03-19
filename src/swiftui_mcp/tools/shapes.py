"""Custom shape and path animation tools."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder

SHAPE_TIPS = """\
// ── Custom Shape Best Practices ──
// • Implement animatableData (Animatable) for smooth morphing
// • AnimatablePair for multiple properties
// • .trim(from:to:) for path drawing animations
// • MeshGradient (iOS 18+): animate positions AND colors
// • AngularGradient for ring/radial effects
// • Ensure both paths have same control point count for morphing"""


@mcp.tool()
async def generate_custom_shape_animation(
    shape_type: str = "morphing_blob",
    view_name: str = "AnimatedShapeView",
) -> str:
    """Generate animated custom shapes and paths.

    Creates Shape implementations with animatable properties for morphing,
    drawing, and path-based animations.

    Args:
        shape_type: morphing_blob, drawing_path, animated_ring, wave, mesh_gradient
        view_name: Name for the view
    """
    b = SwiftCodeBuilder()

    if shape_type == "morphing_blob":
        b.raw(f"""\
// Morphing Blob Shape
struct BlobShape: Shape {{
    var animatableData: AnimatablePair<CGFloat, CGFloat>
    var offset1: CGFloat {{ get {{ animatableData.first }} set {{ animatableData.first = newValue }} }}
    var offset2: CGFloat {{ get {{ animatableData.second }} set {{ animatableData.second = newValue }} }}

    func path(in rect: CGRect) -> Path {{
        let center = CGPoint(x: rect.midX, y: rect.midY)
        let radius = min(rect.width, rect.height) / 2.5
        var path = Path()
        let points = 8
        let step = .pi * 2 / Double(points)
        for i in 0..<points {{
            let angle = step * Double(i)
            let wobble = (i % 2 == 0) ? offset1 : offset2
            let r = radius + wobble * 20
            let pt = CGPoint(x: center.x + cos(angle) * r, y: center.y + sin(angle) * r)
            if i == 0 {{ path.move(to: pt) }}
            else {{
                let prev = step * Double(i - 1)
                let prevR = radius + ((i - 1) % 2 == 0 ? offset1 : offset2) * 20
                let ctrl = CGPoint(
                    x: center.x + cos((prev + angle) / 2) * (r + prevR) / 1.5,
                    y: center.y + sin((prev + angle) / 2) * (r + prevR) / 1.5)
                path.addQuadCurve(to: pt, control: ctrl)
            }}
        }}
        path.closeSubpath()
        return path
    }}
}}

struct {view_name}: View {{
    @State private var phase = false
    var body: some View {{
        BlobShape(animatableData: AnimatablePair(phase ? 1 : -1, phase ? -0.5 : 0.8))
            .fill(
                MeshGradient(width: 3, height: 3,
                    points: [.init(0,0),.init(0.5,0),.init(1,0),
                             .init(0,0.5),.init(0.5,0.5),.init(1,0.5),
                             .init(0,1),.init(0.5,1),.init(1,1)],
                    colors: [.blue,.purple,.indigo,.cyan,.mint,.blue,.purple,.blue,.cyan])
            )
            .frame(width: 250, height: 250)
            .onAppear {{
                withAnimation(.easeInOut(duration: 3).repeatForever(autoreverses: true)) {{ phase.toggle() }}
            }}
    }}
}}""")

    elif shape_type == "drawing_path":
        b.raw(f"""\
// Path Drawing Animation (Trim-based)
struct DrawingPath: Shape {{
    func path(in rect: CGRect) -> Path {{
        var path = Path()
        path.move(to: CGPoint(x: 0.1 * rect.width, y: 0.8 * rect.height))
        path.addCurve(
            to: CGPoint(x: 0.5 * rect.width, y: 0.2 * rect.height),
            control1: CGPoint(x: 0.2 * rect.width, y: 0.4 * rect.height),
            control2: CGPoint(x: 0.4 * rect.width, y: 0.1 * rect.height))
        path.addCurve(
            to: CGPoint(x: 0.9 * rect.width, y: 0.8 * rect.height),
            control1: CGPoint(x: 0.6 * rect.width, y: 0.3 * rect.height),
            control2: CGPoint(x: 0.8 * rect.width, y: 0.5 * rect.height))
        return path
    }}
}}

struct {view_name}: View {{
    @State private var progress: CGFloat = 0
    var body: some View {{
        ZStack {{
            DrawingPath().stroke(.gray.opacity(0.2), style: StrokeStyle(lineWidth: 4, lineCap: .round))
            DrawingPath().trim(from: 0, to: progress)
                .stroke(.blue.gradient, style: StrokeStyle(lineWidth: 4, lineCap: .round, lineJoin: .round))
        }}
        .frame(width: 300, height: 300)
        .onAppear {{ withAnimation(.easeInOut(duration: 2)) {{ progress = 1 }} }}
        .onTapGesture {{
            progress = 0
            withAnimation(.easeInOut(duration: 2).delay(0.3)) {{ progress = 1 }}
        }}
    }}
}}""")

    elif shape_type == "animated_ring":
        b.raw(f"""\
// Animated Progress Ring
struct {view_name}: View {{
    @State private var progress: CGFloat = 0
    let target: CGFloat = 0.75

    var body: some View {{
        ZStack {{
            Circle().stroke(.gray.opacity(0.15), lineWidth: 12)
            Circle().trim(from: 0, to: progress)
                .stroke(AngularGradient(colors: [.blue, .purple, .blue], center: .center),
                        style: StrokeStyle(lineWidth: 12, lineCap: .round))
                .rotationEffect(.degrees(-90))
            Text("\\(Int(progress * 100))%")
                .font(.system(size: 36, weight: .bold, design: .rounded))
                .contentTransition(.numericText())
        }}
        .frame(width: 150, height: 150)
        .onAppear {{ withAnimation(.spring(response: 1.0, dampingFraction: 0.8)) {{ progress = target }} }}
    }}
}}""")

    elif shape_type == "wave":
        b.raw(f"""\
// Animated Wave Shape
struct WaveShape: Shape {{
    var phase: CGFloat; var amplitude: CGFloat; var frequency: CGFloat
    var animatableData: AnimatablePair<CGFloat, AnimatablePair<CGFloat, CGFloat>> {{
        get {{ AnimatablePair(phase, AnimatablePair(amplitude, frequency)) }}
        set {{ phase = newValue.first; amplitude = newValue.second.first; frequency = newValue.second.second }}
    }}
    func path(in rect: CGRect) -> Path {{
        var path = Path()
        path.move(to: CGPoint(x: 0, y: rect.midY))
        for x in stride(from: 0, through: rect.width, by: 1) {{
            let y = rect.midY + sin((x / rect.width * frequency * .pi * 2) + phase) * amplitude
            path.addLine(to: CGPoint(x: x, y: y))
        }}
        path.addLine(to: CGPoint(x: rect.width, y: rect.height))
        path.addLine(to: CGPoint(x: 0, y: rect.height))
        path.closeSubpath()
        return path
    }}
}}

struct {view_name}: View {{
    @State private var phase: CGFloat = 0
    var body: some View {{
        ZStack {{
            WaveShape(phase: phase, amplitude: 20, frequency: 3).fill(.blue.opacity(0.3))
            WaveShape(phase: phase + 1, amplitude: 15, frequency: 4).fill(.cyan.opacity(0.3))
            WaveShape(phase: phase + 2, amplitude: 25, frequency: 2.5).fill(.purple.opacity(0.2))
        }}
        .frame(height: 200)
        .onAppear {{
            withAnimation(.linear(duration: 3).repeatForever(autoreverses: false)) {{ phase = .pi * 2 }}
        }}
    }}
}}""")

    else:  # mesh_gradient
        b.raw(f"""\
// Animated Mesh Gradient (iOS 18+)
struct {view_name}: View {{
    @State private var animating = false
    var body: some View {{
        MeshGradient(width: 3, height: 3,
            points: [
                .init(0,0), .init(0.5,0), .init(1,0),
                .init(0,0.5), animating ? .init(0.7,0.3) : .init(0.3,0.7), .init(1,0.5),
                .init(0,1), .init(0.5,1), .init(1,1)],
            colors: [.red,.orange,.yellow, .purple, animating ? .blue : .mint, .green, .indigo,.cyan,.teal])
        .frame(width: 300, height: 300)
        .clipShape(RoundedRectangle(cornerRadius: 24))
        .onAppear {{
            withAnimation(.easeInOut(duration: 4).repeatForever(autoreverses: true)) {{ animating = true }}
        }}
    }}
}}""")

    b.tips(SHAPE_TIPS)
    return b.build()
