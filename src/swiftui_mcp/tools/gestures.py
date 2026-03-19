"""Gesture-driven interactive animation tools."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder

GESTURE_TIPS = """\
// ── Gesture Animation Best Practices ──
// • ALWAYS use @GestureState for tracking — auto-resets on end
// • .updating() for continuous tracking (every frame)
// • .interactiveSpring() has near-zero response — ideal for gestures
// • For drag: use predictedEndTranslation for momentum
// • Combine with .simultaneously() or .sequenced(before:)
// • .sensoryFeedback() (iOS 17+) for haptics
// • .highPriorityGesture() prevents parent stealing"""


@mcp.tool()
async def generate_gesture_animation(
    gesture_type: str = "drag",
    view_name: str = "GestureView",
    snap_points: list[float] | None = None,
) -> str:
    """Generate gesture-driven interactive animations.

    Creates views with gesture recognizers driving animations, including
    proper state handling and spring-back behavior.

    Args:
        gesture_type: drag, magnification, rotation, long_press, tap_with_feedback
        view_name: Name for the view
        snap_points: For drag, Y-positions to snap to (e.g. [0, -200, -400])
    """
    b = SwiftCodeBuilder()

    if gesture_type == "drag":
        snaps = snap_points or [0, -200, -400]
        snaps_str = ", ".join(str(int(s)) for s in snaps)
        b.raw(f"""\
// Drag Gesture with Snap Points
struct {view_name}: View {{
    @State private var offset: CGSize = .zero
    @State private var lastOffset: CGSize = .zero
    @GestureState private var isDragging = false
    private let snapPoints: [CGFloat] = [{snaps_str}]

    var body: some View {{
        RoundedRectangle(cornerRadius: 24)
            .fill(.blue.gradient)
            .frame(width: 300, height: 200)
            .shadow(radius: isDragging ? 20 : 5, y: isDragging ? 10 : 2)
            .scaleEffect(isDragging ? 1.05 : 1.0)
            .offset(offset)
            .gesture(
                DragGesture()
                    .updating($isDragging) {{ _, state, _ in state = true }}
                    .onChanged {{ gesture in
                        offset = CGSize(
                            width: lastOffset.width + gesture.translation.width,
                            height: lastOffset.height + gesture.translation.height
                        )
                    }}
                    .onEnded {{ gesture in
                        let predictedY = offset.height + gesture.predictedEndTranslation.height * 0.3
                        let nearest = snapPoints.min(by: {{ abs($0 - predictedY) < abs($1 - predictedY) }}) ?? 0
                        withAnimation(.spring(response: 0.4, dampingFraction: 0.75)) {{
                            offset = CGSize(width: 0, height: nearest)
                            lastOffset = CGSize(width: 0, height: nearest)
                        }}
                    }}
            )
            .animation(.interactiveSpring(response: 0.15), value: isDragging)
    }}
}}""")

    elif gesture_type == "magnification":
        b.raw(f"""\
// Pinch-to-Zoom Gesture
struct {view_name}: View {{
    @State private var currentScale: CGFloat = 1.0
    @State private var lastScale: CGFloat = 1.0
    @GestureState private var magnification: CGFloat = 1.0

    var body: some View {{
        Image(systemName: "photo.fill")
            .resizable().aspectRatio(contentMode: .fit)
            .frame(width: 200, height: 200)
            .scaleEffect(currentScale * magnification)
            .gesture(
                MagnifyGesture()
                    .updating($magnification) {{ value, state, _ in state = value.magnification }}
                    .onEnded {{ value in
                        let s = min(max(lastScale * value.magnification, 0.5), 4.0)
                        currentScale = s; lastScale = s
                        if s < 0.8 || s > 3.0 {{
                            withAnimation(.spring(response: 0.3, dampingFraction: 0.7)) {{
                                currentScale = min(max(s, 0.8), 3.0)
                                lastScale = currentScale
                            }}
                        }}
                    }}
            )
            .animation(.interactiveSpring(), value: magnification)
    }}
}}""")

    elif gesture_type == "rotation":
        b.raw(f"""\
// Rotation Gesture with Snap
struct {view_name}: View {{
    @State private var currentAngle: Angle = .zero
    @GestureState private var gestureRotation: Angle = .zero

    var body: some View {{
        Image(systemName: "gearshape.fill")
            .font(.system(size: 100))
            .foregroundStyle(.blue.gradient)
            .rotationEffect(currentAngle + gestureRotation)
            .gesture(
                RotateGesture()
                    .updating($gestureRotation) {{ value, state, _ in state = value.rotation }}
                    .onEnded {{ value in
                        currentAngle += value.rotation
                        let snapped = Angle.degrees((currentAngle.degrees / 90).rounded() * 90)
                        withAnimation(.spring(response: 0.3, dampingFraction: 0.6)) {{
                            currentAngle = snapped
                        }}
                    }}
            )
    }}
}}""")

    elif gesture_type == "long_press":
        b.raw(f"""\
// Long Press with Progressive Animation
struct {view_name}: View {{
    @State private var isPressed = false
    @State private var isCompleted = false

    var body: some View {{
        Circle()
            .fill(isCompleted ? Color.green.gradient : Color.blue.gradient)
            .frame(width: isPressed ? 120 : 100, height: isPressed ? 120 : 100)
            .overlay {{
                Circle().trim(from: 0, to: isPressed ? 1 : 0)
                    .stroke(.white, lineWidth: 3).rotationEffect(.degrees(-90))
                    .animation(.easeInOut(duration: 0.8), value: isPressed)
            }}
            .scaleEffect(isCompleted ? 1.2 : 1.0)
            .gesture(
                LongPressGesture(minimumDuration: 0.8)
                    .onChanged {{ pressing in
                        withAnimation(.easeInOut(duration: 0.2)) {{ isPressed = pressing }}
                    }}
                    .onEnded {{ _ in
                        withAnimation(.spring(response: 0.3, dampingFraction: 0.5)) {{
                            isCompleted = true; isPressed = false
                        }}
                        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) {{
                            withAnimation(.spring) {{ isCompleted = false }}
                        }}
                    }}
            )
            .sensoryFeedback(.impact(weight: .medium), trigger: isCompleted)
    }}
}}""")

    else:  # tap_with_feedback
        b.raw(f"""\
// Tap with Visual Feedback
struct {view_name}: View {{
    @State private var tapped = false

    var body: some View {{
        Image(systemName: "heart.fill")
            .font(.system(size: 60)).foregroundStyle(.red)
            .scaleEffect(tapped ? 1.3 : 1.0)
            .rotationEffect(tapped ? .degrees(-15) : .zero)
            .onTapGesture {{
                withAnimation(.spring(response: 0.3, dampingFraction: 0.4)) {{ tapped = true }}
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) {{
                    withAnimation(.spring(response: 0.4, dampingFraction: 0.6)) {{ tapped = false }}
                }}
            }}
            .sensoryFeedback(.impact(weight: .medium), trigger: tapped)
    }}
}}""")

    b.tips(GESTURE_TIPS)
    return b.build()
