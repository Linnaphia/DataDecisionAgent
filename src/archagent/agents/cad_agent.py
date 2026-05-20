"""CAD Agent: DXF-based architectural drawing generation.

Produces floor plans, elevations, sections in DXF format using ezdxf.
Follows Chinese architectural drawing standards (GB/T 50104).
"""

from pathlib import Path

from archagent.core.agent import BaseAgent, AgentRole, ToolDef
from archagent.tools.dxf_tools import generate_floor_plan, generate_elevation, generate_section


class CADAgent(BaseAgent):
    """Generates CAD architectural drawings in DXF format.

    This agent produces professional construction drawings including:
    - Floor plans with dimension annotations, room labels, area calculations
    - Elevations with material hatch patterns, height markers
    - Sections with structural layer annotations
    - Column grids with axis labels
    - Door/window schedules

    Output conforms to GB/T 50104 architectural drawing standards with proper
    layer management, text styles, and dimension styles.
    """

    role = AgentRole.CAD
    system_prompt = (
        "You are a CAD drafting specialist. "
        "Generate professional DXF architectural drawings following GB/T 50104 standards. "
        "Use proper layers, lineweights, text styles, and dimension styles."
    )

    def __init__(self, model_provider: str = "anthropic", output_dir: str | Path = "./output"):
        super().__init__(model_provider)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.tools = [
            ToolDef(
                name="generate_floor_plan",
                description="Generate a DXF floor plan from design parameters",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "Design parameters as JSON string"}
                    },
                    "required": ["prompt"],
                },
                handler=self._generate_floor_plan,
            ),
            ToolDef(
                name="generate_elevation",
                description="Generate a DXF building elevation drawing",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "Design parameters as JSON string"}
                    },
                    "required": ["prompt"],
                },
                handler=self._generate_elevation,
            ),
            ToolDef(
                name="generate_section",
                description="Generate a DXF building section drawing",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "Design parameters as JSON string"}
                    },
                    "required": ["prompt"],
                },
                handler=self._generate_section,
            ),
        ]

    def build_prompt(self, task: str, context: dict) -> str:
        design_output = context.get("upstream_design", {})
        return (
            f"{self.system_prompt}\n\n"
            f"Task: {context.get('sub_task', task)}\n"
            f"Design Parameters: {design_output}\n"
        )

    def _generate_floor_plan(self, prompt: str) -> dict:
        filepath = self.output_dir / "floor_plan.dxf"
        generate_floor_plan(str(filepath), self._parse_params(prompt))
        return {"file_path": str(filepath), "type": "floor_plan", "format": "DXF"}

    def _generate_elevation(self, prompt: str) -> dict:
        filepath = self.output_dir / "elevation.dxf"
        generate_elevation(str(filepath), self._parse_params(prompt))
        return {"file_path": str(filepath), "type": "elevation", "format": "DXF"}

    def _generate_section(self, prompt: str) -> dict:
        filepath = self.output_dir / "section.dxf"
        generate_section(str(filepath), self._parse_params(prompt))
        return {"file_path": str(filepath), "type": "section", "format": "DXF"}

    @staticmethod
    def _parse_params(prompt: str) -> dict:
        """Parse design parameters from prompt string."""
        import json
        try:
            return json.loads(prompt)
        except json.JSONDecodeError:
            return {"prompt": prompt}
