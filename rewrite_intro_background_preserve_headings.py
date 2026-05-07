from __future__ import annotations

import shutil
import zipfile
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path


ROOT = Path(r"E:\HPC")
SRC = next(p for p in ROOT.glob("others - *.docx") if "integrated" not in p.name)
OUT_DOCX = ROOT / "others_intro_background_preserve_headings_modified.docx"
OUT_MD = ROOT / "Introduction_Background_保留标题格式_中英对照与修改说明.md"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"
ET.register_namespace("w", W_NS)


def q(tag: str) -> str:
    return f"{{{W_NS}}}{tag}"


def node_text(node: ET.Element) -> str:
    return "".join(t.text or "" for t in node.findall(f".//{q('t')}")).strip()


def set_run_font_arial_11(run: ET.Element) -> None:
    rpr = run.find(q("rPr"))
    if rpr is None:
        rpr = ET.Element(q("rPr"))
        run.insert(0, rpr)
    fonts = rpr.find(q("rFonts"))
    if fonts is None:
        fonts = ET.SubElement(rpr, q("rFonts"))
    for key in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(q(key), "Arial")
    sz = rpr.find(q("sz"))
    if sz is None:
        sz = ET.SubElement(rpr, q("sz"))
    sz.set(q("val"), "22")
    sz_cs = rpr.find(q("szCs"))
    if sz_cs is None:
        sz_cs = ET.SubElement(rpr, q("szCs"))
    sz_cs.set(q("val"), "22")


def body_para(text: str, template: ET.Element | None = None) -> ET.Element:
    p = ET.Element(q("p"))
    if template is not None:
        ppr = template.find(q("pPr"))
        if ppr is not None:
            p.append(deepcopy(ppr))
    r = ET.SubElement(p, q("r"))
    set_run_font_arial_11(r)
    t = ET.SubElement(r, q("t"))
    t.set(f"{{{XML_NS}}}space", "preserve")
    t.text = text
    return p


section_body: dict[str, list[tuple[str, str, str]]] = {
    "Introduction": [
        (
            "High-performance computing systems and cloud data centers execute scientific simulations, engineering workloads, data analytics, and artificial intelligence applications under limited computing, memory, network, and energy resources. Scheduling decisions therefore affect not only job waiting time and resource utilization, but also host energy consumption, virtual machine migration overhead, and service-level agreement (SLA) risk. Classical queueing policies and virtual machine consolidation policies provide practical baselines, but their fixed decision rules often become insufficient when workload intensity, host utilization, and runtime demand change over time.",
            "高性能计算系统和云数据中心在有限计算、内存、网络和能源资源下运行科学仿真、工程负载、数据分析和人工智能应用。因此调度决策不仅影响作业等待时间和资源利用率，也影响主机能耗、虚拟机迁移开销和 SLA 风险。传统队列策略和虚拟机整合策略提供了实用基线，但当负载强度、主机利用率和运行需求变化时，固定规则往往不足。",
            "替换原来偏单一 HPC 调度的开头，把后续 CloudSim 虚拟机迁移实验也纳入引言范围。",
        ),
        (
            "This dissertation studies scheduling optimization through a prediction-assisted deep reinforcement learning framework. The work contains two connected decision levels. At the job level, runtime prediction is used to support backfilling decisions in an HPC queue. At the resource level, host-risk prediction and reinforcement learning are used to improve energy-aware virtual machine migration in CloudSim. The revised dissertation places greater emphasis on the resource-level problem because it directly studies the trade-off among energy consumption, SLA violation, migration cost, and load balancing.",
            "本文通过预测辅助的深度强化学习框架研究调度优化。该工作包含两个关联决策层次：作业层使用运行时间预测支持 HPC 队列回填；资源层使用主机风险预测和强化学习改进 CloudSim 中的能耗感知虚拟机迁移。修订后的论文更强调资源层问题，因为它直接研究能耗、SLA、迁移成本和负载均衡的权衡。",
            "说明新论文重点从宽泛双分支收束到资源层 VM 迁移，但不完全删除原作业层工作。",
        ),
        (
            "The resource-level method is organized as a progressive design. First, heuristic and multi-objective optimization policies such as threshold-based consolidation and MOACO provide interpretable scheduling baselines. Second, a DQN controller can be placed above MOACO to select objective-weight modes, allowing reinforcement learning to adjust the optimizer's preference without directly selecting migrations. Third, the revised method moves one step further: RF, GBDT, or XGBoost predicts the set of source hosts that require migration, and DQN or PPO then learns the concrete migration action, namely which VM should be moved and which target host should receive it.",
            "资源层方法被组织为递进式设计：第一阶段使用阈值整合和 MOACO 等启发式/多目标优化方法作为可解释基线；第二阶段把 DQN 放在 MOACO 上方选择目标权重模式；第三阶段进一步使用 RF/GBDT/XGBoost 预测需要迁移的源主机集合，再由 DQN 或 PPO 学习具体迁移动作，即迁移哪个 VM、迁移到哪个目标主机。",
            "建立你要求的递进脉络：从启发式调度，到 DQN 调权重，再到 DQN/PPO 直接迁移动作选择。",
        ),
        (
            "This design follows the original motivation of Deep Q-Networks, where a neural network approximates action values from state observations and learns control through interaction (Mnih et al., 2015). However, VM migration differs from Atari control because its action space is dynamic and strongly constrained. Many VM-host pairs are invalid because of CPU, memory, bandwidth, safety-threshold, or migration-state constraints. Therefore, the revised method uses candidate construction and action masking so that DQN and PPO evaluate only feasible migration actions. PPO and PPO-balanced are included as policy-gradient comparisons rather than replacements for the main DQN method.",
            "该设计继承 DQN 的基本思想：神经网络根据状态观测近似动作价值，并通过交互学习控制策略。但 VM 迁移不同于 Atari 控制，因为其动作空间动态且受约束。许多 VM-主机组合会因 CPU、内存、带宽、安全阈值或迁移状态约束而非法。因此修订方法使用候选构造和动作掩码，使 DQN 和 PPO 只评价可行迁移动作。PPO 和 PPO-balanced 是策略梯度对比方法，不替代主方法 DQN。",
            "引入 DQN 老祖论文，同时解释为什么你的实现需要动作掩码，以及 PPO 在论文中的定位。",
        ),
        (
            "The main research question is therefore not whether deep reinforcement learning should replace all scheduling logic. Instead, the dissertation asks where learning should be placed in a scheduling pipeline. The experiments compare learning as a high-level weight controller, learning as a direct migration-action selector, and learning under different risk-prediction front ends. This makes it possible to evaluate whether stronger decision autonomy improves the energy-SLA-migration trade-off, or whether a more constrained and interpretable learning role is preferable.",
            "本文核心问题不是 DRL 是否应替代所有调度逻辑，而是学习模块应该放在调度流水线中的哪个位置。实验比较三种角色：高层权重控制器、直接迁移动作选择器，以及不同风险预测前端下的学习策略。这样可以评价更强的决策自主性是否改善能耗-SLA-迁移权衡，或者更受约束、更可解释的学习角色是否更合适。",
            "把论文从算法堆叠整理成清晰研究问题。",
        ),
    ],
    "1.2  Background Research": [
        (
            "This section reviews the research areas that support the revised dissertation: HPC task scheduling, prediction-assisted scheduling, energy-aware virtual machine scheduling, and deep reinforcement learning for constrained migration decisions. These areas are connected by a common idea: prediction or learning is used to improve decisions that are otherwise made by fixed rules.",
            "本节综述支撑修订论文的研究方向：HPC 任务调度、预测辅助调度、能耗感知虚拟机调度，以及面向受约束迁移决策的深度强化学习。这些方向由一个共同思想连接：使用预测或学习改进原本由固定规则完成的调度决策。",
            "保留背景研究小标题，但让背景内容服务于新的 DQN/PPO VM 迁移主线。",
        ),
    ],
    "1.2.1 High-Performance Computing Task Scheduling": [
        (
            "HPC task scheduling assigns submitted jobs to limited computing resources while considering queue order, requested nodes, runtime estimates, and system utilization. EASY backfilling remains an important baseline because it reserves a start time for the head job while allowing later jobs to run earlier if they do not delay that reservation (Lifka, 1995; Mu'alem and Feitelson, 2001). Recent DRL-based HPC schedulers, such as RLScheduler and DRAS, show that learning-based agents can improve queue decisions when state information and reward design are carefully defined (Zhang et al., 2020; Fan et al., 2021).",
            "HPC 任务调度需要在队列顺序、请求节点数、运行时间估计和系统利用率之间将作业分配给有限资源。EASY Backfilling 是重要基线，因为它为队首作业保留开始时间，同时允许后续作业在不延迟预约的情况下提前运行。RLScheduler 和 DRAS 等 DRL-HPC 调度研究说明，在状态与奖励设计合理时，学习型智能体可以改善队列决策。",
            "压缩原作业层背景，使其保留但不喧宾夺主。",
        ),
    ],
    "1.2.2 Runtime Prediction and Workload Modelling": [
        (
            "Prediction is useful in scheduling because it reduces uncertainty before the scheduler selects an action. At the job level, runtime prediction improves backfilling by estimating how long candidate jobs will occupy reserved resources. At the resource level, host-risk prediction identifies which physical hosts are likely to require migration in the next scheduling cycle. This dissertation therefore uses prediction in two analogous ways: runtime prediction narrows job-level uncertainty, while RF, GBDT, and XGBoost risk predictors narrow the VM-migration decision scope by producing the source-host set H_src(t).",
            "预测对调度有用，是因为它在调度器选择动作前降低不确定性。在作业层，运行时间预测估计候选作业占用预约资源的时长，从而改进回填；在资源层，主机风险预测识别下一调度周期可能需要迁移的物理主机。因此本文以类似方式使用预测：运行时间预测降低作业层不确定性，RF/GBDT/XGBoost 风险预测器通过产生源主机集合 H_src(t) 缩小 VM 迁移决策范围。",
            "在不改小标题文字的前提下，把原来的 runtime/workload modelling 扩展为风险预测的理论入口。",
        ),
        (
            "Tree-based models are suitable for the risk-prediction stage because host-risk labels are derived from structured CloudSim state records, including utilization statistics, VM-count ratios, migration feasibility, and overload indicators. Random Forest provides robust bagging-based classification, GBDT captures nonlinear feature interactions through additive boosting, and XGBoost provides an efficient regularized boosting implementation. In this framework, the prediction model does not execute migrations; it only identifies candidate source hosts. The reinforcement learning policy remains responsible for selecting the VM and destination host.",
            "树模型适合风险预测阶段，因为主机风险标签来自结构化 CloudSim 状态记录，包括利用率统计、VM 数量比例、迁移可行性和过载指标。Random Forest 提供稳健的 bagging 分类，GBDT 通过加性 boosting 捕获非线性特征交互，XGBoost 提供高效正则化 boosting 实现。在该框架中，预测模型不执行迁移，只识别候选源主机；VM 和目标主机选择仍由强化学习策略完成。",
            "明确 RF/GBDT/XGBoost 与 DQN/PPO 的职责边界。",
        ),
    ],
    "1.2.3 Energy-Aware Virtual Machine Scheduling": [
        (
            "Energy-aware VM scheduling consolidates workloads onto fewer active hosts to reduce idle power, but aggressive consolidation can cause overload, migration overhead, and SLA violations. CloudSim and its power module provide a widely used environment for evaluating such policies under controlled host, VM, workload, and power-model settings (Buyya et al., 2009; Calheiros et al., 2011). Beloglazov and Buyya's VM consolidation work established common CloudSim baselines such as threshold-based overload detection and VM selection policies including MMT, which remain useful comparison points for energy-SLA trade-off studies (Beloglazov and Buyya, 2012).",
            "能耗感知 VM 调度通过将负载整合到更少活动主机上降低空闲功耗，但激进整合可能导致过载、迁移开销和 SLA 违约。CloudSim 及其 power 模块提供了常用仿真环境，可在受控主机、VM、工作负载和功耗模型设置下评价策略。Beloglazov 和 Buyya 的 VM 整合工作建立了阈值过载检测和 MMT 等常用 CloudSim 基线，是能耗-SLA 权衡研究的重要对比点。",
            "连接你当前实验中的 THR+MMT、CloudSim power、PlanetLab 配置与经典文献。",
        ),
        (
            "Recent VM-consolidation studies increasingly use prediction and DRL to handle dynamic workloads. Wang et al. (2021) modelled energy-efficient VM scheduling as a DRL-based resource optimization problem balancing energy and QoS. Zeng et al. (2022) proposed ADVMC, combining VM selection with prediction-aware DRL placement. AVMC further treats VM consolidation as a process involving host-state detection, VM selection, and VM consolidation, with the objective of saving energy while minimizing SLA violations. These studies support the dissertation's decision to separate source-host identification from VM-destination selection.",
            "近期 VM 整合研究越来越多使用预测与 DRL 处理动态负载。Wang 等将能效 VM 调度建模为基于 DRL 的资源优化问题，以平衡能耗和 QoS；Zeng 等提出 ADVMC，将 VM 选择和预测感知 DRL 放置结合；AVMC 进一步把 VM 整合拆成主机状态检测、VM 选择和整合过程，以节能并减少 SLA 违约。这些研究支持本文将源主机识别和 VM-目标主机选择分离的设计。",
            "加入之前调研过的 2021-2022 VM 整合/DRL 文献依据。",
        ),
    ],
    "1.2.4 Deep Reinforcement Learning for Scheduling Optimization": [
        (
            "Deep reinforcement learning is suitable for migration scheduling because VM placement decisions are sequential, state-dependent, and affected by delayed consequences. A migration that reduces overload immediately may increase future energy consumption or cause additional migration overhead. DQN handles this type of discrete action-value learning by approximating Q(s,a) with a neural network and updating it through temporal-difference targets (Mnih et al., 2015). In the revised resource-level design, DQN evaluates feasible migration pairs a_t=(v_j,h_d), where v_j is a VM on a predicted source host and h_d is a feasible destination host.",
            "深度强化学习适合迁移调度，因为 VM 放置决策具有序列性、状态依赖性，并受延迟后果影响。某个迁移可能立即降低过载，但未来增加能耗或迁移开销。DQN 通过神经网络近似 Q(s,a)，并使用时序差分目标更新，适合这种离散动作价值学习。在修订后的资源层设计中，DQN 评价可行迁移对 a_t=(v_j,h_d)，其中 v_j 是预测源主机上的 VM，h_d 是可行目标主机。",
            "在原小标题下加入你的核心动作定义。",
        ),
        (
            "PPO is introduced as a comparison because it represents a policy-gradient alternative to value-based DQN. Instead of selecting the maximum Q-value action, PPO learns a probability distribution over feasible actions and updates the policy with a clipped objective to improve stability. Since the VM-host action space contains many invalid combinations, action masking is required so that both DQN and PPO evaluate only legal actions. This follows the broader principle studied by Huang and Ontanon (2022), who show that invalid action masking is important when policy-gradient agents operate in large discrete action spaces with many infeasible actions.",
            "PPO 作为对比方法加入，因为它代表了不同于 DQN 价值学习的策略梯度路线。PPO 不是选择最大 Q 值动作，而是学习可行动作上的概率分布，并通过 clipped objective 提高策略更新稳定性。由于 VM-主机动作空间有大量非法组合，DQN 和 PPO 都需要动作掩码，只评价合法动作。这与 Huang 和 Ontanon 对 invalid action masking 的研究一致。",
            "解释 PPO 为什么可以用于对比，以及动作掩码为什么对论文有必要。",
        ),
        (
            "The revised dissertation positions PPO-balanced as an ablation-style improvement rather than the main method. PPO-balanced reduces excessive exploration, adds an energy-aware prior to the actor logits, and increases the penalty on negative-advantage actions. This design tests whether the original PPO's extremely low SLA can be made more balanced by discouraging high-energy or low-reward migration choices. The final comparison among DQN, PPO, and PPO-balanced is therefore a study of different reinforcement learning decision mechanisms under the same risk-prediction front end.",
            "修订后的论文将 PPO-balanced 定位为消融式改进，而不是主方法。PPO-balanced 降低过度探索，在 Actor logits 中加入节能先验，并增强负 Advantage 动作惩罚。该设计用于检验原始 PPO 的极低 SLA 是否能通过抑制高能耗或低奖励迁移动作变得更均衡。DQN、PPO 和 PPO-balanced 的最终对比，就是在相同风险预测前端下比较不同强化学习决策机制。",
            "为后续实验结果中 PPO SLA 很低但能耗差、PPO-balanced 更均衡的现象提前铺垫。",
        ),
    ],
}


def replace_range(body: ET.Element, start: int, end: int, new_nodes: list[ET.Element]) -> None:
    body[start:end] = new_nodes


def main() -> None:
    shutil.copyfile(SRC, OUT_DOCX)
    with zipfile.ZipFile(OUT_DOCX, "r") as zin:
        files = {name: zin.read(name) for name in zin.namelist()}

    root = ET.fromstring(files["word/document.xml"])
    body = root.find(q("body"))
    assert body is not None
    children = list(body)
    texts = [node_text(child) for child in children]

    chapter_starts = [i for i, text in enumerate(texts) if text == "Chapter 1 Introduction and Background Research"]
    if not chapter_starts:
        raise RuntimeError("Chapter 1 heading not found.")
    chapter_start = chapter_starts[-1]
    chapter_end = next(i for i, text in enumerate(texts) if i > chapter_start and text == "Chapter 2 Methodology")

    headings = [
        "Introduction",
        "1.2  Background Research",
        "1.2.1 High-Performance Computing Task Scheduling",
        "1.2.2 Runtime Prediction and Workload Modelling",
        "1.2.3 Energy-Aware Virtual Machine Scheduling",
        "1.2.4 Deep Reinforcement Learning for Scheduling Optimization",
    ]
    heading_positions: list[tuple[str, int]] = []
    for heading in headings:
        pos = next(i for i, text in enumerate(texts) if chapter_start < i < chapter_end and text == heading)
        heading_positions.append((heading, pos))

    # Replace from bottom to top so earlier indexes remain valid.
    for idx in range(len(heading_positions) - 1, -1, -1):
        heading, heading_pos = heading_positions[idx]
        content_start = heading_pos + 1
        content_end = heading_positions[idx + 1][1] if idx + 1 < len(heading_positions) else chapter_end
        template = children[content_start] if content_start < content_end else None
        new_nodes = [body_para(en, template) for en, _, _ in section_body[heading]]
        replace_range(body, content_start, content_end, new_nodes)

    files["word/document.xml"] = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    with zipfile.ZipFile(OUT_DOCX, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)

    lines = [
        "# Introduction and Background Research 中英对照与修改说明（保留标题格式版）\n\n",
        "## 修改原则\n\n",
        "- 大标题 `Chapter 1 Introduction and Background Research` 未修改。\n",
        "- 原有小标题文本未修改，小标题段落和样式未替换。\n",
        "- 只替换每个小标题下面的正文内容。\n",
        "- 新增/替换的正文 run 字体设置为 Arial，字号 11 pt。\n",
        f"- 输出 Word：`{OUT_DOCX.name}`。\n\n",
    ]
    for heading in headings:
        lines.append(f"## {heading}\n\n")
        for n, (en, zh, why) in enumerate(section_body[heading], 1):
            lines.append(f"### 段落 {n}\n\n")
            lines.append("**English**\n\n")
            lines.append(en + "\n\n")
            lines.append("**中文理解**\n\n")
            lines.append(zh + "\n\n")
            lines.append("**为什么这样修改**\n\n")
            lines.append(why + "\n\n")
    lines.append("## 引用依据提示\n\n")
    lines.append("- Mnih et al. (2015)：DQN 原始论文，可作为 DQN 动作价值学习依据。\n")
    lines.append("- Buyya et al. (2009), Calheiros et al. (2011)：CloudSim 仿真平台依据。\n")
    lines.append("- Beloglazov and Buyya (2012)：CloudSim VM consolidation、THR/MMT、能耗-SLA 权衡经典依据。\n")
    lines.append("- Wang et al. (2021), Zeng et al. (2022), AVMC (2022)：DRL/预测感知 VM consolidation 依据。\n")
    lines.append("- Huang and Ontanon (2022)：invalid action masking 依据，支撑 DQN/PPO 动作掩码。\n")
    lines.append("- Zhang et al. (2020), Fan et al. (2021)：HPC 中 DRL 调度依据，用于保留作业层背景。\n")
    OUT_MD.write_text("".join(lines), encoding="utf-8")
    print(OUT_DOCX)
    print(OUT_MD)


if __name__ == "__main__":
    main()
