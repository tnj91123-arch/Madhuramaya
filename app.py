from flask import Flask, render_template, request, redirect, session
import pickle
import numpy as np
import pandas as pd
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE SETUP ----------------
conn = sqlite3.connect('users.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    password TEXT
)
''')

conn.commit()
conn.close()

# ---------------- LOAD MODEL ----------------
model = pickle.load(open('model.pkl', 'rb'))

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        cursor.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')


@app.route('/', methods=["GET","POST"])
@app.route('/login', methods=["GET","POST"])
def login():

    if request.method == "POST":
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email=? AND password=?", (email,password))
        user = cursor.fetchone()

        conn.close()

        if user:
            session["user"] = email
            return redirect("/home")
        else:
            return render_template("login.html", error="Invalid Credentials")

    return render_template("login.html")


# ---------------- HOME PAGE ----------------
@app.route('/home')
def home():

    if "user" in session:
        return render_template("home.html")

    return redirect("/login")


# ---------------- PREDICTION PAGE ----------------
@app.route('/predictpage')
def predictpage():

    if "user" in session:
        return render_template("index.html")

    return redirect("/login")


# ---------------- PREDICT FUNCTION ----------------
@app.route('/predict', methods=['POST'])
def predict():

    preg = int(request.form['pregnancies'])
    glucose = int(request.form['glucose'])
    bp = int(request.form['bloodpressure'])
    st = int(request.form['skinthickness'])
    insulin = int(request.form['insulin'])
    bmi = float(request.form['bmi'])
    dpf = float(request.form['dpf'])
    age = int(request.form['age'])

    data = pd.DataFrame([{
        'Pregnancies': preg,
        'Glucose': glucose,
        'BloodPressure': bp,
        'SkinThickness': st,
        'Insulin': insulin,
        'BMI': bmi,
        'DPF': dpf,
        'Age': age
    }])

    prediction = model.predict(data)[0]

    if prediction == 1:
        result_text = "Diabetic"
        risk_level = "High Risk"
    else:
        result_text = "Not Diabetic"
        risk_level = "Low Risk"

    return render_template(
        'result.html',
        prediction=result_text,
        risk=risk_level,
        preg=preg,
        glucose=glucose,
        bp=bp,
        st=st,
        insulin=insulin,
        bmi=bmi,
        dpf=dpf,
        age=age
    )

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop("user", None)
    return redirect("/login")


# ---------------- RUN APP ----------------
if __name__ == '__main__':
    app.run(debug=True)
