# Chapter 3 Implementation and Experimental Configuration

## 3.1 Introduction

This chapter describes how the scheduling methods developed before Section 2.5 are implemented and evaluated. The implementation covers workload processing, runtime-prediction-based backfilling, and CloudSim-based energy-aware VM scheduling, including short-long prediction fusion, MOACO, and DRL-guided MOACO.

本章说明第 2.5 节之前提出的调度方法如何实现与评估。实现内容包括工作负载处理、基于运行时间预测的回填调度，以及基于 CloudSim 的能耗感知虚拟机调度，其中包括短长预测融合、MOACO 和 DRL-guided MOACO。

The chapter then presents the implementation of the risk-prediction-assisted direct VM migration framework introduced in Sections 2.5 and 2.6. In this framework, CloudSim first generates host-risk records, RF/GBDT/XGBoost models predict the source-host set, and DQN, PPO, or PPO-balanced selects feasible VM-host migration actions under the same simulation environment.

随后，本章介绍第 2.5 节和第 2.6 节中风险预测辅助的直接虚拟机迁移框架的实现方式。在该框架中，CloudSim 首先生成主机风险记录，RF/GBDT/XGBoost 模型预测源主机集合，DQN、PPO 或 PPO-balanced 在相同仿真环境下选择可执行的 VM-目标主机迁移动作。

Finally, the chapter explains the validation strategy used to ensure experimental reliability. The experiments are controlled by fixed workload traces, explicit CloudSim parameters, unified output schemas, and batch scripts, while validation checks data correctness, execution stability, output completeness, and reproducibility across compared methods.

最后，本章说明用于保证实验可靠性的验证策略。实验通过固定工作负载轨迹、明确的 CloudSim 参数、统一的输出格式和批处理脚本进行控制，同时从数据正确性、执行稳定性、输出完整性和方法间可复现性四个方面进行验证。

## 3.2 Overall Implementation and Experiment Pipeline

The implementation is organized into two experiment tracks: a job-level scheduling track and a resource-level VM migration track. The job-level track starts from the Blue Waters workload trace and evaluates runtime prediction, trust correction, CR-GBDT, GRU-based prediction, and DQN-assisted Easy Backfilling.

本文实现分为两条实验线：作业层调度实验线和资源层虚拟机迁移实验线。作业层实验线以 Blue Waters 工作负载轨迹为输入，用于评估运行时间预测、信任修正、CR-GBDT、基于 GRU 的预测以及 DQN 辅助的 Easy Backfilling。

The resource-level track is implemented in CloudSim and focuses on energy-aware VM scheduling. It includes the earlier short-long prediction fusion, MOACO, and DRL-guided MOACO policies, and further extends them with the risk-prediction-assisted direct migration framework based on RF/GBDT/XGBoost and DQN/PPO.

资源层实验线基于 CloudSim 实现，重点研究能耗感知虚拟机调度。该实验线包括前期的短长预测融合、MOACO 和 DRL-guided MOACO 策略，并进一步扩展为基于 RF/GBDT/XGBoost 与 DQN/PPO 的风险预测辅助直接迁移框架。

The two tracks are implemented independently but follow the same reproducibility principle. Each experiment fixes its workload input, simulation configuration, policy parameters, output directory, and CSV schema through batch scripts, so that different methods can be compared under controlled settings.

两条实验线在实现上相互独立，但遵循相同的可复现原则。每组实验均通过批处理脚本固定工作负载输入、仿真配置、策略参数、输出目录和 CSV 输出格式，从而保证不同方法在受控条件下进行比较。

Figure 3.1 shows the overall implementation pipeline. It summarizes how workload processing, prediction modules, scheduling policies, CloudSim execution, and result logging are connected in the experimental system.

图 3.1 给出了整体实现流程。该图概括了工作负载处理、预测模块、调度策略、CloudSim 执行和结果记录在实验系统中的连接关系。

**Figure 3.1 Overall implementation and experiment pipeline**  
**图 3.1 整体实现与实验流程**

## 3.3 Workload Processing and Trace Construction

The workload processing module prepares the input traces required by the two experiment tracks. For the job-level backfilling track, the Blue Waters trace is validated and converted into a normalized job trace containing submit time, requested nodes, user-provided runtime estimate, and actual runtime. This trace is used by JRR, trust correction, CR-GBDT, GRU-based prediction, Easy Backfilling, and DQN-based backfilling.

工作负载处理模块用于生成两条实验线所需的输入轨迹。对于作业层回填实验，Blue Waters 轨迹首先经过字段检查，并被转换为包含提交时间、请求节点数、用户运行时间估计和实际运行时间的标准化作业轨迹。该轨迹用于 JRR、信任修正、CR-GBDT、基于 GRU 的预测、Easy Backfilling 和 DQN 回填调度。

Synthetic workload construction is retained for workload modelling and trace comparison. The implemented methods include segmented parametric fitting, VAE-based generation, WAE-based generation, and TVAE as a tabular comparison method. Generated traces are evaluated by KS statistic, Wasserstein distance, total variation distance, histogram plots, CDF plots, status distribution comparison, and top-user frequency comparison.

合成工作负载构造仍用于工作负载建模与轨迹对比。实现的方法包括分段参数拟合、基于 VAE 的生成、基于 WAE 的生成，以及作为表格生成对比方法的 TVAE。生成轨迹通过 KS 统计量、Wasserstein 距离、总变差距离、直方图、CDF 图、状态分布对比和高频用户分布对比进行评估。

For the CloudSim VM migration track, the final risk-prediction and DQN/PPO experiments use the PlanetLab 20110303 workload. Each PlanetLab trace file corresponds to one VM and one Cloudlet, and the CPU utilization sequence is read during simulation to update VM demand at each 300 s scheduling interval.

对于 CloudSim 虚拟机迁移实验线，最终的风险预测与 DQN/PPO 实验使用 PlanetLab 20110303 工作负载。每个 PlanetLab 轨迹文件对应一个 VM 和一个 Cloudlet，仿真过程中按 CPU 利用率序列更新 VM 需求，并在每个 300 s 调度间隔触发资源状态更新。

## 3.4 CloudSim Simulation Environment and Datacenter Configuration

The resource-level experiments are implemented using the CloudSim power module and the PlanetLab runner. The simulation entry is `org.cloudbus.cloudsim.examples.power.planetlab.PlanetLabRunnerConsole`, which initializes the broker, reads PlanetLab utilization traces, creates Cloudlets and VMs, creates the physical hosts, and then executes power-aware VM consolidation.

资源层实验基于 CloudSim power 模块和 PlanetLab runner 实现。仿真入口为 `org.cloudbus.cloudsim.examples.power.planetlab.PlanetLabRunnerConsole`，其流程包括创建 Broker、读取 PlanetLab 利用率轨迹、生成 Cloudlet 与 VM、创建物理主机，并执行能耗感知虚拟机整合。

The final experiments use the PlanetLab `20110303` workload, a simulation limit of 43200 s, and a scheduling interval of 300 s. The datacenter contains 800 physical hosts and 1052 VMs/Cloudlets, where the VM count is determined by the number of trace files in the selected PlanetLab workload directory.

最终实验使用 PlanetLab `20110303` 工作负载，仿真时长为 43200 s，调度间隔为 300 s。数据中心包含 800 台物理主机和 1052 个 VM/Cloudlet，其中 VM 数量由所选 PlanetLab 工作负载目录中的轨迹文件数量决定。

| Parameter | Value | Description |
|---|---:|---|
| Simulation platform | CloudSim power module | Energy-aware VM migration and consolidation simulation |
| Workload | PlanetLab 20110303 | Real CPU utilization traces |
| Simulation time | 43200 s | 12 hours |
| Scheduling interval | 300 s | Resource update and migration decision interval |
| Physical hosts | 800 | `PlanetLabConstants.NUMBER_OF_HOSTS` |
| VMs/Cloudlets | 1052 | One VM and one Cloudlet per PlanetLab trace |
| Virtualization type | Xen | VM type used in CloudSim examples |
| VM scheduler | `CloudletSchedulerDynamicWorkload` | Generates dynamic CPU requests from traces |
| Host scheduler | `VmSchedulerTimeSharedOverSubscription` | Supports CPU oversubscription |

**Table 3.1 Overall CloudSim simulation configuration**  
**表 3.1 CloudSim 仿真环境总体配置**

Physical hosts follow two heterogeneous HP ProLiant server types from the CloudSim power examples. Hosts are created alternately by type, so the 800-host datacenter contains 400 G4 hosts and 400 G5 hosts. Each host has two processing elements, 4096 MB RAM, 1 Gbit/s bandwidth, and a storage parameter of 1000000.

物理主机采用 CloudSim power 示例中的两类异构 HP ProLiant 服务器。主机按照类型交替创建，因此 800 台主机中包含 400 台 G4 主机和 400 台 G5 主机。每台主机包含 2 个处理单元、4096 MB 内存、1 Gbit/s 网络带宽，存储参数设置为 1000000。

| Host type | Server model | CPU capacity | PEs | RAM | Bandwidth | Quantity |
|---|---|---:|---:|---:|---:|---:|
| Type 0 | HP ProLiant ML110 G4 / Xeon 3040 | 1860 MIPS/PE | 2 | 4096 MB | 1 Gbit/s | 400 |
| Type 1 | HP ProLiant ML110 G5 / Xeon 3075 | 2660 MIPS/PE | 2 | 4096 MB | 1 Gbit/s | 400 |

**Table 3.2 Physical host configuration**  
**表 3.2 物理主机资源配置**

As shown in Figure 3.2, both host types use SPECpower-based power models, and their power consumption increases with CPU utilization. The G5 server consumes more power than the G4 server across all utilization levels, rising from 93.7 W to 135 W, while the G4 server rises from 86 W to 117 W. Therefore, VM migration decisions must consider not only target-host capacity, but also the additional power cost of placing VMs on higher-performance hosts.

如图 3.2 所示，两类物理主机均采用基于 SPECpower 的功耗模型，其功耗随 CPU 利用率升高而增加。G5 主机在所有利用率水平下的功耗均高于 G4 主机，其中 G5 功耗从 93.7 W 上升到 135 W，G4 功耗从 86 W 上升到 117 W。因此，虚拟机迁移决策不仅需要考虑目标主机的可用计算能力，还需要考虑将 VM 放置到高性能主机上带来的额外能耗成本。

**Figure 3.2 Host power consumption under different CPU utilization levels**  
**图 3.2 不同 CPU 利用率下的主机功耗变化**

VMs are created using four instance types. The PlanetLab 20110303 workload contains 1052 trace files, so the experiment creates 1052 VMs and 1052 Cloudlets. Each Cloudlet is bound to the corresponding VM, and `UtilizationModelPlanetLabInMemory` reads the CPU utilization sequence at the same 300 s interval.

虚拟机按照四种实例类型创建。PlanetLab 20110303 工作负载包含 1052 个轨迹文件，因此实验创建 1052 个 VM 和 1052 个 Cloudlet。每个 Cloudlet 绑定到对应 VM，`UtilizationModelPlanetLabInMemory` 以相同的 300 s 间隔读取 CPU 利用率序列。

| VM type | MIPS | PEs | RAM | Bandwidth | Image size |
|---|---:|---:|---:|---:|---:|
| Type 0 | 2500 | 1 | 870 MB | 100 Mbit/s | 2500 MB |
| Type 1 | 2000 | 1 | 1740 MB | 100 Mbit/s | 2500 MB |
| Type 2 | 1000 | 1 | 1740 MB | 100 Mbit/s | 2500 MB |
| Type 3 | 500 | 1 | 613 MB | 100 Mbit/s | 2500 MB |

**Table 3.3 VM instance configuration**  
**表 3.3 虚拟机实例配置**

Migration delay is computed from VM memory and target-host bandwidth in CloudSim. Since only half of the host bandwidth is used for migration, a 1 Gbit/s host provides about 500 Mbit/s effective migration bandwidth. This setting makes larger-memory VMs more expensive to migrate and allows migration overhead to influence SLA-related results.

迁移延迟由 CloudSim 根据 VM 内存和目标主机带宽计算。由于只有一半主机带宽用于迁移，1 Gbit/s 主机的实际迁移带宽约为 500 Mbit/s。该设置使大内存 VM 具有更高迁移成本，并使迁移开销能够影响 SLA 相关结果。

## 3.5 Resource-Level Scheduling Policy Implementation

### 3.5.1 Baseline and DRL-Guided MOACO Implementation

The baseline resource-level implementation follows the standard CloudSim VM consolidation cycle: host monitoring, overloaded-host detection, VM selection, target-host search, migration execution, and metric collection. The main baseline used in the risk-prediction experiments is `THR+MMT`, where `THR` applies a static utilization threshold and `MMT` selects the VM with the minimum migration time.

资源层基线实现遵循 CloudSim 标准虚拟机整合周期：主机监控、过载主机检测、VM 选择、目标主机搜索、迁移执行和指标记录。风险预测实验中的主要基线为 `THR+MMT`，其中 `THR` 表示静态利用率阈值策略，`MMT` 表示最小迁移时间 VM 选择策略。

The short-long prediction fusion policy modifies the source-host identification step by combining recent utilization fluctuation, long-term trend, and predicted overload pressure. MOACO modifies the migration-planning step by evaluating candidate placement plans under energy cost, utilization deviation, migration overhead, and overload pressure.

短长预测融合策略修改源主机识别阶段，通过结合近期利用率波动、长期趋势和预测过载压力提前判断迁移需求。MOACO 则修改迁移规划阶段，在能耗成本、利用率偏差、迁移开销和过载压力等目标下评估候选放置方案。

The DRL-guided MOACO policy adds a DQN controller above the MOACO search process. The controller observes a compact datacenter state and selects one predefined objective-weight mode, while MOACO remains responsible for constructing and evaluating concrete VM placement plans.

DRL-guided MOACO 在 MOACO 搜索过程上方加入 DQN 控制器。该控制器观察紧凑的数据中心状态并选择一种预定义目标权重模式，而具体 VM 放置方案的构造与评估仍由 MOACO 完成。

The predefined modes include energy-first, balanced, SLA-first, migration-saving, and high-pressure settings. They are used to change the MOACO objective weights without changing the underlying CloudSim host and VM configuration.

预定义模式包括 energy-first、balanced、SLA-first、migration-saving 和 high-pressure。它们用于改变 MOACO 的目标权重，而不改变底层 CloudSim 主机和 VM 配置。

### 3.5.2 Risk-Prediction-Assisted Direct Migration Pipeline

The direct migration pipeline is implemented as a record-train-predict-execute-feedback loop. First, CloudSim runs once in `record` mode and exports host-risk samples to `cloudsim_host_risk_dataset.csv`. Each row represents one host at one scheduling interval and contains `time`, `host_id`, `label`, and 14 host-risk features.

直接迁移方法实现为 “记录-训练-预测-执行-反馈” 的闭环流程。首先，CloudSim 以 `record` 模式运行一次，并将主机风险样本导出为 `cloudsim_host_risk_dataset.csv`。每一行表示某一调度时刻的一台主机，包含 `time`、`host_id`、`label` 和 14 个主机风险特征。

The recorded features include host requested CPU ratio, CloudSim CPU utilization, historical mean utilization, utilization standard deviation, utilization slope, maximum utilization, VM count ratio, migrable VM count ratio, maximum and average VM CPU share, active-host ratio, global average CPU utilization, and global imbalance. These features describe both local host pressure and global datacenter load.

记录特征包括主机请求 CPU 比例、CloudSim CPU 利用率、历史平均利用率、利用率标准差、利用率斜率、最大利用率、VM 数量比例、可迁移 VM 数量比例、最大和平均 VM CPU 占比、活动主机比例、全局平均 CPU 利用率以及全局负载不均衡程度。这些特征同时描述局部主机压力和全局数据中心负载。

Second, Python trains RF, GBDT, or XGBoost on the exported dataset and writes `risk_predictions.csv`. A host is treated as a predicted source host when its risk probability is no smaller than the configured threshold, which is set to 0.55 in the final experiments.

其次，Python 在导出的数据集上训练 RF、GBDT 或 XGBoost，并输出 `risk_predictions.csv`。当某台主机的风险概率不低于配置阈值时，该主机被视为预测源主机；最终实验中该阈值设置为 0.55。

| Model | Main training configuration |
|---|---|
| Random Forest | `n_estimators=200`, `max_depth=5`, `min_samples_leaf=3`, `class_weight=balanced` |
| GBDT | `n_estimators=200`, `max_depth=5`, `learning_rate=0.05` |
| XGBoost | `n_estimators=200`, `max_depth=5`, `learning_rate=0.05`, `subsample=0.85`, `colsample_bytree=0.85` |

**Table 3.4 Host-risk model training configuration**  
**表 3.4 主机风险模型训练配置**

When a fixed 50-round comparison is required, the script passes `RiskModelRounds=50`; for Random Forest this means 50 trees, and for GBDT/XGBoost it means 50 boosting rounds. This parameter belongs to the supervised risk predictor and is not the DQN or PPO episode count.

当需要固定 50 轮对比时，脚本传入 `RiskModelRounds=50`；对于 Random Forest，这表示 50 棵树，对于 GBDT/XGBoost，这表示 50 轮 boosting。该参数属于监督式风险预测模型，而不是 DQN 或 PPO 的训练 episode 数。

Third, CloudSim reruns the same PlanetLab workload in `predict` mode. At each scheduling interval, the trained risk model provides the source-host set \(H_{src}(t)\), and the DRL policy only selects the concrete migration action \(a_t=(v_j,h_d)\) from these predicted source hosts. This design separates source-host identification from VM-target selection.

第三，CloudSim 以 `predict` 模式重新运行相同的 PlanetLab 工作负载。在每个调度间隔，训练好的风险模型给出源主机集合 \(H_{src}(t)\)，DRL 策略只在这些预测源主机上选择具体迁移动作 \(a_t=(v_j,h_d)\)。该设计将源主机识别与 VM-目标主机选择明确分离。

After an action is selected, CloudSim checks feasibility, executes the migration through `GuestMapping`, records the reward and next state, and continues to the next scheduling interval. The updated host state is then used again by the risk predictor, forming a closed-loop implementation until the simulation limit is reached.

动作选定后，CloudSim 会进行可行性检查，通过 `GuestMapping` 执行迁移，记录 reward 和下一状态，并进入下一个调度间隔。更新后的主机状态再次被风险预测器使用，从而形成持续到仿真结束的闭环实施过程。

### 3.5.3 DQN, PPO, and PPO-Balanced Implementation

Both DQN and PPO use the same predicted source-host set and valid-action construction. For each source host, the policy enumerates feasible VM-host pairs and removes actions that violate resource capacity, source-target difference, VM migrability, target-host safety, or migration-count limits.

DQN 和 PPO 使用相同的预测源主机集合与有效动作构造方式。对于每个源主机，策略枚举可行的 VM-目标主机组合，并剔除违反资源容量、源主机与目标主机不同、VM 可迁移性、目标主机安全阈值或迁移次数限制的动作。

DQN is implemented as the main value-based migration decision method. It uses a 12-dimensional state-action representation, one hidden layer with 24 units, replay capacity of 1024, replay batch size of 24, discount factor of 0.88, learning rate of 0.010, minimum exploration of 0.05, and exploration decay of 0.997.

DQN 是本文主要的基于价值的迁移决策方法。其实现使用 12 维状态-动作表示、24 个隐藏单元的单隐藏层网络、1024 的经验回放容量、24 的回放批大小、0.88 的折扣因子、0.010 的学习率、0.05 的最小探索率以及 0.997 的探索衰减系数。

PPO is implemented as an actor-critic comparison method under the same CloudSim environment and risk-prediction input. It uses the same state-action features and action feasibility filters as DQN, with discount factor 0.88, clip parameter 0.20, actor learning rate 0.0045, critic learning rate 0.010, replay capacity 1024, and replay batch size 24.

PPO 作为 actor-critic 对比方法，在相同 CloudSim 环境和相同风险预测输入下实现。它使用与 DQN 相同的状态-动作特征和动作可行性过滤条件，折扣因子为 0.88，裁剪参数为 0.20，Actor 学习率为 0.0045，Critic 学习率为 0.010，经验回放容量为 1024，回放批大小为 24。

PPO-balanced further adjusts the PPO action-selection process by reducing excessive exploration and adding an energy-aware prior. The implemented parameters are initial temperature 0.85, minimum temperature 0.45, temperature decay 0.995, energy prior weight 0.65, positive advantage scale 0.80, negative advantage scale 1.75, and greedy-after decision count 180.

PPO-balanced 进一步调整 PPO 的动作选择过程，以降低过度探索并加入节能偏好。其实现参数包括初始温度 0.85、最小温度 0.45、温度衰减 0.995、能耗先验权重 0.65、正 advantage 缩放系数 0.80、负 advantage 缩放系数 1.75，以及 180 次决策后的贪婪选择设置。

The direct migration policies are implemented in `PowerVmAllocationPolicyMigrationRiskDqn.java` and `PowerVmAllocationPolicyMigrationRiskPpo.java`. They are selected from the PlanetLab runner through the `risk_dqn` and `risk_ppo` allocation-policy names.

直接迁移策略实现于 `PowerVmAllocationPolicyMigrationRiskDqn.java` 和 `PowerVmAllocationPolicyMigrationRiskPpo.java`。在 PlanetLab runner 中，它们分别通过 `risk_dqn` 和 `risk_ppo` 分配策略名称调用。

The compared resource-level methods are grouped as THR+MMT baseline, RF/GBDT/XGBoost+DQN, RF/GBDT/XGBoost+PPO, and RF/GBDT/XGBoost+PPO-balanced. Their outputs are compared using energy consumption, migration count, SLA violation, host shutdown count, average action reward, and action-level reward distribution.

资源层对比方法包括 THR+MMT 基线、RF/GBDT/XGBoost+DQN、RF/GBDT/XGBoost+PPO 以及 RF/GBDT/XGBoost+PPO-balanced。比较指标包括能耗、迁移次数、SLA 违约、主机关停数量、平均动作奖励以及动作级奖励分布。

## 3.6 Runtime-Prediction-Based Backfilling Implementation

The job-level branch uses a normalized job trace containing `job_id`, `user_id`, `submit_time`, `requested_nodes`, `jrr`, and `actual_runtime`. This common format allows JRR, trust correction, CR-GBDT, GRU, Easy Backfilling, and DQN-based backfilling to be evaluated under the same workload and system capacity.

作业层实验使用包含 `job_id`、`user_id`、`submit_time`、`requested_nodes`、`jrr` 和 `actual_runtime` 的标准化作业轨迹。该统一格式使 JRR、信任修正、CR-GBDT、GRU、Easy Backfilling 和 DQN 回填能够在相同工作负载和系统容量下进行评估。

The implemented runtime estimators include the raw user-provided estimate, trust-based correction, CR-GBDT, and GRU-based trust prediction. Trust correction updates each user's runtime correction ratio from historical behavior, CR-GBDT routes jobs into complexity groups, and GRU uses job sequences to model changing user estimation reliability.

实现的运行时间估计方法包括原始用户估计、基于信任的修正、CR-GBDT 和基于 GRU 的信任预测。信任修正根据历史行为更新用户运行时间修正比例，CR-GBDT 将作业路由到不同复杂度分组，GRU 则利用作业序列建模用户估计可靠性的动态变化。

DQN-based backfilling is integrated into Easy Backfilling at the candidate-selection step. When the head job cannot start immediately, the scheduler reserves a start time for it and filters later jobs that fit into the reservation window. DQN then selects one feasible candidate or skips backfilling, and the branch records waiting time, turnaround time, slowdown, makespan, utilization, backfilled job count, and prediction-related events.

DQN 回填被集成到 Easy Backfilling 的候选作业选择阶段。当队首作业无法立即启动时，调度器先为其保留开始时间，并筛选不会延迟该预约窗口的后续作业。随后 DQN 选择一个可行候选作业或跳过回填，该实验线记录等待时间、周转时间、slowdown、makespan、利用率、回填作业数量和预测相关事件。

## 3.7 Batch Execution, Result Logging, and Validation

Batch execution is controlled by PowerShell scripts. For the direct migration experiments, `run_cloudsim_risk_dqn_experiment.ps1` builds CloudSim when required, exports the host-risk dataset, runs the THR+MMT baseline, trains RF/GBDT/XGBoost models, reruns CloudSim with each prediction file, and writes the experiment summary.

批量实验由 PowerShell 脚本控制。对于直接迁移实验，`run_cloudsim_risk_dqn_experiment.ps1` 在需要时编译 CloudSim，导出主机风险数据集，运行 THR+MMT 基线，训练 RF/GBDT/XGBoost 模型，使用每个预测文件重新运行 CloudSim，并写入实验汇总文件。

The script `run_cloudsim_fixed_prediction_policy.ps1` is used to compare DQN, PPO, and PPO-balanced under a fixed prediction CSV. This ensures that different RL policies face the same source-host set and that the comparison focuses on the VM-target migration decision rather than differences in risk prediction.

脚本 `run_cloudsim_fixed_prediction_policy.ps1` 用于在固定预测 CSV 下比较 DQN、PPO 和 PPO-balanced。该设置保证不同强化学习策略面对相同的源主机集合，使比较重点集中在 VM-目标主机迁移决策，而不是风险预测差异。

Each run creates a timestamped directory under `E:\HPC\cloudsim\results-risk-dqn\`. The key outputs include `cloudsim_host_risk_dataset.csv`, `risk_predictions.csv`, `rl_actions.csv` or `dqn_actions.csv`, `cloudsim_experiment_summary.csv`, model `metrics.json`, `feature_importance.csv`, and CloudSim `*_stats.csv` files.

每次运行都会在 `E:\HPC\cloudsim\results-risk-dqn\` 下创建带时间戳的结果目录。关键输出包括 `cloudsim_host_risk_dataset.csv`、`risk_predictions.csv`、`rl_actions.csv` 或 `dqn_actions.csv`、`cloudsim_experiment_summary.csv`、模型 `metrics.json`、`feature_importance.csv` 以及 CloudSim `*_stats.csv` 文件。

Validation is performed at four levels. Data validation checks required columns, row counts, numeric values, risk labels, and prediction files. Execution validation checks Maven/CloudSim compilation and small smoke runs. Output validation checks energy, SLA, migration count, host shutdowns, reward logs, and summary files. Reproducibility validation fixes workload path, workload date, simulation limit, risk threshold, source-host limit, policy name, model name, and output directory through scripts.

验证从四个层面进行。数据验证检查必要列、行数、数值字段、风险标签和预测文件；执行验证检查 Maven/CloudSim 编译以及小规模 smoke run；输出验证检查能耗、SLA、迁移次数、主机关停、奖励日志和汇总文件；可复现性验证则通过脚本固定工作负载路径、工作负载日期、仿真时长、风险阈值、源主机数量限制、策略名称、模型名称和输出目录。
