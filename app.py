from flask import Flask, request, render_template
import numpy as np
import os
from openai import OpenAI

app = Flask(__name__)

# Bypass the missing file with a Mock Model that simulates inference
class MockModel:
    def predict(self, features):
        sensor_sum = sum(features[0])
        # If the sum of sensor values is > 1000, predict failure (1), else healthy (0)
        return np.array([1]) if sensor_sum > 1000 else np.array([0])

model = MockModel()

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1" 
)

def get_maintenance_advice(prediction_result):
    state = "failure imminent" if prediction_result == 1 else "operating normally"
    prompt = f"An industrial machine's sensor data indicates its state is: {state}. Give a 2-sentence urgent maintenance protocol."
    
    # Updated to the currently supported Groq model
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant", 
        messages=[
            {"role": "system", "content": "You are a factory maintenance AI."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict',methods=['POST'])
def predict():
    int_features = [float(x) for x in request.form.values()]
    final_features = [np.array(int_features)]
    
    prediction = model.predict(final_features)
    llm_advice = get_maintenance_advice(prediction[0])
    output = 'Maintenance Required' if prediction[0] == 1 else 'Machine Healthy'

    return render_template('index.html', prediction_text=f'Status: {output}', llm_text=f'AI Protocol: {llm_advice}')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
