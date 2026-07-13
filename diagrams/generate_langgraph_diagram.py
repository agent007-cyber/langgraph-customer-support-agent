"""
LangGraph-Native Workflow Diagram Generator
Generates the workflow diagram DIRECTLY from the compiled LangGraph graph,
so the picture always reflects the ACTUAL architecture (nodes + edges) that
the code builds — not a hand-drawn approximation.

It uses LangGraph's built-in `get_graph()` renderer:
    1. First tries `draw_mermaid_png()` (renders a PNG image).
    2. Always writes the Mermaid source text (`workflow_diagram.mmd`) as a
       reliable, offline fallback you can paste into https://mermaid.live
       or a Markdown file.

Usage:
    python diagrams/generate_langgraph_diagram.py
"""

import os
import sys
import io


if sys.platform.startswith("win"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.workflow import build_workflow

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
PNG_PATH = os.path.join(OUTPUT_DIR, "workflow_diagram.png")
MMD_PATH = os.path.join(OUTPUT_DIR, "workflow_diagram.mmd")


def generate():
    """Build the graph and export its diagram from the real architecture."""
    print("\nBuilding the LangGraph workflow to extract its architecture...")
    app = build_workflow()
    graph = app.get_graph()

    
    mermaid_src = graph.draw_mermaid()
    with open(MMD_PATH, "w", encoding="utf-8") as f:
        f.write(mermaid_src)
    print(f"  Mermaid source written to: {MMD_PATH}")

    
    try:
        png_bytes = graph.draw_mermaid_png()
        with open(PNG_PATH, "wb") as f:
            f.write(png_bytes)
        print(f"  PNG diagram rendered to:  {PNG_PATH}")
        print("\nDone. The diagram reflects the compiled LangGraph architecture.")
        return PNG_PATH
    except Exception as e:
        print("\n" + "!" * 72)
        print("  Could not render the PNG automatically (this usually needs")
        print("  internet access to mermaid.ink). The Mermaid source was still")
        print("  saved, so you can render it yourself in seconds:")
        print("    1. Open https://mermaid.live")
        print(f"    2. Paste the contents of: {MMD_PATH}")
        print("    3. Export as PNG/SVG.")
        print(f"\n  (Underlying reason: {e})")
        print("!" * 72)
        return None


if __name__ == "__main__":
    generate()
