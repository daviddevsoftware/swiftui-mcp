# SwiftUI MCP Server

Comprehensive SwiftUI UI & Animation MCP (Model Context Protocol) server. Generates production-ready Swift code for animations, transitions, layouts, gestures, and UI patterns following Apple best practices.

## Features

- **Spring & Easing Animations** — Physics-based springs with presets (bouncy, smooth, snappy, etc.) and timing curve animations with custom bezier support
- **Keyframe & Phase Animations** — iOS 17+ `KeyframeAnimator` and `PhaseAnimator` code generation
- **Transitions** — View transitions, matched geometry hero animations, and custom `Transition` protocol implementations
- **Gesture Animations** — Drag with snap points, pinch-to-zoom, rotation, long press, and tap feedback
- **Layout Animations** — Animated grids, `AnyLayout` morphing, expandable sections, animated lists and tabs
- **Navigation Animations** — Zoom transitions (iOS 18+), sheet detents, full-screen covers, custom push
- **Scroll Animations** — Parallax, sticky headers, scroll reveal, `scrollTransition`, scroll position control
- **Custom Shapes** — Morphing blobs, path drawing, animated rings, waves, mesh gradients
- **SF Symbol Effects** — Bounce, pulse, wiggle, breathe, replace, variable color (iOS 17+)
- **Visual Effects** — Glassmorphism, neumorphism, animated gradient borders, shimmer, ripple, glow
- **UI Components** — Loading indicators, toast notifications, confetti, animated toggles/buttons, counters, skeleton screens, particle effects
- **Code Audit** — Animation best practice analysis and accessibility pattern generation
- **API Reference** — Quick reference for all SwiftUI animation APIs organized by topic

## Requirements

- Python >= 3.14
- [uv](https://docs.astral.sh/uv/) (recommended package manager)

## Installation

```bash
# Clone the repository
git clone https://github.com/your-org/swiftui-mcp.git
cd swiftui-mcp

# Install dependencies with uv
uv sync
```

## Usage

### Run the MCP server directly

```bash
# Using uv
uv run python server.py

# Or with the installed script
uv run swiftui-mcp
```

### Configure in Claude Code

Add the following to your Claude Code MCP settings (`~/.claude/claude_desktop_config.json` or project-level `.mcp.json`):

```json
{
  "mcpServers": {
    "swiftui-mcp": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/absolute/path/to/swiftui-mcp",
        "python",
        "server.py"
      ]
    }
  }
}
```

### Configure in OpenCode

Add to your OpenCode configuration (`.opencode/config.json` or `opencode.json`):

```json
{
  "mcp": {
    "swiftui-mcp": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/absolute/path/to/swiftui-mcp",
        "python",
        "server.py"
      ]
    }
  }
}
```

### Configure in Cursor

Add to your Cursor MCP settings (`.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "swiftui-mcp": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/absolute/path/to/swiftui-mcp",
        "python",
        "server.py"
      ]
    }
  }
}
```

### Configure in Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "swiftui-mcp": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/absolute/path/to/swiftui-mcp",
        "python",
        "server.py"
      ]
    }
  }
}
```

## Available Tools

### Animation Generation

| Tool | Description |
|------|-------------|
| `generate_spring_animation` | Spring animations with physics presets (default, bouncy, smooth, snappy, gentle, stiff, interactive) |
| `generate_easing_animation` | Timing curve animations (linear, easeIn, easeOut, easeInOut, customBezier) with repeat and delay |
| `generate_keyframe_animation` | iOS 17+ `KeyframeAnimator` with multiple property tracks (scale, rotation, offset, opacity, blur) |
| `generate_phase_animation` | iOS 17+ `PhaseAnimator` for automatic looping multi-step animations |

### Transitions & Navigation

| Tool | Description |
|------|-------------|
| `generate_transition` | View transitions (slide, scale, opacity, push, blurReplace, combined, asymmetric) |
| `generate_matched_geometry` | `matchedGeometryEffect` hero transitions between view states |
| `generate_custom_transition` | Custom `Transition` protocol implementations (iOS 17+) |
| `generate_navigation_animation` | Navigation patterns (zoom transition, sheet detents, full-screen cover, custom push, animated tabs) |

### Interactive & Gesture

| Tool | Description |
|------|-------------|
| `generate_gesture_animation` | Gesture-driven animations (drag with snap, pinch-to-zoom, rotation, long press, tap feedback) |
| `generate_scroll_animation` | Scroll-driven animations (parallax, sticky header, scroll reveal, scrollTransition, scroll position) |

### Visual & Shapes

| Tool | Description |
|------|-------------|
| `generate_visual_effect` | Visual effects (glassmorphism, neumorphism, animated gradient border, shimmer, ripple, glow) |
| `generate_custom_shape_animation` | Animated shapes (morphing blob, path drawing, animated ring, wave, mesh gradient) |
| `generate_sf_symbol_animation` | SF Symbol effects (bounce, pulse, variableColor, scale, appear, replace, breathe, wiggle, rotate) |

### Components

| Tool | Description |
|------|-------------|
| `generate_animated_component` | Ready-to-use components (loading indicators, toast notifications, confetti, animated toggle/button, FAB, counter, typing indicator, skeleton screen, particle effect) |

### Code Quality

| Tool | Description |
|------|-------------|
| `audit_animation_code` | Analyze SwiftUI code for animation anti-patterns, performance issues, and best practices |
| `generate_accessibility_animation` | Generate accessible animation patterns respecting Reduce Motion and VoiceOver |
| `generate_animation_modifier` | Reusable `ViewModifier` for animation effects (press, shake, staggered appear) |

### Reference

| Tool | Description |
|------|-------------|
| `swiftui_animation_reference` | Quick reference cheat sheet (animations, transitions, gestures, modifiers, performance, iOS versions) |

## Examples

### Generate a bouncy spring animation

```
Use generate_spring_animation with preset "bouncy" and property "isExpanded"
```

### Audit existing animation code

```
Use audit_animation_code and paste your SwiftUI code to get recommendations
```

### Create a hero transition

```
Use generate_matched_geometry with source "Thumbnail" and destination "DetailView"
```

### Get scroll parallax effect

```
Use generate_scroll_animation with animation_type "parallax"
```

## Project Structure

```
swiftui-mcp/
├── server.py                          # Entry point — registers tools and runs MCP server
├── main.py                            # Alt entry point (print hello)
├── pyproject.toml                     # Project metadata and dependencies
├── uv.lock                            # Locked dependency versions
└── src/
    └── swiftui_mcp/
        ├── __init__.py                # FastMCP instance and tool registration
        ├── codegen/
        │   ├── __init__.py
        │   ├── builder.py             # SwiftCodeBuilder — fluent API for Swift code generation
        │   └── snippets.py            # Reusable Swift snippet templates (spring, easing, transition, keyframe configs)
        ├── knowledge/
        │   ├── __init__.py
        │   ├── easings.py             # Timing curve constants and tips
        │   ├── references.py          # Comprehensive SwiftUI animation API reference data
        │   ├── springs.py             # Spring animation presets and tips
        │   └── transitions.py         # Transition type constants and tips
        └── tools/
            ├── __init__.py
            ├── animations.py          # Core animation tools (spring, easing, keyframe, phase)
            ├── audit.py               # Code audit and accessibility tools
            ├── components.py          # Ready-to-use animated UI components
            ├── effects.py             # Visual effects (glass, neumorphism, shimmer, glow, ripple)
            ├── gestures.py            # Gesture-driven interactive animations
            ├── layouts.py             # Animated layout tools (grids, morphing, lists, tabs)
            ├── navigation.py          # Navigation animation tools
            ├── reference.py           # Reference lookup and custom transitions/modifiers
            ├── scroll.py              # Scroll-driven animation tools
            ├── shapes.py              # Custom shape and path animation tools
            └── symbols.py             # SF Symbol animation tools
```

## License

MIT
