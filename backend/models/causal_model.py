"""
Main CausalQAOA-AHA Model
Integrates all components for heart disease prediction
"""

import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score
from .qaoa_optimizer import QAOAOptimizer
from .causal_forest import CausalForest

class CausalQAOAModel:
    """
    Main model integrating:
    - QAOA-inspired feature selection
    - Causal Forest with LTN constraints
    - AHA 2024 guideline enforcement
    - Patient-specific ensemble weighting
    """
    
    def __init__(self, config=None):
        self.config = config or {}
        self.scaler = StandardScaler()
        self.qaoa_optimizer = None
        self.causal_forest = None
        self.feature_names = None
        self.is_fitted = False
        
        # AHA Guidelines
        self.aha_guidelines = {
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
        
    def _generate_training_data(self):
        """Generate synthetic training data based on medical knowledge"""
        np.random.seed(42)
        n_samples = 1000
        
        # Generate features
        age = np.random.normal(54, 9, n_samples).clip(29, 77)
        sex = np.random.binomial(1, 0.68, n_samples)
        cp = np.random.randint(0, 4, n_samples)
        trestbps = np.random.normal(131, 17, n_samples).clip(94, 200)
        cholesterol = np.random.normal(246, 52, n_samples).clip(126, 564)
        fbs = np.random.binomial(1, 0.15, n_samples)
        restecg = np.random.randint(0, 3, n_samples)
        thalach = np.random.normal(149, 23, n_samples).clip(71, 202)
        exang = np.random.binomial(1, 0.33, n_samples)
        oldpeak = np.random.exponential(1.0, n_samples).clip(0, 6.2)
        slope = np.random.randint(0, 3, n_samples)
        ca = np.random.randint(0, 4, n_samples)
        thal = np.random.choice([0, 1, 2, 3], n_samples, p=[0.05, 0.05, 0.55, 0.35])
        
        X = np.column_stack([
            age, sex, cp, trestbps, cholesterol, fbs, 
            restecg, thalach, exang, oldpeak, slope, ca, thal
        ])
        
        self.feature_names = [
            'age', 'sex', 'cp', 'trestbps', 'cholesterol', 'fbs',
            'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal'
        ]
        
        # Generate target based on causal relationships (simplified)
        risk_score = (
            0.03 * (age - 50) +
            0.15 * sex +
            0.2 * (cp / 3) +
            0.02 * (trestbps - 120) / 20 +
            0.015 * (cholesterol - 200) / 50 +
            0.1 * fbs +
            0.05 * restecg +
            -0.02 * (thalach - 150) / 20 +
            0.25 * exang +
            0.15 * oldpeak +
            0.1 * slope +
            0.2 * ca +
            0.15 * (thal == 3).astype(int)
        )
        
        # Add noise and convert to probability
        risk_score += np.random.normal(0, 0.1, n_samples)
        prob = 1 / (1 + np.exp(-risk_score))
        y = (prob > 0.5).astype(int)
        
        return X, y
    
    def fit(self, X=None, y=None, feature_names=None):
        """Fit the complete model"""
        if X is None:
            X, y = self._generate_training_data()
            feature_names = self.feature_names
        else:
            self.feature_names = feature_names
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # QAOA Feature Selection
        self.qaoa_optimizer = QAOAOptimizer(n_features=len(self.feature_names))
        feature_selection = self.qaoa_optimizer.optimize_features(X_scaled, y, self.feature_names)
        
        # Fit Causal Forest
        self.causal_forest = CausalForest(
            n_estimators=100,
            aha_guidelines=self.aha_guidelines
        )
        self.causal_forest.fit(X_scaled, y, self.feature_names)
        
        self.is_fitted = True
        
        return {
            'status': 'success',
            'n_samples': len(X),
            'n_features': len(self.feature_names),
            'feature_selection': feature_selection
        }
    
    def predict(self, patient_data):
        """
        Make prediction for a single patient
        Returns comprehensive analysis
        """
        if not self.is_fitted:
            self.fit()
        
        # Prepare input
        X = np.array(patient_data).reshape(1, -1)
        X_scaled = self.scaler.transform(X)
        
        # Get prediction
        risk_probability = self.causal_forest.predict_proba(X_scaled)[0]
        prediction = int(risk_probability >= 0.5)
        
        # Get causal drivers
        causal_drivers = self.causal_forest.get_patient_causal_drivers(X[0])
        
        # Calculate CCS
        ccs = self._calculate_causal_consistency_score(X[0], risk_probability)
        
        # Generate recommendations
        recommendations = self._generate_aha_recommendations(X[0], causal_drivers)
        
        # Risk category
        if risk_probability < 0.3:
            risk_category = 'Low'
        elif risk_probability < 0.6:
            risk_category = 'Moderate'
        elif risk_probability < 0.8:
            risk_category = 'High'
        else:
            risk_category = 'Very High'
        
        return {
            'prediction': prediction,
            'risk_probability': float(risk_probability),
            'risk_category': risk_category,
            'causal_drivers': causal_drivers,
            'causal_consistency_score': ccs,
            'recommendations': recommendations,
            'aha_compliance': self._check_aha_compliance(X[0])
        }
    
    def _calculate_causal_consistency_score(self, patient_data, prediction):
        """
        Calculate Causal Consistency Score (CCS)
        Measures adherence to causal pathways
        """
        score = 0.0
        total_weight = 0.0
        
        patient_dict = dict(zip(self.feature_names, patient_data))
        
        # Check causal pathway consistency
        causal_pathways = [
            ('cholesterol', 200, 0.6, 'positive'),
            ('trestbps', 140, 0.65, 'positive'),
            ('age', 55, 0.55, 'positive'),
            ('exang', 0.5, 0.6, 'positive'),
            ('oldpeak', 1.5, 0.6, 'positive'),
            ('ca', 0.5, 0.65, 'positive'),
            ('thalach', 150, 0.5, 'negative'),
        ]
        
        for feature, threshold, expected_risk, direction in causal_pathways:
            if feature in patient_dict:
                value = patient_dict[feature]
                weight = 1.0
                
                if direction == 'positive':
                    if value > threshold and prediction >= expected_risk:
                        score += weight
                    elif value <= threshold and prediction < expected_risk:
                        score += weight
                    else:
                        score += 0.5 * weight
                else:  # negative relationship
                    if value < threshold and prediction >= expected_risk:
                        score += weight
                    elif value >= threshold and prediction < expected_risk:
                        score += weight
                    else:
                        score += 0.5 * weight
                
                total_weight += weight
        
        ccs = (score / total_weight) if total_weight > 0 else 0.5
        
        return {
            'score': float(ccs),
            'interpretation': 'High' if ccs > 0.8 else 'Moderate' if ccs > 0.6 else 'Low',
            'pathways_checked': len(causal_pathways)
        }
    
    def _generate_aha_recommendations(self, patient_data, causal_drivers):
        """Generate AHA-aligned treatment recommendations"""
        recommendations = []
        patient_dict = dict(zip(self.feature_names, patient_data))
        
        # Cholesterol management
        if patient_dict.get('cholesterol', 0) > 200:
            recommendations.append({
                'category': 'Cholesterol Management',
                'priority': 'High' if patient_dict['cholesterol'] > 240 else 'Moderate',
                'interventions': [
                    'Consider statin therapy evaluation',
                    'Adopt heart-healthy diet (Mediterranean or DASH)',
                    'Increase physical activity to 150 min/week',
                    'Limit saturated fat intake to <6% of calories'
                ],
                'aha_reference': 'AHA 2024 Cholesterol Guidelines'
            })
        
        # Blood pressure management
        if patient_dict.get('trestbps', 0) > 130:
            recommendations.append({
                'category': 'Blood Pressure Control',
                'priority': 'High' if patient_dict['trestbps'] > 140 else 'Moderate',
                'interventions': [
                    'Monitor blood pressure regularly',
                    'Reduce sodium intake to <2300mg/day',
                    'Consider antihypertensive medication',
                    'Maintain healthy weight (BMI < 25)'
                ],
                'aha_reference': 'AHA 2024 Hypertension Guidelines'
            })
        
        # Exercise and heart rate
        if patient_dict.get('thalach', 200) < 120:
            recommendations.append({
                'category': 'Cardiovascular Fitness',
                'priority': 'Moderate',
                'interventions': [
                    'Cardiac rehabilitation evaluation',
                    'Supervised exercise program',
                    'Gradual increase in aerobic activity'
                ],
                'aha_reference': 'AHA Physical Activity Guidelines'
            })
        
        # Diabetes/glucose management
        if patient_dict.get('fbs', 0) == 1:
            recommendations.append({
                'category': 'Glucose Management',
                'priority': 'High',
                'interventions': [
                    'Monitor blood glucose levels',
                    'Consider diabetes screening (HbA1c)',
                    'Dietary modification for glucose control',
                    'Evaluate for diabetes medications'
                ],
                'aha_reference': 'AHA Diabetes & CVD Guidelines'
            })
        
        # Smoking cessation (if applicable based on other factors)
        recommendations.append({
            'category': 'Lifestyle Modifications',
            'priority': 'Moderate',
            'interventions': [
                'Smoking cessation if applicable',
                'Stress management techniques',
                'Regular sleep schedule (7-9 hours)',
                'Limit alcohol consumption'
            ],
            'aha_reference': 'AHA Lifestyle Guidelines'
        })
        
        return recommendations
    
    def _check_aha_compliance(self, patient_data):
        """Check compliance with AHA guidelines"""
        patient_dict = dict(zip(self.feature_names, patient_data))
        
        compliance = {
            'cholesterol': {
                'value': patient_dict.get('cholesterol', 0),
                'target': '<200 mg/dL',
                'status': 'Compliant' if patient_dict.get('cholesterol', 0) < 200 else 'Non-compliant'
            },
            'blood_pressure': {
                'value': patient_dict.get('trestbps', 0),
                'target': '<130 mmHg systolic',
                'status': 'Compliant' if patient_dict.get('trestbps', 0) < 130 else 'Non-compliant'
            },
            'fasting_glucose': {
                'value': 'Elevated' if patient_dict.get('fbs', 0) == 1 else 'Normal',
                'target': '<100 mg/dL',
                'status': 'Compliant' if patient_dict.get('fbs', 0) == 0 else 'Non-compliant'
            }
        }
        
        compliant_count = sum(1 for v in compliance.values() if v['status'] == 'Compliant')
        
        return {
            'details': compliance,
            'overall_compliance': f'{compliant_count}/{len(compliance)}',
            'percentage': round(compliant_count / len(compliance) * 100, 1)
        }