"""Navigation animation tools."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder

NAV_TIPS = """\
// ── Navigation Animation Best Practices ──
// • .navigationTransition(.zoom) (iOS 18+) for hero transitions
// • .matchedTransitionSource connects source to destination
// • Sheet detents: .height(n), .medium, .large, .fraction(0.4)
// • .presentationBackgroundInteraction(.enabled) for bg interaction
// • .sensoryFeedback(.selection, trigger:) for tab haptics"""


@mcp.tool()
async def generate_navigation_animation(
    navigation_type: str = "zoom_transition",
    view_name: str = "NavigationExample",
) -> str:
    """Generate animated navigation patterns.

    Custom navigation transitions, sheets, full-screen covers, and tab bars.

    Args:
        navigation_type: zoom_transition, sheet_detents, full_screen_cover, custom_push, tab_with_animation
        view_name: Name for the view
    """
    b = SwiftCodeBuilder()

    if navigation_type == "zoom_transition":
        b.raw(f"""\
// Zoom Navigation Transition (iOS 18+)
struct {view_name}: View {{
    @Namespace private var hero
    struct Item: Identifiable {{
        let id: Int; let color: Color
    }}
    let items = (0..<9).map {{ Item(id: $0, color: Color(hue: Double($0)/9, saturation: 0.7, brightness: 0.85)) }}

    var body: some View {{
        NavigationStack {{
            ScrollView {{
                LazyVGrid(columns: [GridItem(.adaptive(minimum: 100), spacing: 12)], spacing: 12) {{
                    ForEach(items) {{ item in
                        NavigationLink(value: item.id) {{
                            RoundedRectangle(cornerRadius: 12).fill(item.color.gradient)
                                .frame(height: 100)
                                .overlay(Text("\\(item.id)").foregroundStyle(.white).bold())
                        }}
                        .matchedTransitionSource(id: item.id, in: hero) {{
                            $0.clipShape(RoundedRectangle(cornerRadius: 12))
                        }}
                    }}
                }}.padding()
            }}
            .navigationTitle("Gallery")
            .navigationDestination(for: Int.self) {{ id in
                items[id].color.gradient.ignoresSafeArea()
                    .overlay(Text("Item \\(id)").font(.largeTitle.bold()).foregroundStyle(.white))
                    .navigationTransition(.zoom(sourceID: id, in: hero))
            }}
        }}
    }}
}}""")

    elif navigation_type == "sheet_detents":
        b.raw(f"""\
// Sheet with Detents
struct {view_name}: View {{
    @State private var show = false
    @State private var detent: PresentationDetent = .medium

    var body: some View {{
        Button("Show Sheet") {{ show = true }}
        .sheet(isPresented: $show) {{
            NavigationStack {{
                ScrollView {{
                    VStack(spacing: 16) {{
                        ForEach(0..<20, id: \\.self) {{ i in
                            RoundedRectangle(cornerRadius: 12).fill(.blue.opacity(0.1))
                                .frame(height: 60).overlay(Text("Row \\(i)"))
                        }}
                    }}.padding()
                }}
                .navigationTitle("Sheet")
                .toolbar {{
                    ToolbarItem(placement: .topBarTrailing) {{
                        Button("Expand") {{
                            withAnimation(.spring) {{ detent = detent == .large ? .medium : .large }}
                        }}
                    }}
                }}
            }}
            .presentationDetents([.height(100), .medium, .large], selection: $detent)
            .presentationDragIndicator(.visible)
            .presentationCornerRadius(24)
            .presentationBackgroundInteraction(.enabled(upThrough: .medium))
            .presentationContentInteraction(.scrolls)
        }}
    }}
}}""")

    elif navigation_type == "full_screen_cover":
        b.raw(f"""\
// Full Screen Cover with Custom Animation
struct {view_name}: View {{
    @State private var show = false
    var body: some View {{
        Button("Show") {{ show = true }}
        .fullScreenCover(isPresented: $show) {{
            FullScreenContent(isPresented: $show)
        }}
    }}
}}

private struct FullScreenContent: View {{
    @Binding var isPresented: Bool
    @State private var appeared = false

    var body: some View {{
        ZStack {{
            Color.black.opacity(appeared ? 0.5 : 0).ignoresSafeArea()
                .onTapGesture {{ dismiss() }}
            VStack(spacing: 20) {{
                Image(systemName: "photo.fill").font(.system(size: 100)).foregroundStyle(.white)
                Text("Full Screen").font(.title.bold()).foregroundStyle(.white)
                Button("Dismiss") {{ dismiss() }}.buttonStyle(.borderedProminent)
            }}
            .scaleEffect(appeared ? 1 : 0.8).opacity(appeared ? 1 : 0)
        }}
        .onAppear {{
            withAnimation(.spring(response: 0.4, dampingFraction: 0.8)) {{ appeared = true }}
        }}
    }}

    private func dismiss() {{
        withAnimation(.spring(response: 0.3, dampingFraction: 0.9)) {{ appeared = false }}
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) {{ isPresented = false }}
    }}
}}""")

    elif navigation_type == "custom_push":
        b.raw(f"""\
// Custom Navigation Push (iOS 18+)
struct {view_name}: View {{
    @Namespace private var ns
    var body: some View {{
        NavigationStack {{
            List {{
                ForEach(0..<10, id: \\.self) {{ i in
                    NavigationLink {{
                        Text("Detail \\(i)").font(.largeTitle)
                            .navigationTransition(.zoom(sourceID: "item_\\(i)", in: ns))
                    }} label: {{
                        Label("Item \\(i)", systemImage: "star.fill")
                            .matchedTransitionSource(id: "item_\\(i)", in: ns)
                    }}
                }}
            }}.navigationTitle("Items")
        }}
    }}
}}""")

    else:  # tab_with_animation
        b.raw(f"""\
// Animated Tab Navigation
struct {view_name}: View {{
    @State private var tab = 0
    @Namespace private var ns
    let tabs: [(String,String)] = [("house.fill","Home"),("magnifyingglass","Search"),("bell.fill","Alerts"),("person.fill","Profile")]

    var body: some View {{
        VStack(spacing: 0) {{
            TabView(selection: $tab) {{
                ForEach(0..<tabs.count, id: \\.self) {{ i in Text(tabs[i].1).font(.largeTitle).tag(i) }}
            }}.tabViewStyle(.page(indexDisplayMode: .never))
            .animation(.spring(response: 0.4, dampingFraction: 0.85), value: tab)

            HStack(spacing: 0) {{
                ForEach(0..<tabs.count, id: \\.self) {{ i in
                    Button {{
                        withAnimation(.spring(response: 0.3, dampingFraction: 0.7)) {{ tab = i }}
                    }} label: {{
                        VStack(spacing: 4) {{
                            Image(systemName: tabs[i].0).font(.system(size: 22))
                                .symbolEffect(.bounce, value: tab == i)
                            if tab == i {{
                                Circle().fill(.blue).frame(width: 5, height: 5)
                                    .matchedGeometryEffect(id: "tab", in: ns)
                            }}
                        }}.frame(maxWidth: .infinity).foregroundStyle(tab == i ? .blue : .gray)
                    }}
                }}
            }}.padding(.vertical, 8).background(.ultraThinMaterial)
        }}
    }}
}}""")

    b.tips(NAV_TIPS)
    return b.build()
