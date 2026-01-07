"""
AHA 2024 Guidelines Engine
"""

class AHAGuidelinesEngine:
    """
    American Heart Association 2024 Guidelines Engine
    for cardiovascular risk assessment and intervention recommendations
    """
    
    GUIDELINES = {
        'cholesterol': {
            'desirable': {'max': 200, 'unit': 'mg/dL'},
            'borderline_high': {'min': 200, 'max': 239, 'unit': 'mg/dL'},
            'high': {'min': 240, 'unit': 'mg/dL'}
        },
        'ldl_cholesterol': {
            'optimal': {'max': 100, 'unit': 'mg/dL'},
            'near_optimal': {'min': 100, 'max': 129, 'unit': 'mg/dL'},
            'borderline_high': {'min': 130, 'max': 159, 'unit': 'mg/dL'},
            'high': {'min': 160, 'max': 189, 'unit': 'mg/dL'},
            'very_high': {'min': 190, 'unit': 'mg/dL'}
        },
        'blood_pressure': {
            'normal': {'systolic_max': 120, 'diastolic_max': 80},
            'elevated': {'systolic_min': 120, 'systolic_max': 129, 'diastolic_max': 80},
            'high_stage1': {'systolic_min': 130, 'systolic_max': 139, 'diastolic_min': 80, 'diastolic_max': 89},
            'high_stage2': {'systolic_min': 140, 'diastolic_min': 90},
            'crisis': {'systolic_min': 180, 'diastolic_min': 120}
        },
        'bmi': {
            'underweight': {'max': 18.5},
            'normal': {'min': 18.5, 'max': 24.9},
            'overweight': {'min': 25, 'max': 29.9},
            'obese': {'min': 30}
        },
        'physical_activity': {
            'minimum_aerobic': {'minutes_per_week': 150, 'intensity': 'moderate'},
            'optimal_aerobic': {'minutes_per_week': 300, 'intensity': 'moderate'}
        }
    }
    
    RISK_FACTORS = [
        'age', 'sex', 'smoking', 'diabetes', 'hypertension', 
        'hyperlipidemia', 'family_history', 'obesity', 'sedentary_lifestyle'
    ]
    
    @classmethod
    def assess_cholesterol_risk(cls, total_cholesterol, ldl=None, hdl=None):
        """Assess cholesterol-related cardiovascular risk"""
        risk_level = 'low'
        recommendations = []
        
        if total_cholesterol >= 240:
            risk_level = 'high'
            recommendations.append('Initiate statin therapy discussion')
            recommendations.append('Intensive lifestyle modification')
        elif total_cholesterol >= 200:
            risk_level = 'moderate'
            recommendations.append('Lifestyle modification')
            recommendations.append('Consider statin therapy based on other risk factors')
        else:
            recommendations.append('Maintain current lifestyle')
            recommendations.append('Regular monitoring recommended')
        
        return {
            'risk_level': risk_level,
            'recommendations': recommendations,
            'guideline_reference': 'AHA/ACC 2024 Cholesterol Guidelines'
        }
    
    @classmethod
    def assess_blood_pressure_risk(cls, systolic, diastolic):
        """Assess blood pressure-related cardiovascular risk"""
        if systolic >= 180 or diastolic >= 120:
            category = 'Hypertensive Crisis'
            risk_level = 'critical'
            recommendations = ['Immediate medical attention required']
        elif systolic >= 140 or diastolic >= 90:
            category = 'High Blood Pressure Stage 2'
            risk_level = 'high'
            recommendations = [
                'Combination of 2 antihypertensive drugs recommended',
                'Lifestyle modification essential',
                'Monthly follow-up until controlled'
            ]
        elif systolic >= 130 or diastolic >= 80:
            category = 'High Blood Pressure Stage 1'
            risk_level = 'moderate'
            recommendations = [
                'Lifestyle modification',
                'Consider medication if high CVD risk',
                'Reassess in 3-6 months'
            ]
        elif systolic >= 120:
            category = 'Elevated'
            risk_level = 'low-moderate'
            recommendations = [
                'Lifestyle modification',
                'Reassess in 3-6 months'
            ]
        else:
            category = 'Normal'
            risk_level = 'low'
            recommendations = ['Annual monitoring', 'Maintain healthy lifestyle']
        
        return {
            'category': category,
            'risk_level': risk_level,
            'recommendations': recommendations,
            'guideline_reference': 'AHA/ACC 2024 Hypertension Guidelines'
        }
    
    @classmethod
    def get_intervention_protocol(cls, risk_factors):
        """Generate intervention protocol based on risk factors"""
        protocols = []
        
        if 'high_cholesterol' in risk_factors:
            protocols.append({
                'intervention': 'Lipid Management',
                'first_line': 'Statin therapy',
                'lifestyle': ['Low saturated fat diet', 'Increase fiber intake', 'Regular exercise'],
                'monitoring': 'Lipid panel every 4-12 weeks initially'
            })
        
        if 'hypertension' in risk_factors:
            protocols.append({
                'intervention': 'Blood Pressure Management',
                'first_line': 'ACE inhibitor or ARB',
                'lifestyle': ['DASH diet', 'Sodium restriction', 'Weight management'],
                'monitoring': 'Home BP monitoring, clinic visits every 1-3 months'
            })
        
        if 'diabetes' in risk_factors:
            protocols.append({
                'intervention': 'Glucose Management',
                'first_line': 'Metformin (if no contraindications)',
                'lifestyle': ['Carbohydrate management', 'Regular physical activity'],
                'monitoring': 'HbA1c every 3 months, glucose monitoring'
            })
        
        return protocols