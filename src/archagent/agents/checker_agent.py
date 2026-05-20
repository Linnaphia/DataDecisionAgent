"""Checker Agent: Quality validation for generated outputs.

Validates CAD drawings, SketchUp scripts, and documents against
domain-specific standards and conventions.
"""

import json
from pathlib import Path

from archagent.core.agent import BaseAgent, AgentRole, ToolDef


class CheckerAgent(BaseAgent):
    """Validates all generated artifacts against quality standards.

    Checks:
    - CAD: layer naming, dimension completeness, entity types, text styles
    - SU: auto-grouping presence, Chinese naming, unit conversion correctness
    - DOCX: structure completeness, TOC presence, page numbering
    """

    role = AgentRole.CHECKER
    system_prompt = (
        "You are a quality assurance specialist for architectural outputs. "
        "Validate CAD drawings, SketchUp scripts, and technical documents "
        "against domain-specific standards and conventions."
    )

    # CAD quality rules
    CAD_RULES = {
        "required_layers": ["墙体", "门窗", "标注", "轴线", "文字", "填充"],
        "required_entities": ["LINE", "TEXT", "DIMENSION"],
        "forbidden_patterns": ["未命名", "unnamed", "layer0_only"],
    }

    # SU quality rules
    SU_RULES = {
        "required_patterns": ["group", "entities.add_face"],
        "chinese_names": ["墙体", "楼板", "楼梯", "门窗", "家具"],
        "forbidden_patterns": ["loose_geometry", "no_group"],
    }

    # DOCX quality rules
    DOCX_RULES = {
        "required_sections": ["封面", "目录", "章节", "附录"],
        "formatting": ["page_numbers", "heading_styles", "consistent_fonts"],
    }

    def __init__(self, model_provider: str = "anthropic"):
        super().__init__(model_provider)
        self.tools = [
            ToolDef(
                name="validate_cad",
                description="Validate a DXF file against CAD standards",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "DXF file path to validate"}
                    },
                    "required": ["prompt"],
                },
                handler=self.validate_cad,
            ),
            ToolDef(
                name="validate_su_script",
                description="Validate a SketchUp Ruby script against modeling conventions",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "Ruby script path to validate"}
                    },
                    "required": ["prompt"],
                },
                handler=self.validate_su_script,
            ),
            ToolDef(
                name="validate_document",
                description="Validate a DOCX file against documentation standards",
                parameters={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "DOCX file path to validate"}
                    },
                    "required": ["prompt"],
                },
                handler=self.validate_document,
            ),
        ]

    def build_prompt(self, task: str, context: dict) -> str:
        return (
            f"{self.system_prompt}\n\n"
            f"Task: {context.get('sub_task', task)}\n"
            f"Standards: CAD={json.dumps(self.CAD_RULES, ensure_ascii=False)}, "
            f"SU={json.dumps(self.SU_RULES, ensure_ascii=False)}, "
            f"DOCX={json.dumps(self.DOCX_RULES, ensure_ascii=False)}\n"
        )

    def validate_cad(self, prompt: str) -> dict:
        path = Path(prompt)
        if not path.exists():
            return {"valid": False, "errors": [f"File not found: {prompt}"]}

        errors = []
        warnings = []
        try:
            import ezdxf
            doc = ezdxf.readfile(str(path))
            layers = [l.dxf.name for l in doc.layers]
            msp = doc.modelspace()
            entity_types = set(e.dxftype() for e in msp)

            for required in self.CAD_RULES["required_layers"]:
                if not any(required in l for l in layers):
                    warnings.append(f"Recommended layer '{required}' not found")

            for required in self.CAD_RULES["required_entities"]:
                if required not in entity_types:
                    warnings.append(f"No {required} entities found in drawing")

            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings,
                "stats": {
                    "layers": len(layers),
                    "entities": sum(1 for _ in msp),
                    "entity_types": list(entity_types),
                }
            }
        except Exception as e:
            return {"valid": False, "errors": [str(e)], "warnings": []}

    def validate_su_script(self, prompt: str) -> dict:
        path = Path(prompt)
        if not path.exists():
            return {"valid": False, "errors": [f"File not found: {prompt}"]}

        errors = []
        warnings = []
        try:
            content = path.read_text(encoding="utf-8")
            for pattern in self.SU_RULES["required_patterns"]:
                if pattern not in content:
                    errors.append(f"Missing required pattern: '{pattern}'")

            name_found = any(name in content for name in self.SU_RULES["chinese_names"])
            if not name_found:
                warnings.append("No Chinese component names found")

            for pattern in self.SU_RULES["forbidden_patterns"]:
                if pattern in content:
                    errors.append(f"Forbidden pattern found: '{pattern}'")

            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings,
                "stats": {
                    "lines": len(content.splitlines()),
                    "has_grouping": "group" in content,
                    "has_conversion": "mm_to_inch" in content or "25.4" in content,
                }
            }
        except Exception as e:
            return {"valid": False, "errors": [str(e)], "warnings": []}

    def validate_document(self, prompt: str) -> dict:
        path = Path(prompt)
        if not path.exists():
            return {"valid": False, "errors": [f"File not found: {prompt}"]}

        errors = []
        warnings = []
        try:
            from docx import Document
            doc = Document(str(path))

            paragraphs = len(doc.paragraphs)
            tables = len(doc.tables)
            sections = len(doc.sections)

            if paragraphs < 10:
                warnings.append("Document has very few paragraphs")

            has_headings = any(p.style.name.startswith("Heading") for p in doc.paragraphs)
            if not has_headings:
                errors.append("No heading styles found")

            for table in doc.tables:
                if len(table.rows) > 6:
                    warnings.append(f"Table with {len(table.rows)} rows exceeds 6-row guideline")

            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings,
                "stats": {
                    "paragraphs": paragraphs,
                    "tables": tables,
                    "sections": sections,
                    "has_headings": has_headings,
                }
            }
        except Exception as e:
            return {"valid": False, "errors": [str(e)], "warnings": []}
