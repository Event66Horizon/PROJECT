from __future__ import annotations

import zipfile
from pathlib import Path
from xml.sax.saxutils import escape


OUT = Path(r"E:\HPC")
DOCX = OUT / "others_中文翻译版_清洗稿.docx"
ANALYSIS = OUT / "论文与DQN_PPO工作整合分析.md"


def p(text: str = "", style: str | None = None, center: bool = False) -> str:
    ppr = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if center:
        ppr.append('<w:jc w:val="center"/>')
    ppr_xml = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
    return f'<w:p>{ppr_xml}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'


def make_docx(paragraphs: list[tuple[str, str | None]]) -> None:
    tmp_parts = []
    for text, style in paragraphs:
        tmp_parts.append(p(text, style))
    body = "".join(tmp_parts)
    body += '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>'
    document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<w:body>{body}</w:body></w:document>'''
    styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="宋体"/><w:sz w:val="21"/></w:rPr><w:pPr><w:spacing w:after="120" w:line="360" w:lineRule="auto"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:rPr><w:b/><w:rFonts w:eastAsia="黑体"/><w:sz w:val="36"/></w:rPr><w:pPr><w:jc w:val="center"/><w:spacing w:after="240"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:rPr><w:b/><w:rFonts w:eastAsia="黑体"/><w:sz w:val="30"/></w:rPr><w:pPr><w:spacing w:before="360" w:after="180"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:rPr><w:b/><w:rFonts w:eastAsia="黑体"/><w:sz w:val="26"/></w:rPr><w:pPr><w:spacing w:before="240" w:after="120"/></w:pPr></w:style>
</w:styles>'''
    content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''
    rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''
    doc_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''
    if DOCX.exists():
        DOCX.unlink()
    with zipfile.ZipFile(DOCX, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/_rels/document.xml.rels", doc_rels)
        z.writestr("word/document.xml", document_xml)
        z.writestr("word/styles.xml", styles_xml)


translation: list[tuple[str, str | None]] = [
    ("当前论文中文译文（清洗稿）", "Title"),
    ("原文档：others - 副本.docx。本译文按照原论文的主要章节顺序整理，去除了封面模板噪声、目录页码噪声和被转义的隐藏 XML 片段；公式保留原编号占位，便于后续统一使用 Word 公式或 LaTeX 重新排版。", None),
    ("题目：基于深度强化学习的高性能计算任务调度优化", "Heading1"),
    ("作者：Haoyang Xie。本科专业：计算机科学。课程项目：XJCO3931 Project。", None),
    ("摘要", "Heading1"),
    ("任务调度是高性能计算中的关键问题，因为调度决策会直接影响作业等待时间、资源利用率、能耗、虚拟机迁移和服务质量。EASY Backfilling、基于信任的运行时间修正、基于阈值的虚拟机整合以及启发式迁移策略等传统方法在特定场景中有效，但其固定规则限制了它们在动态负载压力和运行时间不确定性下的适应能力。", None),
    ("本文围绕高性能计算任务调度构建了一个双分支的深度强化学习辅助框架，实验基础包括 Blue Waters 工作负载数据和 CloudSim 仿真。系统实现了工作负载预处理、合成负载生成、运行时间预测、能耗感知虚拟机调度、回填调度仿真、批量执行以及基于 CSV 的结果记录。工作负载建模阶段使用参数分布拟合、VAE、WAE 和 TVAE 等方法复现资源需求、提交间隔、运行时间、墙钟时间和作业状态等关键特征。", None),
    ("第一条分支关注能耗感知虚拟机调度。基于 CloudSim 功耗仿真，项目实现了复现基线、短长历史预测融合策略、多目标蚁群优化策略以及 DRL 引导的 MOACO 策略。短长预测策略结合近期利用率波动、长期利用率趋势和未来过载风险以改进过载检测。MOACO 将虚拟机迁移建模为同时涉及能耗、主机利用率、迁移开销和过载压力的多目标问题。DRL 引导的 MOACO 进一步使用 DQN 控制器选择目标权重模式，从而在节能、SLA 保护和迁移减少之间实现自适应偏好控制。", None),
    ("第二条分支关注基于运行时间预测的 HPC 回填调度。本文实现并比较了用户提供的运行时间估计、基于信任的运行时间修正、复杂度路由的 GBDT 预测和基于 GRU 的信任序列预测。CR-GBDT 将作业划分为不同复杂度组并分别训练预测模型，GRU 则根据历史作业行为建模用户信任演化。此外，本文实现了一个基于 DQN 的回填调度器，使其观测队列状态、可用节点、预约窗口、运行作业和候选作业特征，然后选择候选作业进行回填或跳过动作。", None),
    ("总体而言，本文将 DRL 引入两个高层决策点：作业层面的自适应回填选择，以及资源层面的 MOACO 目标权重控制。框架使用作业级指标和资源级指标进行评价，包括等待时间、周转时间、慢化率、makespan、利用率、回填作业数、能耗、SLA 违约和迁移次数。该项目为将工作负载建模、运行时间预测、启发式优化和深度强化学习结合到 HPC 调度优化中提供了一个可运行的实现和实验基础。", None),
    ("致谢", "Heading1"),
    ("我感谢项目导师 Like 在整个项目过程中提供的指导、建议和支持。他的建议帮助我明确研究方向，并围绕预测辅助的分层深度强化学习调度框架组织论文结构，也帮助我把工作负载建模、运行时间预测、能耗感知虚拟机调度和 DRL 决策连接成一个相对完整的研究结构。", None),
    ("我也感谢 Xinxiang Yuan 在项目开发过程中的讨论和支持，尤其是在优化算法选择与实现方面，包括将蚁群优化用于调度和迁移决策。最后，感谢同学、朋友以及所有支持我完成本论文的人。", None),
    ("第1章 引言与背景研究", "Heading1"),
    ("高性能计算系统支持科学仿真、工程计算、大规模数据分析和人工智能负载。不同用户提交的作业会竞争有限的处理器、节点、内存和执行窗口，因此任务调度会直接影响等待时间、周转时间、利用率、吞吐量和服务质量。FCFS 和 EASY Backfilling 等经典机制提供了实用的队列管理基础，而后续研究进一步强调了运行时间估计、工作负载建模和动态负载下自适应调度的重要性。", None),
    ("HPC 调度之所以困难，是因为真实工作负载具有异构性、不确定性和时间变化性。作业在请求节点数、运行时间、提交间隔、用户行为和资源需求方面差异明显，而用户提供的墙钟时间估计往往不准确，这会削弱回填决策效果。在虚拟化或云仿真环境中，调度还与虚拟机放置、迁移开销、主机利用率、能耗和 SLA 违约相关，因此资源层面的调度本质上是一个多目标优化问题。", None),
    ("本文通过一个双分支 DRL 辅助框架研究 HPC 任务调度。一个分支关注基于运行时间预测的回填调度，使用信任修正、复杂度路由 GBDT、GRU 预测和 DQN 回填调度器改善作业级决策。另一个分支关注 CloudSim 中的能耗感知虚拟机调度，使用短长过载预测、多目标蚁群优化和 DRL 引导的目标控制提高资源层效率。", None),
    ("1.2 背景研究", "Heading2"),
    ("高性能计算任务调度需要在作业顺序、资源需求、运行时间估计和系统利用率之间做出分配决策。常见策略包括先来先服务、优先级调度和回填调度。EASY Backfilling 为队首作业保留开始时间，同时允许后续作业在不延迟该预约的条件下提前运行。它比保守回填更简单灵活，但性能强烈依赖运行时间估计准确性。", None),
    ("运行时间预测通过减少对保守或不准确用户估计的依赖来改善 HPC 调度。历史预测方法利用以往执行记录和相似应用记录估计未来运行时间，机器学习方法进一步利用作业属性、用户历史、资源请求和执行行为，为异构负载提供更自适应的估计。工作负载建模同样重要，因为调度评估需要真实且可复现的轨迹。", None),
    ("在云计算和虚拟化背景下，HPC 负载也可以在虚拟化或云仿真环境中研究。此时调度不仅关联等待时间和利用率，也关联能耗、虚拟机放置、迁移成本和 SLA 违约。能耗感知虚拟机调度通常将工作负载整合到更少的活动主机上，并使空闲或低利用率主机进入低功耗状态，但过度整合可能引发过载、性能下降和 SLA 违约。", None),
    ("深度强化学习为自适应调度提供了一种学习型方法。智能体观测系统状态、采取动作、获得奖励反馈，并通过重复交互更新策略。调度问题具有序列性、状态依赖性和延迟反馈，因此适合用强化学习建模。本文在作业层使用 DQN 选择回填候选作业，在资源层使用 DQN 为 MOACO 选择目标权重模式。", None),
    ("第2章 方法设计", "Heading1"),
    ("2.2 工作负载建模与轨迹构造", "Heading2"),
    ("本文将工作负载轨迹表示为提交作业序列。每条作业记录包括作业标识、用户标识、请求 GPU 数、CPU 数、节点数、提交间隔、实际运行时间、墙钟时间估计和作业状态。建模前需要将数值字段转换为有效数值，将资源字段取整，裁剪负值，并保证 wall_time 不小于 run_time。", None),
    ("分段参数建模按照运行时间范围、资源类别和作业状态划分作业，并在每个分段中拟合候选分布，包括指数分布、Gamma 分布、Weibull 分布、对数正态分布和 log-logistic 分布。当某个分段样本不足时，方法回退到更粗粒度分段或全局分布。该方法保持了模型可解释性，同时保留了不同作业组之间的异构性。相关公式保留为 [2-1] 至 [2-3]。", None),
    ("深度生成模型也用于构造合成工作负载轨迹。VAE 将工作负载记录映射到潜变量分布并重构输入，其目标函数包括重构项和 KL 正则项。WAE 用聚合后验与先验之间的分布匹配替代逐点 KL 正则，在本文中通过 MMD 惩罚实现。TVAE 作为面向表格数据的生成基线，用于比较参数方法、VAE 和 WAE 的生成效果。相关公式保留为 [2-4] 至 [2-5]。", None),
    ("合成负载质量通过与真实分布比较来评价。数值字段使用 Kolmogorov-Smirnov 统计量和 Wasserstein 距离，类别字段使用总变差距离比较状态分布。KS 衡量累计分布差异，Wasserstein 衡量整体数值分布位移，TVD 衡量类别分布偏差。相关公式保留为 [2-6] 至 [2-8]。", None),
    ("2.3 面向 HPC 回填的运行时间预测", "Heading2"),
    ("本节描述用于 HPC 回填的运行时间估计方法，目标是比原始用户墙钟时间估计更可靠地估计作业运行时间。最简单的估计是用户提供的墙钟时间，即 JRR。为了降低用户估计不准确的影响，基于信任的修正方法根据历史实际运行时间与用户估计之间的比例调整估计值。该方法提供了一个简单的历史感知修正机制，并作为预测辅助调度的重要基线。相关公式保留为 [2-9] 至 [2-11]。", None),
    ("CR-GBDT 面向异构 HPC 作业设计。它不是训练一个全局预测器，而是先计算复杂度分数，再将作业路由到简单组和复杂组，并为不同组训练独立的 GBDT 模型。预测目标是运行时间修正比例，最终运行时间由用户估计和预测修正比例共同计算。该路由设计使模型能够适应不同复杂度作业，减少单一全局预测器对全部负载类型的限制。相关公式保留为 [2-12] 至 [2-16]。", None),
    ("GRU 被用作序列化运行时间修正模型，用于根据历史作业序列建模用户信任演化，并为当前运行时间估计预测修正值。GRU 的更新门、重置门、候选隐藏状态和最终隐藏状态对应公式 [2-17] 至 [2-20]。", None),
    ("2.4 能耗感知虚拟机调度", "Heading2"),
    ("资源层面的目标是在降低能耗的同时控制主机过载、迁移成本、利用率不均衡和 SLA 风险。能耗感知虚拟机调度包括三个耦合决策：过载主机检测、虚拟机选择和目标主机放置。虚拟机整合可以降低活动主机能耗，但过度整合会增加过载压力和 SLA 违约，因此本文将其视为多目标优化问题。", None),
    ("短长预测融合策略结合近期利用率波动、长期趋势和预测不确定性估计过载风险。它根据当前利用率、短窗口均值和长窗口趋势预测未来利用率，并构造过载风险分数。虚拟机选择阶段评估迁移某个 VM 后能够减少多少压力，同时惩罚迁移成本，从而优先选择能够缓解过载且迁移开销较低的 VM。相关公式保留为 [2-21] 至 [2-23]。", None),
    ("MOACO 将虚拟机放置建模为候选 VM 到主机分配的搜索问题。算法先从风险主机中选择待迁移 VM，构建候选目标主机集合，再通过蚁群搜索构造和评价迁移方案。候选方案由加权目标函数评价，目标包括能耗、目标利用率偏差、迁移成本和过载压力。蚁群搜索根据 pheromone 和启发式吸引度计算 VM 分配到主机的概率；如果无法得到可行方案，则使用贪心回退。相关公式保留为 [2-24] 至 [2-25]。", None),
    ("2.5 基于 DQN 的调度决策建模", "Heading2"),
    ("本文将 DQN 用作两个调度场景中的高层决策机制。作业层面，DQN 在 EASY Backfilling 规则下选择回填候选作业；资源层面，DQN 为 MOACO 优化器选择目标权重模式。在两个场景中，DQN 都不替代底层调度器，而是在较紧凑的动作空间中学习自适应决策。", None),
    ("调度决策过程被形式化为马尔可夫决策过程，包含状态空间、动作空间、奖励函数、状态转移和折扣因子。DQN 逼近动作价值函数，并通过目标值和损失函数进行更新。学习策略在训练期间保留探索，同时选择估计价值最高的动作。相关公式保留为 [2-26] 至 [2-28]。", None),
    ("作业层 DQN 使用第 2.3 节得到的运行时间估计选择可行回填作业。EASY Backfilling 首先为队首作业保留开始时间，后续作业只有在预计完成时间不延迟该预约时才能成为回填候选。DQN 用学习到的候选选择策略替代“第一个可行作业”规则。状态向量同时编码全局队列条件和候选作业信息，动作 0 表示跳过回填，其他动作表示选择第 k 个可行候选。奖励综合节点填充、预约窗口匹配、等待时间减少、队列深度惩罚和延迟风险反馈。相关公式保留为 [2-29] 至 [2-34]。", None),
    ("资源层 DQN 是 MOACO 的偏好控制器，而不是直接的虚拟机迁移选择器。智能体观测当前数据中心状态并选择一个目标权重模式，MOACO 再根据该模式在能耗、利用率、迁移和过载压力目标下评价候选迁移方案。状态向量包含主机利用率水平与离散程度、主机状态比例和整体压力指数；动作对应一组 MOACO 权重配置；奖励鼓励紧凑利用率，同时惩罚过载风险、能耗和碎片化。相关公式保留为 [2-35] 至 [2-37]。", None),
    ("第3章 实现与验证", "Heading1"),
    ("该框架被实现为一个可复现实验流水线，包含三个连接模块：工作负载处理、能耗感知虚拟机调度和基于运行时间预测的回填调度。Python 脚本处理工作负载生成、统计比较和运行时间预测；Java CloudSim 模块执行虚拟机调度和功耗仿真；PowerShell 脚本协调批量实验；CSV 文件存储轨迹、预测输出、调度摘要和策略级统计。", None),
    ("整体实现从 Blue Waters 工作负载轨迹开始。原始记录被处理为统一格式，包括作业身份、用户信息、资源需求、提交间隔、运行时间、墙钟时间和作业状态。运行时间预测分支将其转换为作业级调度轨迹，用于信任修正、CR-GBDT、GRU 和 DQN 回填。能耗感知分支将工作负载转换为 CloudSim 兼容的虚拟机负载，用于评价基线、短长预测融合、MOACO 和 DRL-MOACO。两个分支共享工作负载建模基础，但独立执行。", None),
    ("工作负载处理模块验证 Blue Waters 轨迹中的必要字段，包括 u_id、user、gpu_num、cpu_num、node_num、interval、run_time、wall_time 和 new_status。它进行数值转换、资源字段取整、负值裁剪和 wall_time >= run_time 约束。作业层分支将 interval 累加为 submit_time，将 node_num 转换为 requested_nodes，将 wall_time 作为用户运行时间估计，将 run_time 作为实际运行时间。资源层分支则将记录转换为 CloudSim 虚拟机负载。", None),
    ("能耗感知调度分支基于 CloudSim power 仿真框架实现。每次实验初始化主机、VM、cloudlet、分配策略、选择策略和结果收集器。基线遵循标准虚拟机整合流程：周期性监控主机利用率、检测过载主机、选择待迁移 VM、搜索目标主机、执行迁移并更新统计。短长预测融合策略改变过载检测步骤，MOACO 改变迁移规划步骤，DRL-MOACO 在 MOACO 上方增加 DQN 控制器。", None),
    ("DRL-MOACO 控制器观测八维数据中心状态，包括平均利用率、活动主机利用率、最大利用率、利用率不均衡、过载主机比例、活动主机比例、低负载主机比例和压力指数。DQN 选择预定义目标权重模式，而不是直接选择 VM 迁移。原论文表 3.1 给出 ENERGY_FIRST、BALANCED、SLA_FIRST、MIGRATION_SAVING 和 HIGH_PRESSURE 五种权重模式。", None),
    ("运行时间预测分支使用统一作业轨迹格式，包括 job_id、user_id、submit_time、requested_nodes、jrr 和 actual_runtime。JRR、信任修正、CR-GBDT、GRU 和 DQN 回填均在相同工作负载与资源配置下评价。DQN 回填调度器被集成到 EASY Backfilling 的候选选择步骤：当队首作业不能立即启动时，先估计其预约窗口，再筛选不延迟预约的可行候选，最后由 DQN 选择候选或跳过。", None),
    ("验证从数据正确性、执行稳定性、输出完整性和实验可复现性四个层面进行。数据验证检查必要列、行数、数值转换、非负资源值以及 wall_time >= run_time 约束。执行验证包括 Java CloudSim 编译检查和小规模 smoke run。输出验证检查 CSV 中是否包含所需指标。可复现性验证确保同组方法使用相同工作负载轨迹、资源容量、调度时长、策略集合和输出格式。", None),
    ("第4章 结果与评价", "Heading1"),
    ("本章从三方面评价所提出的 HPC 调度框架：工作负载轨迹相似性、作业级回填性能和资源级能耗感知虚拟机调度。评价指标包括工作负载相似度、平均等待时间、慢化率、回填事件、能耗、SLA 指标、迁移次数和执行开销。", None),
    ("在工作负载建模评价中，生成轨迹与 Blue Waters 参考轨迹进行比较，使用平均 KS 统计量、平均 Wasserstein 距离和状态总变差距离。参数方法取得最低平均 KS 值 0.0833 和最低状态 TVD 值 0.0007，说明其更好地保留了数值分布形状和作业状态分布。TVAE 取得最低 Wasserstein 距离 1452.81，但 KS 和状态 TVD 弱于参数方法。WAE 表现居中，VAE 整体最弱。因此参数轨迹最适合作为主要调度实验基础，深度生成轨迹作为补充证据。", None),
    ("作业级回填性能评价比较 JRR 基线、信任修正、GBDT 预测、GRU 预测、DQN 候选选择和 DQN 运行时间估计器选择。JRR EASY 的平均等待时间为 341.2 万秒，平均慢化率为 7709；Trust EASY 更差，等待时间增至 370.8 万秒，慢化率增至 8175。GBDT 系列表现最好，GBDT EASY 将等待时间降至 301.5 万秒，慢化率降至 6334；GBDT + DQN 进一步降至 299.8 万秒和 6291；GBDT + DQN-Estimator 最好，等待时间为 288.1 万秒，慢化率为 5864。", None),
    ("这些结果表明，最大收益来自运行时间估计质量提升，DQN 候选选择提供的是较小但有意义的二次改进。GBDT + DQN 相比 GBDT EASY 仅额外带来约 0.5 个百分点的等待时间改善和 0.6 个百分点的慢化率改善；GBDT + DQN-Estimator 的提升更明显，但它改变的不只是候选选择规则，还改变了调度器使用的运行时间估计，因此应解释为自适应运行时间估计控制带来的收益。GRU 系列结果较弱，说明 DQN 无法完全弥补低质量预测输入。", None),
    ("风险事件结果进一步解释了调度行为。JRR 回填作业数较少但无预测违约和预约延迟事件，反映其较保守。Trust EASY 回填更多作业，但预测违约、重调度和预约延迟事件最多，因此整体表现更差。GBDT 方法形成更有效的权衡：GBDT EASY 回填最多，GBDT + DQN 略微减少回填数并降低部分风险事件，说明 DQN 不是简单增加回填频率，而是在改变候选选择并降低风险暴露。", None),
    ("资源级能耗感知调度在低、中、高负载压力下评价能耗、SLA overall、迁移次数和综合权衡。Scheme5 在所有场景下能耗最低，但 SLA overall 明显更高，说明激进整合通过牺牲服务质量换取节能。IQR 和 MAD 保持较低 SLA，但不稳定地最小化能耗或迁移。MOACO 与 DRL-MOACO 位于两者之间，体现其多目标设计。", None),
    ("能耗结果表明，负载压力越高，能耗越高。Scheme5 在低、中、高压力下分别为 19.7、21.5 和 21.9 kWh。固定 MOACO 为 25.4、29.3 和 30.2 kWh，DRL-MOACO 为 25.9、29.7 和 30.6 kWh。DQN 控制版本相比固定 MOACO 有小幅能耗增加，约 1.3% 至 1.7%，说明 DRL 层并不直接降低能耗，而是略微牺牲能耗以调整优化器走向更安全的调度。", None),
    ("迁移次数结果显示，DQN 控制器并不在所有场景下降低迁移。低压和中压下，DRL-MOACO 分别比固定 MOACO 增加 18.8% 和 26.0% 的迁移；高压下则减少 2.8%。直接对比显示，低压下 DRL-MOACO 在能耗、SLA 和迁移上都略差；中压下 SLA 降低 12.1%，但能耗和迁移增加；高压下效果最明显，SLA 降低 31.8%，迁移也略降，而能耗仅增加 1.5%。这说明 DQN 控制器最有价值的场景是负载压力升高、固定 MOACO 权重不再适合的时候。", None),
    ("评价总结认为，工作负载建模确认 Blue Waters 处理轨迹适合作为主要输入；作业层结果证明运行时间预测质量直接影响回填性能，DQN 只有在预测输入可靠时才能进一步改善候选选择；资源层结果证明能耗感知虚拟机调度是多目标权衡，DRL-MOACO 的贡献不是替代 MOACO，而是在中高压力下调整目标偏好。最强结论不是 DRL 总是优于传统调度，而是当 DRL 嵌入可解释调度组件中作为自适应控制层时，可以提供有用的改进。", None),
    ("第5章 结论", "Heading1"),
    ("本文研究了面向 HPC 仿真环境的分层调度框架，处理两个相关问题：基于运行时间预测的作业级回填调度，以及资源级能耗感知虚拟机调度。主要目标是检验学习型控制，尤其是 DQN 决策，能否在不替代传统调度和优化机制可解释结构的情况下提升性能。", None),
    ("第一部分建立了统一的工作负载基础。Blue Waters 工作负载记录被处理为作业级和资源级实验使用的标准轨迹。参数生成方法最可靠地保留了主要工作负载结构，深度生成轨迹提供辅助证据而不是替代原始轨迹。", None),
    ("作业层实验表明，运行时间预测质量直接影响回填性能。复杂度路由 GBDT 在所评估的预测方法中提供最强调度输入，优于原始用户估计和信任修正。GRU 在本实验中较弱，说明更复杂的模型不一定带来更好调度质量。DQN 回填调度器通过用学习到的候选选择策略替代第一个可行候选规则，改善了 EASY Backfilling，但提升幅度中等，并且无法完全弥补弱预测输入。", None),
    ("资源层 CloudSim 实验确认，能耗感知虚拟机调度是多目标权衡。单纯最小化能耗可能增加 SLA 风险，过度保护 SLA 又可能损失节能机会。DRL-MOACO 在固定 MOACO 上方增加 DQN 控制器，控制器不直接选择迁移，而是根据当前数据中心状态选择底层优化器的目标权重模式。结果表明这种自适应控制在中高负载压力下更有用。", None),
    ("整体而言，本文支持分层 DRL 调度设计，但也强调其边界。深度强化学习在作为自适应决策层嵌入传统调度和优化机制时有价值：作业层 DQN 改善 EASY Backfilling 的候选选择，资源层 DQN 通过调整目标偏好改善 MOACO。然而，结果并不能证明 DRL 普遍优于传统调度；其效果依赖预测质量、工作负载压力、奖励设计和智能体所承担的角色。", None),
    ("未来工作", "Heading2"),
    ("未来应扩展到更多工作负载轨迹和系统配置，包括更多 HPC 轨迹、更大仿真规模、更长调度周期和重复随机种子。运行时间预测与回填分支可以加入不确定性感知预测，例如预测区间或超时概率，使 DQN 区分真正稳定的短作业和表面较短但延迟风险较高的作业。资源层 DRL-MOACO 可以探索连续权重调整、自适应压力阈值和更详细的负载状态特征，但仍应保持 DQN 引导优化器而不是完全替代优化器的结构。", None),
    ("附录与外部材料说明", "Heading1"),
    ("原文附录包括自我评价、个人反思、法律社会伦理专业问题以及外部材料说明。其核心内容是：项目形成了端到端实验结构，将 Blue Waters 工作负载、合成负载生成、运行时间预测、调度策略实现、CloudSim 仿真和 CSV 记录连接起来；项目优势在于可复现工程流程和学习型方法与传统调度方法的结合；主要限制在于范围较宽、仿真评估不能完全代表真实生产环境、工作负载数据仍有限。", None),
    ("外部材料包括 Blue Waters 工作负载数据、CloudSim 仿真框架、Python/Java/机器学习库以及学术参考文献。最终论文中应单独设置 Reference 部分统一列出，不建议在每章末尾分散说明。", None),
]


analysis_text = """# 当前论文与 DQN/PPO 虚拟机迁移工作的整合分析

## 1. 总体判断

当前论文和你后续完成的 RF/GBDT/XGBoost + DQN/PPO 虚拟机迁移工作是兼容的，但不能直接原封不动拼接。原因是当前论文的资源层方法写的是“DQN 作为 MOACO 的高层权重控制器”，也就是 DQN 只决定优化器偏好；而你现在真正完成的新工作是“风险预测模型先筛选源主机，DQN/PPO 直接在候选迁移动作中选择 VM 与目标主机组合”。这两者都属于资源层 VM 迁移调度，但智能体承担的角色不同。

如果直接加入，会出现逻辑冲突：原论文说 DQN 不直接选择 VM 迁移，只选择 MOACO 权重；新工作却说 DQN/PPO 直接输出迁移动作 a_t=(v_j,h_d)。因此必须重构资源层方法章节，把它们组织为递进关系，而不是并列堆叠。

## 2. 推荐主线

建议把论文主线改成：

1. 第一阶段：传统/启发式调度器与多目标优化方法。
   这一阶段包括 THR+MMT、短长预测、MOACO、DRL-MOACO。重点说明传统方法可解释、稳定，但依赖固定规则或固定动作结构。

2. 第二阶段：DQN 作为高层控制器。
   这一阶段保留当前论文中的 DRL-MOACO：DQN 不直接做迁移，只选择 MOACO 权重。它的意义是证明“强化学习可以先从调节优化偏好开始介入调度”。

3. 第三阶段：风险预测 + 端到端迁移动作选择。
   这是你现在真正新的工作。RF/GBDT/XGBoost 先预测风险主机集合 H_src(t)，然后 DQN/PPO 在源主机上的 VM 与目标主机之间学习迁移组合。这里智能体从“调权重”升级为“直接调度器”。

这样就形成递进脉络：从纯启发式调度，到 RL 控制启发式优化器权重，再到 RL 直接决定迁移动作。

## 3. 这个脉络是否可行

可行，而且比单独写某一个方法更有层次。它可以回答一个清晰研究问题：强化学习在资源调度中究竟应该放在什么位置？是作为底层调度器，还是作为高层控制器，还是作为与预测模型结合的直接迁移决策器？

当前论文已经有“DQN 不替代底层调度器，而是作为自适应控制层”的理论基础。新工作则可以作为进一步实验：当我们把 DQN 从权重控制推进到直接迁移动作选择时，是否能获得更好的 SLA、迁移次数或综合奖励？PPO 则用于验证策略梯度方法在相同动作掩码和候选动作空间下的表现。

## 4. 需要大改的地方

### 4.1 摘要需要重写

现在摘要说资源层是 DRL-guided MOACO。加入新工作后，摘要必须说明资源层包含两类强化学习角色：

- DQN-guided MOACO：强化学习作为优化权重控制器；
- Risk prediction + DQN/PPO migration scheduler：强化学习直接选择 VM 与目标主机迁移组合。

否则读者会以为后面的 DQN/PPO 实验突然出现。

### 4.2 第 2 章方法需要重构

当前第 2 章公式较多，而且部分公式只是常规定义，贡献度不高。建议保留必要公式，删除或压缩以下内容：

- VAE/WAE/TVAE 详细目标函数可以压缩。除非你的论文核心仍然强调工作负载生成，否则这些公式会分散主线。
- GRU 门控公式可以删除或移到附录。它是标准模型公式，不是你的核心贡献。
- DQN 通用 Bellman 公式保留即可，不需要在多个地方重复。
- VM 资源约束、能耗、迁移时间、SLA、奖励函数、动作空间必须保留，因为它们直接支撑你新的 DQN/PPO VM 迁移方法。

建议第 2 章改成：

- 2.1 问题定义与调度目标
- 2.2 风险主机预测模型：RF/GBDT/XGBoost
- 2.3 DQN 虚拟机迁移动作选择
- 2.4 PPO 与 PPO-balanced 对比策略
- 2.5 与 DRL-MOACO 权重控制方法的关系

### 4.3 第 3 章实现需要按“实验系统”重写

当前第 3 章实现分支很多：Blue Waters、Backfilling、CloudSim VM、MOACO。你的新工作使用 PlanetLab 20110303、800 主机、1052 VM、CloudSim power 模块，与当前 Blue Waters 资源层描述不完全一致。

如果新工作作为主实验，必须把第 3 章资源层配置换成你现在真实跑的 CloudSim 配置：

- PlanetLab 20110303；
- 仿真 43200 s；
- 800 台主机；
- 1052 个 VM/Cloudlet；
- G4/G5 两类 HP ProLiant 主机；
- 300 s 调度间隔；
- RF/GBDT/XGBoost 风险预测输出；
- DQN、PPO、PPO-balanced 动作选择；
- THR+MMT 基线。

旧 Blue Waters + Backfilling 可以保留为辅助分支，但不应和 PlanetLab VM 迁移实验混在同一个配置表里。

## 5. 两个工作相交在哪里

它们的交点在“预测辅助 + 强化学习调度”。

当前论文的作业层分支是：运行时间预测 -> DQN 回填选择。

新工作的资源层分支是：风险主机预测 -> DQN/PPO 迁移动作选择。

这两个结构非常像。可以抽象成统一框架：

预测模块先降低决策不确定性或缩小候选空间，强化学习模块再在候选动作中进行选择。

作业层：

Runtime predictor -> feasible backfill candidates -> DQN selects job.

资源层：

Risk predictor -> source host set -> DQN/PPO selects (VM, target host).

这个统一抽象非常适合写成论文贡献点。

## 6. “从纯调度器到自己决定权重”这个思路要反过来写

你说“从纯粹当调度器到自己决定权重”，这个方向在逻辑上不如反过来清楚。更自然的递进是：

1. 启发式/优化器直接调度；
2. DQN 不直接调度，只调节优化器权重；
3. DQN/PPO 直接学习迁移动作。

也就是从“固定规则调度”到“学习权重控制”再到“学习动作选择”。这样递进更强，因为强化学习承担的决策责任越来越大。

## 7. 算法部分还应加入什么

必须加入以下内容：

1. 风险预测模型的输入特征。
   包括主机当前 CPU 利用率、均值、方差、趋势、VM 数量比例、可迁移 VM 比例、历史风险标签等。要解释为什么这些特征能预测源主机是否需要迁移。

2. 风险预测标签生成方式。
   必须说明训练 RF/GBDT/XGBoost 的标签从 CloudSim 记录阶段产生，而不是凭空来的。可以解释为根据下一周期或未来窗口的过载风险、SLA 风险、利用率超过安全阈值等生成监督标签。

3. 候选动作构造。
   对每个风险源主机 h_s，候选动作是 a=(v_j,h_d)。其中 v_j 属于 h_s 上可迁移 VM，h_d 属于满足资源约束和安全阈值的目标主机。

4. 动作掩码。
   DQN/PPO 都需要说明非法动作被屏蔽，例如目标主机资源不足、迁移后超过安全阈值、目标主机等于源主机、VM 正在迁移等。

5. 奖励函数。
   奖励函数应围绕能耗、SLA、迁移成本、目标主机利用率、源主机风险缓解和主机关机机会组织。要注意不要把“清空源主机奖励”写成无条件奖励，而应写成“当迁移使源主机可关闭或明显降低低效空闲能耗时给予节能收益”。

6. PPO-balanced 改进。
   说明它在原始 PPO 上加入较低探索强度、节能先验和负 Advantage 惩罚，使策略不只追求极低 SLA，而是降低高能耗和低收益动作概率。

## 8. 哪些公式可以删

建议删除或压缩：

- VAE、WAE 的完整目标函数：除非工作负载生成仍是主要贡献，否则保留文字说明即可。
- GRU 三个门控公式：标准公式，不支撑你的核心 VM 迁移贡献。
- 过多的通用 DQN 推导：保留 MDP、Q target、loss 三个公式足够。
- 重复的资源容量约束：保留一次即可。
- 过细的 JRR/trust 公式：如果 backfilling 不再是主线，可以压缩到背景或附录。

必须保留：

- 数据中心资源约束；
- 主机功耗模型；
- 迁移时间/迁移成本；
- SLA 或过载风险指标；
- MDP 三要素；
- DQN/PPO 动作定义；
- 奖励函数；
- 动作合法性约束。

## 9. 最推荐的最终论文结构

建议最终结构为：

第 1 章 绪论：HPC/CloudSim 调度问题、能耗与 SLA 矛盾、预测辅助强化学习动机。

第 2 章 相关工作：VM consolidation、风险预测、DQN/PPO 调度、CloudSim/PlanetLab。

第 3 章 问题定义与方法设计：

- 数据中心与 VM 模型；
- 风险主机预测；
- DQN 迁移动作选择；
- PPO 与 PPO-balanced；
- 与 DRL-MOACO 权重控制的关系。

第 4 章 系统实现与实验配置：

- CloudSim 平台；
- PlanetLab 20110303；
- 800 主机与 1052 VM；
- RF/GBDT/XGBoost 训练；
- DQN/PPO 执行流程。

第 5 章 实验结果与分析：

- THR+MMT vs DQN；
- RF/GBDT/XGBoost 对 DQN 的影响；
- DQN vs PPO vs PPO-balanced；
- 消融实验；
- Reward、负奖励、迁移曲线、目标利用率、综合热力图。

第 6 章 结论与未来工作。

## 10. 结论

当前论文不能简单把新 DQN/PPO 内容粘进去，但完全可以改造成一个更强的论文。关键是把旧的 DRL-MOACO 定位为“强化学习调权重”的中间阶段，把新的 RF/GBDT/XGBoost + DQN/PPO 定位为“预测辅助的直接迁移动作学习”的主贡献。这样两部分不是冲突关系，而是递进关系。
"""


def main() -> None:
    make_docx(translation)
    ANALYSIS.write_text(analysis_text, encoding="utf-8")
    print(DOCX)
    print(ANALYSIS)


if __name__ == "__main__":
    main()
