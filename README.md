🛢️ Brent Oil Change Point Analysis

Detecting Structural Breaks in Oil Prices Using Bayesian Time Series Modeling

A data science project that analyzes how geopolitical and economic events impact Brent crude oil prices using Bayesian Change Point Detection and an interactive dashboard.

Author: Seniya Sultan
Organization: Birhan Energies
Challenge: Change Point Analysis & Statistical Modeling of Time Series Data
Period: Feb 4–10, 2026
Final Submission: Feb 10, 2026, 8:00 PM UTC

📊 Project Overview

The global oil market is highly volatile and heavily influenced by geopolitical conflicts, economic crises, sanctions, and OPEC decisions.
This project applies Bayesian change point detection to identify structural breaks in Brent crude oil prices and associate them with real-world events.

The goal is to provide actionable, data-driven insights for:

Investors

Policymakers

Energy companies

through statistical modeling, visual analysis, and an interactive dashboard.

🎯 Business Objectives

Identify key geopolitical and economic events that significantly impact oil prices

Quantify price shifts using Bayesian statistical models

Provide insights to support:

Investment strategy optimization

Risk management and hedging

Policy development and market stability

Energy sector operational planning

🧠 What I Built
🔬 Advanced Analytics

Bayesian Change Point Detection (PyMC)

MCMC sampling with convergence diagnostics

Time series stationarity testing

Event correlation and impact quantification

📈 Interactive Dashboard

Real-time price visualization

Event overlays

Change point explorer

Volatility analysis

Exportable results

📊 Reporting

Statistical uncertainty quantification

Stakeholder-ready impact summaries

Business-focused insights

📁 Project Structure
brent-oil-analysis/
├── analysis/
│ ├── 01_data_exploration.ipynb
│ ├── 02_bayesian_change_point.ipynb
│ ├── 03_event_correlation.ipynb
│ └── utils/
│ ├── data_loader.py
│ ├── bayesian_model.py
│ ├── visualization.py
│ └── config.py
│
├── dashboard/
│ ├── backend/ # Flask API
│ └── frontend/ # React UI
│
├── data/
│ ├── raw/
│ ├── processed/
│ └── events/
│
├── reports/
│ ├── final_report.pdf
│ └── presentation/
│
├── requirements.txt
├── README.md
└── .gitignore

🛠️ Installation
Prerequisites

Python 3.8+

Node.js 14+

Git

Clone & Install
git clone https://github.com/SeniyaSultan/brent-oil-change-point-analysis.git
cd brent-oil-change-point-analysis
pip install -r requirements.txt

Frontend (optional)
cd dashboard/frontend
npm install
cd ../..

🚀 Quick Start
Run Analysis
python run_analysis.py

or

jupyter notebook analysis/01_data_exploration.ipynb

Start Dashboard

# Backend

cd dashboard/backend
python app.py

# Frontend

cd dashboard/frontend
npm start

🔬 Methodology

1. Data

Daily Brent prices (1987–2022)

Log returns for stationarity

22+ geopolitical events

2.  Bayesian Model
    with pm.Model():
    τ = pm.DiscreteUniform("τ", 0, T)
    μ1 = pm.Normal("μ1", 0, 10)
    μ2 = pm.Normal("μ2", 0, 10)
    σ = pm.HalfNormal("σ", 10)

        mean = pm.math.switch(t < τ, μ1, μ2)
        y = pm.Normal("y", mean, σ, observed=data)

3.  Sampling

4 chains

2000 draws

R-hat < 1.01

📈 Key Findings
Event Date Price Change Impact
Russia–Ukraine War 2022-02-24 +25.6% 🔴 High
OPEC+ Price War 2020-03-06 -37.3% 🔴 Very High
Lehman Collapse 2008-09-15 -41.0% 🔴 Very High

Average Event Impact: ±25.8%
Annualized Volatility: 34.12%

🖥️ Dashboard Features

Event highlighting

Change point visualization

Filters & date ranges

Volatility panel

Mobile responsive

👩‍💻 Team

Full Implementation: Seniya Sultan

Data Science Lead: Kerod

Bayesian Modeling: Filimon

Dashboard Dev: Mahbubah

📅 Timeline
Phase Status
Task 1 – Foundation ✅
Task 2 – Bayesian Modeling ✅
Task 3 – Dashboard ✅
Final Submission ✅
🙏 Acknowledgments

10 Academy

PyMC Community

React & Flask Teams

Birhan Energies

⭐ Support

If you like this project, give it a ⭐ on GitHub!
