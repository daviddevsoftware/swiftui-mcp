"""Scroll-driven animation tools."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder

SCROLL_TIPS = """\
// ── Scroll Animation Best Practices ──
// • .scrollTransition (iOS 17+) is the preferred scroll-driven API
//   phase.isIdentity=visible, phase.value: -1(entering) to 1(exiting)
// • .visualEffect (iOS 17+) replaces GeometryReader for transforms
// • .scrollTargetBehavior(.viewAligned) for snap-to-item
// • .onScrollGeometryChange (iOS 18+) for precise metrics
// • Use LazyVStack/LazyHStack for large data sets
// • Stagger reveals: delay by index % visible_count"""


@mcp.tool()
async def generate_scroll_animation(
    animation_type: str = "parallax",
    view_name: str = "ScrollAnimatedView",
) -> str:
    """Generate scroll-driven animations.

    Creates smooth animations responding to scroll position.

    Args:
        animation_type: parallax, sticky_header, scroll_reveal, scroll_phase, scroll_position
        view_name: Name for the view
    """
    b = SwiftCodeBuilder()

    if animation_type == "parallax":
        b.raw(f"""\
// Parallax Scroll Effect
struct {view_name}: View {{
    var body: some View {{
        ScrollView {{
            LazyVStack(spacing: 0) {{
                ForEach(0..<10, id: \\.self) {{ index in
                    Image("photo_\\(index)")
                        .resizable().aspectRatio(contentMode: .fill)
                        .frame(height: 400).clipped()
                        .visualEffect {{ content, geometry in
                            content.offset(y: -geometry.frame(in: .scrollView).minY * 0.3)
                        }}
                }}
            }}
        }}
        .ignoresSafeArea()
    }}
}}

// Pre-iOS 17 fallback using GeometryReader:
struct Legacy{view_name}: View {{
    var body: some View {{
        ScrollView {{
            LazyVStack(spacing: 0) {{
                ForEach(0..<10, id: \\.self) {{ index in
                    GeometryReader {{ geo in
                        let minY = geo.frame(in: .global).minY
                        Image("photo_\\(index)")
                            .resizable().aspectRatio(contentMode: .fill)
                            .frame(width: geo.size.width, height: geo.size.height + 100)
                            .offset(y: -minY * 0.3).clipped()
                    }}
                    .frame(height: 400)
                }}
            }}
        }}
        .ignoresSafeArea()
    }}
}}""")

    elif animation_type == "sticky_header":
        b.raw(f"""\
// Sticky Header with Scroll Collapse
struct {view_name}: View {{
    @State private var scrollOffset: CGFloat = 0
    private let headerHeight: CGFloat = 300
    private let minHeight: CGFloat = 80

    var body: some View {{
        ScrollView {{
            LazyVStack(spacing: 0, pinnedViews: [.sectionHeaders]) {{
                Section {{
                    ForEach(0..<50, id: \\.self) {{ i in
                        Text("Item \\(i)")
                            .frame(maxWidth: .infinity, alignment: .leading).padding()
                    }}
                }} header: {{ headerView }}
            }}
        }}
        .ignoresSafeArea(edges: .top)
        .onScrollGeometryChange(for: CGFloat.self) {{ $0.contentOffset.y }}
            action: {{ _, val in scrollOffset = val }}
    }}

    private var headerView: some View {{
        let progress = min(1, max(0, scrollOffset / (headerHeight - minHeight)))
        return ZStack(alignment: .bottomLeading) {{
            Rectangle().fill(.blue.gradient)
                .frame(height: max(minHeight, headerHeight - scrollOffset * 0.5))
                .overlay(Color.black.opacity(0.3 + progress * 0.3))
            Text("Title")
                .font(.system(size: 34 - progress * 14, weight: .bold))
                .foregroundStyle(.white).padding()
        }}
        .frame(height: max(minHeight, headerHeight - scrollOffset))
    }}
}}""")

    elif animation_type == "scroll_reveal":
        b.raw(f"""\
// Scroll-Triggered Reveal Animation
struct {view_name}: View {{
    var body: some View {{
        ScrollView {{
            LazyVStack(spacing: 24) {{
                ForEach(0..<20, id: \\.self) {{ index in
                    ScrollRevealCard(index: index)
                }}
            }}
            .padding()
        }}
    }}
}}

private struct ScrollRevealCard: View {{
    let index: Int
    @State private var isVisible = false

    var body: some View {{
        RoundedRectangle(cornerRadius: 16)
            .fill(.blue.gradient.opacity(0.8))
            .frame(height: 150)
            .overlay {{ Text("Card \\(index)").font(.title2.bold()).foregroundStyle(.white) }}
            .opacity(isVisible ? 1 : 0)
            .offset(y: isVisible ? 0 : 50)
            .scaleEffect(isVisible ? 1 : 0.9)
            .onAppear {{
                withAnimation(.spring(response: 0.6, dampingFraction: 0.8)
                    .delay(Double(index % 3) * 0.1)) {{ isVisible = true }}
            }}
    }}
}}""")

    elif animation_type == "scroll_phase":
        b.raw(f"""\
// scrollTransition Phase Animation (iOS 17+)
struct {view_name}: View {{
    var body: some View {{
        ScrollView {{
            LazyVStack(spacing: 16) {{
                ForEach(0..<30, id: \\.self) {{ index in
                    RoundedRectangle(cornerRadius: 12)
                        .fill(.blue.opacity(0.7)).frame(height: 100)
                        .overlay(Text("Item \\(index)").foregroundStyle(.white))
                        .scrollTransition {{ content, phase in
                            content
                                .opacity(phase.isIdentity ? 1 : 0.3)
                                .scaleEffect(phase.isIdentity ? 1 : 0.9)
                                .offset(x: phase.value * 50)
                                .blur(radius: phase.isIdentity ? 0 : 2)
                        }}
                }}
            }}
            .padding()
        }}
    }}
}}""")

    else:  # scroll_position
        b.raw(f"""\
// ScrollPosition Control (iOS 17+)
struct {view_name}: View {{
    @State private var scrollPosition = ScrollPosition(edge: .top)

    var body: some View {{
        ScrollView {{
            LazyVStack(spacing: 16) {{
                ForEach(0..<30, id: \\.self) {{ index in
                    RoundedRectangle(cornerRadius: 16)
                        .fill(Color(hue: Double(index) / 30, saturation: 0.7, brightness: 0.9).gradient)
                        .frame(height: 200).padding(.horizontal).id(index)
                }}
            }}
            .scrollTargetLayout()
        }}
        .scrollPosition($scrollPosition)
        .scrollTargetBehavior(.viewAligned)
        .safeAreaInset(edge: .bottom) {{
            HStack {{
                Button("Top") {{ withAnimation(.spring) {{ scrollPosition.scrollTo(edge: .top) }} }}
                Button("Item 15") {{ withAnimation(.spring) {{ scrollPosition.scrollTo(id: 15, anchor: .center) }} }}
            }}
            .padding().background(.ultraThinMaterial)
        }}
    }}
}}""")

    b.tips(SCROLL_TIPS)
    return b.build()
