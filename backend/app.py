"""
CausalQ-Heart: Flask Backend API
Fixed version with proper error handling
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import numpy as np
import os
import sys

# Add the backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.causal_model import CausalQAOAModel
from utils.aha_guidelines import AHAGuidelinesEngine
from utils.causal_consistency import CausalConsistencyCalculator
from config import Config

# Get the directory paths
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BACKEND_DIR)
FRONTEND_DIR = os.path.join(PROJECT_DIR, 'frontend')

print(f"Backend Directory: {BACKEND_DIR}")
print(f"Frontend Directory: {FRONTEND_DIR}")

# Initialize Flask app
app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)
app.config.from_object(Config)

# Initialize model
print("Initializing CausalQ-Heart Model...")
model = CausalQAOAModel()

try:
    model.fit()
    print("✓ Model trained successfully!")
except Exception as e:
    print(f"✗ Model training error: {e}")

@app.route('/')
def serve_frontend():
    """Serve the frontend application"""
    try:
        return send_from_directory(FRONTEND_DIR, 'index.html')
    except Exception as e:
        return f"Error loading frontend: {e}. Frontend path: {FRONTEND_DIR}", 500

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files"""
    try:
        return send_from_directory(FRONTEND_DIR, path)
    except Exception as e:
        return f"File not found: {path}", 404

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model.is_fitted,
        'version': '1.0.0',
        'message': 'CausalQ-Heart API is running!'
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Main prediction endpoint
    Expects patient data in JSON format
    """
    try:
        data = request.json
        print(f"Received prediction request: {data}")
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data received'
            }), 400
        
        # Extract patient features with defaults
        patient_data = [
            float(data.get('age', 50)),
            float(data.get('sex', 1)),
            float(data.get('cp', 0)),
            float(data.get('trestbps', 120)),
            float(data.get('cholesterol', 200)),
            float(data.get('fbs', 0)),
            float(data.get('restecg', 0)),
            float(data.get('thalach', 150)),
            float(data.get('exang', 0)),
            float(data.get('oldpeak', 0)),
            float(data.get('slope', 1)),
            float(data.get('ca', 0)),
            float(data.get('thal', 2))
        ]
        
        print(f"Patient data array: {patient_data}")
        
        # Check if model is fitted
        if not model.is_fitted:
            print("Model not fitted, fitting now...")
            model.fit()
        
        # Get prediction
        result = model.predict(patient_data)
        print(f"Prediction result: {result}")
        
        # Add detailed CCS analysis
        patient_features = {
            'age': patient_data[0],
            'cholesterol': patient_data[4],
            'trestbps': patient_data[3],
            'fbs': patient_data[5],
            'thalach': patient_data[7]
        }
        
        detailed_ccs = CausalConsistencyCalculator.calculate_ccs(
            patient_features, 
            result['risk_probability']
        )
        result['detailed_ccs'] = detailed_ccs
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback_str = traceback.format_exc()
        print(f"Prediction error: {error_msg}")
        print(f"Traceback: {traceback_str}")
        
        return jsonify({
            'success': False,
            'error': error_msg,
            'traceback': traceback_str
        }), 500

@app.route('/api/aha-assessment', methods=['POST'])
def aha_assessment():
    """Get AHA guideline assessment for patient"""
    try:
        data = request.json
        
        cholesterol_assessment = AHAGuidelinesEngine.assess_cholesterol_risk(
            float(data.get('cholesterol', 200))
        )
        
        bp_assessment = AHAGuidelinesEngine.assess_blood_pressure_risk(
            float(data.get('systolic', 120)),
            float(data.get('diastolic', 80))
        )
        
        risk_factors = []
        if float(data.get('cholesterol', 200)) > 200:
            risk_factors.append('high_cholesterol')
        if float(data.get('systolic', 120)) > 130:
            risk_factors.append('hypertension')
        if data.get('diabetes', False):
            risk_factors.append('diabetes')
        
        intervention_protocols = AHAGuidelinesEngine.get_intervention_protocol(risk_factors)
        
        return jsonify({
            'success': True,
            'cholesterol_assessment': cholesterol_assessment,
            'blood_pressure_assessment': bp_assessment,
            'intervention_protocols': intervention_protocols
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@app.route('/api/feature-importance', methods=['GET'])
def feature_importance():
    """Get feature importance from QAOA optimization"""
    try:
        if model.qaoa_optimizer and model.qaoa_optimizer.feature_importance is not None:
            importance = {
                name: float(imp) 
                for name, imp in zip(
                    model.feature_names, 
                    model.qaoa_optimizer.feature_importance
                )
            }
            return jsonify({
                'success': True,
                'feature_importance': importance
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Model not fully initialized'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@app.route('/api/treatment-effects', methods=['GET'])
def treatment_effects():
    """Get treatment effects from causal forest"""
    try:
        if model.causal_forest and model.causal_forest.treatment_effects:
            return jsonify({
                'success': True,
                'treatment_effects': model.causal_forest.treatment_effects
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Causal forest not initialized'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get model information"""
    return jsonify({
        'name': 'CausalQ-Heart',
        'version': '1.0.0',
        'description': 'Causal QAOA-AHA Framework for Heart Disease Prediction',
        'features': model.feature_names if model.feature_names else [],
        'is_fitted': model.is_fitted,
        'components': [
            'QAOA-inspired Feature Selection',
            'LTN-enhanced Causal Forest',
            'AHA 2024 Guidelines Engine',
            'Causal Consistency Score (CCS)'
        ],
        'aha_compliance': True
    })

# Error handlers
@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"\n{'='*50}")
    print("CausalQ-Heart Server Starting...")
    print(f"{'='*50}")
    print(f"Server URL: http://127.0.0.1:{port}")
    print(f"API Health: http://127.0.0.1:{port}/api/health")
    print(f"{'='*50}\n")
    
    app.run(host='0.0.0.0', port=port, debug=True)