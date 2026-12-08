# 中枢技术资源扩收 · 2026-12-08

本批收录 159 个官方项目或一手资料入口，覆盖 9 个资源池独立分类。条目保留用途、分类、链接、验活等级和许可核对字段。[完整增量 JSON](harvest-20261208-ai-frontier-tech.json)

| 分类 | 条数 | 代表入口 |
| --- | ---: | --- |
| AI 推理与端侧部署 | 29 | [SGLang](https://github.com/sgl-project/sglang)、[ExecuTorch](https://github.com/pytorch/executorch)、[LMDeploy](https://github.com/InternLM/lmdeploy) |
| AI 智能体与互操作 | 13 | [MCP Registry](https://github.com/modelcontextprotocol/registry)、[A2A Protocol](https://github.com/a2aproject/A2A)、[Qwen-Agent](https://github.com/QwenLM/Qwen-Agent) |
| AI 文档与多模态 | 18 | [Docling](https://github.com/docling-project/docling)、[MinerU](https://github.com/opendatalab/MinerU)、[OmniDocBench](https://github.com/opendatalab/OmniDocBench) |
| AI 评测与可观测性 | 11 | [OpenTelemetry GenAI 语义约定](https://github.com/open-telemetry/semantic-conventions-genai)、[Ragas](https://github.com/vibrantlabsai/ragas)、[EvalScope](https://github.com/modelscope/evalscope) |
| 机器人与工业仿真 | 15 | [LeRobot](https://github.com/huggingface/lerobot)、[Isaac Lab](https://github.com/isaac-sim/IsaacLab)、[MoveIt 2](https://github.com/moveit/moveit2) |
| 空间计算与三维工程 | 15 | [OpenUSD](https://github.com/PixarAnimationStudios/OpenUSD)、[OpenDroneMap](https://github.com/OpenDroneMap/ODM)、[IFCOpenShell](https://github.com/IfcOpenShell/IfcOpenShell) |
| 芯片、嵌入式与开放硬件 | 21 | [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD)、[Zephyr](https://github.com/zephyrproject-rtos/zephyr)、[open62541](https://github.com/open62541/open62541) |
| 工程计算与数字孪生 | 13 | [OpenModelica](https://github.com/OpenModelica/OpenModelica)、[CadQuery](https://github.com/CadQuery/cadquery)、[FMI Standard](https://github.com/modelica/fmi-standard) |
| 数据基础设施与现代运行时 | 24 | [Apache DataFusion](https://github.com/apache/datafusion)、[OpenLineage](https://github.com/OpenLineage/OpenLineage)、[wgpu](https://github.com/gfx-rs/wgpu) |

## 对中枢的用处

- 官网客服与 HR 工作台可以先比较 Docling、MinerU 和 PaddleOCR 的文档解析，再用 Ragas 或 EvalScope 衡量检索问答质量。
- 中枢的工具接入可对照 MCP Registry 与 A2A Protocol。调用链排查可参考 OpenTelemetry 的 GenAI 语义约定。
- 现场测量、设备模型和工程资料可以研究 Open3D 的点云处理、IFCOpenShell 的建筑模型交换，以及 open62541 的工业设备接口。

## 核验记录

- 比对资源池 `main` 的 `b7189d93e96f` 提交，包括 `entries.json` 的 9,923 条、已入库的 178 条批次和收件箱的 223 条批次。批次记录与全量目录可能重叠。
- 170 个候选中移除 11 个重复项。比对规范化网址、明显的同名项目以及跳转后的最终网址。重复项包括 vLLM、Ollama、Microsoft Agent Framework、Google ADK Python、Letta、Mastra、OpenCompass、HELM、Langfuse、FreeCAD、OpenSCAD。
- 收录的 159 个网址均通过 HTTP HEAD 检查，最终返回 200，等级记为 A。本批只登记链接与用途。
- 代码、模型权重、训练数据和文档可能各有许可，商用字段统一标为「待核实」，具体条款以对应发布方为准。
