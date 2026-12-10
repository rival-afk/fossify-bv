#!/usr/bin/env python3
"""graphify.py — a quick offline code map of the launcher fork.

Parses Kotlin sources and XML layouts (no build, no network), then writes
code-graph.html with an SVG dependency map and code-graph.dot for Graphviz.
Run: python graphify.py
"""
import html
import math
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "app" / "src" / "main" / "kotlin"
LAYOUTS = ROOT / "app" / "src" / "main" / "res" / "layout"

DECL = re.compile(r"\b(?:data\s+|sealed\s+|enum\s+)?(?:class|object|interface)\s+(\w+)")
IMPORT = re.compile(r"^\s*import\s+([\w.]+)", re.M)
EXTENDS = re.compile(r"\bclass\s+(\w+)[^{:\n]*:\s*([\w.]+)")
BINDING = re.compile(r"\b(\w+Binding)\b")
LAYOUT_REF = re.compile(r"R\.layout\.(\w+)")


def camel_to_snake(name: str) -> str:
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    name = re.sub(r"Binding$", "", name)
    return name.lower()


def main() -> None:
    files = {}
    for path in SRC.rglob("*.kt"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        decls = DECL.findall(text)
        if not decls:
            continue
        name = decls[0]
        files[name] = {
            "path": path.relative_to(ROOT).as_posix(),
            "imports": {i.rsplit(".", 1)[-1] for i in IMPORT.findall(text) if i.startswith("org.fossify.home.")},
            "extends": {m[1].rsplit(".", 1)[-1] for m in EXTENDS.findall(text)},
            "bindings": {b for b in BINDING.findall(text) if b.endswith("Binding")},
            "layout_refs": set(LAYOUT_REF.findall(text)),
        }

    layout_names = {p.stem for p in LAYOUTS.glob("*.xml")}
    nodes = set(files) | layout_names
    edges = set()

    for name, info in files.items():
        for target in info["imports"] | info["extends"]:
            if target in nodes and target != name:
                edges.add((name, target))
        for binding in info["bindings"]:
            layout = camel_to_snake(binding)
            if layout in layout_names:
                edges.add((name, layout))
        for layout in info["layout_refs"]:
            if layout in layout_names:
                edges.add((name, layout))

    degree = defaultdict(int)
    for a, b in edges:
        degree[a] += 1
        degree[b] += 1

    keep = {n for n, d in degree.items() if d > 0}
    isolated = sorted(nodes - keep)
    keep.update(isolated[:12])
    ordered = sorted(keep, key=lambda n: (-degree[n], n))

    classes = [n for n in ordered if n not in layout_names]
    layouts = [n for n in ordered if n in layout_names]

    def place(items, start, radius, cx=600, cy=450):
        pos = {}
        for i, name in enumerate(items):
            a = start + 2 * math.pi * i / max(len(items), 1)
            pos[name] = (cx + radius * math.cos(a), cy + radius * math.sin(a) * 0.75)
        return pos

    positions = place(classes, -math.pi / 2, 300)
    positions.update(place(layouts, -math.pi / 2, 470))

    hot = {n for n in ordered if degree[n] >= 4}
    edge_svg = []
    for a, b in sorted(edges):
        if a not in positions or b not in positions:
            continue
        x1, y1 = positions[a]
        x2, y2 = positions[b]
        accent = a in hot or b in hot
        edge_svg.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{"#c49148" if accent else "#3b4145"}" '
            f'stroke-opacity="{0.55 if accent else 0.35}" stroke-width="1"/>'
        )

    node_svg = []
    for name in ordered:
        x, y = positions[name]
        is_layout = name in layout_names
        fill = "#2b3033" if not is_layout else "#22282b"
        stroke = "#c49148" if name in hot else "#4a5257"
        node_svg.append(
            f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="{9 if name in hot else 6}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x + 13:.1f}" y="{y + 4:.1f}" fill="{ "#e8e6e1" if name in hot else "#9aa1a5" }" '
            f'font-size="11" font-family="monospace">{html.escape(name)}</text></g>'
        )

    dot = ["digraph launcher {", '  rankdir=LR;', '  node [shape=box,fontname="monospace"];']
    for a, b in sorted(edges):
        dot.append(f'  "{a}" -> "{b}";')
    dot.append("}")
    (ROOT / "code-graph.dot").write_text("\n".join(dot), encoding="utf-8")

    doc = f"""<!doctype html><html lang="ru"><meta charset="utf-8">
<title>fossify-bv — code map</title>
<style>
body{{margin:0;background:#141516;color:#e8e6e1;font:14px/1.5 -apple-system,Segoe UI,Roboto,sans-serif}}
main{{max-width:1240px;margin:0 auto;padding:32px}}
h1{{font-size:20px;font-weight:500;margin:0 0 4px}}
p{{color:#92979a;margin:0 0 24px}}
svg{{width:100%;height:auto;background:#181a1b;border:1px solid #2a2d2f}}
.legend{{color:#92979a;font-size:12px;margin-top:12px}}
</style><main>
<h1>fossify-bv — карта кода</h1>
<p>{len(files)} Kotlin-типов · {len(layout_names)} layout · {len(edges)} связей · сгенерировано graphify.py</p>
<svg viewBox="0 0 1200 900">{''.join(edge_svg)}{''.join(node_svg)}</svg>
<p class="legend"> Amber — узлы с 4+ связями. Внешнее кольцо — XML layout. Полный список рёбер: code-graph.dot</p>
</main></html>
"""
    (ROOT / "code-graph.html").write_text(doc, encoding="utf-8")
    print(f"graphify: {len(files)} types, {len(layout_names)} layouts, {len(edges)} edges -> code-graph.html")


if __name__ == "__main__":
    main()
