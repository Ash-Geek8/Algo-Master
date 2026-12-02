from flask import Flask, render_template, request, redirect, url_for, jsonify
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from keras.models import load_model
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from scipy.stats import chisquare, entropy
import joblib
import os
import json

app = Flask(__name__)

# File paths for the JSON databases
db_user_path = os.path.join('db', 'users.json')
db_input_path = os.path.join('db', 'inputs.json')
db_pred_path = os.path.join('db', 'predictions.json')

# Ensure the necessary folders and files exist
if not os.path.exists('db'):
    os.makedirs('db')

if not os.path.exists(db_user_path):
    with open(db_user_path, 'w') as db_file:
        json.dump([], db_file)

# Helper functions for loading and saving data
def load_users():
    with open(db_user_path, 'r') as db_file:
        return json.load(db_file)

def save_users(users):
    with open(db_user_path, 'w') as db_file:
        json.dump(users, db_file, indent=4)

def save_input_data(input_text):
    with open(db_input_path, 'w') as db_file:
        json.dump(input_text, db_file, indent=4)

def load_input_data():
    try:
        with open(db_input_path, 'r') as db_file:
            return json.load(db_file)
    except json.JSONDecodeError:
        return ""


# Routes for the web application
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        users = load_users()
        user = next((u for u in users if u['email'] == email and u['password'] == password), None)
        
        if user:
            return jsonify({'success': True, 'message': 'Successfully logged in!', 'redirect': url_for('home')})
        else:
            return jsonify({'success': False, 'error': 'Invalid credentials'})
    return render_template('signin.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        users = load_users()
        if any(u['email'] == email for u in users):
            return jsonify({'success': False, 'error': 'Email already registered'})
        else:
            users.append({'email': email, 'password': password})
            save_users(users)
            return jsonify({'success': True, 'message': 'Successfully signed up!', 'redirect': url_for('signin')})
    return render_template('signup.html')

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/input', methods=['GET', 'POST'])
def input_page():
    if request.method == 'POST':
        input_text = request.form['cipher-text']
        save_input_data(input_text)  # Save the input text to inputs.json
        return redirect(url_for('result'))  # Redirect to the results page
    return render_template('input.html')


@app.route('/results', methods=['GET'])
def result():
    model_path = "models/final_neural.h5"
    scaler_path = "models/final_scaler.pkl"
    feature_names_path = "models/feature_names.pkl"
    
    model = load_model(model_path)
    scaler = joblib.load(scaler_path)
    feature_names = joblib.load(feature_names_path)

    # Load the input text from the JSON file
    input_data = load_input_data()
    new_encrypted_message = '5895ba8008e72821cbe6e4194ff25d21'#input_data #.get('input_text', '')

    # Predict the encryption algorithm
    predicted_algorithm_index = predict_algorithm(new_encrypted_message, model, scaler, feature_names)
    algorithm = ['3DES', 'DES', 'AES']
    cipher_text = algorithm[predicted_algorithm_index]
    input_data = load_input_data()

    # Ensure input text is provided
    '''if not input_data:
        return jsonify({'success': False, 'error': 'No input provided'}), 400 '''
    #cipher_text = input_data

    return render_template('results.html', cipher=new_encrypted_message,algo=cipher_text)

# Feature extraction and prediction functions
def extract_features(encrypted_message):
    byte_values = [int(encrypted_message[i:i+2], 16) for i in range(0, len(encrypted_message), 2)]
    length = len(encrypted_message)
    byte_distribution = [byte_values.count(i) / len(byte_values) for i in range(256)]
    entropy_value = entropy(byte_distribution)
    chi_square_value = chisquare(byte_distribution).statistic

    if len(byte_values) > 1:
        correlations = [byte_values[i] * byte_values[i+1] for i in range(len(byte_values)-1)]
        mean_correlation = np.mean(correlations)
        std_correlation = np.std(correlations)
    else:
        mean_correlation = 0
        std_correlation = 0

    return length, entropy_value, std_correlation

def predict_algorithm(encrypted_message, model, scaler, feature_names):
    features = extract_features(encrypted_message)
    features_df = pd.DataFrame([features], columns=feature_names)
    features_scaled = scaler.transform(features_df)
    
    tokenizer = Tokenizer(num_words=5000)
    tokenizer.fit_on_texts([''])
    encrypted_message_seq = tokenizer.texts_to_sequences([encrypted_message])
    encrypted_message_padded = pad_sequences(encrypted_message_seq, maxlen=100)
    
    prediction = model.predict([encrypted_message_padded, features_scaled])
    return np.argmax(prediction[0])

if __name__ == '__main__':
    print("Connecting to the database and initializing the application...")
    app.run(debug=True)
    print("Application successfully connected and running.")

