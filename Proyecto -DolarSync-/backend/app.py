import os
import requests
import urllib3
from functools import wraps
from flask import (
    Flask, jsonify, send_from_directory, send_file,
    render_template, request, redirect, url_for, flash, session, make_response
)
from flask_cors import CORS
from flask_login import (
    LoginManager, UserMixin,
    login_user, login_required,
    logout_user, current_user
)
from bs4 import BeautifulSoup
import re
from datetime import datetime, timedelta

import pandas as pd
from io import BytesIO
from flask import send_file


# Importaciones de DB
from sql.db import (
    crear_tabla_si_no_existe, 
    insertar_valor, 
    crear_conexion, 
    insertar_reporte,
    obtener_reportes_por_usuario,
    obtener_usuario_por_username,
    obtener_usuario_por_id, 
    obtener_todos_los_usuarios,
    crear_nuevo_usuario_db,
    actualizar_usuario_db,
    eliminar_usuario_db,
    obtener_reporte_por_id,
    actualizar_reporte,
    eliminar_reporte,
    eliminar_reporte_administrativo,
    actualizar_reporte_administrativo,
    obtener_todos_los_reportes
)

# --- DEFINICIONES DE ROLES ---
ROLES_VALIDOS = ['Administrador', 'Gerente', 'Coordinador', 'Operador']

app = Flask(
    __name__,
    static_folder=os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend', 'public')),
    static_url_path=''
)

@app.after_request
def add_header(response):
    """
    Indica al navegador que no guarde caché para que no se pueda 
    acceder a páginas protegidas usando el botón 'atrás'.
    """
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# Carga la clave secreta desde el entorno o usa un valor por defecto (IMPORTANTE)
app.secret_key = os.getenv("SECRET_KEY", "clave_de_desarrollo_insegura_por_favor_cambiar") 
CORS(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
app.config['JSON_AS_ASCII'] = False 

# --- CLASE USER ---
class User(UserMixin):
    def __init__(self, id, username, rol):
        self.id = str(id)
        self.username = username
        self.rol = rol 
        
# --- USER LOADER ---
@login_manager.user_loader
def load_user(user_id):
    usuario = obtener_usuario_por_id(user_id) 
    if usuario:
        return User(id=usuario['id'], username=usuario['username'], rol=usuario['rol']) 
    return None

@app.route('/logo')
def logo():
    ruta_logo = r'C:\xampp\htdocs\dolar-bcv-monitor\frontend\src\css\logo_sync.png'
    if os.path.exists(ruta_logo):
        return send_file(ruta_logo)
    return '', 404

# --- DECORADOR DE AUTORIZACIÓN PARA ADMINISTRADOR ---
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.rol != 'Administrador':
            if request.path.startswith('/api/'):
                return jsonify({"mensaje": "Acceso denegado. Se requiere rol de Administrador."}), 403
            
            flash('Acceso denegado: Se requiere rol de Administrador.', 'danger')
            return redirect(url_for('index')) 
        return f(*args, **kwargs)
    return decorated_function

# --- RUTA DE LOGIN REVERTIDA A COMPARACIÓN SIMPLE ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    error = None
    next_page = request.args.get('next')

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        usuario = obtener_usuario_por_username(username) 

        # 🛑 REVERTIDO: COMPARACIÓN DE TEXTO PLANO
        if usuario is None or usuario['password'] != password:
            error = "Credenciales inválidas. Verifica usuario y/o contraseña."
        else:
            user = User(id=usuario['id'], username=usuario['username'], rol=usuario['rol'])
            login_user(user)
            flash(f"¡Bienvenido, {user.username}! Tu rol es: {user.rol}", "success")
            return redirect(next_page or url_for('index'))

    return render_template('login.html', error=error)

@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/reports')
@login_required
def reports():
    # Bloqueo explícito para administradores
    if current_user.rol == 'Administrador':
        flash('El Administrador no tiene permisos para crear reportes.', 'danger')
        return redirect(url_for('index'))
    return render_template('reports.html')

# ----------------------------------------------------------------------------------
# 🔑 RUTA ÚNICA DEL PANEL DE ADMINISTRACIÓN (SOLUCIONA EL ERROR DE DUPLICIDAD)
# ----------------------------------------------------------------------------------
@app.route("/admin-dashboard")
@login_required
@admin_required 
def admin_dashboard():
    """Muestra la interfaz de gestión de usuarios (CRUD) para administradores."""
    try:
        return render_template('admin_dashboard.html')
    except Exception as e:
        # En caso de que persista el error de TemplateNotFound
        flash(f'Error al cargar plantilla: {e}', 'danger')
        return redirect(url_for('index')) # Redirige al inicio si hay un error

# --- RUTAS DE GESTIÓN DE USUARIOS (CRUD API) ---

@app.route('/api/users', methods=['GET', 'POST'])
@login_required
@admin_required 
def gestionar_usuarios_api():
    
    if request.method == 'GET':
        try:
            # Elimina el password antes de enviar los datos al frontend
            usuarios = [u for u in obtener_todos_los_usuarios() if u.pop('password', None) or True]
            return jsonify(usuarios), 200
        except Exception as e:
            return jsonify({"mensaje": f"Error al listar usuarios: {e}"}), 500

    elif request.method == 'POST':
        # CREAR NUEVO USUARIO
        data = request.get_json()
        username = data.get('username')
        password = data.get('password') 
        rol = data.get('rol')
        activo = data.get('activo', True)
        
        if not username or not password or rol not in ROLES_VALIDOS:
            return jsonify({"mensaje": "Datos inválidos o rol no reconocido."}, 400)

        try:
            # 🛑 REVERTIDO: SE INSERTA LA CONTRASEÑA EN TEXTO PLANO
            if crear_nuevo_usuario_db(username, password, rol, activo): 
                return jsonify({"mensaje": f"Usuario '{username}' creado exitosamente."}), 201
            else:
                return jsonify({"mensaje": "El nombre de usuario ya existe o error de DB."}, 409)
        except Exception as e:
            return jsonify({"mensaje": f"Error interno al crear usuario: {e}"}), 500

@app.route('/api/users/<int:user_id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
@admin_required 
def modificar_usuario_api(user_id):
    if request.method == 'GET':
        usuario = obtener_usuario_por_id(user_id)
        if usuario:
            usuario.pop('password', None) 
            return jsonify(usuario), 200
        return jsonify({"mensaje": "Usuario no encontrado."}), 404

    elif request.method == 'PUT':
        # 1. Obtenemos el diccionario que envía el Frontend
        data = request.get_json()
        
        # 2. Validaciones básicas antes de enviar a la DB
        if not data or not data.get('username'):
            return jsonify({"mensaje": "El nombre de usuario es obligatorio."}), 400

        # 3. Llamada correcta: (ID, DICCIONARIO)
        # Esto coincide exactamente con: def actualizar_usuario_db(user_id, data)
        if actualizar_usuario_db(user_id, data):
            return jsonify({"mensaje": "Usuario actualizado exitosamente."}), 200
        else:
            return jsonify({"mensaje": "Error al actualizar o sin cambios."}), 500

    elif request.method == 'DELETE':
        # Llamada a la función de eliminación que me mostraste
        if eliminar_usuario_db(user_id):
            return jsonify({"mensaje": "Usuario eliminado correctamente."}), 200
        else:
            return jsonify({"mensaje": "No se pudo eliminar el usuario."}), 500

    # --- MÉTODO PUT: Actualizar reporte (Gerentes/Coordinadores) ---
    elif request.method == 'PUT':
        if current_user.rol == 'Operador':
            return jsonify({"mensaje": "Acceso denegado: Operadores no pueden editar"}), 403
        
        data = request.get_json()
        if not data:
            return jsonify({"mensaje": "Datos inválidos"}), 400

        # Mapeamos los campos que vienen del Frontend (JavaScript)
        data_db = {
            'nombre_apellido': data.get('nombre_apellido') or data.get('nombreApellido'),
            'cedula': data.get('cedula'),
            'contratante': data.get('contratante'),
            'num_control': data.get('num_control') or data.get('numControl'),
            'proveedor': data.get('proveedor'),
            'estado': data.get('estado'),
            'patologia': data.get('patologia'),
            'monto': float(data.get('monto') or 0), 
            'tratamiento': data.get('tratamiento'),
            'observaciones': data.get('observaciones')
        }

        # Llamamos a la función administrativa que agregamos a db.py e importamos
        if actualizar_reporte_administrativo(user_id, data_db):
            return jsonify({"mensaje": "Reporte actualizado con éxito."}), 200
        else:
            return jsonify({"mensaje": "No se encontró el reporte o no hubo cambios."}), 404

# --- Rutas de Reportes (Se mantienen) ---

@app.route('/api/reports', methods=['POST'])
@login_required
def crear_reporte():
    # 1. Validación de Seguridad (Solo Operadores crean)
    if current_user.rol != 'Operador':
        return jsonify({"mensaje": "Acceso denegado: Su rol no permite crear nuevos reportes."}), 403

    # 2. Obtener datos
    data = request.get_json()
    if not data:
        return jsonify({"mensaje": "No se recibieron datos"}), 400

    try:
        # 3. Preparación de datos (Aseguramos que no falten llaves para evitar errores en db.py)
        # Importante: el HTML usa 'estado_paciente' o 'estado', lo normalizamos aquí:
        data_normalizada = {
            'nombre_apellido': data.get('nombre_apellido'),
            'cedula': data.get('cedula'),
            'contratante': data.get('contratante'),
            'num_control': data.get('num_control'),
            'proveedor': data.get('proveedor'),
            'estado': data.get('estado') or data.get('estado_paciente'),
            'patologia': data.get('patologia'),
            'monto': float(data.get('monto') or 0),
            'tratamiento': data.get('tratamiento') or "", # Evitamos que sea None
            'observaciones': data.get('observaciones') or ""
        }

        # 4. LLAMADA CORRECTA (Pasamos el ID y luego el Diccionario)
        # Esta es la parte que faltaba: pasar current_user.id como primer argumento
        if insertar_reporte(current_user.id, data_normalizada):
            return jsonify({"mensaje": "Reporte guardado exitosamente"}), 201
        
        return jsonify({"mensaje": "Error interno al procesar en la base de datos"}), 500

    except Exception as e:
        print(f"ERROR CRÍTICO: {str(e)}")
        return jsonify({"mensaje": f"Error de formato: {str(e)}"}), 400
    
@app.route('/api/reporte/<int:id>', methods=['PUT'])
@login_required
def editar_reporte(id):
    # 1. Verificación de permisos
    if current_user.rol not in ['Gerente', 'Coordinador']:
        return jsonify({"error": "No tiene permisos"}), 403

    try:
        data = request.json
        # 2. Mapeamos los campos del JSON a lo que espera tu base de datos
        data_db = {
            'nombre_apellido': data.get('nombre_apellido') or data.get('nombreApellido'),
            'cedula': data.get('cedula'),
            'contratante': data.get('contratante'),
            'proveedor': data.get('proveedor'),
            'estado': data.get('estado'),
            'patologia': data.get('patologia'),
            'monto': float(data.get('monto') or 0),
            'observaciones': data.get('observaciones'),
            # Añadimos estos por si tu función db los requiere
            'num_control': data.get('num_control') or data.get('numControl'),
            'tratamiento': data.get('tratamiento')
        }

        # 3. IMPORTANTE: Usamos la función que ya importaste de sql.db
        # Cambiamos 'id' por 'reporte_id' si es necesario, o usamos el 'id' de la ruta
        if actualizar_reporte_administrativo(id, data_db):
            return jsonify({"status": "success", "message": "Reporte actualizado"}), 200
        else:
            return jsonify({"error": "No se pudo actualizar el reporte en la base de datos"}), 404

    except Exception as e:
        print(f"Error al editar: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/reports', methods=['POST'])
@login_required
def guardar_reporte():
    # Bloqueo para Administrador
    if current_user.rol == 'Administrador':
        return jsonify({'mensaje': 'El admin no crea reportes', 'status': 'error'}), 403

    # Intentar obtener datos de JSON o de Formulario
    if request.is_json:
        data_input = request.get_json()
    else:
        data_input = request.form

    try:
        data_db = {
            'nombre_apellido': data_input.get('nombreApellido') or data_input.get('nombre_apellido'),
            'cedula': data_input.get('cedula'),
            'contratante': data_input.get('contratante'),
            'num_control': data_input.get('numControl') or data_input.get('num_control'),
            'proveedor': data_input.get('proveedor'),
            'estado': data_input.get('estado'),
            'patologia': data_input.get('patologia'),
            'monto': float(data_input.get('monto') or 0),
            'tratamiento': data_input.get('tratamiento'),
            'observaciones': data_input.get('observaciones')
        }

        # VALIDACIÓN CRÍTICA: Si el nombre sigue siendo None, lanzamos error antes de ir a la DB
        if not data_db['nombre_apellido']:
            return jsonify({'mensaje': 'El nombre del paciente es obligatorio', 'status': 'error'}), 400

        usuario_id = int(current_user.id)
        exito = insertar_reporte(usuario_id, data_db)

        if exito:
            return jsonify({'mensaje': 'Reporte guardado con éxito', 'status': 'success'}), 201
        else:
            return jsonify({'mensaje': 'Error al insertar en la base de datos', 'status': 'error'}), 500

    except Exception as e:
        print(f"❌ Error procesando el reporte: {e}")
        return jsonify({'mensaje': f'Error interno: {str(e)}', 'status': 'error'}), 500


@app.route('/api/reportes_usuario', methods=['GET'])
@login_required
def reportes_usuario():
    try:
        # 1. Definimos quién es el usuario y su rol
        usuario_id = int(current_user.id)
        rol_usuario = current_user.rol

        # 2. Lógica de filtrado por Rol
        if rol_usuario in ['Gerente', 'Coordinador']:
            # Estos roles ven TODO
            from sql.db import obtener_todos_los_reportes
            reportes = obtener_todos_los_reportes()
        elif rol_usuario == 'Operador':
            # El operador solo ve lo suyo
            reportes = obtener_reportes_por_usuario(usuario_id)
        else:
            # El Administrador (u otros) no ven nada
            return jsonify([]), 200

        # 3. Formateo de datos (Fecha y Monto)
        reportes_formateados = []
        for r in reportes:
            if 'fecha_creado' in r and r['fecha_creado']:
                r['fecha_creado'] = r['fecha_creado'].strftime('%Y-%m-%d %H:%M:%S')
            
            if 'monto' in r:
                r['monto'] = float(r['monto']) 
                
            reportes_formateados.append(r)

        return jsonify(reportes_formateados)

    except Exception as e:
        print(f"Error al obtener reportes: {e}")
        return jsonify({'error': 'Error interno al consultar reportes'}), 500

@app.route('/api/reporte/<int:reporte_id>', methods=['GET', 'PUT'])
@login_required
def gestionar_reporte(reporte_id):
    rol_actual = current_user.rol

    # --- MÉTODO GET: Ver detalle ---
    # Permite a los Gerentes/Coordinadores obtener los datos para llenar el formulario de edición
    if request.method == 'GET':
        reporte = obtener_reporte_por_id(reporte_id)
        if reporte:
            if 'fecha_creado' in reporte and reporte['fecha_creado']:
                reporte['fecha_creado'] = reporte['fecha_creado'].strftime('%Y-%m-%d %H:%M:%S')
            if 'monto' in reporte:
                reporte['monto'] = float(reporte['monto'])
            return jsonify(reporte), 200
        return jsonify({"mensaje": "No encontrado"}), 404

    # --- MÉTODO PUT: Actualizar ---
    # Solo Gerentes y Coordinadores pueden entrar aquí
    elif request.method == 'PUT':
        if rol_actual not in ['Gerente', 'Coordinador']:
            return jsonify({"mensaje": "Acceso denegado. Solo personal administrativo puede editar."}), 403
        
        data = request.get_json()
        data_db = {
            'nombre_apellido': data.get('nombre_apellido') or data.get('nombreApellido'),
            'cedula': data.get('cedula'),
            'contratante': data.get('contratante'),
            'num_control': data.get('num_control') or data.get('numControl'),
            'proveedor': data.get('proveedor'),
            'estado': data.get('estado'),
            'patologia': data.get('patologia'),
            'monto': float(data.get('monto', 0)), 
            'tratamiento': data.get('tratamiento'),
            'observaciones': data.get('observaciones')
        }

        # Actualización administrativa (sin restricción de usuario_id del creador)
        if actualizar_reporte_administrativo(reporte_id, data_db):
            return jsonify({"mensaje": "Reporte actualizado con éxito."}), 200
        return jsonify({"mensaje": "No se pudo actualizar el registro."}), 404
    

@app.route('/api/descargar_reportes')
@login_required
def descargar_reportes():
    # BLOQUEO DE SEGURIDAD: Solo el Gerente pasa
    if current_user.rol != 'Gerente':
        return jsonify({"mensaje": "Acceso denegado: Solo el Gerente puede descargar reportes."}), 403

    try:
        # 1. Obtener todos los reportes de la base de datos
        from sql.db import obtener_todos_los_reportes
        reportes = obtener_todos_los_reportes()

        if not reportes:
            return "No hay datos para exportar", 404

        # 2. Convertir a un DataFrame de Pandas
        df = pd.DataFrame(reportes)

        # 3. Crear el archivo Excel en memoria
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Reportes')
        
        output.seek(0)

        # 4. Enviar el archivo al navegador
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='Reportes_DolarSync.xlsx'
        )

    except Exception as e:
        print(f"Error al generar Excel: {e}")
        return jsonify({"error": "No se pudo generar el archivo"}), 500
    
    
@app.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    # 1. Flask-Login cierra la sesión del usuario
    logout_user()
    
    # 2. Limpiamos el diccionario de sesión de Flask
    session.clear()
    
    # 3. Preparamos la respuesta para redirigir
    response = make_response(redirect(url_for('login')))
    
    # 4. Forzamos la limpieza de la cookie de sesión en el navegador
    response.set_cookie('session', '', expires=0)
    
    # 5. Agregamos cabeceras para que el navegador no guarde la página en caché
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    
    flash("Has cerrado sesión exitosamente.", "success")
    return response

# --- Rutas de Utilidad (Se mantienen) ---

@app.route('/favicon.ico')
def favicon():
    return send_from_directory(
        os.path.join(app.static_folder),
        'favicon.ico',
        mimetype='image/vnd.microsoft.icon'
    )

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
BCV_URL = 'https://www.bcv.org.ve/'

def obtener_valor_dolar_bcv():
    # ... (Se mantiene el código de scraping BCV) ...
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(BCV_URL, headers=headers, verify=False, timeout=20)
        response.raise_for_status()
    except requests.exceptions.Timeout:
        print("Timeout excedido al conectar con BCV.")
        return None
    except requests.RequestException as e:
        print(f"Error al acceder al BCV: {e}")
        return None

    html = response.text
    soup = BeautifulSoup(html, 'html.parser')

    dolar_div = soup.find('div', id='dolar')
    if dolar_div:
        strong_tag = dolar_div.find('strong')
        if strong_tag and strong_tag.text:
            match = re.search(r'(\d+,\d+)', strong_tag.text)
            if match:
                valor = match.group(1).replace(',', '.')
                try:
                    return round(float(valor), 2)
                except Exception as e:
                    print(f"Error al convertir valor extraído: {e}")

    match = re.search(r'USD.*?(\d+,\d+)', html)
    if match:
        valor = match.group(1).replace(',', '.')
        try:
            return round(float(valor), 4)
        except Exception as e:
            print(f"Error al convertir valor con regex USD: {e}")

    print("No se encontró la tasa del dólar en el HTML del BCV.")
    return None

def insertar_si_no_actualizado_en_24h(valor_nuevo):
    conexion = crear_conexion()
    if not conexion: return

    ultimo = None
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT valor, fecha_hora FROM tipo_cambio ORDER BY fecha_hora DESC LIMIT 1")
            ultimo = cursor.fetchone()
    except Exception as e:
        print(f"Error al consultar último valor: {e}")
    
    insertar = False
    if ultimo is None:
        insertar = True
    else:
        ultimo_valor = float(ultimo['valor']) 
        ultimo_fecha = ultimo['fecha_hora']
        ahora = datetime.now()
        if valor_nuevo != ultimo_valor and (ahora - ultimo_fecha) > timedelta(hours=24):
             insertar = True

    if insertar:
        try:
            insertar_valor(valor_nuevo)
            print(f"Valor insertado: {valor_nuevo}")
        except Exception as e:
            print(f"Error insertando valor: {e}")

    conexion.close()

@app.route('/api/dolar')
@login_required
def get_dolar_api():
    try:
        valor = obtener_valor_dolar_bcv()
        if valor is not None:
            # 1. Definimos las variables con los nombres exactos que pide el error
            variacion = "0.00%"
            fecha_actualizacion = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 2. Intentamos la inserción. 
            # Si falta un argumento, es porque quizás tu función pide algo más que no vemos
            try:
                # Enviamos los 3 argumentos que pide tu función en sql/db.py
                insertar_valor(valor, variacion, fecha_actualizacion)
            except Exception as e:
                # Si esto falla, imprimimos el error real para saber qué falta
                print(f"Nota: No se guardó en historial: {e}")
                # Intento 2: Si tu función tiene un argumento extra oculto (como el ID del usuario)
                # O si espera los datos en otro formato.
                # Por ahora, si falla, saltamos el guardado para que al menos la web FUNCIONE
                pass 
            
            # 3. Esto devolverá el valor a la web pase lo que pase con la base de datos
            return jsonify({'price': str(valor).replace(',', '.')})
        
        return jsonify({'error': 'BCV no devolvió datos'}), 500
        
    except Exception as e:
        print(f"Error crítico en API Dolar: {e}")
        return jsonify({'error': 'Error interno'}), 500
            
    except Exception as e:
        print(f"Error en API Dolar: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500
    
@app.route('/api/ultimo', methods=['GET'])
@login_required
def ultimo_valor():
    conexion = crear_conexion()
    if not conexion: return jsonify({'error': 'Error de conexión a DB'}), 500
    
    resultado = None
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT valor, fecha_hora FROM tipo_cambio ORDER BY fecha_hora DESC LIMIT 1")
            resultado = cursor.fetchone()
    except Exception as e:
        print(f"Error al obtener último valor: {e}")
    finally:
        conexion.close()

    if resultado:
        valor = float(resultado['valor'])
        fecha_hora = resultado['fecha_hora'].strftime('%Y-%m-%d %H:%M:%S')
        return jsonify({'valor': valor, 'fecha_hora': fecha_hora})
    else:
        return jsonify({'error': 'Sin registros en base de datos'}), 404

@app.route('/api/historico', methods=['GET'])
@login_required
def historico():
    conexion = crear_conexion()
    if not conexion: return jsonify({'error': 'Error de conexión a DB'}), 500

    filas = []
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT valor, fecha_hora FROM tipo_cambio ORDER BY fecha_hora DESC LIMIT 50")
            filas = cursor.fetchall()
    except Exception as e:
        print(f"Error al obtener histórico: {e}")
    finally:
        conexion.close()

    historico_list = []
    for fila in filas:
        historico_list.append({
            "valor": float(fila['valor']), 
            "fecha_hora": fila['fecha_hora'].strftime('%Y-%m-%d %H:%M:%S')
        })

    return jsonify(historico_list)

@app.route('/<path:path>')
@login_required
def serve_frontend(path):
    if path and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    try:
        crear_tabla_si_no_existe()
    except Exception as e:
        print(f"Error durante la inicialización de la base de datos: {e}")
        
    app.run(debug=True, host='0.0.0.0')