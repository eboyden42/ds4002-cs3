# Do You Look Like Your Name? A Case Study

**DS 4002 CS3 Case Study**
**Source project:** DS 4002 Project 3, Group EAZ Inc. (Eli Boyden, Zilan Saadi, Annie Nguyen)
**Instructor:** Prof. Loreto Alonzi

## Scenario

You are a research assistant in a computational social science lab. A 2013 paper reported that a face carries information about its owner's first name, and your PI is skeptical. Your job is to test whether fine-tuning a pretrained face model on first-name labels adds name-related signal beyond a generic baseline, and to report how confident the lab can be in your answer.

This repository contains the dataset instructions, preprocessing code, training notebooks, and evaluation notebook you need to build the full pipeline and write a research brief.

## How to Complete This Case Study

Work through these steps in order.

1. **Read the hook:** [`hook.pdf`](hook.pdf) sets the scenario and your mission.
2. **Read the rubric:** [`rubric.pdf`](rubric.pdf) explains the task and the criteria your work will be judged against.
3. **Read the supplemental papers** in [`supplemental/`](supplemental/):
   - Chen, Gallagher, and Girod (2013), *What's in a Name? First Names as Facial Attributes* (the source of the Names100 dataset)
   - Zwebner et al. (2024), *Can Names Shape Facial Appearance?*
4. **Run the scripts** by following [Running the Pipeline](#running-the-pipeline) below.
5. **Write your research brief** following the rubric.
6. **Check your work.** After you finish, you can compare your pipeline and results against the group's completed analysis on the [`complete`](https://github.com/eboyden42/ds4002-cs3/tree/complete) branch. Try not to look before you have your own results.

## Running the Pipeline

The pipeline has three stages: preprocessing, training, and evaluation. Preprocessing is light enough to run on your own computer. Training and evaluation need a CUDA GPU, so we recommend [LooseLeaf](https://looseleafcloud.org/). You may instead run everything in an environment of your choice, such as another HPC provider, as long as it has a CUDA GPU for stages 2 and 3.

### Stage 1: Preprocess on your computer

1. **Fork the repository** then clone your fork and open a terminal at the repository root.

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Download the dataset.** Get the Names100 archive from the [Stanford Digital Repository](https://purl.stanford.edu/tp945cq9122) and place it at:

   ```text
   data/raw/Names100Dataset.tar.gz
   ```

   Names100 is not redistributed in this repository. Its terms prohibit using the images to identify individuals. See [`data/metadata.md`](data/metadata.md) for the data dictionary, provenance, and license terms. [`data/exclusions.csv`](data/exclusions.csv) lists the images the group manually excluded, identified by SHA-256 hash.

4. **Run preprocessing** from the repository root:

   ```bash
   python scripts/preprocess/preprocess.py
   ```

   The script detects faces, estimates age, removes faces below the age cutoff, aligns and crops faces, removes duplicates, filters rare names, and creates stratified train, validation, and test splits. It produces:

   - `data/processed/faces.h5` (LARGE, should NOT be committed)
   - `data/processed/manifest.csv`

   Record how many images remain after each step. The rubric asks you to report this.

### Stage 2: Train on LooseLeaf (or your own GPU environment)

[Looseleaf](https://looseleafcloud.org/) is a UVA run GPU environment. You can use it to run your analysis, or use any one of UVAs other [HPC options](https://rc.virginia.edu/).

1. **Set up the workspace.** On LooseLeaf, clone or upload this repository to your home directory so that it lives at `~/ds4002-cs3`. The notebooks assume this location. If you use another environment, edit the `REPO_ROOT` variable at the top of each notebook.

2. **Upload your processed data** to `~/ds4002-cs3/data/processed/`. You need both `faces.h5` and `manifest.csv`.

3. **Download the pretrained weights.** Download `model-r100-ii.zip` (R100 MXNet MS1MV2, from the [InsightFace model zoo](https://github.com/deepinsight/insightface/tree/master/model_zoo)) from this [Google Drive link](https://drive.google.com/file/d/1Hc5zUfBATaXUgcU2haUNa7dcaZSw95h2/view), and place it next to the repository folder, not inside it:

   ```text
   .
   ├── ds4002-cs3/
   └── model-r100-ii.zip
   ```

4. **Run the notebooks in order**, from [`scripts/training/notebooks/`](scripts/training/notebooks/). Each notebook begins with a description, its prerequisites, and run instructions. Read it before running anything. Run the first cell of each notebook on its own to install dependencies.

   | Order | Notebook | What it does | Main outputs |
   |---|---|---|---|
   | 1 | `notebook0.ipynb` | Converts the pretrained weights and records the environment. | `output/models/pretrained/iresnet100.pth`, `output/artifacts/setup_environment.json` |
   | 2 | `notebook1.ipynb` | Exports baseline embeddings from the non-fine-tuned model. | `output/artifacts/embeddings/baseline_iresnet100.npz` |
   | 3 | `notebook2.ipynb` | Fine-tunes with Triplet Margin, ArcFace, and SupCon across 10 trials and selects the best trial per loss using validation data. **Needs a GPU.** | `output/artifacts/trial_results.csv`, `output/models/metric_learning/<trial_id>/best.pt` |
   | 4 | `notebook3.ipynb` | Exports embeddings for the selected models and writes a handoff manifest. | `output/artifacts/embeddings/*_selected.npz`, `output/artifacts/handoff_manifest.json` |

   LooseLeaf limits how long a cell can run, so `notebook2.ipynb` is designed to run in pieces. Follow the instructions inside it. For notebooks that need a GPU, right-click the cell and choose **Run on > GPU**.

### Stage 3: Evaluate

Run [`scripts/eval/eval.ipynb`](scripts/eval/eval.ipynb) in the same environment. It checks the training outputs, computes triplet accuracy for the baseline and the three fine-tuned models on the validation and test splits, and runs 2,000 paired bootstrap replicates to get 95% confidence intervals. It takes roughly 15 to 20 minutes and writes:

- `output/artifacts/final_metrics.csv`: triplet accuracy, similarity lift over the baseline, and confidence intervals for each model and split
- `output/artifacts/eval/`: intermediate bootstrap files

Your research brief should be built from these outputs.

## Repository Structure

```text
ds4002-cs3/
├── README.md
├── LICENSE.md
├── hook.pdf                      (start here)
├── rubric.pdf
├── requirements.txt
├── supplemental/                 (papers to read)
├── data/
│   ├── metadata.md               (data dictionary, provenance, license)
│   ├── exclusions.csv            (manually excluded images)
│   ├── raw/                      (put Names100Dataset.tar.gz here)
│   └── processed/                (faces.h5 and manifest.csv are generated here)
├── scripts/
│   ├── preprocess/
│   │   └── preprocess.py
│   ├── training/
│   │   ├── notebooks/            (notebook0 to notebook3)
│   │   ├── face_name_metric_learning/   (training, loading, and export utilities)
│   │   └── face_name_metrics/           (triplet accuracy and bootstrap utilities)
│   └── eval/
│       └── eval.ipynb
└── output/
    ├── artifacts/                (embeddings, trial results, final metrics)
    └── models/                   (weights and checkpoints, not committed)
```

Package documentation for the training utilities is in [`face_name_metric_learning/README.md`](scripts/training/face_name_metric_learning/README.md), and [`face_name_metrics/README.md`](scripts/training/face_name_metrics/README.md).

## Ethics and Data Use

Names100 contains photos of real people collected from Flickr. Use it only to answer the research question in this case study. Do not use it, or any model you train on it, to identify individuals. Predicting a name from a face can reinforce stereotypes if misapplied, so be careful about how you describe what your results do and do not show.

## License

See [`LICENSE.md`](LICENSE.md).
