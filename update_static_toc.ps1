$copyName = ([char]0x526F).ToString() + ([char]0x672C).ToString()
$DocPath = Join-Path (Get-Location) ("others - " + $copyName + ".docx")
$BackupPath = Join-Path (Get-Location) ("others - " + $copyName + ".toc_backup.docx")

Copy-Item -LiteralPath $DocPath -Destination $BackupPath -Force

$entries = @(
    @{Level=1; Text="Summary"; Page="iii"},
    @{Level=1; Text="Acknowledgements"; Page="v"},
    @{Level=1; Text="Table of Contents"; Page="vi"},
    @{Level=1; Text="Chapter 1 Introduction and Background Research"; Page="1"},
    @{Level=2; Text="1.1 Introduction"; Page="1"},
    @{Level=2; Text="1.2 Background Research"; Page="2"},
    @{Level=3; Text="1.2.1 High-Performance Computing Task Scheduling"; Page="2"},
    @{Level=3; Text="1.2.2 Runtime Prediction and Workload Modelling"; Page="2"},
    @{Level=3; Text="1.2.3 Energy-Aware Virtual Machine Scheduling"; Page="3"},
    @{Level=3; Text="1.2.4 Deep Reinforcement Learning for Scheduling Optimization"; Page="3"},
    @{Level=1; Text="Chapter 2 Methodology"; Page="4"},
    @{Level=2; Text="2.1 Workload Modelling and Trace Construction"; Page="4"},
    @{Level=3; Text="2.1.1 Workload Representation"; Page="4"},
    @{Level=3; Text="2.1.2 Trace Construction for Job-Level and Resource-Level Scheduling"; Page="4"},
    @{Level=3; Text="2.1.3 Deep Generative Workload Models"; Page="5"},
    @{Level=4; Text="2.1.3.1 VAE-Based Workload Generation"; Page="5"},
    @{Level=4; Text="2.1.3.2 WAE-Based Workload Generation"; Page="5"},
    @{Level=4; Text="2.1.3.3 TVAE Comparison Trace"; Page="5"},
    @{Level=2; Text="2.2 Runtime Prediction for HPC Backfilling"; Page="5"},
    @{Level=3; Text="2.2.1 User Estimate and Trust-Based Runtime Correction"; Page="5"},
    @{Level=3; Text="2.2.2 Complexity-Routed GBDT Runtime Prediction"; Page="6"},
    @{Level=3; Text="2.2.3 GRU-Based Trust Sequence Prediction"; Page="7"},
    @{Level=3; Text="2.2.4 DQN-Assisted Backfilling Decision"; Page="7"},
    @{Level=2; Text="2.3 Energy-Aware Virtual Machine Scheduling"; Page="8"},
    @{Level=3; Text="2.3.1 Energy-Aware VM Consolidation Problem"; Page="8"},
    @{Level=3; Text="2.3.2 Short-Long Prediction Fusion"; Page="9"},
    @{Level=3; Text="2.3.3 Multi-Objective Ant Colony Optimization"; Page="9"},
    @{Level=3; Text="2.3.4 DQN-Guided MOACO Objective Control"; Page="10"},
    @{Level=2; Text="2.4 Risk-Prediction-Assisted Direct VM Migration Scheduling"; Page="12"},
    @{Level=3; Text="2.4.1 Host-Risk Prediction and Source-Host Identification"; Page="12"},
    @{Level=3; Text="2.4.2 Optimization Objective and Migration Decision Constraints"; Page="13"},
    @{Level=3; Text="2.4.3 State-Action Representation for Direct VM Migration"; Page="15"},
    @{Level=2; Text="2.5 DRL-Based Direct VM Migration Policy"; Page="16"},
    @{Level=3; Text="2.5.1 DQN-Based Migration Policy"; Page="17"},
    @{Level=3; Text="2.5.2 PPO-Based Migration Policy"; Page="18"},
    @{Level=3; Text="2.5.3 PPO-Balanced Policy"; Page="18"},
    @{Level=3; Text="2.5.4 Reward Function"; Page="19"},
    @{Level=1; Text="Chapter 3 Implementation and Validation"; Page="20"},
    @{Level=2; Text="3.1 Introduction"; Page="20"},
    @{Level=2; Text="3.2 Overall Implementation Framework"; Page="20"},
    @{Level=2; Text="3.3 Workload Processing and Trace Construction"; Page="21"},
    @{Level=2; Text="3.4 CloudSim Simulation Environment and Datacenter Configuration"; Page="22"},
    @{Level=3; Text="3.4.1 CloudSim Platform and PlanetLab Workload"; Page="22"},
    @{Level=3; Text="3.4.2 Physical Host Configuration"; Page="23"},
    @{Level=3; Text="3.4.3 VM and Cloudlet Configuration"; Page="24"},
    @{Level=2; Text="3.5 Resource-Level Scheduling Policy Implementation"; Page="24"},
    @{Level=3; Text="3.5.1 Baseline and DRL-Guided MOACO Implementation"; Page="25"},
    @{Level=3; Text="3.5.2 Risk-Prediction-Assisted Direct Migration Implementation"; Page="26"},
    @{Level=3; Text="3.5.3 DQN, PPO, and PPO-Balanced Implementation"; Page="27"},
    @{Level=2; Text="3.6 Runtime-Prediction-Based Backfilling Implementation"; Page="28"},
    @{Level=2; Text="3.7 Batch Execution, Result Logging, and Validation"; Page="28"},
    @{Level=1; Text="Chapter 4 Results and Evaluation"; Page="30"},
    @{Level=2; Text="4.1 Introduction"; Page="30"},
    @{Level=2; Text="4.2 Workload Modelling Evaluation"; Page="30"},
    @{Level=2; Text="4.3 Job-Level Backfilling Performance"; Page="32"},
    @{Level=2; Text="4.4 Resource-Level Energy-Aware VM Scheduling Results"; Page="33"},
    @{Level=2; Text="4.5 Direct VM Migration with DQN, PPO, and PPO-Balanced"; Page="36"},
    @{Level=3; Text="4.5.1 Host-Risk Prediction Results"; Page="37"},
    @{Level=3; Text="4.5.2 Baseline Method and DQN Main Method Results"; Page="38"},
    @{Level=3; Text="4.5.3 Comparison of DQN, PPO, and PPO-Balanced"; Page="39"},
    @{Level=3; Text="4.5.4 Policy Behaviour Analysis"; Page="40"},
    @{Level=2; Text="4.8 Evaluation Summary"; Page="43"},
    @{Level=1; Text="Chapter 5 Conclusions"; Page="44"},
    @{Level=2; Text="5.1 Conclusions"; Page="44"},
    @{Level=2; Text="5.2 Future work"; Page="45"},
    @{Level=1; Text="List of References"; Page="46"},
    @{Level=1; Text="Appendix A Self-appraisal"; Page="51"},
    @{Level=2; Text="A.1 Critical self-evaluation"; Page="51"},
    @{Level=2; Text="A.2 Personal reflection and lessons learned"; Page="52"},
    @{Level=2; Text="A.3 Legal, social, ethical and professional issues"; Page="53"},
    @{Level=3; Text="A.3.1 Legal issues"; Page="53"},
    @{Level=3; Text="A.3.2 Social issues"; Page="54"},
    @{Level=3; Text="A.3.3 Ethical issues"; Page="55"},
    @{Level=3; Text="A.3.4 Professional issues"; Page="55"},
    @{Level=1; Text="Appendix B External Materials"; Page="57"},
    @{Level=2; Text="1. Dataset"; Page="57"},
    @{Level=2; Text="2. Simulation Framework"; Page="57"},
    @{Level=2; Text="3. Software Libraries and Tools"; Page="58"},
    @{Level=2; Text="4. Algorithmic and Academic Materials"; Page="58"},
    @{Level=2; Text="5. Project-Developed Components"; Page="58"}
)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($DocPath, $false, $false)
    $doc.Repaginate()

    $tocStart = $null
    $tocEnd = $null
    foreach ($p in $doc.Paragraphs) {
        $styleName = $p.Range.Style.NameLocal
        if ($styleName -like "TOC *") {
            if ($null -eq $tocStart) {
                $tocStart = $p.Range.Start
            }
            $tocEnd = $p.Range.End
        } elseif ($null -ne $tocStart -and $null -ne $tocEnd) {
            break
        }
    }

    if ($null -eq $tocStart -or $null -eq $tocEnd) {
        throw "Could not locate static TOC paragraphs."
    }

    $newText = (($entries | ForEach-Object { "$($_.Text)`t$($_.Page)" }) -join "`r") + "`r"
    $range = $doc.Range($tocStart, $tocEnd)
    $range.Text = $newText

    $i = 0
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Start -ge $tocStart -and $i -lt $entries.Count) {
            $level = $entries[$i].Level
            $p.Range.Style = "TOC $level"
            $i++
        }
    }

    $doc.Save()
    $doc.Close($false)
}
finally {
    $word.Quit()
}

Write-Host "Updated static TOC entries: $($entries.Count)"
Write-Host "Backup: $BackupPath"
