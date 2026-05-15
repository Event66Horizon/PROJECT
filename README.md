# Risk-Aware DRL Scheduling for Cloud and HPC Workloads

This repository accompanies the paper submission code artifact for risk-aware
resource scheduling. The clean artifact submitted to GitHub is:

```text
paper_submission_code_20260515.zip
```

The zip file contains the reproducible package `TO_SUBMIT_CODE/`. Use this zip
as the canonical starting point for reproduction instead of the full local
working directory, which may contain drafts, reports, temporary files and large
intermediate outputs.

## What Is Included

After extracting the zip, the package layout is:

```text
TO_SUBMIT_CODE/
  REPRODUCTION_GUIDE.md
  README_SUBMISSION.md
  dqn-vm-migration-scheduler/
  cloudsim-ext/
  DIR-dataset/
  workload-generation-scripts/
```

Main components:

- `dqn-vm-migration-scheduler/`: standalone Java implementation of the
  source-host risk prediction plus DQN VM migration scheduler.
- `cloudsim-ext/`: trimmed CloudSim extension with the paper experiments,
  including risk prediction plus DQN/PPO migration policies, trace-driven
  fusion policies and HPC trust/backfill experiments.
- `DIR-dataset/`: bundled workload traces used by the trace-driven scripts.
- `workload-generation-scripts/`: scripts for synthetic workload generation
  and distribution comparison.
- `REPRODUCTION_GUIDE.md`: detailed paper-submission reproduction guide.

## Environment

Recommended environment:

- Windows PowerShell
- JDK 17 or later. JDK 21 was used when packaging.
- Maven or Maven Daemon (`mvn` or `mvnd`)
- Python 3.10 or later

Check the tools:

```powershell
java -version
mvn -version
python --version
```

If a tool is not on `PATH`, most scripts accept explicit paths such as
`-JavaHome`, `-Mvn`, `-Mvnd` or `-PythonExe`.

Python dependencies are split by component:

```powershell
pip install -r .\dqn-vm-migration-scheduler\requirements-risk.txt
pip install -r .\workload-generation-scripts\requirements-generation.txt
```

The first Maven run may download dependencies unless they already exist in the
local Maven cache.

## Reproduction From The GitHub Zip

From the GitHub repository root:

```powershell
Expand-Archive -Path .\paper_submission_code_20260515.zip -DestinationPath . -Force
cd .\TO_SUBMIT_CODE
```

If you are using this local workspace instead of the GitHub zip, the already
extracted package is under:

```text
paper_submission_clean\TO_SUBMIT_CODE
```

For the full detailed instructions, open:

```text
TO_SUBMIT_CODE\REPRODUCTION_GUIDE.md
```

## Minimal Reproduction Path

The following sequence gives a compact verification path for reviewers.
Each numbered step below assumes that the current directory is the extracted
`TO_SUBMIT_CODE` package root. If you run one step after another, return to the
package root before starting the next step.

### 1. Standalone DQN VM Migration Scheduler

```powershell
cd .\dqn-vm-migration-scheduler
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

This compiles the Java scheduler and runs a baseline DQN scheduling simulation.
Typical output:

```text
dqn-vm-migration-scheduler\out\
```

### 2. Full Standalone Risk-Model Pipeline

```powershell
cd .\dqn-vm-migration-scheduler
powershell -ExecutionPolicy Bypass -File .\scripts\run_full_experiment.ps1 -InstallPythonDeps
```

This runs the complete standalone pipeline:

1. Compile the Java DQN scheduler.
2. Run the heuristic source-host baseline.
3. Export `host_risk_dataset.csv`.
4. Train Random Forest, GBDT and XGBoost risk models.
5. Run DQN again using each model's `risk_predictions.csv`.

Typical output:

```text
dqn-vm-migration-scheduler\results-experiment\
```

### 3. CloudSim Risk Prediction Plus DQN Quick Check

```powershell
cd .\cloudsim-ext
powershell -ExecutionPolicy Bypass -File .\run_cloudsim_risk_dqn_experiment.ps1 -QuickMode
```

`-QuickMode` shortens the simulation and trains only the Random Forest model by
default. It is intended to verify that CloudSim data export, Python risk-model
training, predicted-risk replay and DQN action output all work end to end.

Typical output:

```text
cloudsim-ext\results-risk-dqn\
```

To run the PPO variant with a fixed prediction file:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_cloudsim_fixed_prediction_policy.ps1 `
  -PredictionCsv <path-to-risk_predictions.csv> `
  -VmAllocationPolicy risk_ppo
```

There is no separate standalone `ppo-balanced` project. The PPO CloudSim policy
is implemented in:

```text
cloudsim-ext\modules\cloudsim\src\main\java\org\cloudbus\cloudsim\power\PowerVmAllocationPolicyMigrationRiskPpo.java
```

### 4. Trace-Driven Fusion Experiment

```powershell
cd .\cloudsim-ext
powershell -ExecutionPolicy Bypass -File .\run_tracepower_fused_25_experiments.ps1
```

The default trace input is bundled in the submitted package:

```text
DIR-dataset\Gen-Parallel-Workloads-main\BW\generated_data_custom\synthetic_data_vae.csv
```

Typical outputs:

```text
cloudsim-ext\generated_workload\
cloudsim-ext\batch_output\tracepower_fused_25\
```

### 5. HPC Trust Backfill Plus CRGBDT

```powershell
cd .\cloudsim-ext
powershell -ExecutionPolicy Bypass -File .\run_trust_backfill_crgbdt_experiment.ps1
```

Typical output:

```text
cloudsim-ext\batch_output\trust_backfill_crgbdt\
```

## Workload Generation Reproduction

To regenerate and compare synthetic workload traces:

```powershell
cd .\workload-generation-scripts
pip install -r .\requirements-generation.txt
python .\scripts\generate_and_compare.py `
  --train ..\DIR-dataset\Gen-Parallel-Workloads-main\BW\training_data\blue_waters_data_training.csv `
  --tvae ..\DIR-dataset\Gen-Parallel-Workloads-main\BW\generated_data\synthetic_data_tvae_bw.csv `
  --out ..\DIR-dataset\Gen-Parallel-Workloads-main\BW\generated_data_custom `
  --methods vae wae parametric tvae
```

This writes generated traces, numeric and categorical metrics, comparison
plots and a parametric fitting report.

## Important Output Locations

Runtime outputs are generated under:

```text
dqn-vm-migration-scheduler\out\
dqn-vm-migration-scheduler\results-experiment\
cloudsim-ext\results-risk-dqn\
cloudsim-ext\batch_output\
cloudsim-ext\generated_workload\
```

These folders are reproducible outputs and can be deleted before a fresh run.

## Reproducibility Notes

- Use `paper_submission_code_20260515.zip` as the clean, submitted artifact.
- The package scripts prefer package-local `DIR-dataset/` and
  `dqn-vm-migration-scheduler/` paths when available.
- Default seeds are fixed in the main scripts, but small numerical differences
  can occur across Java, Maven, Python package and hardware versions.
- For a quick review pass, run the standalone scheduler first, then
  `run_cloudsim_risk_dqn_experiment.ps1 -QuickMode`, then the trace-driven and
  trust-backfill scripts.
- Detailed parameters, outputs and script entry points are documented in
  `TO_SUBMIT_CODE\REPRODUCTION_GUIDE.md`.
