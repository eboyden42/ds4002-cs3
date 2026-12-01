# Output

Contains all figures, tables, and artifacts produced for potential use in documents or presentations.

## Table of Contents

* [`artifacts`](./artifacts/README.md): Artifacts produced for final evaluation by [`training`](../scripts/training/README.md).
* `models`: Local-only pretrained IResNet-100 weights (`pretrained/iresnet100.pth`) and per-trial checkpoints (`metric_learning/<trial_id>/best.pt`). Contents are not committed for size reasons; produced by the [`notebooks`](../scripts/training/notebooks/README.md).
* [`eda`](./eda/README.md): Figures and data collected during EDA on raw data.
* *final_metrics.csv*: Contains the final accuracy scores on test and validation datasets for each candidate model, along with 95% confidence intervals on improvements over baseline.  
