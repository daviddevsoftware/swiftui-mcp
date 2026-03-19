"""Animated layout tools — grids, morphing, lists, sections, tabs."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder

LAYOUT_TIPS = """\
// ── Layout Animation Best Practices ──
// • AnyLayout (iOS 16+) morphs between layout types
// • .animation(.spring, value:) on containers animates child changes
// • ForEach + .onDelete/.onMove auto-animates list operations
// • .matchedGeometryEffect on indicators for smooth tab animations
// • Stagger: delay by index for sequential appearance
// • Let SwiftUI handle layout animation — avoid manual frame calcs"""


@mcp.tool()
async def generate_layout_animation(
    layout_type: str = "animated_grid",
    view_name: str = "AnimatedLayoutView",
) -> str:
    """Generate animated layout changes.

    Smooth layout animations for grids, stacks, and adaptive layouts.

    Args:
        layout_type: animated_grid, morphing_layout, animated_list, expandable_section, animated_tab
        view_name: Name for the view
    """
    b = SwiftCodeBuilder()

    if layout_type == "morphing_layout":
        b.raw(f"""\
// Layout Morphing with AnyLayout (iOS 16+)
struct {view_name}: View {{
    @State private var isH = false
    var layout: AnyLayout {{ isH ? AnyLayout(HStackLayout(spacing: 12)) : AnyLayout(VStackLayout(spacing: 12)) }}

    var body: some View {{
        VStack {{
            Button("Toggle") {{
                withAnimation(.spring(response: 0.5, dampingFraction: 0.8)) {{ isH.toggle() }}
            }}.buttonStyle(.bordered)

            layout {{
                ForEach(0..<4, id: \\.self) {{ i in
                    RoundedRectangle(cornerRadius: 16)
                        .fill(Color(hue: Double(i) / 4, saturation: 0.7, brightness: 0.85).gradient)
                        .frame(width: isH ? 80 : nil, height: isH ? 80 : 60)
                        .frame(maxWidth: isH ? nil : .infinity)
                }}
            }}.padding()
        }}
    }}
}}""")

    elif layout_type == "expandable_section":
        b.raw(f"""\
// Expandable Section
struct ExpandableCard: View {{
    let title: String; let content: String
    @State private var expanded = false

    var body: some View {{
        VStack(alignment: .leading, spacing: 0) {{
            Button {{
                withAnimation(.spring(response: 0.4, dampingFraction: 0.8)) {{ expanded.toggle() }}
            }} label: {{
                HStack {{
                    Text(title).font(.headline); Spacer()
                    Image(systemName: "chevron.down")
                        .rotationEffect(.degrees(expanded ? 180 : 0))
                        .animation(.spring(response: 0.3, dampingFraction: 0.7), value: expanded)
                }}.padding()
            }}.buttonStyle(.plain)

            if expanded {{
                Text(content).font(.body).foregroundStyle(.secondary)
                    .padding([.horizontal, .bottom])
                    .transition(.asymmetric(insertion: .opacity.combined(with: .move(edge: .top)), removal: .opacity))
            }}
        }}
        .background(RoundedRectangle(cornerRadius: 12).fill(.background)
            .shadow(color: .black.opacity(0.08), radius: expanded ? 8 : 2, y: expanded ? 4 : 1))
    }}
}}

struct {view_name}: View {{
    var body: some View {{
        ScrollView {{
            VStack(spacing: 12) {{
                ForEach(0..<5, id: \\.self) {{ i in
                    ExpandableCard(title: "Section \\(i)", content: "Content for section \\(i).")
                }}
            }}.padding()
        }}
    }}
}}""")

    elif layout_type == "animated_tab":
        b.raw(f"""\
// Custom Animated Tab Bar
struct {view_name}: View {{
    @State private var selected = 0
    @Namespace private var ns
    let tabs = ["house.fill", "magnifyingglass", "heart.fill", "person.fill"]

    var body: some View {{
        VStack(spacing: 0) {{
            TabView(selection: $selected) {{
                ForEach(0..<tabs.count, id: \\.self) {{ i in Text("Tab \\(i)").font(.largeTitle).tag(i) }}
            }}.tabViewStyle(.page(indexDisplayMode: .never))

            HStack {{
                ForEach(0..<tabs.count, id: \\.self) {{ i in
                    Button {{
                        withAnimation(.spring(response: 0.3, dampingFraction: 0.7)) {{ selected = i }}
                    }} label: {{
                        VStack(spacing: 4) {{
                            Image(systemName: tabs[i]).font(.system(size: 22))
                                .symbolEffect(.bounce, value: selected == i)
                            if selected == i {{
                                Circle().fill(.blue).frame(width: 5, height: 5)
                                    .matchedGeometryEffect(id: "dot", in: ns)
                            }}
                        }}
                        .frame(maxWidth: .infinity)
                        .foregroundStyle(selected == i ? .blue : .gray)
                    }}
                }}
            }}.padding(.vertical, 8).background(.ultraThinMaterial)
        }}
    }}
}}""")

    elif layout_type == "animated_list":
        b.raw(f"""\
// Animated List with Insert/Delete
struct {view_name}: View {{
    @State private var items = (0..<10).map {{ "Item \\($0)" }}

    var body: some View {{
        List {{
            ForEach(items, id: \\.self) {{ item in
                Text(item).padding(.vertical, 8)
                    .transition(.asymmetric(
                        insertion: .move(edge: .leading).combined(with: .opacity),
                        removal: .move(edge: .trailing).combined(with: .opacity)))
            }}
            .onDelete {{ idx in
                withAnimation(.spring(response: 0.4, dampingFraction: 0.8)) {{ items.remove(atOffsets: idx) }}
            }}
            .onMove {{ from, to in
                withAnimation(.spring(response: 0.3)) {{ items.move(fromOffsets: from, toOffset: to) }}
            }}
        }}
        .toolbar {{
            ToolbarItem(placement: .topBarLeading) {{ EditButton() }}
            ToolbarItem(placement: .topBarTrailing) {{
                Button("Add") {{
                    withAnimation(.spring(response: 0.4, dampingFraction: 0.7)) {{
                        items.insert("New \\(items.count)", at: 0)
                    }}
                }}
            }}
        }}
    }}
}}""")

    else:  # animated_grid
        b.raw(f"""\
// Animated Grid with Column Change
struct {view_name}: View {{
    @State private var cols = 2
    private var grid: [GridItem] {{ Array(repeating: GridItem(.flexible(), spacing: 12), count: cols) }}

    var body: some View {{
        VStack {{
            Picker("Columns", selection: $cols) {{
                Text("2").tag(2); Text("3").tag(3); Text("4").tag(4)
            }}.pickerStyle(.segmented).padding()

            ScrollView {{
                LazyVGrid(columns: grid, spacing: 12) {{
                    ForEach(0..<12, id: \\.self) {{ i in
                        RoundedRectangle(cornerRadius: 12)
                            .fill(Color(hue: Double(i)/12, saturation: 0.7, brightness: 0.9).gradient)
                            .frame(height: cols == 2 ? 150 : 100)
                    }}
                }}.padding()
                .animation(.spring(response: 0.5, dampingFraction: 0.8), value: cols)
            }}
        }}
    }}
}}""")

    b.tips(LAYOUT_TIPS)
    return b.build()
