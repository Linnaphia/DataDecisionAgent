"""Document Agent: Technical document generation with python-docx.

Generates professional DOCX documents with:
- Cover page, auto-generated table of contents with page numbers
- Structured chapters with heading hierarchy
- Tables, images, appendices
- GOTOBUTTON cross-reference links for internal navigation
"""

from pathlib import Path

from archagent.core.agent import BaseAgent, AgentRole, ToolDef
from archagent.tools.docx_tools import generate_technical_document


class DocumentAgent(BaseAgent):
    """Generates structured technical documents in DOCX format.

    Produces professional documents including:
    - Architectural design specifications
    - Technical manuals with step-by-step procedures
    - Knowledge compendiums with cross-references
    - Project reports with tables, appendices, and page numbering

    Document standards:
    - Cover → TOC (with hyperlinks) → Chapters → Appendices → Page numbers
    - Tables ≤ 6 rows for readability
    - Images kept with contextual text (keep_with_next)
    - GOTOBUTTON field codes for internal cross-reference navigation
    """

    role = AgentRole.DOCUMENT
    system_prompt = (
        "You are a technical documentation specialist. "
        "Generate professional DOCX documents with proper structure, "
        "table of contents, cross-references, and consistent formatting."
    )

    def __init__(self, model_provider: str = "anthropic", output_dir: str | Path = "./output"):
        super().__init__(model_provider)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.tools = [
            ToolDef(
                name="generate_document",
                description="Generate a structured DOCX document from content specification",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "Document specification as JSON with title, chapters, content"}
                    },
                    "required": ["prompt"],
                },
                handler=self._generate_document,
            ),
        ]

    def build_prompt(self, task: str, context: dict) -> str:
        return (
            f"{self.system_prompt}\n\n"
            f"Task: {context.get('sub_task', task)}\n"
            f"Context: {context.get('task', '')}\n"
        )

    def _generate_document(self, prompt: str) -> dict:
        filepath = self.output_dir / "document.docx"
        generate_technical_document(str(filepath), self._parse_params(prompt))
        return {"file_path": str(filepath), "type": "document", "format": "DOCX"}

    @staticmethod
    def _parse_params(prompt: str) -> dict:
        import json
        try:
            return json.loads(prompt)
        except json.JSONDecodeError:
            return {"prompt": prompt}
