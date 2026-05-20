"""SketchUp Agent: Ruby script generation for 3D modeling.

Generates SketchUp Ruby (.rb) scripts that create 3D architectural models
following SU modeling conventions: auto-grouping, metric-to-inch conversion,
Chinese naming standards.
"""

from pathlib import Path

from archagent.core.agent import BaseAgent, AgentRole, ToolDef
from archagent.tools.su_tools import generate_building_model, generate_furniture_layout


class SketchUpAgent(BaseAgent):
    """Generates SketchUp Ruby scripts for 3D architectural modeling.

    Produces .rb scripts that, when executed in SketchUp, automatically create:
    - Building structure (walls, slabs, stairs, doors, windows)
    - Interior furniture layout with proper dimensions
    - Auto-grouping with Chinese naming conventions
    - Unit conversion (mm → inches) for SketchUp compatibility

    Follows SU modeling standards:
    - Every geometry auto-grouped on creation
    - Chinese naming: 墙体, 楼板, 楼梯, etc.
    - Millimeter to inch conversion: value / 25.4
    """

    role = AgentRole.SKETCHUP
    system_prompt = (
        "You are a SketchUp 3D modeling specialist. "
        "Generate Ruby scripts that create architectural models with auto-grouping. "
        "Follow SU conventions: Chinese naming, mm→inch conversion, component usage."
    )

    def __init__(self, model_provider: str = "anthropic", output_dir: str | Path = "./output"):
        super().__init__(model_provider)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.tools = [
            ToolDef(
                name="generate_building_structure",
                description="Generate SketchUp Ruby script for building structure (walls, floors, roof)",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "Building design parameters as JSON"}
                    },
                    "required": ["prompt"],
                },
                handler=self._generate_building,
            ),
            ToolDef(
                name="generate_furniture",
                description="Generate SketchUp Ruby script for interior furniture layout",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "Furniture layout parameters as JSON"}
                    },
                    "required": ["prompt"],
                },
                handler=self._generate_furniture,
            ),
        ]

    def build_prompt(self, task: str, context: dict) -> str:
        design_output = context.get("upstream_design", {})
        return (
            f"{self.system_prompt}\n\n"
            f"Task: {context.get('sub_task', task)}\n"
            f"Design Parameters: {design_output}\n"
        )

    def _generate_building(self, prompt: str) -> dict:
        filepath = self.output_dir / "building_model.rb"
        generate_building_model(str(filepath), self._parse_params(prompt))
        return {"file_path": str(filepath), "type": "sketchup_building", "format": "Ruby"}

    def _generate_furniture(self, prompt: str) -> dict:
        filepath = self.output_dir / "furniture_layout.rb"
        generate_furniture_layout(str(filepath), self._parse_params(prompt))
        return {"file_path": str(filepath), "type": "sketchup_furniture", "format": "Ruby"}

    @staticmethod
    def _parse_params(prompt: str) -> dict:
        import json
        try:
            return json.loads(prompt)
        except json.JSONDecodeError:
            return {"prompt": prompt}
