"""SF Symbol animation tools."""

from __future__ import annotations

from swiftui_mcp import mcp
from swiftui_mcp.codegen.builder import SwiftCodeBuilder

EFFECTS = {
    "bounce": ".bounce", "pulse": ".pulse", "variableColor": ".variableColor",
    "scale": ".scale.up", "appear": ".appear", "disappear": ".disappear",
    "replace": ".replace", "breathe": ".breathe", "wiggle": ".wiggle", "rotate": ".rotate",
}

SYMBOL_TIPS = """\
// ── SF Symbol Animation Best Practices ──
// • .symbolEffect(effect, value:) — one-shot per change
// • .symbolEffect(effect, isActive:) — continuous while true
// • .contentTransition(.symbolEffect(.replace)) — morph symbols
// • Options: .repeating, .repeat(count), .speed(n)
// • .symbolRenderingMode affects animated layers
// • .bounce works on virtually any symbol
// • .replace for play/pause, like/unlike toggles"""


@mcp.tool()
async def generate_sf_symbol_animation(
    symbol_name: str = "heart.fill",
    effect_type: str = "bounce",
    trigger_type: str = "discrete",
) -> str:
    """Generate SF Symbol animation effects (iOS 17+).

    Built-in effects perfectly designed by Apple for polished interactions.

    Args:
        symbol_name: SF Symbol name (e.g. "heart.fill", "wifi")
        effect_type: bounce, pulse, variableColor, scale, appear, disappear, replace, breathe, wiggle, rotate
        trigger_type: discrete (one-shot), indefinite (continuous), transition
    """
    effect = EFFECTS.get(effect_type, ".bounce")
    b = SwiftCodeBuilder(f"SF Symbol — {effect_type} on {symbol_name}")
    b.raw(f"""\
struct SymbolAnimationExample: View {{
    @State private var trigger = false
    @State private var isActive = false

    var body: some View {{
        VStack(spacing: 30) {{
            // One-shot:
            Image(systemName: "{symbol_name}")
                .font(.system(size: 60)).foregroundStyle(.blue)
                .symbolEffect({effect}, value: trigger)
                .onTapGesture {{ trigger.toggle() }}

            // Continuous:
            Image(systemName: "{symbol_name}")
                .font(.system(size: 60)).foregroundStyle(.green)
                .symbolEffect({effect}, isActive: isActive)

            // Replace morph:
            Image(systemName: isActive ? "pause.fill" : "play.fill")
                .font(.system(size: 60)).foregroundStyle(.orange)
                .contentTransition(.symbolEffect(.replace))
                .onTapGesture {{ withAnimation {{ isActive.toggle() }} }}

            // With options:
            Image(systemName: "{symbol_name}")
                .symbolEffect({effect}, options: .repeating.speed(2), value: trigger)

            // Variable color:
            Image(systemName: "wifi")
                .symbolRenderingMode(.hierarchical)
                .symbolEffect(.variableColor.iterative.dimInactiveLayers, isActive: isActive)

            Toggle("Active", isOn: $isActive).padding()
        }}
    }}
}}""")
    b.tips(SYMBOL_TIPS)
    return b.build()
