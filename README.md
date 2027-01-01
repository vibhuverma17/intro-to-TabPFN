# Intro to TabPFN

Slides and notebooks on TabPFN, a pretrained model for tables: how it works, how it compares with XGBoost, and when to use it.

**Slides:** [docs/tabpfn_intro_slides.pdf](docs/tabpfn_intro_slides.pdf)

A 25-slide lesson in three parts: how it works, using it, and its history and what is next. Five appendix slides hold the details. Each slide links to the code behind it, in the top right corner.

## Setup

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab notebooks
```

### Prior Labs account

Notebooks 1 to 3 use TabPFN on Prior Labs' servers, so they need an account. `4_build_tiny_tabpfn` does not.

1. Sign up at [platform.priorlabs.ai](https://platform.priorlabs.ai) and copy your [API key](https://platform.priorlabs.ai/account/api-keys).
2. Run the first code cell of a notebook. If it asks, choose `1`, paste the key and press Enter. It is remembered for next time.

To skip the question, set the key before you start Jupyter:

```
export TABPFN_TOKEN="your-api-key"
```

Keep the key out of the notebooks, because anything typed in a cell is saved with them.

These notebooks upload their tables to Prior Labs. Don't use private data without permission.

## Notebooks

Start with [1_predict](notebooks/1_predict.ipynb).

| Notebook | What it covers |
|---|---|
| [1_predict](notebooks/1_predict.ipynb) | Classification, regression and forecasting, next to XGBoost |
| [2_explain](notebooks/2_explain.ipynb) | SHAP and response curves |
| [3_cache](notebooks/3_cache.ipynb) | The KV cache, and when it helps |
| [4_build_tiny_tabpfn](notebooks/4_build_tiny_tabpfn.ipynb) | Pretrain a small TabPFN from scratch, and compare it with XGBoost |

## Folders

```
data/                 the tables
notebooks/            the notebooks
notebooks/helpers/    shared code: data, client, xgb, plots, explain, speed, tiny
notebooks/images/     diagrams for 4_build_tiny_tabpfn
docs/                 the slides
docs/slides/          the script that draws them
```

## Sources

- The tiny TabPFN follows [nanoTabPFN](https://github.com/automl/nanoTabPFN) ([paper](https://arxiv.org/abs/2511.03634)).
- TabPFN is made by [Prior Labs](https://github.com/PriorLabs/TabPFN). Check the license of the version you use before putting it in production.
- Data: [UCI Heart Disease](https://archive.ics.uci.edu/dataset/45/heart+disease), [Ames Housing](https://www.openml.org/d/42165), and German day-ahead electricity prices from [Nixtla](https://github.com/Nixtla/transfer-learning-time-series).
