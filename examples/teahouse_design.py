#!/usr/bin/env python3
"""Complete Tea House Architectural Design Pipeline.

This example demonstrates the full multi-agent collaboration pipeline:
  DesignAgent → CADAgent    → CheckerAgent
             → SketchUpAgent → CheckerAgent
             → DocumentAgent  → CheckerAgent

The pipeline takes a natural language design requirement and produces:
  1. DXF floor plan, elevation, and section drawings
  2. SketchUp Ruby script for 3D building model
  3. Technical design document (DOCX)

Project: "枕水而茶，围坐闲谈" — 苏州平江路休闲型交流茶馆
Building: 3-story, 1200㎡ (400/400/400), frame structure, Suzhou style
"""

import json
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from archagent.core.orchestrator import AgentOrchestrator, PipelineStep
from archagent.core.agent import AgentRole
from archagent.agents.design_agent import DesignAgent
from archagent.agents.cad_agent import CADAgent
from archagent.agents.su_agent import SketchUpAgent
from archagent.agents.doc_agent import DocumentAgent
from archagent.agents.checker_agent import CheckerAgent


def main():
    # Output directory
    output_dir = Path(__file__).parent / "outputs" / "teahouse"
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("  ArchAgent: Tea House Architectural Design Pipeline")
    print("  多Agent协作 — 茶馆建筑设计全流程")
    print("=" * 60)

    # Step 1: Initialize the orchestrator and register agents
    print("\n[1/5] Initializing multi-agent system...")
    orchestrator = AgentOrchestrator()

    orchestrator.register_agent(DesignAgent())
    orchestrator.register_agent(CADAgent(output_dir=output_dir))
    orchestrator.register_agent(SketchUpAgent(output_dir=output_dir))
    orchestrator.register_agent(DocumentAgent(output_dir=output_dir))
    orchestrator.register_agent(CheckerAgent())

    # Step 2: Define the pipeline
    print("[2/5] Defining 5-agent collaboration pipeline...")

    pipeline = [
        # Phase 1: Design agent analyzes requirements
        PipelineStep(
            agent_role=AgentRole.DESIGN,
            task="Analyze tea house design requirements and produce space plan",
        ),
        # Phase 2: Three generation agents work in parallel
        PipelineStep(
            agent_role=AgentRole.CAD,
            task="Generate DXF floor plan, elevation, and section",
            depends_on=[AgentRole.DESIGN],
        ),
        PipelineStep(
            agent_role=AgentRole.SKETCHUP,
            task="Generate SketchUp Ruby script for 3D building model",
            depends_on=[AgentRole.DESIGN],
        ),
        PipelineStep(
            agent_role=AgentRole.DOCUMENT,
            task="Generate architectural design specification document",
            depends_on=[AgentRole.DESIGN],
        ),
        # Phase 3: Checker validates all outputs
        PipelineStep(
            agent_role=AgentRole.CHECKER,
            task="Validate all generated drawings, scripts, and documents",
            depends_on=[AgentRole.CAD, AgentRole.SKETCHUP, AgentRole.DOCUMENT],
        ),
    ]

    orchestrator.register_pipeline("teahouse_design", pipeline)

    # Step 3: Design parameters
    print("[3/5] Loading design parameters...")

    design_params = {
        "project_name": "枕水而茶，围坐闲谈 — 苏州平江路休闲型交流茶馆",
        "location": "苏州平江路历史街区",
        "building_type": "teahouse",
        "total_area_m2": 1200,
        "floors": 3,
        "floor_areas_m2": [400, 400, 400],
        "floor_heights_mm": [4200, 3800, 3800],
        "total_height_mm": 11200,
        "structural_system": "frame",
        "column_grid_mm": [8000, 8000],
        "wall_thickness_exterior_mm": 240,
        "wall_thickness_interior_mm": 120,
        "style": "traditional_suzhou",
        "materials": ["青砖", "木材", "青石", "玻璃", "竹子"],
        "rooms": [
            {"name": "门厅", "center": (4000, 2000), "area_m2": 32, "floor": 1},
            {"name": "大厅", "center": (12000, 6000), "area_m2": 96, "floor": 1},
            {"name": "包厢A", "center": (4000, 10000), "area_m2": 24, "floor": 1},
            {"name": "包厢B", "center": (16000, 10000), "area_m2": 24, "floor": 1},
            {"name": "备茶间", "center": (20000, 6000), "area_m2": 20, "floor": 1},
            {"name": "卫生间", "center": (20000, 2000), "area_m2": 16, "floor": 1},
            {"name": "二层大厅", "center": (12000, 6000), "area_m2": 80, "floor": 2},
            {"name": "包厢C-E", "center": (8000, 10000), "area_m2": 72, "floor": 2},
            {"name": "三层阁楼", "center": (10000, 6000), "area_m2": 60, "floor": 3},
            {"name": "露台", "center": (18000, 10000), "area_m2": 40, "floor": 3},
        ],
    }

    # Step 4: Execute the pipeline
    print("[4/5] Executing multi-agent pipeline...")
    print("      Agent chain: Design → CAD + SU + Doc (parallel) → Checker")

    result = orchestrator.run_pipeline(
        pipeline_name="teahouse_design",
        task=json.dumps(design_params, ensure_ascii=False),
        initial_context=design_params,
    )

    # Step 5: Report results
    print("\n[5/5] Pipeline complete!")
    print("-" * 60)
    print(f"  Success: {result.success}")
    print(f"  Steps completed: {result.completed_steps}/{result.total_steps}")
    print(f"  Artifacts generated: {len(result.total_artifacts)}")
    print()

    for step_result in result.steps:
        status = "[OK]" if step_result.success else "[FAIL]"
        print(f"  {status} {step_result.agent.value}:")
        if step_result.artifacts:
            for art in step_result.artifacts:
                print(f"       -> {art}")
        if step_result.error:
            print(f"       Error: {step_result.error}")
        print()

    print("=" * 60)
    print("  Generated Artifacts:")
    for art in result.total_artifacts:
        p = Path(art)
        if p.exists():
            size_kb = p.stat().st_size / 1024
            print(f"  [FILE] {p.name} ({size_kb:.1f} KB)")
    print("=" * 60)

    return result


if __name__ == "__main__":
    main()
