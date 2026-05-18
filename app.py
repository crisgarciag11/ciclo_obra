from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import hashlib
import os
from datetime import datetime
import math
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'rcd_barranquilla_2025_secret_key_xyz'
DATABASE = 'rcd.db'

# --- CONFIGURACIÓN PARA SUBIDA DE IMÁGENES ---
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# ---------------------------------------------

# ─────────────────────────────────────────────────────────────
# BASE DE DATOS
# ─────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS usuarios (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo             TEXT NOT NULL,
        nombre           TEXT NOT NULL,
        direccion        TEXT NOT NULL,
        telefono         TEXT NOT NULL,
        email            TEXT UNIQUE NOT NULL,
        password         TEXT NOT NULL,
        nombre_empresa   TEXT,
        sector           TEXT,
        fecha_registro   TEXT NOT NULL
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS tickets (
        id                   INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id              INTEGER NOT NULL,
        material             TEXT NOT NULL,
        cantidad             REAL NOT NULL,
        unidad               TEXT NOT NULL,
        almacenamiento       TEXT NOT NULL,
        direccion_escombro   TEXT NOT NULL,
        lat                  REAL,
        lng                  REAL,
        empresa_seleccionada TEXT,
        fecha                TEXT NOT NULL,
        estado               TEXT DEFAULT 'pendiente'
    )''')
    
    # Truco para agregar la columna 'foto' si la base de datos ya existía
    try:
        c.execute("ALTER TABLE tickets ADD COLUMN foto TEXT")
    except sqlite3.OperationalError:
        pass # La columna ya existe
        
    conn.commit()
    conn.close()

def hash_password(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

def row_to_dict(row):
    return dict(row) if row else None

def rows_to_list(rows):
    return [dict(r) for r in rows]

# ─────────────────────────────────────────────────────────────
# BASE DE DATOS DE EMPRESAS AUTORIZADAS
# ─────────────────────────────────────────────────────────────

EMPRESAS = [
    {
        'id': 1,
        'nombre': 'igNEO - Argos',
        'direccion': 'Carretera 11 # 13-95, Juan Mina, Colombia',
        'telefono': '+57 (314) 488-4194',
        'link': 'https://igneocolombia.com/contacto/',
        'lat': 10.957293426157637,
        'lng': -74.89175890540646
    },
    {
        'id': 2,
        'nombre': 'Triple A S.A E.S.P.',
        'direccion': 'Parque Ambiental Los Pocitos Km 15, Tubará, Atlántico',
        'telefono': '(01 800) 752-2222',
        'link': 'https://www.aaa.com.co/servicios-especiales/',
        'lat': 10.934023471445057,
        'lng': -74.92412354232737
    },
    {
        'id': 3,
        'nombre': 'Interaseo S.A.S E.S.P.',
        'direccion': 'Relleno Sanitario "El Clavo" Vía Palmar de Varela - Burrusco, Atlántico',
        'telefono': '(01 800) 042-3711',
        'link': 'https://interaseo.com.co/contacto/',
        'lat': 10.708213063281159,
        'lng': -74.77240491534528
    },
    {
        'id': 4,
        'nombre': 'Maraseo S.A.S',
        'direccion': 'Cra 64 # 79-117, Barranquilla, Atlántico',
        'telefono': '(035) 373-1655',
        'link': 'https://maraseo.co/servicio-de-recoleccion-y-transporte/',
        'lat': 11.011315110117824,
        'lng': -74.80654221349104
    }
]

def haversine(lat1, lng1, lat2, lng2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

# ─────────────────────────────────────────────────────────────
# RUTAS
# ─────────────────────────────────────────────────────────────

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        tipo           = request.form['tipo']
        nombre         = request.form['nombre'].strip()
        direccion      = request.form['direccion'].strip()
        telefono       = request.form['telefono'].strip()
        email          = request.form['email'].strip().lower()
        password       = request.form['password']
        nombre_empresa = request.form.get('nombre_empresa', '').strip()
        sector         = request.form.get('sector', '').strip()

        if len(password) < 8:
            flash('La contraseña debe tener al menos 8 caracteres.', 'error')
            return render_template('register.html')

        conn = get_db()
        try:
            conn.execute(
                '''INSERT INTO usuarios
                   (tipo, nombre, direccion, telefono, email, password,
                    nombre_empresa, sector, fecha_registro)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (tipo, nombre, direccion, telefono, email,
                 hash_password(password), nombre_empresa, sector,
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            )
            conn.commit()
            flash('Registro exitoso. Ya puedes iniciar sesión.', 'success')
            return redirect(url_for('index'))
        except sqlite3.IntegrityError:
            flash('Este correo electrónico ya está registrado.', 'error')
        finally:
            conn.close()

    return render_template('register.html')


@app.route('/login', methods=['POST'])
def login():
    email    = request.form['email'].strip().lower()
    password = request.form['password']
    conn     = get_db()
    user     = row_to_dict(
        conn.execute('SELECT * FROM usuarios WHERE email = ? AND password = ?',
                     (email, hash_password(password))).fetchone()
    )
    conn.close()
    if user:
        session['user_id']     = user['id']
        session['user_nombre'] = user['nombre']
        session['user_tipo']   = user['tipo']
        return redirect(url_for('dashboard'))
    flash('Correo o contraseña incorrectos.', 'error')
    return redirect(url_for('index'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    conn    = get_db()
    tickets = rows_to_list(
        conn.execute('SELECT * FROM tickets WHERE user_id = ? ORDER BY fecha DESC',
                     (session['user_id'],)).fetchall()
    )
    conn.close()
    total_kg = sum(t['cantidad'] for t in tickets if t['unidad'] == 'kg')
    total_ton = sum(t['cantidad'] for t in tickets if t['unidad'] == 'ton')
    return render_template('dashboard.html', tickets=tickets, total_kg=total_kg, total_ton=total_ton)


@app.route('/ticket/nuevo', methods=['GET', 'POST'])
def new_ticket():
    if 'user_id' not in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        material           = request.form['material']
        cantidad           = float(request.form['cantidad'])
        unidad             = request.form['unidad']
        almacenamiento     = request.form['almacenamiento']
        direccion_escombro = request.form['direccion_escombro'].strip()
        lat_raw            = request.form.get('lat', '').strip()
        lng_raw            = request.form.get('lng', '').strip()
        lat                = float(lat_raw) if lat_raw else None
        lng                = float(lng_raw) if lng_raw else None

        # --- LÓGICA DE LA IMAGEN ---
        nombre_foto = None
        if 'foto' in request.files:
            foto = request.files['foto']
            if foto and foto.filename != '':
                filename = secure_filename(foto.filename)
                nombre_foto = f"{int(datetime.now().timestamp())}_{filename}"
                ruta_guardado = os.path.join(app.config['UPLOAD_FOLDER'], nombre_foto)
                foto.save(ruta_guardado)
        # ---------------------------

        conn = get_db()
        cursor = conn.execute(
            '''INSERT INTO tickets
               (user_id, material, cantidad, unidad, almacenamiento,
                direccion_escombro, lat, lng, fecha, foto)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (session['user_id'], material, cantidad, unidad, almacenamiento,
             direccion_escombro, lat, lng,
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'), nombre_foto)
        )
        ticket_id = cursor.lastrowid
        conn.commit()
        conn.close()
        flash('Reporte creado exitosamente.', 'success')
        return redirect(url_for('ticket_detail', ticket_id=ticket_id))

    return render_template('new_ticket.html')


@app.route('/ticket/<int:ticket_id>')
def ticket_detail(ticket_id):
    if 'user_id' not in session:
        return redirect(url_for('index'))
    conn   = get_db()
    ticket = row_to_dict(
        conn.execute('SELECT * FROM tickets WHERE id = ? AND user_id = ?',
                     (ticket_id, session['user_id'])).fetchone()
    )
    conn.close()
    if not ticket:
        flash('Reporte no encontrado.', 'error')
        return redirect(url_for('dashboard'))

    empresas_con_distancia = []
    for emp in EMPRESAS:
        e = dict(emp)
        if ticket.get('lat') and ticket.get('lng'):
            e['distancia_km'] = round(haversine(ticket['lat'], ticket['lng'], emp['lat'], emp['lng']), 1)
        else:
            e['distancia_km'] = None
        empresas_con_distancia.append(e)

    empresas_con_distancia.sort(key=lambda x: x['distancia_km'] if x['distancia_km'] is not None else 9999)

    selected = next((e for e in EMPRESAS if e['nombre'] == ticket.get('empresa_seleccionada')), None)
    return render_template('ticket_detail.html',
                           ticket=ticket,
                           empresas=empresas_con_distancia,
                           empresa_seleccionada=selected)


@app.route('/ticket/<int:ticket_id>/empresa', methods=['POST'])
def select_empresa(ticket_id):
    if 'user_id' not in session:
        return redirect(url_for('index'))
    empresa_id = int(request.form['empresa_id'])
    empresa    = next((e for e in EMPRESAS if e['id'] == empresa_id), None)
    if empresa:
        conn = get_db()
        conn.execute('UPDATE tickets SET empresa_seleccionada = ? WHERE id = ? AND user_id = ?',
                     (empresa['nombre'], ticket_id, session['user_id']))
        conn.commit()
        conn.close()
        flash(f'Empresa seleccionada: {empresa["nombre"]}', 'success')
    return redirect(url_for('ticket_detail', ticket_id=ticket_id))


@app.route('/empresas')
def empresas():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('empresas.html', empresas=EMPRESAS)


@app.route('/api/empresas')
def api_empresas():
    return jsonify(EMPRESAS)

if __name__ == '__main__':
    init_db()
    print("\n RCD Barranquilla — Iniciando servidor...")
    print("   → http://localhost:5000\n")
    app.run(debug=True, port=5000)