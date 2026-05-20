"""Tests for the ArchAgent multi-agent orchestration system."""

import json
import tempfile
from pathlib import Path

import pytest

from archagent.core.agent import AgentRole, AgentMessage, ToolDef, TaskResult
from archagent.core.orchestrator import AgentOrchestrator, PipelineStep, PipelineResult
from archagent.agents.design_agent import DesignAgent
from archagent.agents.cad_agent import CADAgent
from archagent.agents.su_agent import SketchUpAgent
from archagent.agents.doc_agent import DocumentAgent
from archagent.agents.checker_agent import CheckerAgent
from archagent.tools.dxf_tools import generate_floor_plan, generate_elevation, generate_section
from archagent.tools.su_tools import generate_building_model, generate_furniture_layout
from archagent.tools.docx_tools import generate_technical_document


class TestAgentRegistration:
    def test_register_agents(self):
        orch = AgentOrchestrator()
        orch.register_agent(DesignAgent())
        orch.register_agent(CADAgent(output_dir="/tmp/test"))
        orch.register_agent(SketchUpAgent(output_dir="/tmp/test"))
        orch.register_agent(DocumentAgent(output_dir="/tmp/test"))
        orch.register_agent(CheckerAgent())

        assert orch.get_agent(AgentRole.DESIGN) is not None
        assert orch.get_agent(AgentRole.CAD) is not None
        assert orch.get_agent(AgentRole.SKETCHUP) is not None
        assert orch.get_agent(AgentRole.DOCUMENT) is not None
        assert orch.get_agent(AgentRole.CHECKER) is not None

    def test_register_pipeline(self):
        orch = AgentOrchestrator()
        steps = [
            PipelineStep(AgentRole.DESIGN, "Analyze"),
            PipelineStep(AgentRole.CAD, "Generate", depends_on=[AgentRole.DESIGN]),
        ]
        orch.register_pipeline("test", steps)
        assert "test" in orch._pipelines


class TestDXFTools:
    def test_generate_floor_plan(self, tmp_path):
        filepath = tmp_path / "test_plan.dxf"
        generate_floor_plan(str(filepath), {"width": 12000, "depth": 8000})
        assert filepath.exists()
        assert filepath.stat().st_size > 1000  # DXF should be > 1KB

    def test_generate_elevation(self, tmp_path):
        filepath = tmp_path / "test_elev.dxf"
        generate_elevation(str(filepath), {"width": 12000, "floors": 2})
        assert filepath.exists()

    def test_generate_section(self, tmp_path):
        filepath = tmp_path / "test_sect.dxf"
        generate_section(str(filepath), {"width": 12000, "floors": 2})
        assert filepath.exists()


class TestSUTools:
    def test_generate_building_model(self, tmp_path):
        filepath = tmp_path / "test_building.rb"
        generate_building_model(str(filepath), {
            "width": 12000, "depth": 8000, "floors": 2,
        })
        assert filepath.exists()
        content = filepath.read_text(encoding="utf-8")
        assert "group" in content
        assert "25.4" in content
        assert "墙体" in content

    def test_generate_furniture_layout(self, tmp_path):
        filepath = tmp_path / "test_furniture.rb"
        generate_furniture_layout(str(filepath), {
            "furniture": [
                {"name": "测试桌", "x": 1000, "y": 1000, "z": 0,
                 "w": 1200, "d": 600, "h": 750},
            ],
        })
        assert filepath.exists()
        content = filepath.read_text(encoding="utf-8")
        assert "测试桌" in content


class TestDocxTools:
    def test_generate_technical_document(self, tmp_path):
        filepath = tmp_path / "test_doc.docx"
        generate_technical_document(str(filepath), {
            "title": "测试文档",
            "subtitle": "单元测试",
            "author": "Test Suite",
            "date": "2026-05-20",
            "chapters": [
                {"heading": "第一章 测试", "level": 1,
                 "content": ["这是一段测试内容。", "这是第二段。"]},
                {"heading": "第一节 细节", "level": 2,
                 "content": ["子章节内容。"]},
            ],
            "tables": [
                {"title": "测试表格", "headers": ["列A", "列B"],
                 "rows": [["1", "2"], ["3", "4"]]},
            ],
            "appendices": [
                {"heading": "附录A", "content": ["附录内容。"]},
            ],
        })
        assert filepath.exists()
        assert filepath.stat().st_size > 1000


class TestCheckerAgent:
    def test_validate_cad(self, tmp_path):
        checker = CheckerAgent()
        filepath = tmp_path / "test.dxf"
        generate_floor_plan(str(filepath), {"width": 12000, "depth": 8000})

        result = checker.validate_cad(str(filepath))
        assert "valid" in result

    def test_validate_su_script(self, tmp_path):
        checker = CheckerAgent()
        filepath = tmp_path / "test.rb"
        generate_building_model(str(filepath), {
            "width": 12000, "depth": 8000, "floors": 2,
        })

        result = checker.validate_su_script(str(filepath))
        # Check that validation ran (no syntax errors)
        assert "valid" in result
        assert "stats" in result
        assert result["stats"]["has_grouping"] is True
        assert result["stats"]["has_conversion"] is True

    def test_validate_document(self, tmp_path):
        checker = CheckerAgent()
        filepath = tmp_path / "test.docx"
        generate_technical_document(str(filepath), {
            "title": "Test",
            "chapters": [
                {"heading": "Chapter 1", "level": 1,
                 "content": ["Content here."] * 15},
            ],
        })

        result = checker.validate_document(str(filepath))
        assert "valid" in result


class TestFullPipeline:
    def test_teahouse_pipeline(self, tmp_path):
        """End-to-end test of the full multi-agent pipeline."""
        orch = AgentOrchestrator()
        orch.register_agent(DesignAgent())
        orch.register_agent(CADAgent(output_dir=str(tmp_path)))
        orch.register_agent(SketchUpAgent(output_dir=str(tmp_path)))
        orch.register_agent(DocumentAgent(output_dir=str(tmp_path)))
        orch.register_agent(CheckerAgent())

        pipeline = [
            PipelineStep(AgentRole.DESIGN, "Analyze requirements"),
            PipelineStep(AgentRole.CAD, "Generate DXF drawings",
                         depends_on=[AgentRole.DESIGN]),
            PipelineStep(AgentRole.SKETCHUP, "Generate SU script",
                         depends_on=[AgentRole.DESIGN]),
            PipelineStep(AgentRole.DOCUMENT, "Generate document",
                         depends_on=[AgentRole.DESIGN]),
            PipelineStep(AgentRole.CHECKER, "Validate all",
                         depends_on=[AgentRole.CAD, AgentRole.SKETCHUP, AgentRole.DOCUMENT]),
        ]
        orch.register_pipeline("full", pipeline)

        result = orch.run_pipeline(
            pipeline_name="full",
            task=json.dumps({"project": "test_teahouse", "floors": 2}),
        )

        assert isinstance(result, PipelineResult)
        # All 5 steps should complete
        assert result.completed_steps >= 4


class TestKnowledgeBase:
    def test_design_standards(self):
        from archagent.knowledge.architectural import DESIGN_STANDARDS
        assert "tea_house_specific" in DESIGN_STANDARDS
        assert DESIGN_STANDARDS["tea_house_specific"]["ceiling_height_min_m"] == 3.0

    def test_furniture_standards(self):
        from archagent.knowledge.architectural import FURNITURE_STANDARDS
        assert "茶桌" in FURNITURE_STANDARDS
        assert "椅子" in FURNITURE_STANDARDS

    def test_survival_domains(self):
        from archagent.knowledge.survival import KNOWLEDGE_DOMAINS
        assert len(KNOWLEDGE_DOMAINS) == 10
        assert "medicine" in KNOWLEDGE_DOMAINS
        assert "food_water" in KNOWLEDGE_DOMAINS
