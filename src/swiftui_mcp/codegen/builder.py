"""SwiftCodeBuilder — fluent API for generating well-formatted Swift code."""

from __future__ import annotations


class SwiftCodeBuilder:
    """Builds Swift source text with consistent formatting.

    Usage::

        code = (
            SwiftCodeBuilder("Spring Animation — bouncy preset")
            .state("isExpanded", "Bool", "false")
            .blank()
            .line("withAnimation(.spring(response: 0.5, dampingFraction: 0.6)) {")
            .line("    isExpanded.toggle()")
            .line("}")
            .section("Apply to view")
            .line(".scaleEffect(isExpanded ? 1.2 : 1.0)")
            .tips(SPRING_TIPS)
            .build()
        )
    """

    def __init__(self, title: str = "") -> None:
        self._lines: list[str] = []
        if title:
            self._lines.append(f"// {title}")

    # ── Core ──────────────────────────────────────────────────────────────

    def line(self, text: str = "") -> SwiftCodeBuilder:
        self._lines.append(text)
        return self

    def lines(self, *texts: str) -> SwiftCodeBuilder:
        self._lines.extend(texts)
        return self

    def blank(self) -> SwiftCodeBuilder:
        self._lines.append("")
        return self

    def comment(self, text: str) -> SwiftCodeBuilder:
        self._lines.append(f"// {text}")
        return self

    def section(self, name: str) -> SwiftCodeBuilder:
        self._lines.append("")
        self._lines.append(f"// ── {name} ──")
        return self

    # ── Swift-specific helpers ────────────────────────────────────────────

    def state(self, name: str, type_: str = "Bool", default: str = "false") -> SwiftCodeBuilder:
        self._lines.append(f"@State private var {name}: {type_} = {default}")
        return self

    def state_object(self, name: str, type_: str) -> SwiftCodeBuilder:
        self._lines.append(f"@State private var {name} = {type_}")
        return self

    def namespace(self, name: str = "animation") -> SwiftCodeBuilder:
        self._lines.append(f"@Namespace private var {name}")
        return self

    def gesture_state(self, name: str, type_: str = "Bool", default: str = "false") -> SwiftCodeBuilder:
        self._lines.append(f"@GestureState private var {name}: {type_} = {default}")
        return self

    def environment(self, name: str, keypath: str) -> SwiftCodeBuilder:
        self._lines.append(f"@Environment(\\.{keypath}) private var {name}")
        return self

    # ── Struct / View wrappers ────────────────────────────────────────────

    def struct_open(self, name: str, conforms: str = "View") -> SwiftCodeBuilder:
        self._lines.append(f"struct {name}: {conforms} {{")
        return self

    def struct_close(self) -> SwiftCodeBuilder:
        self._lines.append("}")
        return self

    def body_open(self) -> SwiftCodeBuilder:
        self._lines.append("    var body: some View {")
        return self

    def body_close(self) -> SwiftCodeBuilder:
        self._lines.append("    }")
        return self

    def indent(self, text: str, level: int = 1) -> SwiftCodeBuilder:
        self._lines.append("    " * level + text)
        return self

    # ── Block helpers ─────────────────────────────────────────────────────

    def block(self, header: str, body: list[str], indent_level: int = 0) -> SwiftCodeBuilder:
        prefix = "    " * indent_level
        self._lines.append(f"{prefix}{header} {{")
        for b in body:
            self._lines.append(f"{prefix}    {b}")
        self._lines.append(f"{prefix}}}")
        return self

    def raw(self, text: str) -> SwiftCodeBuilder:
        """Append a multi-line string verbatim (dedented at call site)."""
        for ln in text.splitlines():
            self._lines.append(ln)
        return self

    # ── Tips / documentation ──────────────────────────────────────────────

    def tips(self, text: str) -> SwiftCodeBuilder:
        self._lines.append("")
        for ln in text.strip().splitlines():
            self._lines.append(ln)
        return self

    # ── Build ─────────────────────────────────────────────────────────────

    def build(self) -> str:
        return "\n".join(self._lines)
