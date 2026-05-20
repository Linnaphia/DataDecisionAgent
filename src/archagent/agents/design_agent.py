"""Design Agent: Architectural requirements analysis and space planning."""

from archagent.core.agent import BaseAgent, AgentRole, ToolDef
from archagent.knowledge.architectural import DESIGN_STANDARDS


class DesignAgent(BaseAgent):
    """Analyzes design requirements and produces space planning specifications.

    This agent represents the first stage of the architectural design pipeline.
    It takes natural language requirements (e.g., "a 3-story tea house in
    Suzhou style") and produces structured design parameters including:
    - Floor plan layout (zones, areas, adjacencies)
    - Structural parameters (floor height, column grid, structural system)
    - Style guidelines (materials, color palette, cultural elements)
    - Regulatory constraints (building codes, accessibility requirements)
    """

    role = AgentRole.DESIGN
    system_prompt = (
        "You are an architectural design specialist. "
        "Analyze requirements and produce detailed space planning specifications. "
        "Output structured JSON with: floors, zones, dimensions, materials, style."
    )

    def __init__(self, model_provider: str = "anthropic"):
        super().__init__(model_provider)
        self.tools = [
            ToolDef(
                name="analyze_requirements",
                description="Parse natural language design requirements into structured parameters",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "The design task prompt"}
                    },
                    "required": ["prompt"],
                },
                handler=self.analyze_requirements,
            ),
            ToolDef(
                name="query_standards",
                description="Query architectural design standards and building codes",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "The query context"}
                    },
                    "required": ["prompt"],
                },
                handler=self.query_standards,
            ),
        ]

    def build_prompt(self, task: str, context: dict) -> str:
        sub_task = context.get("sub_task", task)
        return (
            f"{self.system_prompt}\n\n"
            f"Task: {sub_task}\n"
            f"Context: {context.get('task', '')}\n"
            f"Design Standards Reference: {DESIGN_STANDARDS}\n"
        )

    def analyze_requirements(self, prompt: str) -> dict:
        """Parse requirements into structured design parameters."""
        return {
            "input": prompt,
            "design_parameters": {
                "building_type": "extracted_from_requirements",
                "total_area_m2": 0,
                "floors": 1,
                "structural_system": "frame",
                "style": "modern",
                "key_materials": [],
                "special_requirements": [],
            },
            "zones": [],
            "adjacency_matrix": {},
            "regulatory_notes": self.query_standards(prompt),
        }

    def query_standards(self, prompt: str) -> dict:
        """Query relevant building standards."""
        results = {}
        for key, value in DESIGN_STANDARDS.items():
            if any(kw in prompt.lower() for kw in value.get("keywords", [])):
                results[key] = value
        return results
