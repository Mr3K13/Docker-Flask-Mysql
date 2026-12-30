from flask import Flask, request, jsonify, render_template_string
import mysql.connector 
import os
import time
from contextlib import closing

app = Flask(__name__)

# Função para conectar (tenta reconectar até o DB ficar disponível)
def get_db_connection():
    config = {
        'user':     os.getenv('MYSQL_USER', 'user'),
        'password': os.getenv('MYSQL_PASSWORD', 'pass'),
        'host':     os.getenv('MYSQL_HOST', 'db'),
        'database': os.getenv('MYSQL_DATABASE', 'testdb'),
    }
    # simples retry
    for attempt in range(5):
        try:
            return mysql.connector.connect(**config)
        except (mysql.connector.errors.InterfaceError, mysql.connector.errors.OperationalError):
            if attempt == 4:
                raise
            time.sleep(2)

# Rota HTML simples
@app.route('/')
def index():
    return render_template_string('''
      <h1>Trabalho DevOps</h1>
      <form action="/set" method="post">
        <input name="value" placeholder="Digite algo" required>
        <button>Salvar</button>
      </form>
      <a href="/get">Ver último salvo</a>
    ''')        

# Endpoint para gravar
@app.route('/set', methods=['POST'])
def set_value():
    val = request.form.get('value')
    if not val or not val.strip() or len(val) > 255:
        return jsonify(error="Informe de 1 a 255 caracteres."), 400
    with closing(get_db_connection()) as conn, closing(conn.cursor()) as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS entries (id INT AUTO_INCREMENT PRIMARY KEY, value VARCHAR(255))")
        cur.execute("INSERT INTO entries (value) VALUES (%s)", (val,))
        conn.commit()
    return jsonify({'status':'ok','saved': val})

# Endpoint para ler
@app.route('/get', methods=['GET'])
def get_value():
    with closing(get_db_connection()) as conn, closing(conn.cursor()) as cur:
        cur.execute("SELECT value FROM entries ORDER BY id DESC LIMIT 1")
        row = cur.fetchone()
    return jsonify({'latest': row[0] if row else None})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
