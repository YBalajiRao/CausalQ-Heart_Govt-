"""
Configuration settings for CausalQ-Heart Application
"""

import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'causalq-heart-secret-key-2025'
    DEBUG = True
    
    # Model parameters
    N_ESTIMATORS = 100
    CAUSAL_THRESHOLD = 0.5
    ATE_THRESHOLD = 0.1
    
    # AHA Guidelines thresholds (2024)
    AHA_GUIDELINES = {
        'cholesterol_high': 200,
        'cholesterol_very_high': 240,
        'bp_systolic_normal': 120,
        'bp_systolic_elevated': 130,
        'bp_systolic_high': 140,
        'bp_diastolic_normal': 80,
        'bp_diastolic_high': 90,
        'heart_rate_low': 60,
        'heart_rate_high': 100,
        'bmi_normal': 25,
        'bmi_overweight': 30,
        'fasting_glucose_normal': 100,
        'fasting_glucose_prediabetes': 126
    }