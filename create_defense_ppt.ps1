param(
    [string]$OutputPath = "E:\HPC\HPC_DRL_Scheduling_Defence.pptx",
    [string]$FigureDir = "E:\HPC\report_assets\chapter4",
    [string]$PngFigureDir = "E:\HPC\report_assets\chapter4_ppt_png"
)

$ErrorActionPreference = "Stop"

function Rgb {
    param([int]$R, [int]$G, [int]$B)
    return $R + ($G * 256) + ($B * 65536)
}

$Navy = Rgb 24 32 51
$Slate = Rgb 71 85 105
$Muted = Rgb 100 116 139
$Teal = Rgb 42 157 143
$Blue = Rgb 76 120 168
$Orange = Rgb 217 107 39
$Red = Rgb 224 87 89
$Green = Rgb 89 161 79
$LightBg = Rgb 248 250 252
$Panel = Rgb 241 245 249
$Line = Rgb 203 213 225

New-Item -ItemType Directory -Force -Path $PngFigureDir | Out-Null

function Resolve-Figure {
    param([string]$FileName)
    $svgPath = Join-Path $FigureDir $FileName
    $pngName = [System.IO.Path]::GetFileNameWithoutExtension($FileName) + ".png"
    $pngPath = Join-Path $PngFigureDir $pngName
    if ((Test-Path $pngPath) -and (Test-Path $svgPath)) {
        if ((Get-Item $pngPath).LastWriteTime -ge (Get-Item $svgPath).LastWriteTime) {
            return $pngPath
        }
    }
    if (!(Test-Path $svgPath)) {
        return $svgPath
    }

    $edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if (!(Test-Path $edge)) {
        return $svgPath
    }

    $htmlPath = Join-Path $PngFigureDir ([System.IO.Path]::GetFileNameWithoutExtension($FileName) + "_wrap.html")
    $svgUri = ([System.Uri]$svgPath).AbsoluteUri
    @"
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
html,body{margin:0;width:100%;height:100%;overflow:hidden;background:white;}
img{width:100vw;height:100vh;object-fit:contain;display:block;}
</style>
</head>
<body><img src="$svgUri"></body>
</html>
"@ | Set-Content -LiteralPath $htmlPath -Encoding UTF8
    $htmlUri = ([System.Uri]$htmlPath).AbsoluteUri
    & $edge --headless --disable-gpu --no-first-run --user-data-dir="E:\HPC\edge_ppt_profile" --screenshot=$pngPath --window-size=1600,900 $htmlUri | Out-Null
    for ($i = 0; $i -lt 20 -and !(Test-Path $pngPath); $i++) {
        Start-Sleep -Milliseconds 250
    }
    if (Test-Path $pngPath) {
        return $pngPath
    }
    return $svgPath
}

function Add-Text {
    param(
        [object]$Slide,
        [double]$X,
        [double]$Y,
        [double]$W,
        [double]$H,
        [string]$Text,
        [double]$Size = 18,
        [int]$Color = $Navy,
        [bool]$Bold = $false,
        [string]$Font = "Aptos"
    )
    $shape = $Slide.Shapes.AddTextbox(1, $X, $Y, $W, $H)
    $shape.TextFrame.MarginLeft = 0
    $shape.TextFrame.MarginRight = 0
    $shape.TextFrame.MarginTop = 0
    $shape.TextFrame.MarginBottom = 0
    $shape.TextFrame.WordWrap = -1
    $shape.TextFrame.TextRange.Text = $Text
    $shape.TextFrame.TextRange.Font.Name = $Font
    $shape.TextFrame.TextRange.Font.Size = $Size
    $shape.TextFrame.TextRange.Font.Color.RGB = $Color
    $shape.TextFrame.TextRange.Font.Bold = if ($Bold) { -1 } else { 0 }
    return $shape
}

function Add-Header {
    param([object]$Slide, [string]$Title, [int]$No)
    Add-Text $Slide 36 23 860 34 $Title 21 $Navy $true | Out-Null
    $line = $Slide.Shapes.AddShape(1, 36, 63, 888, 3)
    $line.Fill.ForeColor.RGB = $Teal
    $line.Line.Visible = 0
    Add-Text $Slide 872 512 60 16 ("{0}" -f $No) 10 $Muted $false | Out-Null
}

function Add-Takeaway {
    param([object]$Slide, [string]$Text)
    $bar = $Slide.Shapes.AddShape(5, 38, 476, 884, 36)
    $bar.Fill.ForeColor.RGB = $LightBg
    $bar.Line.ForeColor.RGB = $Line
    $bar.TextFrame.MarginLeft = 12
    $bar.TextFrame.MarginRight = 10
    $bar.TextFrame.MarginTop = 7
    $bar.TextFrame.TextRange.Text = "Takeaway: " + $Text
    $bar.TextFrame.TextRange.Font.Name = "Aptos"
    $bar.TextFrame.TextRange.Font.Size = 13
    $bar.TextFrame.TextRange.Font.Color.RGB = $Navy
    $bar.TextFrame.TextRange.Font.Bold = -1
}

function Add-Bullets {
    param(
        [object]$Slide,
        [double]$X,
        [double]$Y,
        [double]$W,
        [double]$H,
        [string[]]$Bullets,
        [double]$Size = 18,
        [int]$Color = $Slate
    )
    $text = ($Bullets | ForEach-Object { "- " + $_ }) -join "`r"
    $shape = Add-Text $Slide $X $Y $W $H $text $Size $Color $false
    $shape.TextFrame.TextRange.ParagraphFormat.SpaceAfter = 6
    return $shape
}

function Add-SectionTag {
    param([object]$Slide, [string]$Text, [double]$X, [double]$Y, [int]$Color = $Teal)
    $tag = $Slide.Shapes.AddShape(5, $X, $Y, 150, 28)
    $tag.Fill.ForeColor.RGB = $Color
    $tag.Line.Visible = 0
    $tag.TextFrame.TextRange.Text = $Text
    $tag.TextFrame.TextRange.Font.Name = "Aptos"
    $tag.TextFrame.TextRange.Font.Size = 12
    $tag.TextFrame.TextRange.Font.Bold = -1
    $tag.TextFrame.TextRange.Font.Color.RGB = Rgb 255 255 255
    $tag.TextFrame.MarginLeft = 10
    $tag.TextFrame.MarginTop = 5
}

function Add-Card {
    param(
        [object]$Slide,
        [double]$X,
        [double]$Y,
        [double]$W,
        [double]$H,
        [string]$Title,
        [string]$Body,
        [int]$Accent = $Teal
    )
    $box = $Slide.Shapes.AddShape(5, $X, $Y, $W, $H)
    $box.Fill.ForeColor.RGB = $LightBg
    $box.Line.ForeColor.RGB = $Line
    $stripe = $Slide.Shapes.AddShape(1, $X, $Y, 6, $H)
    $stripe.Fill.ForeColor.RGB = $Accent
    $stripe.Line.Visible = 0
    Add-Text $Slide ($X+16) ($Y+12) ($W-24) 22 $Title 15 $Navy $true | Out-Null
    Add-Text $Slide ($X+16) ($Y+42) ($W-24) ($H-48) $Body 12.8 $Slate $false | Out-Null
}

function Add-Arrow {
    param([object]$Slide, [double]$X1, [double]$Y1, [double]$X2, [double]$Y2, [int]$Color = $Muted)
    $line = $Slide.Shapes.AddLine($X1, $Y1, $X2, $Y2)
    $line.Line.ForeColor.RGB = $Color
    $line.Line.Weight = 2.0
    $line.Line.EndArrowheadStyle = 3
}

function Add-ImageFit {
    param(
        [object]$Slide,
        [string]$Path,
        [double]$X,
        [double]$Y,
        [double]$MaxW,
        [double]$MaxH,
        [bool]$Border = $true
    )
    if (!(Test-Path $Path)) {
        Add-Text $Slide $X $Y $MaxW 36 ("Missing figure: " + (Split-Path $Path -Leaf)) 14 $Red $true | Out-Null
        return $null
    }
    if ($Border) {
        $bg = $Slide.Shapes.AddShape(5, $X, $Y, $MaxW, $MaxH)
        $bg.Fill.ForeColor.RGB = Rgb 255 255 255
        $bg.Line.ForeColor.RGB = $Line
    }
    $pic = $Slide.Shapes.AddPicture($Path, 0, -1, $X, $Y, -1, -1)
    $origW = $pic.Width
    $origH = $pic.Height
    $scale = [Math]::Min($MaxW / $origW, $MaxH / $origH)
    $newW = $origW * $scale
    $newH = $origH * $scale
    $pic.Width = $newW
    $pic.Height = $newH
    $pic.Left = $X + ($MaxW - $pic.Width) / 2.0
    $pic.Top = $Y + ($MaxH - $pic.Height) / 2.0
    return $pic
}

function Add-Metric {
    param([object]$Slide, [double]$X, [double]$Y, [string]$Value, [string]$Label, [int]$Color = $Teal)
    $box = $Slide.Shapes.AddShape(5, $X, $Y, 186, 82)
    $box.Fill.ForeColor.RGB = $LightBg
    $box.Line.ForeColor.RGB = $Line
    Add-Text $Slide ($X+12) ($Y+12) 160 28 $Value 24 $Color $true | Out-Null
    Add-Text $Slide ($X+12) ($Y+47) 160 24 $Label 11.5 $Slate $false | Out-Null
}

function New-Slide {
    param([object]$Presentation)
    return $Presentation.Slides.Add($Presentation.Slides.Count + 1, 12)
}

$ppt = New-Object -ComObject PowerPoint.Application
$ppt.Visible = -1
$ppt.DisplayAlerts = 1
$pres = $ppt.Presentations.Add()
$pres.PageSetup.SlideWidth = 960
$pres.PageSetup.SlideHeight = 540

# Slide 1
$s = New-Slide $pres
$s.Background.Fill.ForeColor.RGB = Rgb 255 255 255
$shape = $s.Shapes.AddShape(1, 0, 0, 960, 540)
$shape.Fill.ForeColor.RGB = $Navy
$shape.Line.Visible = 0
$accent = $s.Shapes.AddShape(1, 0, 420, 960, 120)
$accent.Fill.ForeColor.RGB = $Teal
$accent.Line.Visible = 0
Add-Text $s 58 82 780 115 "Task Scheduling Optimization via Deep Reinforcement Learning in High-Performance Computing" 34 (Rgb 255 255 255) $true | Out-Null
Add-Text $s 60 224 660 60 "Final Project Defence | BSc Computer Science" 19 (Rgb 226 232 240) $false | Out-Null
Add-Text $s 60 455 520 34 "Haoyang Xie | University of Leeds | 2025/26" 16 (Rgb 255 255 255) $true | Out-Null
Add-Text $s 715 455 190 30 "Core idea: DRL as an adaptive control layer" 13 (Rgb 255 255 255) $true | Out-Null

# Slide 2
$s = New-Slide $pres; Add-Header $s "Defence Roadmap" 2
Add-Bullets $s 70 100 380 260 @(
    "What problem is addressed in HPC scheduling",
    "What the project built: a dual-branch simulation framework",
    "How the methods work at job level and resource level",
    "How the implementation was validated and evaluated",
    "What the results show about DQN/DRL contribution"
) 21 | Out-Null
Add-Card $s 535 108 320 230 "One-sentence thesis" "Traditional HPC scheduling rules are interpretable but rigid. This project embeds DQN into backfilling and MOACO so that scheduling priorities can change with queue state and resource pressure." $Teal
Add-Takeaway $s "I will follow the dissertation logic: motivation, framework, methods, implementation, results, conclusions."

# Slide 3
$s = New-Slide $pres; Add-Header $s "Project Summary: What Was Built" 3
Add-Card $s 48 100 260 145 "Input foundation" "Blue Waters workload records were processed into normalized traces for job-level and resource-level experiments." $Blue
Add-Card $s 350 100 260 145 "Job-level branch" "Runtime prediction plus Easy Backfilling. DQN replaces the first-feasible backfill candidate rule." $Teal
Add-Card $s 652 100 260 145 "Resource-level branch" "CloudSim VM scheduling with overload detection, VM selection, MOACO placement, and DRL-guided weight control." $Orange
Add-Metric $s 96 300 "15,000" "jobs in final job-level runs" $Teal
Add-Metric $s 306 300 "512" "effective cluster nodes" $Blue
Add-Metric $s 516 300 "3" "resource pressure levels" $Orange
Add-Metric $s 726 300 "2" "DQN roles evaluated" $Green
Add-Takeaway $s "The project is not just a single model; it is a reproducible HPC scheduling simulation pipeline."

# Slide 4
$s = New-Slide $pres; Add-Header $s "Research Problem and Aim" 4
Add-Bullets $s 54 95 420 250 @(
    "HPC jobs compete for limited nodes and execution windows.",
    "User runtime estimates are often conservative or inaccurate.",
    "Energy-aware VM consolidation saves power but can increase SLA risk.",
    "Fixed scheduling rules cannot adapt well to changing workload pressure."
) 18 | Out-Null
Add-Card $s 560 100 318 95 "Aim" "Build and evaluate a DRL-assisted framework that improves scheduling decisions while preserving the structure of established algorithms." $Teal
Add-Card $s 560 220 318 120 "Design principle" "Use DRL as a high-level controller: it guides candidate selection or objective weights, rather than replacing the scheduler completely." $Blue
Add-Takeaway $s "The evaluation asks when DRL actually helps, not just whether it can be added."

# Slide 5
$s = New-Slide $pres; Add-Header $s "Overall Framework" 5
Add-Card $s 45 120 160 95 "Blue Waters trace" "Job records, users, resources, runtime, wall time, status." $Blue
Add-Arrow $s 205 168 248 168
Add-Card $s 250 120 185 95 "Workload processing" "Cleaning, normalization, synthetic trace comparison." $Teal
Add-Arrow $s 435 168 492 116
Add-Arrow $s 435 168 492 260
Add-Card $s 500 70 220 110 "Job-level branch" "Runtime prediction -> Easy Backfilling -> DQN candidate selection." $Green
Add-Card $s 500 222 220 120 "Resource-level branch" "CloudSim VM scheduling -> MOACO -> DRL-guided objective control." $Orange
Add-Arrow $s 720 126 785 126
Add-Arrow $s 720 282 785 282
Add-Card $s 792 70 128 272 "Evaluation" "Workload similarity, waiting time, slowdown, backfilled jobs, energy, SLA, migrations." $Navy
Add-Takeaway $s "Both branches share the workload foundation but evaluate different levels of scheduling decisions."

# Slide 6
$s = New-Slide $pres; Add-Header $s "Method Part 1: Workload Modelling" 6
Add-Bullets $s 52 94 410 300 @(
    "Raw records are converted into a consistent workload format.",
    "For job-level scheduling: interval becomes submit_time; wall_time becomes JRR; run_time is actual_runtime.",
    "For resource-level scheduling: records are converted into CloudSim VM workloads.",
    "Synthetic traces are generated or compared using parametric fitting, VAE, WAE, and TVAE."
) 17 | Out-Null
Add-Card $s 550 105 320 85 "Why it matters" "Scheduling experiments are only meaningful if the trace preserves realistic runtime, resource demand, arrival, and status patterns." $Teal
Add-Card $s 550 220 320 110 "Evaluation metrics" "Numerical similarity: KS and Wasserstein. Categorical similarity: status total variation distance." $Blue
Add-Takeaway $s "The workload stage gives the rest of the framework a controlled and reproducible input."

# Slide 7
$s = New-Slide $pres; Add-Header $s "Method Part 2: Job-Level Runtime Prediction" 7
Add-Card $s 46 104 196 135 "JRR baseline" "Uses the original user-provided wall-time estimate. Simple but often conservative." $Muted
Add-Card $s 270 104 196 135 "Trust correction" "Updates runtime estimates from each user's historical estimation behaviour." $Blue
Add-Card $s 494 104 196 135 "CR-GBDT" "Routes jobs into simple and complex groups, then trains separate GBDT predictors." $Teal
Add-Card $s 718 104 196 135 "GRU trust model" "Models user trust evolution from historical job sequences." $Orange
Add-Bullets $s 85 298 780 110 @(
    "All predictors output a predicted runtime used by Easy Backfilling.",
    "This separates the effect of prediction quality from the effect of DQN candidate selection.",
    "The main comparison in Chapter 4 is whether better prediction leads to better scheduling."
) 16 | Out-Null
Add-Takeaway $s "Runtime prediction is the input quality layer for backfilling; weak estimates limit what DQN can improve."

# Slide 8
$s = New-Slide $pres; Add-Header $s "Method Part 3: DQN-Based Backfilling" 8
Add-Card $s 46 118 160 90 "Blocked head job" "The head job cannot start because nodes are insufficient." $Blue
Add-Arrow $s 206 162 250 162
Add-Card $s 254 118 170 90 "Reservation window" "Estimate the reserved start time for the head job." $Teal
Add-Arrow $s 424 162 468 162
Add-Card $s 472 118 170 90 "Candidate set" "Keep up to five feasible backfill jobs." $Green
Add-Arrow $s 642 162 686 162
Add-Card $s 690 118 185 90 "DQN action" "Skip or select one candidate." $Orange
Add-Card $s 90 275 340 105 "State" "Global queue features plus candidate features: free nodes, queue length, running jobs, head-job demand, candidate nodes, predicted runtime, waiting time, and queue position." $Teal
Add-Card $s 510 275 340 105 "Reward" "Immediate node/window filling plus delayed feedback from prediction violation and reservation delay." $Orange
Add-Takeaway $s "DQN changes the decision from first-feasible selection to state-dependent candidate selection."

# Slide 9
$s = New-Slide $pres; Add-Header $s "Method Part 4: Energy-Aware VM Scheduling" 9
Add-Bullets $s 55 95 410 250 @(
    "The CloudSim branch evaluates VM consolidation policies.",
    "Core decisions: overloaded host detection, VM selection, and new host placement.",
    "Energy saving is useful only if SLA and overload risk remain controlled.",
    "MOACO treats placement as a multi-objective search problem."
) 17 | Out-Null
Add-Card $s 535 95 330 90 "Short-long prediction fusion" "Combines current utilization, short-term fluctuation, long-term trend, and predicted overload risk." $Blue
Add-Card $s 535 215 330 95 "MOACO placement" "Searches migration plans under energy, utilization, migration cost, and pressure objectives." $Teal
Add-Card $s 535 340 330 75 "Main trade-off" "Lower energy is not enough: SLA overall and migration count must be evaluated together." $Orange
Add-Takeaway $s "Resource-level scheduling is a multi-objective control problem, not a single energy-minimization task."

# Slide 10
$s = New-Slide $pres; Add-Header $s "Method Part 5: What is MOACO?" 10
Add-Card $s 48 88 390 102 "Definition" "MOACO means Multi-Objective Ant Colony Optimization. In this project, it is a heuristic search method, not the reinforcement learning model." $Teal
Add-Card $s 500 88 390 102 "Plain meaning" "The question it solves is: after selecting VMs for migration, which target host should each VM be moved to?" $Blue
Add-Card $s 42 230 150 92 "1. Input VMs" "Candidate VMs are taken from overloaded hosts." $Blue
Add-Arrow $s 192 276 222 276
Add-Card $s 226 230 150 92 "2. Build plans" "Each search agent builds VM i -> Host j assignments." $Teal
Add-Arrow $s 376 276 406 276
Add-Card $s 410 230 165 92 "3. Score plans" "Score combines energy, utilization gap, migration cost, and pressure." $Orange
Add-Arrow $s 575 276 605 276
Add-Card $s 609 230 150 92 "4. Update search" "Better assignments become more likely in later search rounds." $Green
Add-Arrow $s 759 276 789 276
Add-Card $s 793 230 125 92 "5. Output" "Apply the best feasible placement." $Navy
Add-Card $s 75 355 810 82 "Why use MOACO?" "VM placement has many possible VM-to-host combinations. MOACO searches this large space while scoring energy, SLA risk, and migration cost together." $Orange
Add-Takeaway $s "MOACO is the lower-level VM placement optimizer; DQN controls how this optimizer balances its objectives."

# Slide 11
$s = New-Slide $pres; Add-Header $s "Method Part 6: How DQN Guides MOACO" 11
Add-Text $s 58 82 830 42 "Key point: DRL-guided MOACO means DQN-controlled MOACO. DQN is the upper-level controller; MOACO still performs the detailed VM placement search." 15.5 $Navy $true | Out-Null
Add-Card $s 48 140 250 128 "1. State from CloudSim" "At each consolidation interval, CloudSim reports the current pressure state: utilization level, utilization imbalance, host-pressure ratios, and pressure index." $Blue
Add-Arrow $s 298 204 335 204
Add-Card $s 338 140 250 128 "2. DQN action" "The action is not a VM ID and not a target host. It selects one policy mode: energy-first, balanced, SLA-first, migration-saving, or high-pressure." $Teal
Add-Arrow $s 588 204 625 204
Add-Card $s 628 140 250 128 "3. Mode to weights" "The selected mode sets MOACO parameters: energy weight, utilization weight, migration weight, pressure weight, target utilization, and pressure thresholds." $Orange
Add-Card $s 80 318 242 114 "4. MOACO search" "MOACO builds migration plans and scores them using the selected weights: energy, utilization gap, migration overhead, and overload pressure." $Green
Add-Arrow $s 322 375 359 375
Add-Card $s 362 318 242 114 "5. Execute plan" "CloudSim applies the best feasible plan and records energy consumption, SLA overall, SLA violation, migration count, and utilization." $Navy
Add-Arrow $s 604 375 641 375
Add-Card $s 644 318 242 114 "6. Learn from reward" "Reward tells DQN whether the chosen mode produced a good trade-off. Over repeated decisions, DQN learns when fixed MOACO weights are too rigid." $Orange
Add-Takeaway $s "The DRL contribution is adaptive objective control: DQN chooses the mode; MOACO chooses the actual placement."

# Slide 12
$s = New-Slide $pres; Add-Header $s "Method Part 7: DQN-MOACO Decision Design" 12
Add-Card $s 45 90 270 132 "State: what DQN sees" "8-dimensional data-center state: average utilization, active-host utilization, maximum utilization, utilization imbalance, overloaded-host ratio, active-host ratio, underloaded-host ratio, and pressure index." $Blue
Add-Card $s 345 90 270 132 "Action: what DQN changes" "DQN chooses one objective-weight mode. This changes MOACO's preference between saving energy, controlling utilization, reducing migrations, and avoiding overload pressure." $Teal
Add-Card $s 645 90 270 132 "Reward: what DQN learns" "The reward favours compact resource usage but penalizes overload risk, SLA degradation, migration overhead, energy cost, and fragmented utilization." $Orange
Add-Card $s 70 270 245 122 "Energy-first mode" "Prioritizes lower energy by allowing tighter consolidation. Useful when pressure is low and SLA risk is limited." $Green
Add-Card $s 360 270 245 122 "SLA/high-pressure modes" "Increase pressure weight and lower utilization targets. Useful when overload risk is more important than marginal energy saving." $Orange
Add-Card $s 650 270 245 122 "Migration-saving mode" "Raises the migration penalty so MOACO avoids unnecessary VM movement when the expected benefit is small." $Navy
Add-Takeaway $s "This is why DQN improves MOACO mainly under medium/high pressure: it changes the optimizer's priorities before placement search starts."

# Slide 13
$s = New-Slide $pres; Add-Header $s "Implementation and Validation" 13
Add-Card $s 52 96 250 112 "Python modules" "Workload processing, synthetic trace comparison, CR-GBDT prediction, GRU prediction, result plotting." $Blue
Add-Card $s 355 96 250 112 "Java / CloudSim" "VM scheduling, power simulation, Easy Backfilling, DQN schedulers, summary metrics." $Teal
Add-Card $s 658 96 250 112 "PowerShell scripts" "Batch execution, fixed inputs, policy names, output paths, build steps." $Orange
Add-Bullets $s 80 265 790 120 @(
    "Validation checks data schema, numeric ranges, build success, smoke runs, output files, and metric completeness.",
    "Final outputs are CSV files, so Chapter 4 figures are generated from reproducible experiment summaries.",
    "Job-level metrics: wait, turnaround, slowdown, makespan, utilization, backfilled jobs, risk events.",
    "Resource-level metrics: energy, SLA overall, SLAV, migrations, execution overhead."
) 15.5 | Out-Null
Add-Takeaway $s "The implementation was designed as a repeatable simulation pipeline rather than a one-off experiment."

# Slide 14
$s = New-Slide $pres; Add-Header $s "Result 1: Workload Trace Similarity" 14
Add-ImageFit $s (Resolve-Figure "figure_4_1_workload_similarity_heatmap.svg") 45 92 540 330 $true | Out-Null
Add-Bullets $s 625 110 280 230 @(
    "Parametric modelling gives the best average KS and status TVD.",
    "TVAE gives the best Wasserstein distance but is less balanced overall.",
    "WAE is intermediate; VAE is the weakest on the reported metrics.",
    "Processed Blue Waters-based traces are therefore used as the main experimental input."
) 15.5 | Out-Null
Add-Takeaway $s "The workload evaluation supports the trace foundation used by the scheduling experiments."

# Slide 15
$s = New-Slide $pres; Add-Header $s "Result 2: Job-Level Scheduling Performance" 15
Add-ImageFit $s (Resolve-Figure "figure_4_2_job_absolute_performance_all_methods.svg") 38 90 430 300 $true | Out-Null
Add-ImageFit $s (Resolve-Figure "figure_4_3_job_relative_improvement_all_methods.svg") 496 90 420 300 $true | Out-Null
Add-Bullets $s 70 405 820 48 @(
    "CR-GBDT gives the strongest prediction input and the best job-level scheduling results.",
    "DQN improves candidate selection modestly, but it cannot fully compensate for weak prediction input."
) 14.5 | Out-Null
Add-Takeaway $s "At job level, DQN helps most when runtime prediction is already reliable."

# Slide 16
$s = New-Slide $pres; Add-Header $s "Result 3: Backfilling Events and Risk" 16
Add-ImageFit $s (Resolve-Figure "figure_4_3_backfilling_event_counts.svg") 55 88 520 330 $true | Out-Null
Add-Bullets $s 620 104 280 240 @(
    "More backfilling is not automatically better.",
    "Trust correction increases backfilled jobs but also performs worse on waiting and slowdown.",
    "CR-GBDT produces more useful backfilling opportunities.",
    "DQN shifts the candidate choice rather than simply maximizing backfill count."
) 15.5 | Out-Null
Add-Takeaway $s "The value of DQN is selective backfilling, not aggressive backfilling."

# Slide 17
$s = New-Slide $pres; Add-Header $s "Result 4: Resource-Level Trade-off Overview" 17
Add-ImageFit $s (Resolve-Figure "figure_4_5_resource_tradeoff_bubble.svg") 42 88 870 350 $true | Out-Null
Add-Bullets $s 65 445 820 42 @(
    "Scheme5 has very low energy but much worse SLA overall, so it is not a balanced policy.",
    "MOACO and DRL-MOACO sit between aggressive energy saving and conservative SLA protection."
) 14.5 | Out-Null
Add-Takeaway $s "Energy-aware VM scheduling must be judged as an energy-SLA-migration trade-off."

# Slide 18
$s = New-Slide $pres; Add-Header $s "Result 5: Energy, SLA and Migration Metrics" 18
Add-ImageFit $s (Resolve-Figure "figure_4_5_resource_energy_by_pressure.svg") 22 88 298 240 $true | Out-Null
Add-ImageFit $s (Resolve-Figure "figure_4_6_resource_sla_by_pressure.svg") 331 88 298 240 $true | Out-Null
Add-ImageFit $s (Resolve-Figure "figure_4_7_resource_migrations_by_pressure.svg") 640 88 298 240 $true | Out-Null
Add-Bullets $s 80 366 800 75 @(
    "Lowest energy is not the same as best scheduling quality.",
    "IQR/MAD protect SLA well but are not always energy-optimal.",
    "MOACO/DRL-MOACO aim for a more balanced solution across pressure levels."
) 15.5 | Out-Null
Add-Takeaway $s "The resource-level results confirm the need for multi-objective evaluation."

# Slide 19
$s = New-Slide $pres; Add-Header $s "Result 6: Effect of DQN Weight Control on MOACO" 19
Add-ImageFit $s (Resolve-Figure "figure_4_8_moaco_drl_moaco_dumbbell.svg") 48 86 560 342 $true | Out-Null
Add-Bullets $s 650 100 260 270 @(
    "Low pressure: DRL-MOACO does not improve fixed MOACO.",
    "Medium pressure: SLA overall improves, but migration count increases.",
    "High pressure: SLA overall decreases by 31.8%; migrations also decrease by 2.8%.",
    "Energy cost remains small: about 1.3%-1.7% higher than fixed MOACO."
) 15 | Out-Null
Add-Takeaway $s "DQN improves MOACO mainly when workload pressure makes fixed objective weights less suitable."

# Slide 20
$s = New-Slide $pres; Add-Header $s "Conclusions" 20
Add-Bullets $s 70 95 800 270 @(
    "The project built a dual-branch DRL-assisted HPC scheduling framework.",
    "Workload modelling confirmed that the processed Blue Waters-based trace is suitable for simulation.",
    "At job level, CR-GBDT gives the strongest runtime input; DQN improves candidate selection incrementally.",
    "At resource level, DRL-guided MOACO is most useful under medium and high workload pressure.",
    "The strongest conclusion is conditional: DRL is useful as an adaptive control layer, not as a universal replacement for traditional scheduling."
) 18 | Out-Null
Add-Card $s 118 380 720 62 "Main contribution" "The dissertation shows how interpretable scheduling and optimization methods can be strengthened by DQN-based adaptive decision control." $Teal
Add-Takeaway $s "The value of DRL appears when the learning layer has a clear, bounded scheduling role."

# Slide 21
$s = New-Slide $pres; Add-Header $s "Future Work" 21
Add-Card $s 75 110 250 210 "1. Broader evaluation" "Use more HPC traces, larger simulation scales, longer scheduling horizons, repeated random seeds, and statistical significance testing." $Blue
Add-Card $s 355 110 250 210 "2. Uncertainty-aware prediction" "Use prediction intervals or overrun probabilities instead of only point runtime estimates, so DQN can reason about delay risk more directly." $Teal
Add-Card $s 635 110 250 210 "3. More adaptive DRL-MOACO" "Explore continuous objective weights or adaptive pressure thresholds while keeping DQN as a controller rather than a black-box optimizer." $Orange
Add-Takeaway $s "The next step is to improve robustness and adaptiveness without losing interpretability."

# Slide 22
$s = New-Slide $pres; Add-Header $s "Key References" 22
Add-Bullets $s 58 92 850 320 @(
    "Lifka (1995): EASY backfilling scheduling foundation.",
    "Mu'alem and Feitelson (2001); Feitelson (2015): runtime estimates, workloads, and scheduling evaluation.",
    "Buyya et al. (2009); Calheiros et al. (2011): CloudSim simulation framework.",
    "Beloglazov and Buyya (2012): energy-aware dynamic VM consolidation.",
    "Dorigo et al. (1996): ant colony optimization.",
    "Mnih et al. (2015); Sutton and Barto (2018): DQN and reinforcement learning foundation.",
    "Zhang et al. (2020); Fan et al. (2021); Kolker-Hicks et al. (2024): RL/DRL for HPC scheduling and backfilling."
) 17 | Out-Null
Add-Text $s 60 438 820 24 "Full reference details are provided in the dissertation reference list." 14 $Muted $false | Out-Null
Add-Takeaway $s "The project builds on classical scheduling, CloudSim-based VM consolidation, and recent DRL scheduling research."

$pres.SaveAs($OutputPath)
$pres.Close()
$ppt.Quit()

Write-Host "Created presentation: $OutputPath"
