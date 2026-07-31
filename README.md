# retention-lab — 电商用户复购预测项目

基于 Online Retail II 数据集构建端到端的用户复购预测流水线，覆盖数据质量检测、特征工程、特征回溯、模型回溯打分、报告产出全流程。

## 项目结构

```
retention-lab/
├── data/
│   ├── online_retail_ii.csv      # 原始交易数据（80 万行）
│   ├── features.csv              # 特征表（运行 02 后生成）
│   └── user_scores.csv           # 用户打分表（运行 04 后生成）
├── notebooks/
│   ├── 01_data_quality.ipynb     # 数据质量检测
│   ├── 02_feature_engineering.ipynb  # 特征工程
│   ├── 03_feature_stability.ipynb    # 特征回溯（PSI 漂移）
│   ├── 04_model_backtest.ipynb       # 模型回溯打分
│   └── 05_report.ipynb               # 项目报告
├── src/
│   ├── generate_data.py          # 生成合成数据集
│   └── generate_notebooks.py     # 生成所有 Notebook
├── reports/
└── README.md
```

## 运行环境

- Python 3.13+
- 依赖：pandas, numpy, scikit-learn, matplotlib, seaborn

## 运行步骤

```bash
# 1. 安装依赖
pip install pandas numpy scikit-learn matplotlib seaborn

# 2. 启动 JupyterLab
jupyter lab

# 3. 在 JupyterLab 中按顺序打开并运行 Notebook
# notebooks/01_data_quality.ipynb
# notebooks/02_feature_engineering.ipynb
# notebooks/03_feature_stability.ipynb
# notebooks/04_model_backtest.ipynb
# notebooks/05_report.ipynb
```

## 数据说明

使用 UCI Online Retail II 数据集（英国电商 2009-12 至 2011-12 交易记录）。
项目内附 `src/generate_data.py` 可生成符合真实分布的合成数据，无需下载。

## 模型选择

- 逻辑回归（基线）
- 随机森林（主模型）

评估指标：AUC、准确率、混淆矩阵、ROC 曲线。
