import os
import sqlite3
import warnings
import joblib
import pandas as pd
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash

warnings.filterwarnings('ignore')

app = Flask(__name__)
# Set a secret key for session management and flash messages
app.secret_key = os.urandom(24)

def is_logged_in():
    return 'user' in session

@app.route('/')
def index():
    if is_logged_in():
        return redirect(url_for('Home'))
    return render_template('index.html')

@app.route('/login')
@app.route('/logon')
def login():
    if is_logged_in():
        return redirect(url_for('Home'))
    return render_template('signup.html')

@app.route('/signin', methods=['POST'])
def signin():
    mail1 = request.form.get('user', '').strip()
    password1 = request.form.get('password', '').strip()
    
    if not mail1 or not password1:
        flash("Username and password are required.", "danger")
        return redirect(url_for('login'))
        
    # Hardcoded Admin credentials check
    if mail1 == 'admin' and password1 == 'admin':
        session['user'] = 'admin'
        flash("Welcome back, Admin!", "success")
        return redirect(url_for('Home'))

    try:
        con = sqlite3.connect('signup.db')
        cur = con.cursor()
        cur.execute("SELECT `user`, `password` FROM info WHERE `user` = ? AND `password` = ?", (mail1, password1))
        data = cur.fetchone()
        con.close()
    except Exception as e:
        flash(f"Database error: {str(e)}", "danger")
        return redirect(url_for('login'))

    if data is not None:
        session['user'] = str(data[0])
        flash("Successfully signed in!", "success")
        return redirect(url_for('Home'))
    else:
        flash("Invalid username or password.", "danger")
        return redirect(url_for('login'))

@app.route('/signup', methods=['POST'])
def signup():
    username = request.form.get('user', '').strip()
    email = request.form.get('email', '').strip()
    number = request.form.get('mobile', '').strip()
    password = request.form.get('password', '').strip()

    if not username or not email or not password:
        flash("Username, email and password are required fields.", "danger")
        return redirect(url_for('login'))

    try:
        con = sqlite3.connect('signup.db')
        cur = con.cursor()
        
        # Check if username already exists
        cur.execute("SELECT `user` FROM info WHERE `user` = ?", (username,))
        if cur.fetchone() is not None:
            con.close()
            flash("Username already exists. Please choose a different one.", "danger")
            return redirect(url_for('login'))

        # Insert user info
        cur.execute("INSERT INTO `info` (`user`, `email`, `password`, `mobile`, `name`) VALUES (?, ?, ?, ?, ?)", 
                    (username, email, password, number, username))
        con.commit()
        con.close()
        flash("Registration successful! Please sign in below.", "success")
        return redirect(url_for('login'))
    except Exception as e:
        flash(f"Registration failed: {str(e)}", "danger")
        return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("You have been successfully logged out.", "success")
    return redirect(url_for('login'))

@app.route('/Home')
def Home():
    if not is_logged_in():
        flash("Access Denied. Please sign in first.", "danger")
        return redirect(url_for('login'))
    return render_template('Home.html')

@app.route('/about')
def about():
    if not is_logged_in():
        flash("Access Denied. Please sign in first.", "danger")
        return redirect(url_for('login'))
    return render_template('about.html')

@app.route('/FAILURE') 
def FAILURE():
    if not is_logged_in():
        flash("Access Denied. Please sign in first.", "danger")
        return redirect(url_for('login'))
    return render_template('FAILURE.html')

@app.route('/predict', methods=['POST'])
def predict():
    if not is_logged_in():
        flash("Access Denied. Please sign in first.", "danger")
        return redirect(url_for('login'))
        
    # Feature names expected by the model
    feature_names = ['footfall', 'tempMode', 'AQ', 'USS', 'CS', 'VOC', 'RP', 'IP', 'Temperature']
    
    # Safely convert form values to float by key
    int_features = []
    for name in feature_names:
        val = request.form.get(name, '0.0')
        try:
            int_features.append(float(val))
        except ValueError:
            int_features.append(0.0)

    # Build DataFrame to pass features with correct names
    features_df = pd.DataFrame([int_features], columns=feature_names)
    
    try:
        # Load model and predict
        model = joblib.load('model_cm1.sav')
        predict_array = model.predict(features_df)
        prediction_val = int(predict_array[0])
    except Exception as e:
        flash(f"Prediction error: {str(e)}", "danger")
        return redirect(url_for('Home'))

    if prediction_val == 0:
        output = 'Based on the given input, the machine is in GOOD CONDITION!'
        color = 'green'
    else:
        output = 'Based on the given input, a MACHINE FAILURE is predicted!'
        color = 'red'

    # Print prediction details to console
    print("\n" + "="*50)
    print("NEW PREDICTION REQUEST")
    print(f"Inputs: {dict(zip(feature_names, int_features))}")
    print(f"Raw model prediction: {predict_array}")
    print(f"Condition: {output} (color={color})")
    print("="*50 + "\n")

    return render_template('result.html', output=output, color=color, features=int_features)

if __name__ == '__main__':
    app.run(debug=True)