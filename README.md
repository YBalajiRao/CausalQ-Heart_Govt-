# CausalQ-Heart: Patient-Specific Causal Ensemble for Heart Disease Prediction

## Project Overview

CausalQ-Heart is a causality-driven, clinically validated framework for cardiovascular disease risk prediction. It integrates quantum-inspired optimization with AHA 2024 guidelines for reliable and interpretable heart disease assessment.

## Features

- **QAOA-Inspired Feature Selection**: Quantum approximate optimization for causal feature selection based on Average Treatment Effect (ATE)
- **LTN-Enhanced Causal Forest**: Logic Tensor Network constraints enforcing AHA 2024 guidelines
- **Patient-Specific Ensemble**: Dynamic model weighting based on individual causal drivers
- **Causal Consistency Score (CCS)**: Novel metric for validating prediction adherence to causal pathways
- **AHA 2024 Compliance**: Full integration with American Heart Association guidelines

## Installation

### Prerequisites

- Python 3.8+
- Node.js (optional, for development)

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```
