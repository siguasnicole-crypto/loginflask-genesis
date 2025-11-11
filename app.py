from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "clave_super_secreta"  # puedes cambiarla por cualquier texto

# --- Función para conectar con la base de datos ---
def get_db_connection():
    conn = sqlite3.connect("castillonv2.db")
    conn.row_factory = sqlite3.Row
    return conn

# --- Página principal ---
@app.route('/')
def index():
    if "user" in session:
        return f"👋 Hola, {session['user']} — Has iniciado sesión correctamente. <a href='/logout'>Cerrar sesión</a>"
    return redirect(url_for('login'))

# --- Página de login ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user"] = user["full_name"] or user["username"]
            flash("Inicio de sesión exitoso ✅", "success")
            return redirect(url_for('index'))
        else:
            flash("Usuario o contraseña incorrectos ❌", "danger")

    return render_template('login.html')

# --- Página de registro ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        full_name = request.form['full_name']

        password_hash = generate_password_hash(password)

        try:
            conn = get_db_connection()
            conn.execute("INSERT INTO users (username, password_hash, full_name) VALUES (?, ?, ?)",
                         (username, password_hash, full_name))
            conn.commit()
            conn.close()
            flash("Usuario registrado correctamente ✅", "success")
            return redirect(url_for('login'))
        except:
            flash("El usuario ya existe ❗", "danger")

    return render_template('register.html')

# --- Cerrar sesión ---
@app.route('/logout')
def logout():
    session.clear()
    flash("Has cerrado sesión correctamente 👋", "info")
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
