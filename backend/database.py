# database.py
import mysql.connector
from mysql.connector import Error
import sys

# Configuración de la base de datos
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Cambia esto por tu contraseña de MySQL
    'database': 'inventario_db',
    'charset': 'utf8mb4'
}

def crear_conexion():
    """
    Crea y retorna una conexión a la base de datos
    """
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        if conexion.is_connected():
            print("✅ Conexión exitosa a la base de datos")
            return conexion
    except Error as e:
        print(f"❌ Error al conectar a MySQL: {e}")
        return None

def crear_base_datos():
    """
    Crea la base de datos y las tablas si no existen
    """
    try:
        # Conectar sin especificar base de datos
        config_sin_db = DB_CONFIG.copy()
        config_sin_db.pop('database')
        
        conexion = mysql.connector.connect(**config_sin_db)
        cursor = conexion.cursor()
        
        # Crear base de datos
        cursor.execute("CREATE DATABASE IF NOT EXISTS inventario_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("✅ Base de datos 'inventario_db' creada/verificada")
        
        # Usar la base de datos
        cursor.execute("USE inventario_db")
        
        # Crear tabla productos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(255) NOT NULL,
                descripcion TEXT,
                categoria VARCHAR(100),
                precio_compra DECIMAL(10, 2) NOT NULL,
                precio_venta DECIMAL(10, 2) NOT NULL,
                stock INT NOT NULL DEFAULT 0,
                stock_minimo INT NOT NULL DEFAULT 5,
                imagen LONGTEXT,
                fecha_agregado DATETIME DEFAULT CURRENT_TIMESTAMP,
                activo BOOLEAN DEFAULT TRUE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("✅ Tabla 'productos' creada/verificada")
        
        # Crear tabla historial
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS historial (
                id INT AUTO_INCREMENT PRIMARY KEY,
                producto_id INT,
                producto_nombre VARCHAR(255) NOT NULL,
                tipo_movimiento VARCHAR(50) NOT NULL,
                cantidad INT NOT NULL,
                stock_anterior INT NOT NULL,
                stock_nuevo INT NOT NULL,
                fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print("✅ Tabla 'historial' creada/verificada")
        
        conexion.commit()
        cursor.close()
        conexion.close()
        print("\n🎉 Base de datos configurada correctamente\n")
        return True
        
    except Error as e:
        print(f"❌ Error al crear la base de datos: {e}")
        return False

def verificar_conexion():
    """
    Verifica que la conexión a la base de datos funcione correctamente
    """
    conexion = crear_conexion()
    if conexion:
        try:
            cursor = conexion.cursor()
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()[0]
            print(f"📊 Base de datos actual: {db_name}")
            
            # Verificar tablas
            cursor.execute("SHOW TABLES")
            tablas = cursor.fetchall()
            print(f"📋 Tablas disponibles: {len(tablas)}")
            for tabla in tablas:
                print(f"   - {tabla[0]}")
            
            cursor.close()
            conexion.close()
            return True
        except Error as e:
            print(f"❌ Error al verificar la conexión: {e}")
            return False
    return False

def insertar_datos_prueba():
    """
    Inserta datos de prueba en la base de datos
    """
    conexion = crear_conexion()
    if not conexion:
        return False
    
    try:
        cursor = conexion.cursor()
        
        # Verificar si ya hay datos
        cursor.execute("SELECT COUNT(*) FROM productos WHERE activo = TRUE")
        count = cursor.fetchone()[0]
        
        if count > 0:
            print(f"⚠️  Ya existen {count} productos en la base de datos")
            respuesta = input("¿Deseas agregar datos de prueba adicionales? (s/n): ")
            if respuesta.lower() != 's':
                cursor.close()
                conexion.close()
                return False
        
        # Datos de prueba
        productos_prueba = [
            ('Laptop HP', 'Laptop HP 15.6" i5 8GB RAM', 'Electrónica', 450.00, 650.00, 10, 3),
            ('Mouse Logitech', 'Mouse inalámbrico Logitech', 'Accesorios', 15.00, 25.00, 50, 10),
            ('Teclado Mecánico', 'Teclado mecánico RGB', 'Accesorios', 35.00, 55.00, 25, 5),
            ('Monitor 24"', 'Monitor LED 24 pulgadas', 'Electrónica', 120.00, 180.00, 15, 3),
            ('Audífonos Sony', 'Audífonos inalámbricos Sony', 'Audio', 80.00, 120.00, 30, 8),
        ]
        
        query = """
            INSERT INTO productos 
            (nombre, descripcion, categoria, precio_compra, precio_venta, stock, stock_minimo)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        for producto in productos_prueba:
            cursor.execute(query, producto)
            producto_id = cursor.lastrowid
            
            # Registrar en historial
            historial_query = """
                INSERT INTO historial 
                (producto_id, producto_nombre, tipo_movimiento, cantidad, stock_anterior, stock_nuevo)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(historial_query, (
                producto_id,
                producto[0],
                'Producto Agregado',
                producto[5],
                0,
                producto[5]
            ))
        
        conexion.commit()
        print(f"✅ {len(productos_prueba)} productos de prueba insertados correctamente")
        
        cursor.close()
        conexion.close()
        return True
        
    except Error as e:
        print(f"❌ Error al insertar datos de prueba: {e}")
        return False

def mostrar_productos():
    """
    Muestra todos los productos en la base de datos
    """
    conexion = crear_conexion()
    if not conexion:
        return
    
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT * FROM productos WHERE activo = TRUE ORDER BY id DESC")
        productos = cursor.fetchall()
        
        if not productos:
            print("📦 No hay productos en la base de datos")
        else:
            print(f"\n{'='*120}")
            print(f"📦 PRODUCTOS EN INVENTARIO ({len(productos)} productos)")
            print(f"{'='*120}")
            print(f"{'ID':<5} {'Nombre':<25} {'Categoría':<15} {'P.Compra':<12} {'P.Venta':<12} {'Stock':<8} {'Min':<6} {'Ganancia':<10}")
            print(f"{'-'*120}")
            
            for p in productos:
                ganancia = p['precio_venta'] - p['precio_compra']
                stock_status = '⚠️' if p['stock'] <= p['stock_minimo'] else '✓'
                
                print(f"{p['id']:<5} {p['nombre'][:24]:<25} {(p['categoria'] or '')[:14]:<15} "
                      f"${p['precio_compra']:<11.2f} ${p['precio_venta']:<11.2f} "
                      f"{p['stock']:<8} {p['stock_minimo']:<6} ${ganancia:<9.2f} {stock_status}")
            
            print(f"{'='*120}\n")
        
        cursor.close()
        conexion.close()
        
    except Error as e:
        print(f"❌ Error al mostrar productos: {e}")

def mostrar_historial(limite=10):
    """
    Muestra el historial de movimientos
    """
    conexion = crear_conexion()
    if not conexion:
        return
    
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(f"SELECT * FROM historial ORDER BY fecha DESC LIMIT {limite}")
        movimientos = cursor.fetchall()
        
        if not movimientos:
            print("📜 No hay movimientos en el historial")
        else:
            print(f"\n{'='*120}")
            print(f"📜 HISTORIAL DE MOVIMIENTOS (Últimos {len(movimientos)} movimientos)")
            print(f"{'='*120}")
            print(f"{'ID':<5} {'Fecha':<20} {'Tipo':<20} {'Producto':<25} {'Cant':<6} {'Stock Ant.':<12} {'Stock Nuevo':<12}")
            print(f"{'-'*120}")
            
            for m in movimientos:
                fecha_str = m['fecha'].strftime('%d/%m/%Y %H:%M:%S') if m['fecha'] else 'N/A'
                
                print(f"{m['id']:<5} {fecha_str:<20} {m['tipo_movimiento'][:19]:<20} "
                      f"{m['producto_nombre'][:24]:<25} {m['cantidad']:<6} "
                      f"{m['stock_anterior']:<12} {m['stock_nuevo']:<12}")
            
            print(f"{'='*120}\n")
        
        cursor.close()
        conexion.close()
        
    except Error as e:
        print(f"❌ Error al mostrar historial: {e}")

def mostrar_estadisticas():
    """
    Muestra estadísticas generales del inventario
    """
    conexion = crear_conexion()
    if not conexion:
        return
    
    try:
        cursor = conexion.cursor(dictionary=True)
        
        # Total productos
        cursor.execute("SELECT COUNT(*) as total FROM productos WHERE activo = TRUE")
        total_productos = cursor.fetchone()['total']
        
        # Stock bajo
        cursor.execute("SELECT COUNT(*) as total FROM productos WHERE stock <= stock_minimo AND activo = TRUE")
        stock_bajo = cursor.fetchone()['total']
        
        # Total ventas
        cursor.execute("SELECT SUM(cantidad) as total FROM historial WHERE tipo_movimiento = 'Venta'")
        total_vendido = cursor.fetchone()['total'] or 0
        
        # Ganancias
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
            (v['precio_venta'] - v['precio_compra']) * v['cantidad'] 
            for v in ventas
        )
        
        # Valor del inventario
        cursor.execute("""
            SELECT 
                SUM(stock * precio_compra) as valor_compra,
                SUM(stock * precio_venta) as valor_venta
            FROM productos 
            WHERE activo = TRUE
        """)
        valores = cursor.fetchone()
        valor_compra = valores['valor_compra'] or 0
        valor_venta = valores['valor_venta'] or 0
        
        print(f"\n{'='*60}")
        print(f"📊 ESTADÍSTICAS DEL INVENTARIO")
        print(f"{'='*60}")
        print(f"📦 Total de Productos:        {total_productos}")
        print(f"⚠️  Productos con Stock Bajo:  {stock_bajo}")
        print(f"📈 Total Unidades Vendidas:   {int(total_vendido)}")
        print(f"💰 Ganancias Totales:         ${ganancias_totales:.2f}")
        print(f"💵 Valor Inventario (Compra): ${valor_compra:.2f}")
        print(f"💵 Valor Inventario (Venta):  ${valor_venta:.2f}")
        print(f"{'='*60}\n")
        
        cursor.close()
        conexion.close()
        
    except Error as e:
        print(f"❌ Error al mostrar estadísticas: {e}")

def menu_principal():
    """
    Menú principal de la aplicación
    """
    while True:
        print("\n" + "="*60)
        print("🐈 SISTEMA DE GESTIÓN DE INVENTARIO - Base de Datos 🐈")
        print("="*60)
        print("1. 🔧 Crear/Verificar Base de Datos")
        print("2. 📊 Mostrar Estadísticas")
        print("3. 📦 Mostrar Productos")
        print("4. 📜 Mostrar Historial")
        print("5. 🧪 Insertar Datos de Prueba")
        print("6. ✅ Verificar Conexión")
        print("0. 🚪 Salir")
        print("="*60)
        
        opcion = input("\n👉 Selecciona una opción: ")
        
        if opcion == "1":
            crear_base_datos()
        elif opcion == "2":
            mostrar_estadisticas()
        elif opcion == "3":
            mostrar_productos()
        elif opcion == "4":
            limite = input("¿Cuántos movimientos deseas ver? (por defecto 10): ")
            limite = int(limite) if limite.isdigit() else 10
            mostrar_historial(limite)
        elif opcion == "5":
            insertar_datos_prueba()
        elif opcion == "6":
            verificar_conexion()
        elif opcion == "0":
            print("\n👋 ¡Hasta luego!")
            sys.exit(0)
        else:
            print("❌ Opción no válida")
        
        input("\nPresiona ENTER para continuar...")

if __name__ == "__main__":
    print("\n🐱 Sistema de Gestión de Inventario 🐈\n")
    menu_principal()