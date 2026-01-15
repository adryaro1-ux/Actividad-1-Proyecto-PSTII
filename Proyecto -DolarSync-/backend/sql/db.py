import pymysql
import os
from datetime import datetime
from dotenv import load_dotenv

# Carga las variables de entorno
load_dotenv()

# --- Configuración de la Base de Datos ---
DB_HOST = os.getenv("DB_HOST", 'localhost')
DB_USER = os.getenv("DB_USER", 'root')
DB_PASSWORD = os.getenv("DB_PASSWORD", '')
DB_NAME = os.getenv("DB_DATABASE", 'data_sync_db') 

def crear_conexion():
    """Establece conexión y retorna diccionarios en lugar de tuplas."""
    try:
        return pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            cursorclass=pymysql.cursors.DictCursor # Crucial para ver nombres en la tabla
        )
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return None

# --- 1. INICIALIZACIÓN (Lo que pedía app.py al inicio) ---
def crear_tabla_si_no_existe():
    conexion = crear_conexion()
    if not conexion: return
    try:
        with conexion.cursor() as cursor:
            # Tabla para el Dólar
            cursor.execute('''CREATE TABLE IF NOT EXISTS tipo_cambio (
                id INT AUTO_INCREMENT PRIMARY KEY,
                valor DECIMAL(10,4) NOT NULL,
                fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP)''')

            # Tabla para Usuarios (Con ROL para gestión)
            cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(100) NOT NULL, 
                rol VARCHAR(50) NOT NULL DEFAULT 'Operador',
                activo BOOLEAN DEFAULT TRUE,
                fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
                ultimo_login DATETIME NULL)''')
            
            # Tabla para Reportes
            cursor.execute('''CREATE TABLE IF NOT EXISTS reports (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL, 
                nombre_apellido VARCHAR(255),
                cedula VARCHAR(50),
                contratante VARCHAR(255),
                num_control VARCHAR(50),
                proveedor VARCHAR(255),
                estado VARCHAR(100),
                patologia VARCHAR(255),
                monto DECIMAL(10, 2),
                tratamiento VARCHAR(255),
                observaciones TEXT,
                fecha_creado DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id))''')
        conexion.commit()
    finally:
        conexion.close()

# --- 2. VALOR DEL DÓLAR ---
def insertar_valor(nombre, valor, variacion, fecha_actualizacion):
    conexion = crear_conexion()
    if not conexion: return
    try:
        with conexion.cursor() as cursor:
            cursor.execute("INSERT INTO tipo_cambio (valor) VALUES (%s)", (valor,))
            conexion.commit()
    finally:
        conexion.close()

# --- 3. GESTIÓN DE USUARIOS (Para el Administrador) ---

def obtener_todos_los_usuarios():
    """El Admin usa esta función para gestionar la lista de usuarios."""
    conn = crear_conexion()
    if not conn: return []
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, username, rol, activo, fecha_registro FROM users")
            return cursor.fetchall()
    finally:
        conn.close()

def obtener_usuario_por_id(user_id):
    conn = crear_conexion()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            return cursor.fetchone()
    finally:
        conn.close()

def obtener_usuario_por_username(username):
    conn = crear_conexion()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            return cursor.fetchone()
    finally:
        conn.close()

def crear_nuevo_usuario_db(username, password, rol, activo=True):
    conn = crear_conexion()
    if not conn: return False
    try:
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO users (username, password, rol, activo) VALUES (%s, %s, %s, %s)", 
                           (username, password, rol, activo))
            conn.commit()
            return True
    except: return False
    finally:
        conn.close()

def actualizar_usuario_db(user_id, data):
    conn = crear_conexion()
    if not conn: return False
    try:
        with conn.cursor() as cursor:
            # Si el Administrador envió una contraseña nueva
            if data.get('password') and data.get('password').strip() != "":
                sql = """UPDATE users 
                         SET username=%s, password=%s, rol=%s, activo=%s 
                         WHERE id=%s"""
                params = (data.get('username'), data.get('password'), 
                          data.get('rol'), data.get('activo'), user_id)
            else:
                # Si no hay contraseña nueva, solo actualizamos el resto
                sql = """UPDATE users 
                         SET username=%s, rol=%s, activo=%s 
                         WHERE id=%s"""
                params = (data.get('username'), data.get('rol'), 
                          data.get('activo'), user_id)
            
            cursor.execute(sql, params)
            conn.commit()
            return True
    except Exception as e:
        print(f"❌ Error al actualizar usuario: {e}")
        return False
    finally:
        conn.close()

def eliminar_usuario_db(user_id):
    conn = crear_conexion()
    if not conn: return False
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
            conn.commit()
            return True
    finally:
        conn.close()

# --- 4. REPORTES (Lógica de Visibilidad) ---

def obtener_reportes_por_usuario(user_id=None):
    """Si user_id es None, el Admin ve todo. Si no, solo lo del Operador."""
    conexion = crear_conexion()
    if not conexion: return []
    try:
        with conexion.cursor() as cursor:
            if user_id is None:
                cursor.execute("SELECT * FROM reports ORDER BY fecha_creado DESC")
            else:
                cursor.execute("SELECT * FROM reports WHERE user_id = %s ORDER BY fecha_creado DESC", (user_id,))
            return cursor.fetchall()
    finally:
        conexion.close()

def obtener_reporte_por_id(reporte_id):
    conexion = crear_conexion()
    if not conexion: return None
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT * FROM reports WHERE id = %s", (reporte_id,))
            return cursor.fetchone()
    finally:
        conexion.close()

def obtener_todos_los_reportes():
    """Retorna absolutamente todos los reportes de la base de datos."""
    conexion = crear_conexion()
    if not conexion: return []
    try:
        with conexion.cursor() as cursor:
            # Traemos todo y unimos con la tabla users para saber quién lo creó si es necesario
            sql = "SELECT * FROM reports ORDER BY fecha_creado DESC"
            cursor.execute(sql)
            return cursor.fetchall()
    finally:
        conexion.close()

def insertar_reporte(user_id, data):
    conexion = crear_conexion()
    if not conexion: return False
    try:
        with conexion.cursor() as cursor:
            sql = """INSERT INTO reports (user_id, nombre_apellido, cedula, contratante, num_control, 
                     proveedor, estado, patologia, monto, tratamiento, observaciones) 
                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(sql, (user_id, data['nombre_apellido'], data['cedula'], data['contratante'],
                                 data['num_control'], data['proveedor'], data['estado'],
                                 data['patologia'], data['monto'], data['tratamiento'], data['observaciones']))
            conexion.commit()
            return True
    finally:
        conexion.close()

def actualizar_reporte(reporte_id, user_id, data):
    conexion = crear_conexion()
    if not conexion: return False
    try:
        with conexion.cursor() as cursor:
            sql = """UPDATE reports SET nombre_apellido=%s, cedula=%s, contratante=%s, num_control=%s, 
                     proveedor=%s, estado=%s, patologia=%s, monto=%s, tratamiento=%s, observaciones=%s 
                     WHERE id=%s"""
            cursor.execute(sql, (data['nombre_apellido'], data['cedula'], data['contratante'], 
                                 data['num_control'], data['proveedor'], data['estado'], 
                                 data['patologia'], data['monto'], data['tratamiento'], 
                                 data['observaciones'], reporte_id))
            conexion.commit()
            return True
    finally:
        conexion.close()

def eliminar_reporte(reporte_id, user_id):
    """Elimina si el reporte pertenece al usuario (Seguridad para Operadores)."""
    conn = crear_conexion()
    try:
        with conn.cursor() as cursor:
            sql = "DELETE FROM reports WHERE id = %s AND user_id = %s"
            cursor.execute(sql, (reporte_id, user_id))
            conn.commit()
            return cursor.rowcount > 0
    finally: conn.close()

def eliminar_reporte_administrativo(reporte_id):
    conn = crear_conexion()
    try:
        with conn.cursor() as cursor:
            sql = "DELETE FROM reports WHERE id = %s"
            cursor.execute(sql, (reporte_id,))
            conn.commit()
            return cursor.rowcount > 0
    finally: conn.close()

def actualizar_reporte_administrativo(reporte_id, data):
    """Actualiza cualquier reporte por su ID sin filtrar por usuario."""
    conn = crear_conexion()
    try:
        with conn.cursor() as cursor:
            sql = """UPDATE reports SET 
                     nombre_apellido=%s, cedula=%s, contratante=%s, num_control=%s, 
                     proveedor=%s, estado=%s, patologia=%s, monto=%s, 
                     tratamiento=%s, observaciones=%s 
                     WHERE id = %s"""
            cursor.execute(sql, (
                data['nombre_apellido'], data['cedula'], data['contratante'],
                data['num_control'], data['proveedor'], data['estado'],
                data['patologia'], data['monto'], data['tratamiento'],
                data['observaciones'], reporte_id
            ))
            conn.commit()
            return cursor.rowcount > 0
    except Exception as e:
        print(f"Error en actualización administrativa: {e}")
        return False
    finally:
        conn.close()

def obtener_todos_los_reportes():
    """Trae todos los reportes de la tabla para los Gerentes."""
    conn = crear_conexion()
    try:
        with conn.cursor() as cursor:
            sql = "SELECT * FROM reports ORDER BY fecha_creado DESC"
            cursor.execute(sql)
            return cursor.fetchall()
    finally: conn.close()