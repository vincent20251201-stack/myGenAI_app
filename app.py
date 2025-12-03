from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
import os
import traceback
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import json

app = Flask(__name__)

# Configure Gemini with your API key
GEMINI_API_KEY = "AIzaSyBuYvi8VN7_wynPUwo1duCJpcs8HGx4Ek4"
genai.configure(api_key=GEMINI_API_KEY)

# Initialize the model with the latest version
try:
    # List available models and find the best one
    print("Available models:")
    available_models = []
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            available_models.append(m.name)
            print(f"- {m.name}")
    
    # Try to use the most recent model
    model_name = 'gemini-1.5-pro' if 'models/gemini-1.5-pro' in available_models else \
                'gemini-pro' if 'models/gemini-pro' in available_models else \
                available_models[0] if available_models else None
    
    if model_name:
        model = genai.GenerativeModel(model_name)
        print(f"Using model: {model_name}")
    else:
        model = None
        print("Error: No suitable model found")
        
except Exception as e:
    print(f"Error initializing model: {e}")
    model = None

# Add datetime to Jinja environment
@app.template_filter('strftime')
def _jinja2_filter_datetime(date, fmt=None):
    date = datetime.now()
    return date.strftime(fmt) if fmt else str(date)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    if model is None:
        return jsonify({
            'error': 'AI model is not available',
            'details': 'Failed to initialize the AI model. Please check the server logs.'
        }), 500
        
    try:
        if not request.is_json:
            return jsonify({'error': 'Request must be JSON'}), 400
            
        data = request.get_json()
        user_input = data.get('message')
        
        if not user_input:
            return jsonify({'error': 'No message provided'}), 400
        
        print(f"[{datetime.now()}] Sending to Gemini: {user_input}")
        
        # Generate response with safety settings
        response = model.generate_content(
            user_input,
            safety_settings={
                'HATE_SPEECH': 'BLOCK_NONE',
                'HARASSMENT': 'BLOCK_NONE',
                'SEXUAL' : 'BLOCK_NONE',
                'DANGEROUS' : 'BLOCK_NONE',
            }
        )
        
        if not response.text:
            return jsonify({'error': 'Empty response from Gemini API'}), 500
            
        return jsonify({'response': response.text})
        
    except Exception as e:
        error_msg = f"Error in /ask endpoint: {str(e)}"
        print(f"[{datetime.now()}] {error_msg}")
        print(traceback.format_exc())
        return jsonify({
            'error': 'Failed to process your request',
            'details': str(e)
        }), 500

def scrape_kfc_promotions():
    try:
        # This is a placeholder - in a real app, you'd need to implement proper web scraping
        # or use an official API if KFC provides one
        response = requests.get('https://kfc.com.my/menu/promotions')
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # This is a simplified example - actual implementation would need to parse the KFC website
        # For now, we'll use sample data
        return [
            {
                'id': 1,
                'title': 'Bucket Bonanza',
                'description': 'Get a bucket of chicken at 30% off',
                'valid_until': '2023-12-31',
                'image': 'https://via.placeholder.com/300x200?text=Bucket+Bonanza',
                'price': 'RM 29.99',
                'original_price': 'RM 42.99',
                'savings': '30% OFF'
            },
            {
                'id': 2,
                'title': 'Zinger Mania',
                'description': '2 Zinger burgers + fries + drinks',
                'valid_until': '2023-12-25',
                'image': 'https://via.placeholder.com/300x200?text=Zinger+Mania',
                'price': 'RM 24.99',
                'original_price': 'RM 34.99',
                'savings': '28% OFF'
            },
            {
                'id': 3,
                'title': 'Family Feast',
                'description': 'Feeds 4-5 people with this amazing deal',
                'valid_until': '2024-01-15',
                'image': 'https://via.placeholder.com/300x200?text=Family+Feast',
                'price': 'RM 49.99',
                'original_price': 'RM 69.99',
                'savings': '29% OFF'
            }
        ]
    except Exception as e:
        print(f"Error scraping promotions: {e}")
        return []

@app.route('/promotions')
def promotions():
    promotions_data = scrape_kfc_promotions()
    return render_template('promotions.html', promotions=promotions_data, now=datetime.now)

@app.route('/get-promotion-insights')
def get_promotion_insights():
    promotions = scrape_kfc_promotions()
    
    # Simple analysis
    total_promotions = len(promotions)
    total_savings = sum(float(p['savings'].split('%')[0]) for p in promotions) if promotions else 0
    avg_savings = round(total_savings / total_promotions, 1) if total_promotions > 0 else 0
    
    # Generate AI insights
    if promotions:
        best_deal = max(promotions, key=lambda x: float(x['savings'].split('%')[0]))
        next_expiring = min(promotions, key=lambda x: x['valid_until'])
        
        insights = f"""
        <div class="space-y-4">
            <div class="p-4 bg-blue-50 rounded-lg">
                <h4 class="font-medium text-blue-800">Promotion Overview</h4>
                <p class="text-blue-700">There are currently {total_promotions} active promotions with an average savings of {avg_savings}%.</p>
            </div>
            <div class="p-4 bg-green-50 rounded-lg">
                <h4 class="font-medium text-green-800">Best Value</h4>
                <p class="text-green-700">The best deal is "{best_deal['title']}" with {best_deal['savings']} savings.</p>
            </div>
            <div class="p-4 bg-yellow-50 rounded-lg">
                <h4 class="font-medium text-yellow-800">Expiring Soon</h4>
                <p class="text-yellow-700">"{next_expiring['title']}" is the next promotion to expire on {next_expiring['valid_until']}.</p>
            </div>
        </div>
        """
    else:
        insights = """
        <div class="p-4 bg-red-50 text-red-700 rounded-lg">
            No promotions available at the moment. Please check back later.
        </div>
        """
    
    return jsonify({'insights': insights})

if __name__ == '__main__':
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    app.run(debug=True, port=5000, host='0.0.0.0')