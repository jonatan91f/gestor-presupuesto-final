from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)

DB_NAME = 'data.db'

# Crear base de datos si no existe
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            categoria TEXT NOT NULL,
            cantidad REAL NOT NULL,
            fecha TEXT NOT NULL
        )''')
        conn.commit()

@app.route('/')
def index():
    mes_actual = datetime.now().strftime("%Y-%m")
    return redirect(url_for('ver_mes', mes=mes_actual))

@app.route('/mes/<mes>')
def ver_mes(mes):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movimientos WHERE substr(fecha, 1, 7)=? ORDER BY fecha DESC", (mes,))
        movimientos = cursor.fetchall()

        cursor.execute("SELECT SUM(cantidad) FROM movimientos WHERE tipo='Ingreso' AND substr(fecha, 1, 7)=?", (mes,))
        total_ingresos = cursor.fetchone()[0] or 0

        cursor.execute("SELECT SUM(cantidad) FROM movimientos WHERE tipo='Gasto' AND substr(fecha, 1, 7)=?", (mes,))
        total_gastos = cursor.fetchone()[0] or 0

    balance = total_ingresos - total_gastos
    return render_template('index.html', movimientos=movimientos, mes=mes,
                           ingresos=total_ingresos, gastos=total_gastos, balance=balance)

@app.route('/agregar', methods=['POST'])
def agregar():
    tipo = request.form['tipo']
    categoria = request.form['categoria']
    cantidad = float(request.form['cantidad'])
    fecha = request.form['fecha']

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO movimientos (tipo, categoria, cantidad, fecha) VALUES (?, ?, ?, ?)",
                       (tipo, categoria, cantidad, fecha))
        conn.commit()
    return redirect(url_for('ver_mes', mes=fecha[:7]))

@app.route('/eliminar/<int:id>/<mes>')
def eliminar(id, mes):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM movimientos WHERE id=?", (id,))
        conn.commit()
    return redirect(url_for('ver_mes', mes=mes))

@app.route('/editar/<int:id>', methods=['POST'])
def editar(id):
    tipo = request.form['tipo']
    categoria = request.form['categoria']
    cantidad = float(request.form['cantidad'])
    fecha = request.form['fecha']

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE movimientos SET tipo=?, categoria=?, cantidad=?, fecha=? WHERE id=?",
                       (tipo, categoria, cantidad, fecha, id))
        conn.commit()
    return redirect(url_for('ver_mes', mes=fecha[:7]))

@app.route('/datos/<mes>')
def datos(mes):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT categoria, SUM(cantidad) FROM movimientos WHERE tipo='Gasto' AND substr(fecha,1,7)=? GROUP BY categoria", (mes,))
        gastos_por_categoria = cursor.fetchall()
    return jsonify(gastos_por_categoria)

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
