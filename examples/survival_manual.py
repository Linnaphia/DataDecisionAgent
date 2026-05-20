#!/usr/bin/env python3
"""Survival Manual Generation Pipeline.

Demonstrates multi-agent document generation for knowledge-intensive content.
The Document Agent uses structured survival knowledge to produce comprehensive,
well-formatted DOCX manuals with:
  - Cover page, auto-generated TOC, structured chapters
  - Tables with equipment specifications
  - Step-by-step procedures
  - Appendices with reference data

This showcases the long-chain reasoning capability:
  Knowledge selection → Content structuring → Document generation → Quality check
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from archagent.tools.docx_tools import generate_technical_document


def build_manual_params(domain: str) -> dict:
    """Build document parameters for a survival knowledge domain."""
    from archagent.knowledge.survival import (
        KNOWLEDGE_DOMAINS, SURVIVAL_PRIORITY, ESSENTIAL_KIT,
    )

    domain_info = KNOWLEDGE_DOMAINS.get(domain, {})
    if not domain_info:
        raise ValueError(f"Unknown domain: {domain}. "
                         f"Available: {list(KNOWLEDGE_DOMAINS.keys())}")

    chapters = []
    for i, chapter_title in enumerate(domain_info.get("chapters", []), 1):
        chapters.append({
            "heading": f"第{i}章 {chapter_title}",
            "level": 1,
            "content": [
                f"本章介绍{chapter_title}的核心知识。"
                f"以下内容基于{domain_info['name']}领域的实战经验与科学依据。",
                "（实际使用时，此处由LLM Agent根据知识库生成详细内容）",
            ],
        })

    # Append survival priority as appendix
    appendices = [{
        "heading": "附录A：生存优先级（3法则）",
        "content": [
            f"优先级 {p['priority']}: {p['item']} — 极限时间: {p['time_limit']} — {p['action']}"
            for p in SURVIVAL_PRIORITY
        ],
    }]

    # Add essential kit if applicable
    if domain == "equipment":
        for kit_name, items in ESSENTIAL_KIT.items():
            item_lines = [
                f"• {i['item']} ({i['weight_g']}g) {'[核心]' if i['essential'] else '[选配]'}"
                for i in items
            ]
            appendices.append({
                "heading": f"附录：{kit_name}",
                "content": item_lines + [
                    f"\n总重: {sum(i['weight_g'] for i in items)}g"
                ],
            })

    return {
        "title": f"独立生存知识手册 — {domain_info['name']}",
        "subtitle": "野外生存 · 应急准备 · 知识系统化",
        "author": "ArchAgent Document Agent 生成",
        "date": "2026-05-20",
        "chapters": chapters,
        "tables": [
            {
                "title": "知识域概览",
                "headers": ["域", "章节数", "难度等级"],
                "rows": [
                    [domain_info["name"], len(chapters), "中级"],
                ],
            },
        ],
        "appendices": appendices,
    }


def main():
    output_dir = Path(__file__).parent / "outputs" / "survival_manuals"
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("  ArchAgent: Survival Manual Generation")
    print("  长链推理文档生成 — 独立生存知识手册")
    print("=" * 60)

    # Generate manuals for completed knowledge domains
    domains = ["medicine", "food_water", "equipment"]

    for domain in domains:
        print(f"\n[生成] {domain} 领域生存手册...")

        params = build_manual_params(domain)
        filepath = output_dir / f"{domain}_survival_manual.docx"

        try:
            generate_technical_document(str(filepath), params)
            size_kb = filepath.stat().st_size / 1024
            print(f"  [OK] {filepath.name} ({size_kb:.1f} KB)")
        except Exception as e:
            print(f"  [FAIL] {e}")

    # Also demonstrate direct DXF generation as a standalone example
    print("\n[DXF 演示] 生成示例平面图...")
    from archagent.tools.dxf_tools import generate_floor_plan

    dxf_path = output_dir / "example_floor_plan.dxf"
    try:
        generate_floor_plan(str(dxf_path), {
            "width": 24000,
            "depth": 16000,
            "project_name": "生存庇护所平面图",
            "rooms": [
                {"name": "居住区", "center": (8000, 4000), "area_m2": 64},
                {"name": "储藏区", "center": (18000, 4000), "area_m2": 32},
                {"name": "净水区", "center": (8000, 12000), "area_m2": 24},
                {"name": "卫生区", "center": (18000, 12000), "area_m2": 16},
            ],
        })
        size_kb = dxf_path.stat().st_size / 1024
        print(f"  [OK] {dxf_path.name} ({size_kb:.1f} KB)")
    except Exception as e:
        print(f"  [FAIL] {e}")

    print("\n" + "=" * 60)
    print("  所有文件已生成至:", output_dir)
    print("=" * 60)


if __name__ == "__main__":
    main()
