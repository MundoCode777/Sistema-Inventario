# app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

# Configuración de la base de datos
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Cambia esto por tu contraseña de MySQL
    'database': 'inventario_db',
    'charset': 'utf8mb4'
}

# Función para obtener conexión
def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None

# ==================== RUTA PRINCIPAL ====================

@app.route('/')
def home():
    """Ruta principal"""
    return jsonify({
        'message': '🎃 API de Inventario - Halloween Edition 👻',
        'version': '1.0',
        'endpoints': {
            'productos': '/api/productos',
            'ventas': '/api/ventas',
            'historial': '/api/historial',
            'estadisticas': '/api/estadisticas'
        }
    }), 200

# ==================== RUTAS DE PRODUCTOS ====================

@app.route('/api/productos', methods=['GET'])
def get_productos():
    """Obtener todos los productos"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a la base de datos'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM productos WHERE activo = TRUE ORDER BY id DESC")
        productos = cursor.fetchall()
        
        # Convertir datetime a string y Decimal a float
        for producto in productos:
            if producto['fecha_agregado']:
                producto['fecha_agregado'] = producto['fecha_agregado'].strftime('%d/%m/%Y %H:%M:%S')
            producto['precio_compra'] = float(producto['precio_compra'])
            producto['precio_venta'] = float(producto['precio_venta'])
        
        cursor.close()
        conn.close()
        return jsonify(productos), 200
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/productos', methods=['POST'])
def add_producto():
    """Agregar nuevo producto"""
    data = request.json
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión'}), 500
    
    try:
        cursor = conn.cursor()
        query = """
            INSERT INTO productos 
            (nombre, descripcion, categoria, precio_compra, precio_venta, stock, stock_minimo, imagen)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            data['nombre'],
            data.get('descripcion', ''),
            data.get('categoria', ''),
            data['precio_compra'],
            data['precio_venta'],
            data['stock'],
            data.get('stock_minimo', 5),
            data.get('imagen', '')
        )
        
        cursor.execute(query, values)
        producto_id = cursor.lastrowid
        
        # Registrar en historial
        historial_query = """
            INSERT INTO historial 
            (producto_id, producto_nombre, tipo_movimiento, cantidad, stock_anterior, stock_nuevo)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(historial_query, (
            producto_id,
            data['nombre'],
            'Producto Agregado',
            data['stock'],
            0,
            data['stock']
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            'id': producto_id, 
            'message': 'Producto agregado exitosamente'
        }), 201
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/productos/<int:producto_id>', methods=['PUT'])
def update_producto(producto_id):
    """Actualizar producto"""
    data = request.json
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión'}), 500
    
    try:
        cursor = conn.cursor()
        query = """
            UPDATE productos 
            SET stock = %s
            WHERE id = %s
        """
        cursor.execute(query, (data['stock'], producto_id))
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Producto actualizado exitosamente'}), 200
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/productos/<int:producto_id>', methods=['DELETE'])
def delete_producto(producto_id):
    """Eliminar producto (soft delete)"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Obtener información del producto antes de eliminarlo
        cursor.execute("SELECT * FROM productos WHERE id = %s", (producto_id,))
        producto = cursor.fetchone()
        
        if not producto:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        # Soft delete
        cursor.execute("UPDATE productos SET activo = FALSE WHERE id = %s", (producto_id,))
        
        # Registrar en historial
        historial_query = """
            INSERT INTO historial 
            (producto_id, producto_nombre, tipo_movimiento, cantidad, stock_anterior, stock_nuevo)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(historial_query, (
            producto_id,
            producto['nombre'],
            'Producto Eliminado',
            0,
            producto['stock'],
            0
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'message': 'Producto eliminado exitosamente'}), 200
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== RUTAS DE VENTAS ====================

@app.route('/api/ventas', methods=['POST'])
def add_venta():
    """Registrar venta"""
    data = request.json
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Obtener producto
        cursor.execute("SELECT * FROM productos WHERE id = %s", (data['producto_id'],))
        producto = cursor.fetchone()
        
        if not producto:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        if producto['stock'] < data['cantidad']:
            return jsonify({'error': 'Stock insuficiente'}), 400
        
        # Calcular valores
        ganancia_unitaria = float(producto['precio_venta']) - float(producto['precio_compra'])
        ganancia_total = ganancia_unitaria * data['cantidad']
        total_venta = float(producto['precio_venta']) * data['cantidad']
        nuevo_stock = producto['stock'] - data['cantidad']
        
        # Actualizar stock
        cursor.execute(
            "UPDATE productos SET stock = %s WHERE id = %s",
            (nuevo_stock, data['producto_id'])
        )
        
        # Registrar en historial
        historial_query = """
            INSERT INTO historial 
            (producto_id, producto_nombre, tipo_movimiento, cantidad, stock_anterior, stock_nuevo)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(historial_query, (
            data['producto_id'],
            producto['nombre'],
            'Venta',
            data['cantidad'],
            producto['stock'],
            nuevo_stock
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            'message': 'Venta registrada exitosamente',
            'ganancia_total': ganancia_total,
            'total_venta': total_venta,
            'nuevo_stock': nuevo_stock
        }), 201
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== RUTAS DE STOCK ====================

@app.route('/api/productos/<int:producto_id>/agregar-stock', methods=['POST'])
def agregar_stock(producto_id):
    """Agregar stock a un producto"""
    data = request.json
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Obtener producto
        cursor.execute("SELECT * FROM productos WHERE id = %s", (producto_id,))
        producto = cursor.fetchone()
        
        if not producto:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        nuevo_stock = producto['stock'] + data['cantidad']
        
        # Actualizar stock
        cursor.execute(
            "UPDATE productos SET stock = %s WHERE id = %s",
            (nuevo_stock, producto_id)
        )
        
        # Registrar en historial
        tipo_movimiento = data.get('tipo', 'Agregado de Stock')
        historial_query = """
            INSERT INTO historial 
            (producto_id, producto_nombre, tipo_movimiento, cantidad, stock_anterior, stock_nuevo)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(historial_query, (
            producto_id,
            producto['nombre'],
            tipo_movimiento,
            data['cantidad'],
            producto['stock'],
            nuevo_stock
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            'message': 'Stock agregado exitosamente',
            'nuevo_stock': nuevo_stock
        }), 200
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== RUTAS DE HISTORIAL ====================

@app.route('/api/historial', methods=['GET'])
def get_historial():
    """Obtener historial completo"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM historial ORDER BY fecha DESC")
        historial = cursor.fetchall()
        
        # Convertir datetime a string
        for item in historial:
            if item['fecha']:
                item['fecha'] = item['fecha'].strftime('%d/%m/%Y %H:%M:%S')
        
        cursor.close()
        conn.close()
        return jsonify(historial), 200
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== ESTADÍSTICAS ====================

@app.route('/api/estadisticas', methods=['GET'])
def get_estadisticas():
    """Obtener estadísticas del dashboard"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Total productos
        cursor.execute("SELECT COUNT(*) as total FROM productos WHERE activo = TRUE")
        total_productos = cursor.fetchone()['total']
        
        # Productos con stock bajo
        cursor.execute("""
            SELECT COUNT(*) as total 
            FROM productos 
            WHERE stock <= stock_minimo AND activo = TRUE
        """)
        stock_bajo = cursor.fetchone()['total']
        
        # Total vendido
        cursor.execute("""
            SELECT 
                COALESCE(SUM(cantidad), 0) as total_vendido
            FROM historial 
            WHERE tipo_movimiento = 'Venta'
        """)
        ventas_data = cursor.fetchone()
        total_vendido = int(ventas_data['total_vendido'])
        
        # Calcular ganancias totales
        cursor.execute("""
            SELECT 
                h.cantidad,
                p.precio_venta,
                p.precio_compra
            FROM historial h
            JOIN productos p ON h.producto_id = p.id
            WHERE h.tipo_movimiento = 'Venta'
        """)
        ventas = cursor.fetchall()
        
        ganancias_totales = sum(
            (float(v['precio_venta']) - float(v['precio_compra'])) * v['cantidad'] 
            for v in ventas
        )
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'total_productos': total_productos,
            'stock_bajo': stock_bajo,
            'total_vendido': total_vendido,
            'ganancias_totales': round(ganancias_totales, 2)
        }), 200
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== HEALTH CHECK ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Verificar estado del servidor y BD"""
    conn = get_db_connection()
    if conn:
        conn.close()
        return jsonify({
            'status': 'healthy',
            'database': 'connected'
        }), 200