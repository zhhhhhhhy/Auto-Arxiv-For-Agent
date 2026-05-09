# CCF A 已发表/新匹配智能体论文日报 · 2026-05-09

> 采集时间：2026-05-09 03:13 UTC  
> 今日新发表或新匹配 CCF A 论文：**25** 篇
> S/A 展开具体思路与评估意见；B/C/待评分只做简要归档

## 目录

- 推荐精读（S/A 级）：6 篇
- 可以略读（B 级）：5 篇
- 仅归档（C 级）：14 篇
- 待评分：0 篇

## 推荐精读（S/A 级）

### ICAM-Trans: Implicit-Context-Aware Multi-Agent Framework for Function-Level Code Translation

- **论文ID**: doi:10.1145/3810952
- **方向**: `multi_agent_systems`
- **期刊**: ACM Transactions on Software Engineering and Methodology（TOSEM，CCF A）
- **发表日期**: 2026-04-21
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3810952
- **作者**: Ruolin Chen、Jiexin Wang、Liuwen Cao
- **论文页面**: https://doi.org/10.1145/3810952
- **PDF**: 暂无
- **质量评级**: S（91.0/100）
- **推荐动作**: 优先精读
- **本地总结**: data/multi_agent_systems/icam_trans_implicit_context_aware_multi_agent_framework_for_function_lev/summary.md
- **质量评审**: data/multi_agent_systems/icam_trans_implicit_context_aware_multi_agent_framework_for_function_lev/review.md

**研究问题**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。

**关键难点**

难点在于多个智能体之间的协作、通信、角色分工和冲突处理，系统还需要控制协作成本和错误传播。

**核心思路**

论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

**方法路径**

论文的解决方式可概括为：先明确智能体任务或环境约束，再设计相应的模型、系统、数据、工具或评测流程，最后通过实验或案例验证其效果。当前可识别的实现线索包括：构建或使用评测基准来衡量智能体能力；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制。

**摘要线索**

- 核心方法：To address these issues, we introduce FuncTransEval, an enhanced multilingual benchmark.
- 任务场景：With the rapid advancement of large language models (LLMs), code translation has become a critical yet challenging task in software engineering.
- 实验验证：Existing evaluations of this task remain unreliable due to two key limitations: the absence of specialized function-level code translation benchmarks and flawed evaluation pipelines.

**评估意见（仅 S/A）**

- 推荐动作：优先精读
- 推荐理由：已归入 multi_agent_systems 方向；命中较具体的智能体方向关键词；标题/摘要中多处出现智能体任务或系统信号
- 主要顾虑：暂无

### AgencyTree: Automated Multimedia Workflow Generation with Robust Planning via an Abstract Capability Tree

- **论文ID**: doi:10.1145/3812545
- **方向**: `multi_agent_systems`
- **期刊**: ACM Transactions on Software Engineering and Methodology（TOSEM，CCF A）
- **发表日期**: 2026-05-05
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3812545
- **作者**: Wei Liu、Bowen Luo、X H Chen
- **论文页面**: https://doi.org/10.1145/3812545
- **PDF**: 暂无
- **质量评级**: A（83.5/100）
- **推荐动作**: 推荐阅读
- **本地总结**: data/multi_agent_systems/agencytree_automated_multimedia_workflow_generation_with_robust_planning/summary.md
- **质量评审**: data/multi_agent_systems/agencytree_automated_multimedia_workflow_generation_with_robust_planning/review.md

**研究问题**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。

**关键难点**

难点在于多个智能体之间的协作、通信、角色分工和冲突处理，系统还需要控制协作成本和错误传播。

**核心思路**

论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

**方法路径**

论文的解决方式可概括为：先明确智能体任务或环境约束，再设计相应的模型、系统、数据、工具或评测流程，最后通过实验或案例验证其效果。当前可识别的实现线索包括：构建或使用评测基准来衡量智能体能力；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制。

**摘要线索**

- 核心方法：Existing large language model (LLM)-based automation methods suffer from planning brittleness: they often produce infeasible plans due to an unstructured understanding of model capabilities, and their tightly-coupled architectures are vulnerable to rapid changes in the underlying model ecosystem.
- 任务场景：Despite the rapid progress in Generative AI, building applications that fulfill complex demands still requires the manual orchestration of multiple AI models into workflows, which is time-consuming and error prone.
- 实验验证：Evaluated on a comprehensive benchmark, AgencyTree achieves significantly higher task success and output quality than state-of-the-art baselines.

**评估意见（仅 S/A）**

- 推荐动作：推荐阅读
- 推荐理由：已归入 multi_agent_systems 方向；命中较具体的智能体方向关键词；标题/摘要中多处出现智能体任务或系统信号
- 主要顾虑：暂未看到明显代码、数据或实现细节信号

### Hallucination to Consensus: Multi-Agent LLMs for End-to-End JUnit Test Generation

- **论文ID**: doi:10.1145/3803418
- **方向**: `multi_agent_systems`
- **期刊**: ACM Transactions on Software Engineering and Methodology（TOSEM，CCF A）
- **发表日期**: 2026-03-25
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3803418
- **作者**: Qinghua Xu、Guancheng Wang、Lionel Briand
- **论文页面**: https://doi.org/10.1145/3803418
- **PDF**: https://arxiv.org/pdf/2506.02943
- **质量评级**: A（82.8/100）
- **推荐动作**: 推荐阅读
- **本地总结**: data/multi_agent_systems/hallucination_to_consensus_multi_agent_llms_for_end_to_end_junit_test_ge/summary.md
- **质量评审**: data/multi_agent_systems/hallucination_to_consensus_multi_agent_llms_for_end_to_end_junit_test_ge/review.md

**研究问题**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。

**关键难点**

难点在于多个智能体之间的协作、通信、角色分工和冲突处理，系统还需要控制协作成本和错误传播。

**核心思路**

论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

**方法路径**

论文的解决方式可概括为：先明确智能体任务或环境约束，再设计相应的模型、系统、数据、工具或评测流程，最后通过实验或案例验证其效果。当前可识别的实现线索包括：构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法。

**摘要线索**

- 核心方法：However, writing unit tests manually is labor-intensive, especially for strongly typed languages like Java, motivating the need for automated approaches.
- 任务场景：However, existing LLM-based methods often require LLM fine-tuning or rely on external tools such as EvoSuite for test prefix generation, making them costly or cumbersome to apply in practice.
- 实验验证：Additionally, to reduce the verbosity of reasoning LLMs’ outputs, we propose a novel dual-LLM pipeline to produce concise and structured oracle evaluations.

**评估意见（仅 S/A）**

- 推荐动作：推荐阅读
- 推荐理由：已归入 multi_agent_systems 方向；命中较具体的智能体方向关键词；方法或系统设计信号较明确
- 主要顾虑：暂无

### Interactive Fast Computation Offloading and Resource Allocation: A Joint Optimization Approach for Metaverse Applications

- **论文ID**: doi:10.1109/tsc.2026.3674125
- **方向**: `multi_agent_systems`
- **期刊**: IEEE Transactions on Services Computing（TSC，CCF A）
- **发表日期**: 2026-03-01
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1109/tsc.2026.3674125
- **作者**: Qi Wang、Huiying Jin、Changhong Tai
- **论文页面**: https://doi.org/10.1109/tsc.2026.3674125
- **PDF**: 暂无
- **质量评级**: A（80.0/100）
- **推荐动作**: 推荐阅读
- **本地总结**: data/multi_agent_systems/interactive_fast_computation_offloading_and_resource_allocation_a_joint/summary.md
- **质量评审**: data/multi_agent_systems/interactive_fast_computation_offloading_and_resource_allocation_a_joint/review.md

**研究问题**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；通过训练、蒸馏、强化学习或参数更新来提升模型行为；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。

**关键难点**

难点在于多个智能体之间的协作、通信、角色分工和冲突处理，系统还需要控制协作成本和错误传播。

**核心思路**

论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；通过训练、蒸馏、强化学习或参数更新来提升模型行为；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

**方法路径**

论文的解决方式可概括为：先明确智能体任务或环境约束，再设计相应的模型、系统、数据、工具或评测流程，最后通过实验或案例验证其效果。当前可识别的实现线索包括：构建或使用评测基准来衡量智能体能力；通过训练、蒸馏、强化学习或参数更新来提升模型行为；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制。

**摘要线索**

- 核心方法：However, existing communication designs and traditional offloading and allocation approaches fall short of meeting the dynamic network conditions and real-time performance demands of the metaverse.
- 任务场景：MetaTMCO uses a metric named Interaction Frequency (IF) to evaluate resource competition between users and resource interaction between users and the environment, combining QoS to maximize utility under resource constraints.
- 实验验证：Experimental results demonstrate that MetaTMCO significantly outperforms other approaches in metaverse environments, achieving superior strategy optimization and resource efficiency.

**评估意见（仅 S/A）**

- 推荐动作：推荐阅读
- 推荐理由：已归入 multi_agent_systems 方向；命中较具体的智能体方向关键词；方法或系统设计信号较明确
- 主要顾虑：暂无

### CLAP: Cross-Layer Adaptive Pipelining Inference Scheduling for Resource-Efficient Edge-Cloud Vision Systems

- **论文ID**: doi:10.1145/3803806
- **方向**: `multi_agent_systems`
- **期刊**: ACM Transactions on Architecture and Code Optimization（TACO，CCF A）
- **发表日期**: 2026-03-25
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3803806
- **作者**: Zheming Yang、Wen Ji、Qi Guo
- **论文页面**: https://doi.org/10.1145/3803806
- **PDF**: 暂无
- **质量评级**: A（75.0/100）
- **推荐动作**: 推荐阅读
- **本地总结**: data/multi_agent_systems/clap_cross_layer_adaptive_pipelining_inference_scheduling_for_resource_e/summary.md
- **质量评审**: data/multi_agent_systems/clap_cross_layer_adaptive_pipelining_inference_scheduling_for_resource_e/review.md

**研究问题**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。

**关键难点**

难点在于多个智能体之间的协作、通信、角色分工和冲突处理，系统还需要控制协作成本和错误传播。

**核心思路**

论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

**方法路径**

论文的解决方式可概括为：先明确智能体任务或环境约束，再设计相应的模型、系统、数据、工具或评测流程，最后通过实验或案例验证其效果。当前可识别的实现线索包括：构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法。

**摘要线索**

- 核心方法：However, existing edge-cloud systems primarily emphasize task offloading and static resource allocation, often overlooking the dynamic and heterogeneous nature of real-world scenarios.
- 任务场景：The significant variability in scene complexity across tasks leads to inefficient system performance.
- 实验验证：Extensive evaluations on public datasets demonstrate that CLAP can improve the throughput by more than 2.1x compared to traditional cloud-only and edge-only solutions while meeting accuracy requirements.

**评估意见（仅 S/A）**

- 推荐动作：推荐阅读
- 推荐理由：已归入 multi_agent_systems 方向；命中较具体的智能体方向关键词；方法或系统设计信号较明确
- 主要顾虑：暂无

### Navigating the Risks: A Survey of Security and Privacy Threats in LLM-Based Agents

- **论文ID**: doi:10.1145/3807666
- **方向**: `tool_use_agents`
- **期刊**: ACM Transactions on Software Engineering and Methodology（TOSEM，CCF A）
- **发表日期**: 2026-05-07
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3807666
- **作者**: Yuyou Gan、Yi Yang、Z W
- **论文页面**: https://doi.org/10.1145/3807666
- **PDF**: 暂无
- **质量评级**: A（73.6/100）
- **推荐动作**: 推荐阅读
- **本地总结**: data/tool_use_agents/navigating_the_risks_a_survey_of_security_and_privacy_threats_in_llm_bas/summary.md
- **质量评审**: data/tool_use_agents/navigating_the_risks_a_survey_of_security_and_privacy_threats_in_llm_bas/review.md

**研究问题**

这篇论文属于“工具调用智能体”方向，主要关注：提升智能体选择工具、调用工具、理解工具反馈并继续执行任务的能力。从标题、分类和摘要线索看，论文重点涉及构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；面向网页、浏览器、截图或 GUI 环境中的智能体交互。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。

**关键难点**

难点在于工具选择、参数生成、调用时机、调用失败后的恢复，以及如何让模型把工具反馈可靠地纳入后续决策。

**核心思路**

论文的解决思路是围绕“工具调用智能体”场景建立一个更可执行或更可评估的智能体方案，并通过构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；面向网页、浏览器、截图或 GUI 环境中的智能体交互来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

**方法路径**

论文的解决方式可概括为：先明确智能体任务或环境约束，再设计相应的模型、系统、数据、工具或评测流程，最后通过实验或案例验证其效果。当前可识别的实现线索包括：构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；面向网页、浏览器、截图或 GUI 环境中的智能体交互。

**摘要线索**

- 核心方法：This survey systematizes the threat landscape for LLM-based agents from a software engineering perspective.
- 任务场景：Large language models (LLMs) are increasingly embedded into software engineering workflows as autonomous or semi-autonomous agents for code generation, test synthesis, tool orchestration, and end-to-end task automation.

**评估意见（仅 S/A）**

- 推荐动作：推荐阅读
- 推荐理由：已归入 tool_use_agents 方向；命中较具体的智能体方向关键词；标题/摘要中多处出现智能体任务或系统信号
- 主要顾虑：实验、评测或 baseline 信号不足

## 可以略读（B 级）

### Exploring Image Similarity to Optimize Resource Provisioning in Container-Enabled Edge Computing

- **论文ID**: doi:10.1109/tsc.2026.3668419
- **方向**: `multi_agent_systems`
- **期刊**: IEEE Transactions on Services Computing（TSC，CCF A）
- **发表日期**: 2026-03-01
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1109/tsc.2026.3668419
- **作者**: Sisi Li、Ao Zhou、Xiao Ma
- **论文页面**: https://doi.org/10.1109/tsc.2026.3668419
- **PDF**: 暂无
- **本地总结**: data/multi_agent_systems/exploring_image_similarity_to_optimize_resource_provisioning_in_containe/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；通过训练、蒸馏、强化学习或参数更新来提升模型行为；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；通过训练、蒸馏、强化学习或参数更新来提升模型行为；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替...

### Challenges in Testing Large Language Model Based Software: A Faceted Taxonomy

- **论文ID**: doi:10.1145/3806396
- **方向**: `multi_agent_systems`
- **期刊**: ACM Transactions on Software Engineering and Methodology（TOSEM，CCF A）
- **发表日期**: 2026-04-03
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3806396
- **作者**: Felix Dobslaw、Robert Feldt、Juyeon Yoon
- **论文页面**: https://doi.org/10.1145/3806396
- **PDF**: 暂无
- **本地总结**: data/multi_agent_systems/challenges_in_testing_large_language_model_based_software_a_faceted_taxo/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及围绕工具调用、外部 API 或执行环境交互设计方法；关注多智能体协作、通信或协调机制；面向网页、浏览器、截图或 GUI 环境中的智能体交互；关注智能体工作流、系统编排、架构设计或运行框架。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过围绕工具调用、外部 API 或执行环境交互设计方法；关注多智能体协作、通信或协调机制；面向网页、浏览器、截图或 GUI 环境中的智能体交互；关注智能体工作流、系统编排、架构设计或运行框架来支撑核心目标。该归...

### Factored planning in partially observable and deterministic multi-agent domains

- **论文ID**: doi:10.1016/j.artint.2026.104515
- **方向**: `multi_agent_systems`
- **期刊**: Artificial Intelligence（AI，CCF A）
- **发表日期**: 2026-03-24
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1016/j.artint.2026.104515
- **作者**: Shashank Shekhar、Ronen I. Brafman、Guy Shani
- **论文页面**: https://doi.org/10.1016/j.artint.2026.104515
- **PDF**: 暂无
- **本地总结**: data/multi_agent_systems/factored_planning_in_partially_observable_and_deterministic_multi_agent/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制；强调规划、推理、任务分解或步骤级控制。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制；强调规划、推理、任务分解或步骤级控制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

### Towards Fine-Grained Knowledge Tracing by Hierarchical Fusion of Multiple Question Attributes

- **论文ID**: doi:10.1145/3797886
- **方向**: `education_tutoring_agents`
- **期刊**: ACM Transactions on Information Systems（TOIS，CCF A）
- **发表日期**: 2026-02-16
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3797886
- **作者**: Shuanghong Shen、Qi Mo、Zhenya Huang
- **论文页面**: https://doi.org/10.1145/3797886
- **PDF**: 暂无
- **本地总结**: data/education_tutoring_agents/towards_fine_grained_knowledge_tracing_by_hierarchical_fusion_of_multipl/summary.md

**简要概览**

这篇论文属于“教育与辅导智能体”方向，主要关注：研究智能体如何进行个性化教学、学习诊断、反馈生成和教育场景中的协作支持。从标题、分类和摘要线索看，论文重点涉及构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；引入检索、知识状态或记忆机制来支撑长期任务；关注智能体工作流、系统编排、架构设计或运行框架；面向科研发现、文献理解、假设生成或实验设计流程。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“教育与辅导智能体”场景建立一个更可执行或更可评估的智能体方案，并通过构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；引入检索、知识状态或记忆机制来支撑长期任务；关注智能体工作流、系统编排、架构设计或运行框架；面向科研发现、文献理解、假设生成或实验设计流程...

### Complete axiomatization and decidability of the logic of two-agent cooperative strategic interaction

- **论文ID**: doi:10.1016/j.ic.2026.105428
- **方向**: `multi_agent_systems`
- **期刊**: Information and Computation（IANDC，CCF A）
- **发表日期**: 2026-03-07
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1016/j.ic.2026.105428
- **作者**: Valentin Goranko
- **论文页面**: https://doi.org/10.1016/j.ic.2026.105428
- **PDF**: 暂无
- **本地总结**: data/multi_agent_systems/complete_axiomatization_and_decidability_of_the_logic_of_two_agent_coope/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制；强调规划、推理、任务分解或步骤级控制。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过引入检索、知识状态或记忆机制来支撑长期任务；关注多智能体协作、通信或协调机制；强调规划、推理、任务分解或步骤级控制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

## 仅归档（C 级）

### Fault-Tolerant Design and Multi-Objective Model Checking for Real-Time Deep Reinforcement Learning Systems

- **论文ID**: doi:10.1145/3809499
- **方向**: `agentic_rl_agents`
- **期刊**: ACM Transactions on Software Engineering and Methodology（TOSEM，CCF A）
- **发表日期**: 2026-04-17
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3809499
- **作者**: Guoxin Su、Thomas J. Robinson、Hoa Khanh Dam
- **论文页面**: https://doi.org/10.1145/3809499
- **PDF**: 暂无
- **本地总结**: data/agentic_rl_agents/fault_tolerant_design_and_multi_objective_model_checking_for_real_time_d/summary.md

**简要概览**

这篇论文属于“强化学习与训练智能体”方向，主要关注：研究如何用强化学习、奖励建模或轨迹优化提升智能体的多轮任务执行能力。从标题、分类和摘要线索看，论文重点涉及通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；关注智能体安全、可靠性、权限控制或攻击防护。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“强化学习与训练智能体”场景建立一个更可执行或更可评估的智能体方案，并通过通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务；关注智能体安全、可靠性、权限控制或攻击防护来支...

### Multi-Agent Contracts

- **论文ID**: doi:10.1145/3801154
- **方向**: `multi_agent_systems`
- **期刊**: Journal of the ACM（JACM，CCF A）
- **发表日期**: 2026-03-11
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3801154
- **作者**: Paul Dütting、Tomer Ezra、Michal Feldman
- **论文页面**: https://doi.org/10.1145/3801154
- **PDF**: 暂无
- **本地总结**: data/multi_agent_systems/multi_agent_contracts/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及围绕工具调用、外部 API 或执行环境交互设计方法；关注多智能体协作、通信或协调机制。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过围绕工具调用、外部 API 或执行环境交互设计方法；关注多智能体协作、通信或协调机制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

### A Survey of Personalization: From RAG to Agent

- **论文ID**: doi:10.1145/3802586
- **方向**: `llm_agents`
- **期刊**: ACM Transactions on Information Systems（TOIS，CCF A）
- **发表日期**: 2026-04-01
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3802586
- **作者**: Xiaopeng Li、Pengyue Jia、Derong Xu
- **论文页面**: https://doi.org/10.1145/3802586
- **PDF**: 暂无
- **本地总结**: data/llm_agents/a_survey_of_personalization_from_rag_to_agent/summary.md

**简要概览**

这篇论文属于“大语言模型智能体”方向，主要关注：让大语言模型从被动回答问题扩展为能够持续感知、规划、调用工具并完成任务的智能体系统。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；引入检索、知识状态或记忆机制来支撑长期任务；强调规划、推理、任务分解或步骤级控制。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“大语言模型智能体”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；引入检索、知识状态或记忆机制来支撑长期任务；强调规划、推理、任务分解或步骤级控制来支撑核心目标。该归纳来自论文摘...

### Prescribed performance-based optimal formation tracking control of nonlinear heterogeneous multi-agent systems via identifier-critic-actor reinforcement learning

- **论文ID**: doi:10.1016/j.artint.2026.104521
- **方向**: `multi_agent_systems`
- **期刊**: Artificial Intelligence（AI，CCF A）
- **发表日期**: 2026-03-19
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1016/j.artint.2026.104521
- **作者**: Boyan Zhu、Deepak Kumar Jain、Guangdeng Zong
- **论文页面**: https://doi.org/10.1016/j.artint.2026.104521
- **PDF**: 暂无
- **本地总结**: data/multi_agent_systems/prescribed_performance_based_optimal_formation_tracking_control_of_nonli/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及通过训练、蒸馏、强化学习或参数更新来提升模型行为；关注多智能体协作、通信或协调机制。摘要信息不足，需阅读全文确认。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过通过训练、蒸馏、强化学习或参数更新来提升模型行为；关注多智能体协作、通信或协调机制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

### TrEnv-X: Transparently Share Serverless Execution Environments Across Different Functions and Nodes

- **论文ID**: doi:10.1145/3805475
- **方向**: `llm_agents`
- **期刊**: ACM Transactions on Computer Systems（TOCS，CCF A）
- **发表日期**: 2026-03-28
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3805475
- **作者**: Jianda Huang、Teng Ma、Zheng Liu
- **论文页面**: https://doi.org/10.1145/3805475
- **PDF**: 暂无
- **本地总结**: data/llm_agents/trenv_x_transparently_share_serverless_execution_environments_across_dif/summary.md

**简要概览**

这篇论文属于“大语言模型智能体”方向，主要关注：让大语言模型从被动回答问题扩展为能够持续感知、规划、调用工具并完成任务的智能体系统。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“大语言模型智能体”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；通过训练、蒸馏、强化学习或参数更新来提升模型行为；围绕工具调用、外部 API 或执行环境交互设计方法；引入检索、知识状态或记忆机制来支撑长期任务来支撑核心目...

### On the Use of Agentic Coding: An Empirical Study of Pull Requests on GitHub

- **论文ID**: doi:10.1145/3798166
- **方向**: `llm_agents`
- **期刊**: ACM Transactions on Software Engineering and Methodology（TOSEM，CCF A）
- **发表日期**: 2026-03-06
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3798166
- **作者**: M Watanabe、Hao Li、Yutaro Kashiwa
- **论文页面**: https://doi.org/10.1145/3798166
- **PDF**: 暂无
- **本地总结**: data/llm_agents/on_the_use_of_agentic_coding_an_empirical_study_of_pull_requests_on_gith/summary.md

**简要概览**

这篇论文属于“大语言模型智能体”方向，主要关注：让大语言模型从被动回答问题扩展为能够持续感知、规划、调用工具并完成任务的智能体系统。从标题、分类和摘要线索看，论文重点涉及围绕工具调用、外部 API 或执行环境交互设计方法；面向屏幕、桌面、移动端或操作系统中的 GUI/电脑控制任务。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“大语言模型智能体”场景建立一个更可执行或更可评估的智能体方案，并通过围绕工具调用、外部 API 或执行环境交互设计方法；面向屏幕、桌面、移动端或操作系统中的 GUI/电脑控制任务来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

### Robust model predictive control for perturbed nonlinear multi-agent systems via dynamic event-triggered scheme

- **论文ID**: doi:10.1007/s11432-024-4807-5
- **方向**: `multi_agent_systems`
- **期刊**: Science China Information Sciences（SCIS，CCF A）
- **发表日期**: 2026-03-10
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1007/s11432-024-4807-5
- **作者**: Rui Guo、Jianwen Feng、Yi Zhao
- **论文页面**: https://doi.org/10.1007/s11432-024-4807-5
- **PDF**: 暂无
- **本地总结**: data/multi_agent_systems/robust_model_predictive_control_for_perturbed_nonlinear_multi_agent_syst/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及关注多智能体协作、通信或协调机制；关注智能体安全、可靠性、权限控制或攻击防护。摘要信息不足，需阅读全文确认。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过关注多智能体协作、通信或协调机制；关注智能体安全、可靠性、权限控制或攻击防护来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

### Large Language Model-Based Agents for Software Engineering: A Survey

- **论文ID**: doi:10.1145/3796507
- **方向**: `llm_agents`
- **期刊**: ACM Transactions on Software Engineering and Methodology（TOSEM，CCF A）
- **发表日期**: 2026-03-05
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1145/3796507
- **作者**: Junwei Liu、Kaixin Wang、Yixuan Chen
- **论文页面**: https://doi.org/10.1145/3796507
- **PDF**: 暂无
- **本地总结**: data/llm_agents/large_language_model_based_agents_for_software_engineering_a_survey/summary.md

**简要概览**

这篇论文属于“大语言模型智能体”方向，主要关注：让大语言模型从被动回答问题扩展为能够持续感知、规划、调用工具并完成任务的智能体系统。从标题、分类和摘要线索看，论文重点涉及围绕工具调用、外部 API 或执行环境交互设计方法。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“大语言模型智能体”场景建立一个更可执行或更可评估的智能体方案，并通过围绕工具调用、外部 API 或执行环境交互设计方法来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

### Teacher Agent: A Knowledge Distillation-Free Framework for Rehearsal-Based Video Incremental Learning

- **论文ID**: doi:10.1007/s11263-026-02779-2
- **方向**: `education_tutoring_agents`
- **期刊**: International Journal of Computer Vision（IJCV，CCF A）
- **发表日期**: 2026-03-10
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1007/s11263-026-02779-2
- **作者**: Shengqin Jiang、Yaoyu Fang、Haokui Zhang
- **论文页面**: https://doi.org/10.1007/s11263-026-02779-2
- **PDF**: 暂无
- **本地总结**: data/education_tutoring_agents/teacher_agent_a_knowledge_distillation_free_framework_for_rehearsal_base/summary.md

**简要概览**

这篇论文属于“教育与辅导智能体”方向，主要关注：研究智能体如何进行个性化教学、学习诊断、反馈生成和教育场景中的协作支持。从标题、分类和摘要线索看，论文重点涉及通过训练、蒸馏、强化学习或参数更新来提升模型行为；引入检索、知识状态或记忆机制来支撑长期任务；关注智能体工作流、系统编排、架构设计或运行框架；融合图像、视频、音频或界面等多模态信息来支撑智能体行动。摘要信息不足，需阅读全文确认。 论文的解决思路是围绕“教育与辅导智能体”场景建立一个更可执行或更可评估的智能体方案，并通过通过训练、蒸馏、强化学习或参数更新来提升模型行为；引入检索、知识状态或记忆机制来支撑长期任务；关注智能体工作流、系统编排、架构设计或运行框架；融合图像、视频、音频或界面等多模态信息来支撑智能体行动来支撑核心目标。该归纳来自论文摘要中的方...

### Sample-efficient Audio-Visual Learning of Scene Acoustics

- **论文ID**: doi:10.1007/s11263-026-02767-6
- **方向**: `embodied_robot_agents`
- **期刊**: International Journal of Computer Vision（IJCV，CCF A）
- **发表日期**: 2026-03-11
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1007/s11263-026-02767-6
- **作者**: Arjun Somayazulu、Sagnik Majumder、Changan Chen
- **论文页面**: https://doi.org/10.1007/s11263-026-02767-6
- **PDF**: 暂无
- **本地总结**: data/embodied_robot_agents/sample_efficient_audio_visual_learning_of_scene_acoustics/summary.md

**简要概览**

这篇论文属于“具身与机器人智能体”方向，主要关注：提升智能体在真实或仿真环境中的感知、语言理解、动作生成和闭环控制能力。从标题、分类和摘要线索看，论文重点涉及构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；通过训练、蒸馏、强化学习或参数更新来提升模型行为；面向网页、浏览器、截图或 GUI 环境中的智能体交互。由于当前总结仅基于 arXiv 元数据和摘要，细节仍需结合 PDF 全文复核。 论文的解决思路是围绕“具身与机器人智能体”场景建立一个更可执行或更可评估的智能体方案，并通过构建或使用评测基准来衡量智能体能力；构造或利用数据集、交互轨迹或任务样本来支撑训练与评测；通过训练、蒸馏、强化学习或参数更新来提升模型行为；面向网页、浏览器、截图或 GUI 环境中的智能体交...

### Multi-Agent Image Restoration

- **论文ID**: doi:10.1007/s11263-026-02792-5
- **方向**: `multi_agent_systems`
- **期刊**: International Journal of Computer Vision（IJCV，CCF A）
- **发表日期**: 2026-04-07
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1007/s11263-026-02792-5
- **作者**: Xu Jiang、Gehui Li、Bin Chen
- **论文页面**: https://doi.org/10.1007/s11263-026-02792-5
- **PDF**: https://arxiv.org/pdf/2503.09403
- **本地总结**: data/multi_agent_systems/multi_agent_image_restoration/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及关注多智能体协作、通信或协调机制。摘要信息不足，需阅读全文确认。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过关注多智能体协作、通信或协调机制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

### Distributed fault-tolerant control for multi-agent pursuit-evasion games under communication link faults

- **论文ID**: doi:10.1007/s11432-025-4765-9
- **方向**: `multi_agent_systems`
- **期刊**: Science China Information Sciences（SCIS，CCF A）
- **发表日期**: 2026-03-23
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1007/s11432-025-4765-9
- **作者**: Wenjing Hou、Li Liang、Youqing Wang
- **论文页面**: https://doi.org/10.1007/s11432-025-4765-9
- **PDF**: 暂无
- **本地总结**: data/multi_agent_systems/distributed_fault_tolerant_control_for_multi_agent_pursuit_evasion_games/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及关注多智能体协作、通信或协调机制；面向屏幕、桌面、移动端或操作系统中的 GUI/电脑控制任务。摘要信息不足，需阅读全文确认。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过关注多智能体协作、通信或协调机制；面向屏幕、桌面、移动端或操作系统中的 GUI/电脑控制任务来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

### Multiple interdependent Simple Temporal Networks with Uncertainty: A semi-decentralized multi-agent model with shared control of activity durations

- **论文ID**: doi:10.1016/j.ic.2026.105423
- **方向**: `multi_agent_systems`
- **期刊**: Information and Computation（IANDC，CCF A）
- **发表日期**: 2026-03-15
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1016/j.ic.2026.105423
- **作者**: Ajdin Sumic、Thierry Vidal、Andrea Micheli
- **论文页面**: https://doi.org/10.1016/j.ic.2026.105423
- **PDF**: 暂无
- **本地总结**: data/multi_agent_systems/multiple_interdependent_simple_temporal_networks_with_uncertainty_a_semi/summary.md

**简要概览**

这篇论文属于“多智能体系统”方向，主要关注：研究多个智能体如何协作、通信、分工，并在不完全信息或复杂环境中完成任务。从标题、分类和摘要线索看，论文重点涉及关注多智能体协作、通信或协调机制。摘要信息不足，需阅读全文确认。 论文的解决思路是围绕“多智能体系统”场景建立一个更可执行或更可评估的智能体方案，并通过关注多智能体协作、通信或协调机制来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

### CT-Agent: a multimodal-LLM agent for 3D CT radiology question answering

- **论文ID**: doi:10.1007/s11432-025-4818-7
- **方向**: `llm_agents`
- **期刊**: Science China Information Sciences（SCIS，CCF A）
- **发表日期**: 2026-04-23
- **匹配方式**: direct_ccf_source
- **DOI**: 10.1007/s11432-025-4818-7
- **作者**: Yuren Mao、Wenyi Xu、Yuyang Qin
- **论文页面**: https://doi.org/10.1007/s11432-025-4818-7
- **PDF**: 暂无
- **本地总结**: data/llm_agents/ct_agent_a_multimodal_llm_agent_for_3d_ct_radiology_question_answering/summary.md

**简要概览**

这篇论文属于“大语言模型智能体”方向，主要关注：让大语言模型从被动回答问题扩展为能够持续感知、规划、调用工具并完成任务的智能体系统。从标题、分类和摘要线索看，论文重点涉及融合图像、视频、音频或界面等多模态信息来支撑智能体行动。摘要信息不足，需阅读全文确认。 论文的解决思路是围绕“大语言模型智能体”场景建立一个更可执行或更可评估的智能体方案，并通过融合图像、视频、音频或界面等多模态信息来支撑智能体行动来支撑核心目标。该归纳来自论文摘要中的方法、任务和实验线索，不直接替代全文阅读。

## 待评分

暂无。
