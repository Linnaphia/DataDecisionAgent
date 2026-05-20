# ArchAgent — AI Agent驱动的建筑设计与文档自动生成系统

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**ArchAgent** 是一个基于多Agent协作架构的AI驱动设计与文档生成系统。它将复杂的建筑/室内设计任务拆解为多个专业子任务，由不同领域的专业Agent并行协作完成，实现从自然语言需求到可交付图纸/文档的全自动化流程。

---

## 1. 项目解决的核心痛点

### 痛点一：专业设计工作流存在大量重复劳动

建筑设计从概念到交付的完整链路中，设计师需要反复进行：
- **需求→空间规划**：手动将文字需求转化为平面布局
- **空间规划→图纸**：逐张绘制平面图、立面图、剖面图（DXF/DWG）
- **图纸→三维模型**：在SketchUp等软件中手工建模
- **设计→文档**：撰写设计说明、技术文档、计算书

每个环节都需要人工参与，且格式转换（二维↔三维、图纸↔文档）耗费大量时间。一个中型茶馆项目的完整设计文档通常需要2-3周。

### 痛点二：单一AI模型无法处理复杂的长链专业任务

传统AI辅助设计工具存在根本性局限：
- **单步推理**：一次LLM调用只能处理一个简单任务，无法完成需求→图纸的长链推理
- **无领域知识**：缺乏对建筑规范、材料标准、空间规划的深度理解
- **无法多格式输出**：不能同时生成DXF图纸、Ruby建模脚本、DOCX文档
- **无质量检查**：生成即结束，缺少专业规范验证环节

### 痛点三：知识密集型文档编写门槛高

生存手册、技术规范、设计说明等知识密集型文档需要：
- 跨领域知识整合（医学+户外+建筑+心理学...）
- 结构化组织（章节目录、表格、附录）
- 专业格式化（封面、页码、交叉引用、图文同页）
- 人工编写一本完整的生存手册需要100+小时

### ArchAgent 的解决方案

```
传统流程（人工，2-3周）:
  需求 → [设计师] → 平面图 → [设计师] → 立面图 → [设计师] → 剖面图
       → [建模师] → SU模型 → [文案] → 设计说明
       → [审核] → 修改 → 交付

ArchAgent流程（自动化，分钟级）:
  需求 → DesignAgent → CADAgent ──→ CheckerAgent
                      → SUAgent   ──→ CheckerAgent  → 合成交付
                      → DocAgent  ──→ CheckerAgent
```

---

## 2. 核心逻辑流

### 架构总览

```
┌─────────────────────────────────────────────────────┐
│                  AgentOrchestrator                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │ 任务分解  │→│ 依赖排序  │→│ 并行调度  │          │
│  └──────────┘  └──────────┘  └──────────┘          │
│                         │                            │
│         ┌───────────────┼───────────────┐           │
│         ▼               ▼               ▼           │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐      │
│  │ DesignAgent│ │ Context    │ │  Context   │      │
│  │ (需求分析)  │ │ Propagation│ │  Merging   │      │
│  └────────────┘ └────────────┘ └────────────┘      │
│         │                                           │
│    ┌────┼────┬────────────┐                         │
│    ▼    ▼    ▼            ▼                         │
│  ┌────┐┌────┐┌────┐   ┌────┐                       │
│  │CAD ││ SU ││Doc │   │... │  (并行执行)             │
│  │Agent││Agent││Agent│  │    │                       │
│  └────┘└────┘└────┘   └────┘                       │
│    │     │     │         │                          │
│    └────┼────┴─────────┘                           │
│         ▼                                           │
│  ┌────────────┐                                    │
│  │CheckerAgent│  (质量验证)                          │
│  └────────────┘                                    │
│         │                                           │
│         ▼                                           │
│  ┌────────────┐                                    │
│  │ 迭代修正    │  (验证失败时重试)                     │
│  └────────────┘                                    │
└─────────────────────────────────────────────────────┘
```

### 长链推理机制

ArchAgent实现了7阶段长链推理流水线：

```
阶段0: 任务分解 (Orchestrator)
  ├─ 解析复杂任务，识别子任务边界
  ├─ 匹配Agent专业领域
  └─ 生成依赖图 (DAG)

阶段1: 上下文准备 (Context Propagation)
  ├─ 上游Agent输出 → 下游Agent输入
  ├─ 结构化上下文合并（避免信息丢失）
  └─ 领域知识注入（建筑规范/材料标准）

阶段2: 并行执行 (Agent Execution)
  ├─ 无依赖关系的Agent并行运行
  ├─ 每个Agent独立调用专业工具
  └─ 工具链: ezdxf → python-docx → PIL → httpx

阶段3: 工具调用 (Tool Invocation)
  ├─ CADAgent: generate_floor_plan / generate_elevation / generate_section
  ├─ SUAgent: generate_building_model / generate_furniture_layout
  ├─ DocAgent: generate_technical_document
  └─ 每个工具返回结构化结果 + 文件路径

阶段4: 结果收集 (Result Aggregation)
  ├─ 收集所有Agent的输出产物
  ├─ 跟踪artifact文件路径
  └─ 记录执行状态（成功/失败/错误信息）

阶段5: 质量验证 (CheckerAgent)
  ├─ DXF: 图层规范/实体完整性/文本样式
  ├─ SU脚本: 自动成组/中文命名/单位转换
  ├─ DOCX: 结构完整性/标题层级/页码
  └─ 返回通过/警告/错误列表

阶段6: 迭代修正 (Iterative Refinement)
  ├─ 验证失败 → 错误信息注入上下文
  ├─ 重新执行失败的Agent
  └─ 循环至通过或达到最大重试次数
```

### 多Agent协作模式

| Agent | 角色 | 专业工具 | 输出产物 |
|-------|------|---------|---------|
| **DesignAgent** | 需求分析与空间规划 | analyze_requirements, query_standards | 设计参数JSON |
| **CADAgent** | DXF建筑施工图生成 | generate_floor_plan, generate_elevation, generate_section | .dxf 图纸文件 |
| **SketchUpAgent** | 三维建模脚本生成 | generate_building_model, generate_furniture_layout | .rb Ruby脚本 |
| **DocumentAgent** | 技术文档自动生成 | generate_technical_document | .docx 文档 |
| **CheckerAgent** | 规范符合性验证 | validate_cad, validate_su_script, validate_document | 验证报告JSON |

### 协作模式示例

```python
# 定义茶馆设计流水线
pipeline = [
    # 阶段1: 设计Agent分析需求
    PipelineStep(AgentRole.DESIGN, "Analyze tea house requirements"),

    # 阶段2: 三个专业Agent并行生成（依赖DESIGN完成）
    PipelineStep(AgentRole.CAD, "Generate DXF drawings",
                 depends_on=[AgentRole.DESIGN]),
    PipelineStep(AgentRole.SKETCHUP, "Generate SU model script",
                 depends_on=[AgentRole.DESIGN]),
    PipelineStep(AgentRole.DOCUMENT, "Generate design specification",
                 depends_on=[AgentRole.DESIGN]),

    # 阶段3: 检查Agent统一验证（依赖所有生成Agent完成）
    PipelineStep(AgentRole.CHECKER, "Validate all outputs",
                 depends_on=[AgentRole.CAD, AgentRole.SKETCHUP, AgentRole.DOCUMENT]),
]
```

---

## 3. 实际产出成果

### 已完成项目

| 项目 | 描述 | 产出 | Token消耗 |
|------|------|------|-----------|
| 茶馆毕业设计 | 3层1200㎡苏州平江路茶馆 | DXF图纸 + SU脚本 + 论文DOCX(240段/11表/21参考文献) | ~500K tokens |
| 生存手册指南 | 独立生存知识手册系统 | 3本完整DOCX(药物/食物/装备)，含目录跳转+页码+附录 | ~300K tokens |
| CAD规范分析 | 4份参考CAD图纸深度解析 | 图层/实体/标注/填充规范提取 + 生成脚本 | ~100K tokens |
| SU模型库建设 | SketchUp模型与贴图库 | 多类别家具组件 + 材质库 + 调用脚本 | ~200K tokens |

### 生成产物示例

**平面图 (DXF)**：包含轴网、墙体、门窗、尺寸标注、房间名称及面积、楼梯、图框标题栏，符合GB/T 50104标准。

**立面图 (DXF)**：含楼层线、标高标注、窗户排列、材质填充、地面线，3层建筑总高标注。

**剖面图 (DXF)**：含基础垫层、框架柱、楼板、屋顶结构层、楼层名称标注。

**SU建模脚本 (.rb)**：在SketchUp中执行即生成3D模型，自动成组，中文命名（墙体/楼板/柱子/门/窗洞/楼梯/家具），毫米→英寸自动转换。

**技术文档 (.docx)**：封面→目录→章节→表格→附录→页码，黑体标题+仿宋正文，符合学术/技术文档规范。

---

## 4. 技术亮点

### 4.1 领域知识注入
每个Agent在初始化时加载结构化领域知识：
- **建筑规范**：GB/T 50104图层标准、无障碍设计规范、消防疏散要求、茶馆专用参数
- **家具尺寸库**：10类标准家具（茶桌/椅子/沙发/柜子/床/书桌等）的mm级尺寸
- **材质色板**：8类常用材料的名称、RGB值、使用场景（木材/石材/青砖/白墙/竹材/玻璃/金属）
- **生存知识库**：10大领域（药物/食物/装备/庇护所/急救/导航/自卫/心理/灾害/特殊环境）

### 4.2 依赖感知并行调度
Orchestrator自动构建任务DAG（有向无环图）：
- 分析PipelineStep之间的依赖关系
- 无依赖的Agent并发执行（理论加速比 = Agent并行数）
- 上游输出自动作为下游的上下文注入

### 4.3 闭环质量验证
CheckerAgent不是摆设——验证失败会触发自动修正：
```
CADAgent生成 → CheckerAgent验证 → 图层缺失? → CADAgent重试(带错误上下文)
                                  → 通过 ✓ → 进入合成阶段
```

### 4.4 工具抽象层
所有外部工具（ezdxf、python-docx、PIL）封装为标准ToolDef接口：
```python
ToolDef(
    name="generate_floor_plan",
    description="Generate a DXF floor plan from design parameters",
    parameters={"type": "object", "properties": {...}, "required": ["prompt"]},
    handler=self._generate_floor_plan,
)
```
这意味着可以无缝接入任何LLM的function calling机制（Anthropic Tool Use / OpenAI Function Calling）。

---

## 5. 快速开始

### 安装

```bash
pip install -r requirements.txt
```

或：

```bash
pip install archagent/
```

### 运行茶馆设计示例

```bash
python examples/teahouse_design.py
```

输出：
```
outputs/teahouse/
├── floor_plan.dxf        # 一层平面图
├── elevation.dxf         # 建筑立面图
├── section.dxf           # 建筑剖面图
├── building_model.rb     # SketchUp建模脚本
├── furniture_layout.rb   # 家具布局脚本
└── document.docx         # 建筑设计说明文档
```

### 运行生存手册生成示例

```bash
python examples/survival_manual.py
```

输出：
```
outputs/survival_manuals/
├── medicine_survival_manual.docx
├── food_water_survival_manual.docx
├── equipment_survival_manual.docx
└── example_floor_plan.dxf
```

---

## 6. 项目结构

```
ArchAgent/
├── README.md
├── LICENSE
├── pyproject.toml
├── requirements.txt
├── src/archagent/
│   ├── __init__.py
│   ├── core/
│   │   ├── agent.py              # BaseAgent, ToolDef, AgentMessage
│   │   └── orchestrator.py       # AgentOrchestrator, PipelineStep
│   ├── agents/
│   │   ├── design_agent.py       # 需求分析与空间规划
│   │   ├── cad_agent.py          # DXF图纸生成
│   │   ├── su_agent.py           # SketchUp脚本生成
│   │   ├── doc_agent.py          # DOCX文档生成
│   │   └── checker_agent.py      # 质量验证
│   ├── tools/
│   │   ├── dxf_tools.py          # ezdxf图纸生成工具
│   │   ├── su_tools.py           # Ruby建模脚本生成
│   │   └── docx_tools.py         # python-docx文档生成
│   └── knowledge/
│       ├── architectural.py      # 建筑规范/家具尺寸/材质色板
│       └── survival.py           # 生存知识库(10大领域)
├── examples/
│   ├── teahouse_design.py        # 茶馆设计完整流水线
│   └── survival_manual.py        # 生存手册生成
└── tests/
    └── test_orchestrator.py
```

---

## 7. 扩展方向

- **LLM集成**：当前Agent输出为模板化生成，下一步接入Anthropic Claude API / OpenAI API实现真正的LLM驱动推理
- **ComfyUI渲染桥接**：已有SU截图→ComfyUI SDXL→室内效果图的完整渲染管线
- **实时协作**：多Agent之间的流式通信与中间结果可视化
- **更多专业领域**：结构计算、MEP（暖通电气给排水）、景观设计

---

## License

MIT © 2026 Filinna
