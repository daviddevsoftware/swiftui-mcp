"""Ready-to-use animated UI component tools."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder

# ── Component code templates ──────────────────────────────────────────────

_COMPONENTS: dict[str, str] = {}

_COMPONENTS["loading_indicator"] = """\
// Custom Loading Indicator — Multiple Styles
struct LoadingIndicator: View {
    enum Style { case dots, ring, pulse, wave }
    let style: Style; var color: Color = .blue
    var body: some View {
        switch style {
        case .dots: DotsLoader(color: color)
        case .ring: RingLoader(color: color)
        case .pulse: PulseLoader(color: color)
        case .wave: WaveLoader(color: color)
        }
    }
}

private struct DotsLoader: View {
    let color: Color; @State private var on = false
    var body: some View {
        HStack(spacing: 6) {
            ForEach(0..<3, id: \\.self) { i in
                Circle().fill(color).frame(width: 10, height: 10)
                    .offset(y: on ? -8 : 0)
                    .animation(.spring(response: 0.4, dampingFraction: 0.4)
                        .repeatForever(autoreverses: true).delay(Double(i) * 0.15), value: on)
            }
        }.onAppear { on = true }
    }
}

private struct RingLoader: View {
    let color: Color; @State private var rot: Angle = .zero
    var body: some View {
        Circle().trim(from: 0.2, to: 1)
            .stroke(AngularGradient(colors: [color.opacity(0), color], center: .center),
                    style: StrokeStyle(lineWidth: 3, lineCap: .round))
            .frame(width: 30, height: 30).rotationEffect(rot)
            .onAppear { withAnimation(.linear(duration: 0.8).repeatForever(autoreverses: false)) { rot = .degrees(360) } }
    }
}

private struct PulseLoader: View {
    let color: Color; @State private var scale: CGFloat = 0.5; @State private var opacity = 1.0
    var body: some View {
        ZStack {
            Circle().fill(color.opacity(opacity * 0.3)).frame(width: 40, height: 40).scaleEffect(scale)
            Circle().fill(color).frame(width: 12, height: 12)
        }.onAppear { withAnimation(.easeInOut(duration: 1).repeatForever(autoreverses: false)) { scale = 2; opacity = 0 } }
    }
}

private struct WaveLoader: View {
    let color: Color; @State private var on = false
    var body: some View {
        HStack(spacing: 3) {
            ForEach(0..<5, id: \\.self) { i in
                RoundedRectangle(cornerRadius: 2).fill(color)
                    .frame(width: 4, height: on ? 25 : 10)
                    .animation(.easeInOut(duration: 0.5).repeatForever(autoreverses: true)
                        .delay(Double(i) * 0.1), value: on)
            }
        }.frame(height: 25).onAppear { on = true }
    }
}
// Usage: LoadingIndicator(style: .dots, color: .purple)"""

_COMPONENTS["toast_notification"] = """\
// Toast Notification System
struct Toast: Equatable {
    let message: String; let type: Kind; var duration: TimeInterval = 3
    enum Kind {
        case success, error, warning, info
        var icon: String { switch self { case .success: "checkmark.circle.fill"; case .error: "xmark.circle.fill"
            case .warning: "exclamationmark.triangle.fill"; case .info: "info.circle.fill" } }
        var color: Color { switch self { case .success: .green; case .error: .red; case .warning: .orange; case .info: .blue } }
    }
    static func == (l: Toast, r: Toast) -> Bool { l.message == r.message }
}

struct ToastModifier: ViewModifier {
    @Binding var toast: Toast?
    func body(content: Content) -> some View {
        content.overlay(alignment: .top) {
            if let toast {
                HStack(spacing: 12) {
                    Image(systemName: toast.type.icon).font(.title3).foregroundStyle(toast.type.color)
                        .symbolEffect(.bounce, value: true)
                    Text(toast.message).font(.subheadline.weight(.medium)); Spacer()
                }
                .padding()
                .background(RoundedRectangle(cornerRadius: 16).fill(.ultraThinMaterial).shadow(radius: 10, y: 5))
                .padding(.horizontal).padding(.top, 8)
                .transition(.move(edge: .top).combined(with: .opacity))
                .onAppear {
                    DispatchQueue.main.asyncAfter(deadline: .now() + toast.duration) {
                        withAnimation(.spring(response: 0.3, dampingFraction: 0.8)) { self.toast = nil }
                    }
                }.zIndex(1)
            }
        }.animation(.spring(response: 0.4, dampingFraction: 0.8), value: toast != nil)
    }
}
extension View { func toast(_ t: Binding<Toast?>) -> some View { modifier(ToastModifier(toast: t)) } }
// Usage: @State var toast: Toast?; view.toast($toast); toast = Toast(message: "Saved!", type: .success)"""

_COMPONENTS["confetti"] = """\
// Confetti Celebration
struct ConfettiParticle: Identifiable {
    let id = UUID(); let color: Color
    let startX: CGFloat; let endX: CGFloat; let endY: CGFloat
    let rotation: Angle; let delay: Double
}
struct ConfettiPiece: View {
    let particle: ConfettiParticle; @State private var on = false
    var body: some View {
        Rectangle().fill(particle.color)
            .frame(width: .random(in: 6...12), height: .random(in: 6...12))
            .offset(x: on ? particle.endX : particle.startX, y: on ? particle.endY : -50)
            .rotationEffect(on ? particle.rotation : .zero).opacity(on ? 0 : 1)
            .onAppear { withAnimation(.spring(response: 1.5, dampingFraction: 0.6).delay(particle.delay)) { on = true } }
    }
}
struct ConfettiView: View {
    @State private var particles: [ConfettiParticle] = []; let trigger: Bool
    var body: some View {
        ZStack { ForEach(particles) { ConfettiPiece(particle: $0) } }.onChange(of: trigger) { emit() }
    }
    private func emit() {
        let c: [Color] = [.red,.blue,.green,.yellow,.pink,.orange,.purple,.cyan]
        particles = (0..<60).map { i in
            ConfettiParticle(color: c[i % c.count], startX: .random(in: -20...20),
                endX: .random(in: -200...200), endY: .random(in: 300...600),
                rotation: .degrees(.random(in: 0...720)), delay: .random(in: 0...0.3))
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 3) { particles.removeAll() }
    }
}
// Usage: ZStack { content; ConfettiView(trigger: celebrate) }"""

_COMPONENTS["animated_toggle"] = """\
// Custom Animated Toggle
struct AnimatedToggle: View {
    @Binding var isOn: Bool; var onColor: Color = .green
    var body: some View {
        ZStack(alignment: isOn ? .trailing : .leading) {
            Capsule().fill(isOn ? onColor : .gray.opacity(0.3)).frame(width: 56, height: 32)
            Circle().fill(.white).frame(width: 28, height: 28)
                .shadow(color: .black.opacity(0.15), radius: 2, y: 1).padding(2)
                .overlay { Image(systemName: isOn ? "checkmark" : "xmark")
                    .font(.system(size: 10, weight: .bold)).foregroundStyle(isOn ? onColor : .gray)
                    .contentTransition(.symbolEffect(.replace)) }
        }
        .onTapGesture { withAnimation(.spring(response: 0.3, dampingFraction: 0.65)) { isOn.toggle() } }
        .sensoryFeedback(.impact(weight: .light), trigger: isOn)
    }
}"""

_COMPONENTS["animated_button"] = """\
// Animated Button with Completion State
struct AnimatedButton: View {
    let title: String; let icon: String?; let action: () -> Void
    @State private var done = false
    init(_ title: String, icon: String? = nil, action: @escaping () -> Void) {
        self.title = title; self.icon = icon; self.action = action
    }
    var body: some View {
        Button {
            withAnimation(.spring(response: 0.2, dampingFraction: 0.6)) { done = true }
            action()
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { withAnimation(.spring) { done = false } }
        } label: {
            HStack(spacing: 8) {
                if let icon { Image(systemName: done ? "checkmark" : icon).contentTransition(.symbolEffect(.replace)) }
                Text(done ? "Done!" : title).contentTransition(.numericText())
            }
            .font(.headline).foregroundStyle(.white)
            .padding(.horizontal, 24).padding(.vertical, 14)
            .background(Capsule().fill(done ? .green : .blue))
            .shadow(color: (done ? Color.green : .blue).opacity(0.3), radius: 8, y: 4)
        }.buttonStyle(.plain)
        .sensoryFeedback(.impact(weight: .medium), trigger: done)
    }
}
// Usage: AnimatedButton("Subscribe", icon: "star.fill") { }"""

_COMPONENTS["floating_action_button"] = """\
// Expandable Floating Action Button
struct FloatingActionButton: View {
    @State private var expanded = false
    let actions: [(icon: String, color: Color, action: () -> Void)]
    init(actions: [(icon: String, color: Color, action: () -> Void)] = [
        ("pencil",.blue,{}),("camera.fill",.green,{}),("photo.fill",.orange,{})
    ]) { self.actions = actions }

    var body: some View {
        VStack(spacing: 16) {
            ForEach(Array(actions.enumerated()), id: \\.offset) { i, a in
                if expanded {
                    Button { a.action(); withAnimation(.spring(response: 0.3, dampingFraction: 0.7)) { expanded = false }
                    } label: {
                        Image(systemName: a.icon).font(.system(size: 20)).foregroundStyle(.white)
                            .frame(width: 48, height: 48).background(a.color, in: Circle())
                            .shadow(color: a.color.opacity(0.3), radius: 5, y: 3)
                    }.transition(.scale.combined(with: .opacity)
                        .animation(.spring(response: 0.4, dampingFraction: 0.7).delay(Double(actions.count-1-i)*0.05)))
                }
            }
            Button {
                withAnimation(.spring(response: 0.35, dampingFraction: 0.7)) { expanded.toggle() }
            } label: {
                Image(systemName: "plus").font(.system(size: 24, weight: .medium)).foregroundStyle(.white)
                    .rotationEffect(.degrees(expanded ? 45 : 0))
                    .frame(width: 60, height: 60).background(.blue, in: Circle())
                    .shadow(color: .blue.opacity(0.3), radius: 8, y: 4)
            }.sensoryFeedback(.impact(weight: .medium), trigger: expanded)
        }
    }
}
// Usage: ZStack(alignment: .bottomTrailing) { content; FloatingActionButton().padding() }"""

_COMPONENTS["animated_counter"] = """\
// Animated Number Counter
struct AnimatedCounter: View {
    let value: Int
    let font: Font; let color: Color
    init(_ value: Int, font: Font = .system(size: 48, weight: .bold, design: .rounded), color: Color = .primary) {
        self.value = value; self.font = font; self.color = color
    }
    var body: some View {
        Text("\\(value)").font(font).foregroundStyle(color)
            .contentTransition(.numericText(countsDown: false))
            .animation(.spring(response: 0.3, dampingFraction: 0.8), value: value)
    }
}
// Usage: @State var count = 0; AnimatedCounter(count); Button("+") { count += 1 }"""

_COMPONENTS["typing_indicator"] = """\
// Typing Indicator (Chat Style)
struct TypingIndicator: View {
    @State private var on = false
    var body: some View {
        HStack(spacing: 4) {
            ForEach(0..<3, id: \\.self) { i in
                Circle().fill(.gray).frame(width: 8, height: 8)
                    .scaleEffect(on ? 1 : 0.5).opacity(on ? 1 : 0.4)
                    .animation(.easeInOut(duration: 0.6).repeatForever(autoreverses: true)
                        .delay(Double(i) * 0.2), value: on)
            }
        }.padding(.horizontal, 16).padding(.vertical, 12)
        .background(Capsule().fill(Color(.systemGray5)))
        .onAppear { on = true }
    }
}"""

_COMPONENTS["skeleton_screen"] = """\
// Skeleton Loading Screen
struct SkeletonShape: View {
    enum Kind { case rect, circle }
    let kind: Kind; var width: CGFloat?; var height: CGFloat; var cr: CGFloat
    @State private var offset: CGFloat = -1
    init(_ kind: Kind, width: CGFloat? = nil, height: CGFloat = 20, cr: CGFloat = 6) {
        self.kind = kind; self.width = width; self.height = height
        self.cr = kind == .circle ? height / 2 : cr
    }
    var body: some View {
        RoundedRectangle(cornerRadius: cr).fill(Color(.systemGray5))
            .frame(width: width ?? (kind == .circle ? height : nil), height: height)
            .frame(maxWidth: width == nil && kind != .circle ? .infinity : nil, alignment: .leading)
            .overlay(GeometryReader { g in
                LinearGradient(colors: [.clear,.white.opacity(0.4),.clear], startPoint: .leading, endPoint: .trailing)
                    .frame(width: g.size.width * 0.5).offset(x: offset * g.size.width)
            })
            .clipShape(RoundedRectangle(cornerRadius: cr))
            .onAppear { withAnimation(.linear(duration: 1.5).repeatForever(autoreverses: false)) { offset = 1.5 } }
    }
}
struct SkeletonView: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack(spacing: 12) { SkeletonShape(.circle, height: 50)
                VStack(alignment: .leading, spacing: 6) { SkeletonShape(.rect, width: 120, height: 14)
                    SkeletonShape(.rect, width: 80, height: 12) } }
            SkeletonShape(.rect, height: 200, cr: 12)
            SkeletonShape(.rect, height: 14); SkeletonShape(.rect, width: 200, height: 14)
        }.padding()
    }
}"""

_COMPONENTS["particle_effect"] = """\
// Particle Emitter via Canvas + TimelineView
struct Particle: Identifiable {
    let id = UUID(); let birth: TimeInterval; let life: TimeInterval
    let sx: CGFloat; let sy: CGFloat; let vx: CGFloat; let vy: CGFloat; let size: CGFloat
}
struct ParticleEffect: View {
    let color: Color; let count: Int
    @State private var particles: [Particle] = []
    init(color: Color = .blue, count: Int = 20) { self.color = color; self.count = count }
    var body: some View {
        TimelineView(.animation) { tl in
            Canvas { ctx, _ in
                let now = tl.date.timeIntervalSinceReferenceDate
                for p in particles {
                    let age = now - p.birth; let prog = age / p.life
                    guard prog < 1 else { continue }
                    let x = p.sx + p.vx * age; let y = p.sy + p.vy * age + 50 * age * age
                    let s = p.size * (1 - prog * 0.5)
                    var c = ctx; c.opacity = 1 - prog
                    c.fill(Circle().path(in: CGRect(x: x-s/2, y: y-s/2, width: s, height: s)), with: .color(color.opacity(1-prog)))
                }
            }
        }.onAppear { emit() }.onTapGesture { emit() }
    }
    private func emit() {
        let now = Date().timeIntervalSinceReferenceDate
        particles = (0..<count).map { _ in
            Particle(birth: now + .random(in: 0...0.5), life: .random(in: 1...3),
                sx: 150 + .random(in: -20...20), sy: 150 + .random(in: -20...20),
                vx: .random(in: -80...80), vy: .random(in: -150...(-50)), size: .random(in: 4...10))
        }
    }
}
// Usage: ParticleEffect(color: .orange, count: 30).frame(width: 300, height: 300)"""

AVAILABLE = list(_COMPONENTS.keys())


@mcp.tool()
async def generate_animated_component(component_type: str = "loading_indicator") -> str:
    """Generate ready-to-use animated UI components.

    Complete, production-ready components with proper state handling.

    Args:
        component_type: loading_indicator, animated_button, toast_notification, confetti,
            animated_toggle, floating_action_button, animated_counter, particle_effect,
            typing_indicator, skeleton_screen
    """
    if component_type in _COMPONENTS:
        return _COMPONENTS[component_type]
    return f"// Unknown component. Available: {', '.join(AVAILABLE)}"
