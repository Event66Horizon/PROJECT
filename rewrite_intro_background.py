from __future__ import annotations

import shutil
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(r"E:\HPC")
SRC = next(ROOT.glob("others*.docx"))
OUT_DOCX = ROOT / "others_integrated_intro_background_modified.docx"
OUT_MD = ROOT / "Introduction_Background_中英对照与修改说明.md"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
ET.register_namespace("w", W_NS)


def para_xml(text: str, style: str | None = None) -> ET.Element:
    p = ET.Element(f"{{{W_NS}}}p")
    if style:
        ppr = ET.SubElement(p, f"{{{W_NS}}}pPr")
        ET.SubElement(ppr, f"{{{W_NS}}}pStyle", {f"{{{W_NS}}}val": style})
    r = ET.SubElement(p, f"{{{W_NS}}}r")
    t = ET.SubElement(r, f"{{{W_NS}}}t")
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return p


def node_text(node: ET.Element) -> str:
    return "".join(t.text or "" for t in node.findall(f".//{{{W_NS}}}t")).strip()


sections = [
    (
        "Chapter 1 Introduction and Background Research",
        "第1章 引言与背景研究",
        "Heading1",
        "Replaces the old resource-level framing that only mentioned DRL-guided MOACO. The new heading keeps the original chapter identity but prepares the chapter for the risk-prediction + DQN/PPO migration scheduler.",
        "替换原来只围绕 DRL-guided MOACO 的资源层表述。标题保持原章节身份，但为后续“风险预测 + DQN/PPO 迁移调度器”铺垫。",
    ),
    (
        "1.1 Introduction",
        "1.1 引言",
        "Heading2",
        "Keeps the original introduction structure.",
        "保留原论文引言结构。",
    ),
    (
        "High-performance computing and cloud data centers execute scientific simulations, engineering workloads, data analytics, and artificial intelligence applications under limited computing, memory, network, and energy resources. Scheduling decisions therefore affect not only job waiting time and resource utilization, but also host energy consumption, virtual machine migration overhead, and service-level agreement (SLA) risk. Classical queueing and consolidation policies provide practical baselines, but their fixed decision rules often become insufficient when workload intensity, host utilization, and runtime demand change over time.",
        "高性能计算系统和云数据中心在有限的计算、内存、网络和能源资源下运行科学仿真、工程负载、数据分析和人工智能应用。因此，调度决策不仅影响作业等待时间和资源利用率，也影响主机能耗、虚拟机迁移开销和 SLA 风险。传统队列调度与虚拟机整合策略提供了实用基线，但当工作负载强度、主机利用率和运行需求随时间变化时，固定规则往往不足。",
        None,
        "Broadens the opening from HPC job scheduling alone to the joint HPC/cloud resource-management problem actually evaluated by the later CloudSim experiments.",
        "把开头从单纯 HPC 作业调度扩展到后续 CloudSim 实验真正研究的 HPC/云资源管理问题。",
    ),
    (
        "This dissertation studies scheduling optimization through a prediction-assisted deep reinforcement learning (DRL) framework. The work contains two connected decision levels. At the job level, runtime prediction is used to support backfilling decisions in an HPC queue. At the resource level, host-risk prediction and reinforcement learning are used to improve energy-aware virtual machine migration in CloudSim. The resource-level part is the main focus of the revised dissertation because it directly studies the trade-off among energy consumption, SLA violation, migration cost, and load balancing.",
        "本文通过预测辅助的深度强化学习框架研究调度优化。该工作包含两个相互关联的决策层次：在作业层，运行时间预测用于支持 HPC 队列中的回填调度；在资源层，主机风险预测与强化学习用于改进 CloudSim 中的能耗感知虚拟机迁移。修订后的论文将资源层作为重点，因为它直接研究能耗、SLA 违约、迁移成本和负载均衡之间的权衡。",
        None,
        "Clarifies that the new DQN/PPO VM migration work is now the main resource-level contribution instead of a side experiment.",
        "明确新的 DQN/PPO 虚拟机迁移工作是资源层主要贡献，而不是附加实验。",
    ),
    (
        "The resource-level method is organized as a progressive design. First, heuristic and multi-objective optimization policies such as threshold-based consolidation and MOACO provide interpretable scheduling baselines. Second, a DQN controller can be placed above MOACO to select objective-weight modes, allowing reinforcement learning to adjust the optimizer's preference without directly selecting migrations. Third, the revised method moves one step further: RF, GBDT, or XGBoost predicts the set of source hosts that require migration, and DQN or PPO then learns the concrete migration action, namely which VM should be moved and which target host should receive it.",
        "资源层方法被组织为递进式设计。第一阶段，基于阈值的整合策略和 MOACO 等启发式/多目标优化方法提供可解释调度基线。第二阶段，DQN 控制器放置在 MOACO 上层，用于选择目标权重模式，使强化学习能够调节优化器偏好而不直接选择迁移。第三阶段，修订后的方法进一步推进：RF、GBDT 或 XGBoost 先预测需要迁移的源主机集合，然后 DQN 或 PPO 学习具体迁移动作，即选择迁移哪个 VM 以及迁移到哪个目标主机。",
        None,
        "Builds the requested storyline: from heuristic scheduler, to learning objective weights, to direct migration-action learning.",
        "建立用户要求的主线：从启发式调度器，到学习目标权重，再到直接学习迁移动作。",
    ),
    (
        "This design follows the original motivation of Deep Q-Networks, where a neural network approximates action values from state observations and learns control through interaction (Mnih et al., 2015). However, unlike Atari control, VM migration has a dynamic and constrained action space. Many VM-host pairs are invalid because of CPU, memory, bandwidth, safety-threshold, or migration-state constraints. Therefore, the revised resource-level method uses candidate construction and action masking to ensure that DQN and PPO evaluate only feasible migration actions. PPO and PPO-balanced are included as policy-gradient comparisons, not as replacements for the main DQN method.",
        "该设计继承了 DQN 的基本思想：神经网络根据状态观测近似动作价值，并通过与环境交互学习控制策略（Mnih et al., 2015）。但与 Atari 控制不同，虚拟机迁移具有动态且受约束的动作空间。许多 VM-主机组合会因为 CPU、内存、带宽、安全阈值或迁移状态约束而非法。因此，修订后的资源层方法使用候选构造与动作掩码，确保 DQN 和 PPO 只评价可行迁移动作。PPO 和 PPO-balanced 作为策略梯度对比方法加入，而不是替代主方法 DQN。",
        None,
        "Introduces DQN foundation, explains why action masking is necessary, and positions PPO correctly.",
        "引入 DQN 基础，解释动作掩码为何必要，并正确定位 PPO。",
    ),
    (
        "The main research question is therefore not whether DRL should replace all scheduling logic. Instead, the dissertation asks where learning should be placed in a scheduling pipeline. The experiments compare learning as a high-level weight controller, learning as a direct migration-action selector, and learning under different risk-prediction front ends. This makes it possible to evaluate whether stronger decision autonomy improves the energy-SLA-migration trade-off, or whether a more constrained and interpretable learning role is preferable.",
        "因此，本文的核心问题并不是 DRL 是否应该替代所有调度逻辑，而是强化学习应该放在调度流水线的哪个位置。实验比较了三种角色：作为高层权重控制器的学习、作为直接迁移动作选择器的学习，以及在不同风险预测前端下的学习。这样可以评价更强的决策自主性是否改善能耗-SLA-迁移权衡，或者更受约束、可解释性更强的学习角色是否更合适。",
        None,
        "Turns the thesis into a coherent research question instead of a collection of unrelated algorithms.",
        "把论文从算法堆叠变成一个清晰研究问题。",
    ),
    (
        "1.2 Background Research",
        "1.2 背景研究",
        "Heading2",
        "Keeps the original background section but refocuses it toward the new method.",
        "保留原背景研究部分，但将其重心调整到新方法。",
    ),
    (
        "1.2.1 High-Performance Computing Task Scheduling",
        "1.2.1 高性能计算任务调度",
        "Heading2",
        "Keeps the original HPC scheduling background because the dissertation still contains a job-level branch.",
        "保留 HPC 调度背景，因为论文仍然包含作业层分支。",
    ),
    (
        "HPC task scheduling assigns submitted jobs to limited computing resources while considering queue order, requested nodes, runtime estimates, and system utilization. EASY backfilling remains an important baseline because it reserves a start time for the head job while allowing later jobs to run earlier if they do not delay that reservation (Lifka, 1995; Mu'alem and Feitelson, 2001). Recent DRL-based HPC schedulers, such as RLScheduler and DRAS, show that learning-based agents can improve queue decisions when state information and reward design are carefully defined (Zhang et al., 2020; Fan et al., 2021).",
        "HPC 任务调度需要在队列顺序、请求节点数、运行时间估计和系统利用率之间将提交作业分配给有限计算资源。EASY Backfilling 是重要基线，因为它为队首作业保留开始时间，同时允许后续作业在不延迟该预约的条件下提前运行（Lifka, 1995; Mu'alem and Feitelson, 2001）。RLScheduler 和 DRAS 等近期 DRL-HPC 调度研究表明，在状态信息和奖励设计合理时，学习型智能体可以改善队列决策（Zhang et al., 2020; Fan et al., 2021）。",
        None,
        "Keeps the previous job-level material but shortens it so it does not dominate the VM-migration thesis direction.",
        "保留原作业层内容，但压缩篇幅，避免盖过 VM 迁移主线。",
    ),
    (
        "1.2.2 Runtime Prediction and Risk Prediction",
        "1.2.2 运行时间预测与风险预测",
        "Heading2",
        "Merges runtime prediction with the new host-risk prediction idea.",
        "将运行时间预测与新的主机风险预测思路合并。",
    ),
    (
        "Prediction is useful in scheduling because it reduces uncertainty before the scheduler selects an action. At the job level, runtime prediction improves backfilling by estimating how long candidate jobs will occupy reserved resources. At the resource level, host-risk prediction identifies which physical hosts are likely to require migration in the next scheduling cycle. This dissertation therefore uses prediction in two analogous ways: runtime prediction narrows job-level uncertainty, while RF, GBDT, and XGBoost risk predictors narrow the VM-migration decision scope by producing the source-host set H_src(t).",
        "预测之所以对调度有用，是因为它在调度器选择动作前降低不确定性。在作业层，运行时间预测通过估计候选作业占用预约资源的时长来改进回填。在资源层，主机风险预测识别下一调度周期中可能需要迁移的物理主机。因此，本文在两个层面以类似方式使用预测：运行时间预测降低作业层不确定性，RF、GBDT 和 XGBoost 风险预测器则通过输出源主机集合 H_src(t) 缩小虚拟机迁移决策范围。",
        None,
        "Explains why RF/GBDT/XGBoost can be connected to the older prediction-assisted scheduling branch.",
        "解释 RF/GBDT/XGBoost 如何与原来的预测辅助调度分支连起来。",
    ),
    (
        "Tree-based models are suitable for the risk-prediction stage because host-risk labels are derived from structured CloudSim state records, including utilization statistics, VM-count ratios, migration feasibility, and overload indicators. Random Forest provides robust bagging-based classification, GBDT captures nonlinear feature interactions through additive boosting, and XGBoost provides an efficient regularized boosting implementation. In this framework, the prediction model does not execute migrations; it only identifies candidate source hosts. The reinforcement learning policy remains responsible for selecting the VM and destination host.",
        "树模型适合风险预测阶段，因为主机风险标签来自结构化 CloudSim 状态记录，包括利用率统计、VM 数量比例、可迁移性和过载指标等。Random Forest 提供稳健的 bagging 分类，GBDT 通过加性 boosting 捕获非线性特征交互，XGBoost 则提供高效的正则化 boosting 实现。在该框架中，预测模型不执行迁移，只识别候选源主机；VM 和目标主机选择仍由强化学习策略完成。",
        None,
        "Clarifies the boundary between supervised prediction and RL scheduling.",
        "明确监督预测和强化学习调度之间的边界。",
    ),
    (
        "1.2.3 Energy-Aware Virtual Machine Scheduling",
        "1.2.3 能耗感知虚拟机调度",
        "Heading2",
        "Keeps CloudSim and VM consolidation background while aligning it with the PlanetLab experiments.",
        "保留 CloudSim 与 VM 整合背景，并与 PlanetLab 实验对齐。",
    ),
    (
        "Energy-aware VM scheduling consolidates workloads onto fewer active hosts to reduce idle power, but aggressive consolidation can cause overload, migration overhead, and SLA violations. CloudSim and its power module provide a widely used environment for evaluating such policies under controlled host, VM, workload, and power-model settings (Buyya et al., 2009; Calheiros et al., 2011). Beloglazov and Buyya's VM consolidation work established common CloudSim baselines such as threshold-based overload detection and VM selection policies including MMT, which remain useful comparison points for energy-SLA trade-off studies (Beloglazov and Buyya, 2012).",
        "能耗感知虚拟机调度通过将负载整合到更少的活动主机上来降低空闲功耗，但激进整合可能导致过载、迁移开销和 SLA 违约。CloudSim 及其 power 模块提供了一个常用环境，可以在受控的主机、VM、负载和功耗模型设置下评价此类策略（Buyya et al., 2009; Calheiros et al., 2011）。Beloglazov 和 Buyya 的虚拟机整合研究建立了 CloudSim 常用基线，例如基于阈值的过载检测和 MMT 等 VM 选择策略，这些方法仍然是能耗-SLA 权衡研究的重要对比点（Beloglazov and Buyya, 2012）。",
        None,
        "Connects the new THR+MMT baseline and CloudSim PlanetLab experiments to established literature.",
        "把新的 THR+MMT 基线和 CloudSim PlanetLab 实验连接到已有文献。",
    ),
    (
        "Recent VM-consolidation studies increasingly use prediction and DRL to handle dynamic workloads. Wang et al. (2021) modelled energy-efficient VM scheduling as a DRL-based resource optimization problem balancing energy and QoS. Zeng et al. (2022) proposed ADVMC, combining VM selection with prediction-aware DRL placement. AVMC further treats VM consolidation as a process involving host-state detection, VM selection, and VM consolidation, with the objective of saving energy while minimizing SLA violations. These studies support the dissertation's decision to separate source-host identification from VM-destination selection.",
        "近期虚拟机整合研究越来越多地使用预测和 DRL 处理动态负载。Wang 等（2021）将能效型 VM 调度建模为基于 DRL 的资源优化问题，以平衡能耗与 QoS。Zeng 等（2022）提出 ADVMC，将 VM 选择与预测感知 DRL 放置结合起来。AVMC 进一步将 VM 整合视为包含主机状态检测、VM 选择和 VM 整合的过程，目标是在节能的同时减少 SLA 违约。这些研究支持本文将源主机识别和 VM-目标主机选择分离的设计。",
        None,
        "Adds the 2021-2022 VM-consolidation papers previously discussed with the user.",
        "加入之前讨论过的 2021-2022 年 VM 整合相关论文。",
    ),
    (
        "1.2.4 Deep Reinforcement Learning for Migration Scheduling",
        "1.2.4 面向迁移调度的深度强化学习",
        "Heading2",
        "Expands the old DQN-only background to include direct DQN/PPO migration selection.",
        "把原来只讲 DQN 的背景扩展到 DQN/PPO 直接迁移选择。",
    ),
    (
        "Deep reinforcement learning is suitable for migration scheduling because VM placement decisions are sequential, state-dependent, and affected by delayed consequences. A migration that reduces overload immediately may increase future energy consumption or cause additional migration overhead. DQN handles this type of discrete action-value learning by approximating Q(s,a) with a neural network and updating it through temporal-difference targets (Mnih et al., 2015). In the revised resource-level design, DQN evaluates feasible migration pairs a_t=(v_j,h_d), where v_j is a VM on a predicted source host and h_d is a feasible destination host.",
        "深度强化学习适合迁移调度，因为 VM 放置决策具有序列性、状态依赖性，并受延迟后果影响。某个迁移动作可能立即降低过载，但未来增加能耗或带来额外迁移开销。DQN 通过神经网络近似 Q(s,a)，并使用时序差分目标更新，适合处理这种离散动作价值学习问题（Mnih et al., 2015）。在修订后的资源层设计中，DQN 评价可行迁移对 a_t=(v_j,h_d)，其中 v_j 是预测源主机上的 VM，h_d 是可行目标主机。",
        None,
        "Introduces the direct action definition that was absent in the old thesis.",
        "引入旧论文缺失的直接动作定义。",
    ),
    (
        "PPO is introduced as a comparison because it represents a policy-gradient alternative to value-based DQN. Instead of selecting the maximum Q-value action, PPO learns a probability distribution over feasible actions and updates the policy with a clipped objective to improve stability. Since the VM-host action space contains many invalid combinations, action masking is required so that both DQN and PPO evaluate only legal actions. This follows the broader principle studied by Huang and Ontanon (2022), who show that invalid action masking is important when policy-gradient agents operate in large discrete action spaces with many infeasible actions.",
        "PPO 作为对比方法加入，因为它代表了不同于基于价值的 DQN 的策略梯度路线。PPO 不是选择最大 Q 值动作，而是学习可行动作上的概率分布，并通过 clipped objective 提高策略更新稳定性。由于 VM-主机动作空间包含大量非法组合，必须使用动作掩码，使 DQN 和 PPO 都只评价合法动作。这与 Huang 和 Ontanon（2022）关于 invalid action masking 的研究一致，即当策略梯度智能体面对大量不可行动作的大离散动作空间时，动作掩码非常重要。",
        None,
        "Explains PPO and action masking in a way that matches the implemented code and later experiments.",
        "用与代码和实验一致的方式解释 PPO 与动作掩码。",
    ),
    (
        "The revised dissertation therefore positions PPO-balanced as an ablation-style improvement rather than the main method. PPO-balanced reduces excessive exploration, adds an energy-aware prior to the actor logits, and increases the penalty on negative-advantage actions. This design is used to test whether the original PPO's extremely low SLA can be made more balanced by discouraging high-energy or low-reward migration choices. The final comparison among DQN, PPO, and PPO-balanced is thus a study of different reinforcement learning decision mechanisms under the same risk-prediction front end.",
        "因此，修订后的论文将 PPO-balanced 定位为一种消融式改进，而不是主方法。PPO-balanced 降低过度探索，在 Actor logits 中加入节能先验，并增强对负 Advantage 动作的惩罚。该设计用于检验原始 PPO 的极低 SLA 表现能否通过抑制高能耗或低奖励迁移动作变得更加均衡。DQN、PPO 和 PPO-balanced 的最终对比，本质上是在相同风险预测前端下比较不同强化学习决策机制。",
        None,
        "Prepares the reader for the later experiment chapter where PPO is useful but not better than DQN overall.",
        "为后续实验章铺垫：PPO 有比较价值，但整体不优于 DQN。",
    ),
    (
        "1.3 Research Gap and Contributions",
        "1.3 研究空白与贡献",
        "Heading2",
        "Adds a clear contribution section because the old introduction did not clearly distinguish old and new contributions.",
        "新增贡献部分，因为旧引言没有清楚区分旧工作和新工作贡献。",
    ),
    (
        "The first gap is that many VM-consolidation methods still rely on fixed thresholds or fixed objective weights. These methods are interpretable, but they cannot easily change scheduling preference when the data center state shifts from normal load to high-risk load. The second gap is that some DRL approaches treat migration as a single-stage decision, while practical VM migration naturally contains source-host identification, VM selection, and destination-host placement. The third gap is that policy-gradient methods such as PPO are less often compared with DQN under the same constrained VM-migration action space.",
        "第一个研究空白是，许多 VM 整合方法仍依赖固定阈值或固定目标权重。这些方法可解释，但当数据中心状态从正常负载转向高风险负载时，不易改变调度偏好。第二个空白是，一些 DRL 方法将迁移视为单阶段决策，而实际 VM 迁移天然包含源主机识别、VM 选择和目标主机放置。第三个空白是，在相同受约束 VM 迁移动作空间下，PPO 等策略梯度方法与 DQN 的对比还不充分。",
        None,
        "Identifies why the new work is necessary.",
        "说明新工作的必要性。",
    ),
    (
        "The dissertation addresses these gaps through three contributions. First, it builds a prediction-assisted migration framework in which RF, GBDT, and XGBoost generate the risky source-host set at each scheduling cycle. Second, it formulates direct VM migration as a constrained DRL decision with action a_t=(v_j,h_d), enabling DQN to learn which VM should be migrated and where it should be placed. Third, it implements PPO and PPO-balanced under the same CloudSim configuration to compare value-based and policy-gradient migration scheduling. The resulting evaluation explains not only which method performs best, but also why different learning roles produce different energy, SLA, migration, and reward behaviours.",
        "本文通过三点贡献回应这些空白。第一，构建预测辅助迁移框架，使 RF、GBDT 和 XGBoost 在每个调度周期生成风险源主机集合。第二，将直接 VM 迁移形式化为受约束 DRL 决策，动作定义为 a_t=(v_j,h_d)，使 DQN 学习迁移哪个 VM 以及迁移到哪里。第三，在相同 CloudSim 配置下实现 PPO 和 PPO-balanced，对比基于价值和基于策略梯度的迁移调度。最终评价不仅说明哪种方法表现最好，也解释不同学习角色为什么产生不同的能耗、SLA、迁移和奖励行为。",
        None,
        "States the revised dissertation contributions in a form that matches the implemented experiments.",
        "用与已实现实验一致的形式陈述修订版论文贡献。",
    ),
]


def replace_chapter_one() -> None:
    shutil.copyfile(SRC, OUT_DOCX)
    with zipfile.ZipFile(OUT_DOCX, "r") as zin:
        files = {name: zin.read(name) for name in zin.namelist()}

    root = ET.fromstring(files["word/document.xml"])
    body = root.find(f"{{{W_NS}}}body")
    assert body is not None
    children = list(body)
    texts = [node_text(child) for child in children]

    candidates = [i for i, text in enumerate(texts) if text == "Chapter 1 Introduction and Background Research"]
    if not candidates:
        raise RuntimeError("Could not find actual Chapter 1 heading.")
    start = candidates[-1]
    end_candidates = [i for i, text in enumerate(texts) if i > start and text == "Chapter 2 Methodology"]
    if not end_candidates:
        raise RuntimeError("Could not find Chapter 2 heading after Chapter 1.")
    end = end_candidates[0]

    new_nodes = [para_xml(en, style) for en, _, style, _, _ in sections]
    body[start:end] = new_nodes
    files["word/document.xml"] = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    with zipfile.ZipFile(OUT_DOCX, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)


def write_md() -> None:
    lines: list[str] = []
    lines.append("# Introduction and Background Research 修改说明与中英对照\n")
    lines.append("## 修改总览\n")
    lines.append("- 修改对象：`others - 副本.docx` 中实际正文的 `Chapter 1 Introduction and Background Research`，不是目录中的同名条目。\n")
    lines.append("- 输出 Word：`others_integrated_intro_background_modified.docx`。\n")
    lines.append("- 修改原则：保留原论文的 HPC 调度和 DRL 背景，但把资源层主线从“DQN 只控制 MOACO 权重”扩展为“启发式/多目标优化 -> DQN 权重控制 -> 风险预测 + DQN/PPO 直接迁移动作选择”的递进结构。\n")
    lines.append("- 为什么这样改：原论文与新实验不是不能兼容，而是智能体角色不同。必须先解释 DQN 在不同阶段承担的决策责任，否则后续 DQN/PPO 实验会显得突然。\n")
    lines.append("\n## 逐段中英对照与修改理由\n")
    for idx, (en, zh, style, why_en, why_zh) in enumerate(sections, 1):
        label = "标题" if style else "正文"
        lines.append(f"\n### {idx}. {label}\n")
        lines.append("**English**\n\n")
        lines.append(en + "\n\n")
        lines.append("**中文理解**\n\n")
        lines.append(zh + "\n\n")
        lines.append("**修改原因 / Why**\n\n")
        lines.append(f"- {why_zh}\n")
        lines.append(f"- {why_en}\n")

    lines.append("\n## 本章中建议保留或新增的引用依据\n")
    refs = [
        ("Mnih et al., 2015", "DQN 基础论文，说明 DQN 如何用神经网络近似动作价值函数，是本文 DQN 迁移动作选择的理论起点。", "https://doi.org/10.1038/nature14236"),
        ("Buyya et al., 2009; Calheiros et al., 2011", "CloudSim 仿真平台依据，用于支撑本文 CloudSim power 模块实验。", "https://arxiv.org/abs/0907.4878 / https://www.buyya.com/papers/CloudSim2010.pdf"),
        ("Beloglazov and Buyya, 2012", "CloudSim VM consolidation 经典基线依据，支撑 THR、MMT、能耗-SLA 权衡和动态迁移实验。", "https://beloglazov.info/papers/2012-ccpe-vm-consolidation-algorithms.pdf"),
        ("Wang et al., 2021", "Energy-efficient VM scheduling based on deep reinforcement learning，说明 DRL 可用于能效型 VM 调度并平衡 QoS/SLA。", "https://doi.org/10.1016/j.future.2021.07.023"),
        ("Zeng et al., 2022", "ADVMC，包含 VM selection 与 prediction-aware DRL placement，支持本文把源主机识别和迁移动作选择拆开的设计。", "https://doi.org/10.1109/TPDS.2022.3147851"),
        ("Autonomous DRL-based energy efficient VM consolidation, 2022", "AVMC，把 VM consolidation 拆成主机状态检测、VM 选择和整合过程，支持分阶段迁移调度。", "https://doi.org/10.1016/j.phycom.2022.101925"),
        ("Huang and Ontanon, 2022", "Invalid action masking 依据，支撑 DQN/PPO 在大量非法 VM-host 组合下使用动作掩码。", "https://doi.org/10.32473/flairs.v35i.130584"),
        ("Zhang et al., 2020; Fan et al., 2021", "HPC 中 DRL 调度依据，用于保留原论文作业层 backfilling 与 DQN 调度背景。", "https://arxiv.org/abs/1910.08925 / https://arxiv.org/abs/2102.06243"),
    ]
    for key, desc, url in refs:
        lines.append(f"- **{key}**：{desc} 链接：{url}\n")

    lines.append("\n## 后续章节需要同步改动的提醒\n")
    lines.append("- 第 2 章需要新增风险预测模型、DQN/PPO 直接迁移动作、动作掩码和奖励函数。\n")
    lines.append("- 第 3 章需要把 CloudSim 实验配置改成 PlanetLab 20110303、800 hosts、1052 VMs、43200 s、300 s 调度间隔。\n")
    lines.append("- 第 4 章需要接入现有 RF/GBDT/XGBoost+DQN/PPO/PPO-balanced 实验结果。\n")
    lines.append("- 原来的 VAE/WAE/GRU 标准公式建议压缩或移到附录，避免冲淡 VM 迁移主线。\n")
    OUT_MD.write_text("".join(lines), encoding="utf-8")


def main() -> None:
    replace_chapter_one()
    write_md()
    print(OUT_DOCX)
    print(OUT_MD)


if __name__ == "__main__":
    main()
