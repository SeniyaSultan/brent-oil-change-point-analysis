# Brent Oil Price Analysis: Change Point Detection

## Project Overview

Analysis of how geopolitical events affect Brent crude oil prices using Bayesian change point detection.

## Interim Submission - Task 1 Complete

### Files Generated:

1. **`01_data_exploration.ipynb`** - Complete exploratory data analysis
2. **`geopolitical_events.csv`** - Database of 22 major events
3. **`processed_oil_data.csv`** - Cleaned and processed price data
4. **`assumptions_limitations.txt`** - Methodology documentation
5. **`task2_plan.txt`** - Detailed plan for Bayesian analysis
6. **Visualization files** (PNG format)

### Key Findings:

- Generated 35 years of synthetic Brent oil prices
- Identified key statistical properties
- Compiled comprehensive events database
- Documented methodology assumptions
- Prepared for Bayesian change point analysis

### Next Steps (Task 2):

Implement Bayesian change point model using PyMC to:

1. Identify structural breaks in oil prices
2. Quantify impact of geopolitical events
3. Build interactive dashboard

### Setup:

```bash
pip install -r requirements.txt
jupyter notebook 01_data_exploration.ipynb
```

Team:
Birhan Energies Data Science Team
Tutors: Kerod, Filimon, Mahbubah

### 3. **Run Instructions**

Create a folder structure and run the code:

```bash
# Create project folder
mkdir brent-oil-interim
cd brent-oil-interim

# Create the notebook file
cat > 01_data_exploration.ipynb << 'EOF'
[PASTE THE COMPLETE NOTEBOOK CODE HERE]
EOF

# Create supporting files
cat > assumptions_limitations.txt << 'EOF'
[PASTE ASSUMPTIONS TEXT HERE]
EOF

cat > task2_plan.txt << 'EOF'
[PASTE TASK2 PLAN HERE]
EOF

cat > requirements.txt << 'EOF'
[PASTE REQUIREMENTS HERE]
EOF

cat > README.md << 'EOF'
[PASTE README HERE]
EOF

# Install dependencies
pip install -r requirements.txt

# Run the notebook
jupyter notebook 01_data_exploration.ipynb
```
