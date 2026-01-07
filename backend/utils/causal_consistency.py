"""
Causal Consistency Score Calculator
"""

import numpy as np

class CausalConsistencyCalculator:
    """
    Calculate Causal Consistency Score (CCS)
    Measures adherence to established causal pathways in cardiovascular disease
    """
    
    # Established causal relationships in CVD
    CAUSAL_PATHWAYS = {
        'cholesterol': {
            'direction': 'positive',
            'threshold': 200,
            'strength': 0.8,
            'evidence_level': 'A',
            'mechanism': 'Atherosclerosis formation'
        },
        'blood_pressure': {
            'direction': 'positive',
            'threshold': 130,
            'strength': 0.85,
            'evidence_level': 'A',
            'mechanism': 'Vascular damage and cardiac workload'
        },
        'age': {
            'direction': 'positive',
            'threshold': 55,
            'strength': 0.7,
            'evidence_level': 'A',
            'mechanism': 'Cumulative vascular aging'
        },
        'diabetes': {
            'direction': 'positive',
            'threshold': 0.5,
            'strength': 0.75,
            'evidence_level': 'A',
            'mechanism': 'Metabolic dysfunction and vascular damage'
        },
        'smoking': {
            'direction': 'positive',
            'threshold': 0.5,
            'strength': 0.9,
            'evidence_level': 'A',
            'mechanism': 'Endothelial damage and inflammation'
        },
        'exercise': {
            'direction': 'negative',
            'threshold': 150,
            'strength': 0.65,
            'evidence_level': 'A',
            'mechanism': 'Cardioprotective effects'
        },
        'max_heart_rate': {
            'direction': 'negative',
            'threshold': 150,
            'strength': 0.6,
            'evidence_level': 'B',
            'mechanism': 'Cardiovascular fitness indicator'
        }
    }
    
    @classmethod
    def calculate_ccs(cls, patient_features, prediction_probability, feature_mapping=None):
        """
        Calculate Causal Consistency Score
        
        Args:
            patient_features: dict of patient feature values
            prediction_probability: model's predicted probability of disease
            feature_mapping: optional mapping from model features to causal pathway names
        
        Returns:
            dict with CCS score and detailed analysis
        """
        if feature_mapping is None:
            feature_mapping = {
                'cholesterol': 'cholesterol',
                'trestbps': 'blood_pressure',
                'age': 'age',
                'fbs': 'diabetes',
                'thalach': 'max_heart_rate'
            }
        
        scores = []
        pathway_details = []
        
        for model_feature, pathway_name in feature_mapping.items():
            if model_feature not in patient_features:
                continue
            if pathway_name not in cls.CAUSAL_PATHWAYS:
                continue
            
            pathway = cls.CAUSAL_PATHWAYS[pathway_name]
            value = patient_features[model_feature]
            
            # Determine if the feature is above/below threshold
            if pathway['direction'] == 'positive':
                is_risk_elevated = value > pathway['threshold']
                expected_high_risk = is_risk_elevated
            else:
                is_risk_elevated = value < pathway['threshold']
                expected_high_risk = is_risk_elevated
            
            # Check consistency with prediction
            prediction_is_high = prediction_probability > 0.5
            
            # Calculate pathway score
            if expected_high_risk == prediction_is_high:
                pathway_score = 1.0  # Consistent
            elif abs(prediction_probability - 0.5) < 0.2:
                pathway_score = 0.7  # Borderline case
            else:
                pathway_score = 0.3  # Inconsistent
            
            # Weight by evidence strength
            weighted_score = pathway_score * pathway['strength']
            scores.append(weighted_score)
            
            pathway_details.append({
                'pathway': pathway_name,
                'feature': model_feature,
                'value': value,
                'threshold': pathway['threshold'],
                'direction': pathway['direction'],
                'is_risk_elevated': is_risk_elevated,
                'consistency_score': pathway_score,
                'weighted_score': weighted_score,
                'evidence_level': pathway['evidence_level'],
                'mechanism': pathway['mechanism']
            })
        
        # Calculate overall CCS
        if scores:
            overall_ccs = np.mean(scores)
        else:
            overall_ccs = 0.5  # Default if no pathways could be evaluated
        
        # Interpretation
        if overall_ccs >= 0.85:
            interpretation = 'Excellent'
            description = 'Prediction aligns very well with established causal pathways'
        elif overall_ccs >= 0.7:
            interpretation = 'Good'
            description = 'Prediction generally consistent with causal pathways'
        elif overall_ccs >= 0.5:
            interpretation = 'Moderate'
            description = 'Some inconsistencies with established causal relationships'
        else:
            interpretation = 'Low'
            description = 'Prediction may not align with clinical expectations'
        
        return {
            'overall_ccs': round(float(overall_ccs), 3),
            'interpretation': interpretation,
            'description': description,
            'pathways_evaluated': len(scores),
            'pathway_details': pathway_details
        }