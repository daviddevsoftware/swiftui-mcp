"""Comprehensive SwiftUI animation API reference data."""

from __future__ import annotations

SECTIONS: dict[str, str] = {}

SECTIONS["animations"] = """\
// ANIMATION TYPES
// ── Spring (RECOMMENDED DEFAULT) ──
.spring()                                            // Default
.spring(duration: 0.5, bounce: 0.3)                 // Duration + bounce
.spring(response: 0.5, dampingFraction: 0.8)         // Response + damping
.interactiveSpring(response: 0.15, dampingFraction: 0.86)  // For gestures
.interpolatingSpring(stiffness: 170, damping: 15)    // Physics
.snappy / .bouncy / .smooth                          // iOS 17+ presets

// ── Timing Curves ──
.linear(duration:) / .easeIn(duration:) / .easeOut(duration:) / .easeInOut(duration:)
.timingCurve(c0x, c0y, c1x, c1y, duration:)         // Custom bezier

// ── Modifiers ──
.delay(0.2) / .speed(2.0) / .repeatCount(3) / .repeatForever()

// ── Applying ──
withAnimation(.spring) { state.toggle() }            // Explicit
.animation(.spring, value: someState)                 // Reactive
.transaction { $0.animation = .spring }               // Transaction"""

SECTIONS["transitions"] = """\
// TRANSITIONS
.opacity / .slide / .scale / .move(edge:) / .push(from:) / .blurReplace
.asymmetric(insertion:, removal:)
.combined(with:)

// Content Transitions (no if/else):
.contentTransition(.numericText()) / .interpolate / .symbolEffect(.replace)

// Navigation (iOS 18+):
.navigationTransition(.zoom(sourceID:, in:))
.matchedTransitionSource(id:, in:)

// Custom Transition (iOS 17+):
struct MyTransition: Transition {
    func body(content: Content, phase: TransitionPhase) -> some View {
        content.opacity(phase.isIdentity ? 1 : 0).offset(y: phase.isIdentity ? 0 : 30)
    }
}"""

SECTIONS["gestures"] = """\
// GESTURES
TapGesture(count:) / LongPressGesture(minimumDuration:) / DragGesture(minimumDistance:)
MagnifyGesture() / RotateGesture() / SpatialTapGesture()

.updating($gestureState) { }  // Continuous (auto-resets)
.onChanged { }                // Value changed
.onEnded { }                  // Gesture ended

gesture1.simultaneously(with: gesture2)  // Both
gesture1.sequenced(before: gesture2)     // Sequential
.highPriorityGesture()                   // Prevents parent stealing"""

SECTIONS["modifiers"] = """\
// ANIMATABLE MODIFIERS
// Transform: .offset() .scaleEffect() .rotationEffect() .rotation3DEffect()
// Appearance: .opacity() .blur() .brightness() .contrast() .saturation() .hueRotation()
// Shape: .trim(from:to:) .stroke() .fill() .clipShape()
// Effect: .shadow() .background(.material) .drawingGroup() .compositingGroup()

// iOS 17+:
.visualEffect { content, geo in content.offset(y: geo.frame(in: .scrollView).minY * 0.3) }
.scrollTransition { content, phase in content.opacity(phase.isIdentity ? 1 : 0.3) }
.sensoryFeedback(.impact(weight: .medium), trigger: value)"""

SECTIONS["performance"] = """\
// PERFORMANCE
.drawingGroup()          // Rasterize to Metal texture
.compositingGroup()      // Flatten before effects

// DO: animate offset, scale, rotation, opacity (GPU transforms)
// AVOID: animate frame/size, blur radius, complex paths
// PREFER .spring() — optimized for GPU interpolation

// Use Lazy containers in ScrollView for large data
// Use .animation(_, value:) NOT .animation(_) (deprecated, very expensive)
// Profile with Instruments > Core Animation — target 60/120fps"""

SECTIONS["ios_versions"] = """\
// iOS VERSION MAP
// iOS 15: .animation(_, value:), Canvas, TimelineView, .task, .refreshable
// iOS 16: AnyLayout, Grid, NavigationStack, ViewThatFits
// iOS 17: KeyframeAnimator, PhaseAnimator, .spring/.bouncy/.snappy/.smooth,
//         .symbolEffect, .contentTransition(.numericText()), .scrollTransition,
//         .visualEffect, .sensoryFeedback, .scrollPosition, @Observable, #Preview
// iOS 18: .navigationTransition(.zoom), .matchedTransitionSource, MeshGradient,
//         .onScrollGeometryChange, .onScrollPhaseChange, CustomAnimation protocol"""
