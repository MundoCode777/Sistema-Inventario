# ver_datos.py
import mysql.connector
from datetime import datetime
import sys

# Configuración de la base de datos
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Cambia esto por tu contraseña de MySQL
    'database': 'inventario_db',
    'charset': 'utf8mb4'
}

def conectar_db():
    """Conectar a la base de datos"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"❌ Error de conexión: {err}")
        return None

def mostrar_todos_los_productos():
    """Muestra TODOS los productos (activos e inactivos)"""
    conn = conectar_db()
    if not conn:
        return
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM productos ORDER BY id DESC")
        productos = cursor.fetchall()
        
        if not productos:
            print("\n📦 No hay productos en la base de datos\n")
        else:
            print(f"\n{'='*140}")
            print(f"📦 TODOS LOS PRODUCTOS ({len(productos)} productos)")
            print(f"{'='*140}")
            print(f"{'ID':<5} {'Nombre':<25} {'Categoría':<15} {'P.Compra':<12} {'P.Venta':<12} "
                  f"{'Stock':<8} {'Min':<6} {'Ganancia':<10} {'Estado':<10} {'Fecha':<20}")
            print(f"{'-'*140}")
            
            for p in productos:
                ganancia = float(p['precio_venta']) - float(p['precio_compra'])
                estado = '✅ Activo' if p['activo'] else '❌ Inactivo'
                stock_status = '⚠️' if p['stock'] <= p['stock_minimo'] and p['activo'] else ''
                fecha = p['fecha_agregado'].strftime('%d/%m/%Y %H:%M') if p['fecha_agregado'] else 'N/A'
                
                print(f"{p['id']:<5} {p['nombre'][:24]:<25} {(p['categoria'] or '')[:14]:<15} "
                      f"${float(p['precio_compra']):<11.2f} ${float(p['precio_venta']):<11.2f} "
                      f"{p['stock']:<8} {p['stock_minimo']:<6} ${ganancia:<9.2f} {estado:<10} "
                      f"{fecha:<20} {stock_status}")
            
            print(f"{'='*140}\n")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def mostrar_productos_activos():
    """Muestra solo productos activos"""
    conn = conectar_db()
    if not conn:
        return
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM productos WHERE activo = TRUE ORDER BY id DESC")
        productos = cursor.fetchall()
        
        if not productos:
            print("\n📦 No hay productos activos\n")
        else:
            print(f"\n{'='*120}")
            print(f"✅ PRODUCTOS ACTIVOS ({len(productos)} productos)")
            print(f"{'='*120}")
            print(f"{'ID':<5} {'Nombre':<25} {'Categoría':<15} {'P.Compra':<12} {'P.Venta':<12} "
                  f"{'Stock':<8} {'Min':<6} {'Ganancia':<10}")
            print(f"{'-'*120}")
            
            total_valor_compra = 0
            total_valor_venta = 0
            
            for p in productos:
                ganancia = float(p['precio_venta']) - float(p['precio_compra'])
                stock_status = '⚠️' if p['stock'] <= p['stock_minimo'] else '✓'
                
                valor_compra = float(p['precio_compra']) * p['stock']
                valor_venta = float(p['precio_venta']) * p['stock']
                
                total_valor_compra += valor_compra
                total_valor_venta += valor_venta
                
                print(f"{p['id']:<5} {p['nombre'][:24]:<25} {(p['categoria'] or '')[:14]:<15} "
                      f"${float(p['precio_compra']):<11.2f} ${float(p['precio_venta']):<11.2f} "
                      f"{p['stock']:<8} {p['stock_minimo']:<6} ${ganancia:<9.2f} {stock_status}")
            
            print(f"{'-'*120}")
            print(f"{'TOTALES':<71} ${total_valor_compra:<11.2f} ${total_valor_venta:<11.2f}")
            print(f"{'='*120}\n")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def mostrar_productos_stock_bajo():
    """Muestra productos con stock bajo"""
    conn = conectar_db()
    if not conn:
        return
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM productos 
            WHERE stock <= stock_minimo AND activo = TRUE 
            ORDER BY stock ASC
        """)
        productos = cursor.fetchall()
        
        if not productos:
            print("\n✅ No hay productos con stock bajo\n")
        else:
            print(f"\n{'='*100}")
            print(f"⚠️  PRODUCTOS CON STOCK BAJO ({len(productos)} productos)")
            print(f"{'='*100}")
            print(f"{'ID':<5} {'Nombre':<30} {'Stock':<10} {'Stock Mínimo':<15} {'Diferencia':<15}")
            print(f"{'-'*100}")
            
            for p in productos:
                diferencia = p['stock_minimo'] - p['stock']
                print(f"{p['id']:<5} {p['nombre'][:29]:<30} {p['stock']:<10} "
                      f"{p['stock_minimo']:<15} {diferencia:<15}")
            
            print(f"{'='*100}\n")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def mostrar_historial_completo():
    """Muestra todo el historial de movimientos"""
    conn = conectar_db()
    if not conn:
        return
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM historial ORDER BY fecha DESC")
        movimientos = cursor.fetchall()
        
        if not movimientos:
            print("\n📜 No hay movimientos en el historial\n")
        else:
            print(f"\n{'='*140}")
            print(f"📜 HISTORIAL COMPLETO ({len(movimientos)} movimientos)")
            print(f"{'='*140}")
            print(f"{'ID':<5} {'Fecha':<20} {'Tipo':<20} {'Producto':<30} "
                  f"{'Cant':<8} {'Stock Ant.':<12} {'Stock Nuevo':<12}")
            print(f"{'-'*140}")
            
            for m in movimientos:
                fecha_str = m['fecha'].strftime('%d/%m/%Y %H:%M:%S') if m['fecha'] else 'N/A'
                
                print(f"{m['id']:<5} {fecha_str:<20} {m['tipo_movimiento'][:19]:<20} "
                      f"{m['producto_nombre'][:29]:<30} {m['cantidad']:<8} "
                      f"{m['stock_anterior']:<12} {m['stock_nuevo']:<12}")
            
            print(f"{'='*140}\n")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def mostrar_solo_ventas():
    """Muestra solo las ventas realizadas"""
    conn = conectar_db()
    if not conn:
        return
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT h.*, p.precio_compra, p.precio_venta
            FROM historial h
            LEFT JOIN productos p ON h.producto_id = p.id
            WHERE h.tipo_movimiento = 'Venta'
            ORDER BY h.fecha DESC
        """)
        ventas = cursor.fetchall()
        
        if not ventas:
            print("\n💰 No hay ventas registradas\n")
        else:
            print(f"\n{'='*140}")
            print(f"💰 VENTAS REALIZADAS ({len(ventas)} ventas)")
            print(f"{'='*140}")
            print(f"{'ID':<5} {'Fecha':<20} {'Producto':<30} {'Cant':<8} "
                  f"{'P.Unitario':<12} {'Total Venta':<15} {'Ganancia':<15}")
            print(f"{'-'*140}")
            
            total_ventas = 0
            total_ganancias = 0
            total_unidades = 0
            
            for v in ventas:
                fecha_str = v['fecha'].strftime('%d/%m/%Y %H:%M:%S') if v['fecha'] else 'N/A'
                
                if v['precio_venta'] and v['precio_compra']:
                    precio_unitario = float(v['precio_venta'])
                    total_venta = precio_unitario * v['cantidad']
                    ganancia_unitaria = float(v['precio_venta']) - float(v['precio_compra'])
                    ganancia_total = ganancia_unitaria * v['cantidad']
                    
                    total_ventas += total_venta
                    total_ganancias += ganancia_total
                    total_unidades += v['cantidad']
                    
                    print(f"{v['id']:<5} {fecha_str:<20} {v['producto_nombre'][:29]:<30} "
                          f"{v['cantidad']:<8} ${precio_unitario:<11.2f} ${total_venta:<14.2f} "
                          f"${ganancia_total:<14.2f}")
                else:
                    print(f"{v['id']:<5} {fecha_str:<20} {v['producto_nombre'][:29]:<30} "
                          f"{v['cantidad']:<8} {'N/A':<12} {'N/A':<15} {'N/A':<15}")
            
            print(f"{'-'*140}")
            print(f"{'TOTALES:':<68} {total_unidades:<8} ${total_ventas:<26.2f} ${total_ganancias:<14.2f}")
            print(f"{'='*140}\n")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def mostrar_estadisticas_detalladas():
    """Muestra estadísticas detalladas del sistema"""
    conn = conectar_db()
    if not conn:
        return
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Estadísticas de productos
        cursor.execute("SELECT COUNT(*) as total FROM productos WHERE activo = TRUE")
        total_productos = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM productos WHERE activo = FALSE")
        productos_eliminados = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM productos WHERE stock <= stock_minimo AND activo = TRUE")
        stock_bajo = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM productos WHERE stock = 0 AND activo = TRUE")
        sin_stock = cursor.fetchone()['total']
        
        # Estadísticas de ventas
        cursor.execute("SELECT COALESCE(SUM(cantidad), 0) as total FROM historial WHERE tipo_movimiento = 'Venta'")
        total_vendido = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM historial WHERE tipo_movimiento = 'Venta'")
        num_ventas = cursor.fetchone()['total']
        
        # Calcular valores monetarios
        cursor.execute("""
            SELECT 
                SUM(stock * precio_compra) as valor_compra,
                SUM(stock * precio_venta) as valor_venta
            FROM productos 
            WHERE activo = TRUE
        """)
        valores = cursor.fetchone()
        valor_compra = float(valores['valor_compra']) if valores['valor_compra'] else 0
        valor_venta = float(valores['valor_venta']) if valores['valor_venta'] else 0
        
        # Calcular ganancias de ventas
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
        
        # Producto más vendido
        cursor.execute("""
            SELECT producto_nombre, SUM(cantidad) as total_vendido
            FROM historial
            WHERE tipo_movimiento = 'Venta'
            GROUP BY producto_nombre
            ORDER BY total_vendido DESC
            LIMIT 1
        """)
        mas_vendido = cursor.fetchone()
        
        print(f"\n{'='*70}")
        print(f"📊 ESTADÍSTICAS DETALLADAS DEL SISTEMA")
        print(f"{'='*70}")
        print(f"\n📦 PRODUCTOS:")
        print(f"   ├─ Total Activos:          {total_productos}")
        print(f"   ├─ Eliminados:             {productos_eliminados}")
        print(f"   ├─ Con Stock Bajo:         {stock_bajo}")
        print(f"   └─ Sin Stock:              {sin_stock}")
        
        print(f"\n💰 VENTAS:")
        print(f"   ├─ Número de Ventas:       {num_ventas}")
        print(f"   ├─ Unidades Vendidas:      {int(total_vendido)}")
        print(f"   └─ Ganancias Totales:      ${ganancias_totales:.2f}")
        
        if mas_vendido:
            print(f"\n🏆 PRODUCTO MÁS VENDIDO:")
            print(f"   ├─ Nombre:                 {mas_vendido['producto_nombre']}")
            print(f"   └─ Unidades Vendidas:      {int(mas_vendido['total_vendido'])}")
        
        print(f"\n💵 VALOR DEL INVENTARIO:")
        print(f"   ├─ Valor de Compra:        ${valor_compra:.2f}")
        print(f"   ├─ Valor de Venta:         ${valor_venta:.2f}")
        print(f"   └─ Ganancia Potencial:     ${(valor_venta - valor_compra):.2f}")
        
        print(f"{'='*70}\n")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def buscar_producto():
    """Buscar un producto específico"""
    nombre = input("\n🔍 Ingresa el nombre del producto a buscar: ")
    
    conn = conectar_db()
    if not conn:
        return
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM productos 
            WHERE nombre LIKE %s
            ORDER BY activo DESC, id DESC
        """, (f'%{nombre}%',))
        productos = cursor.fetchall()
        
        if not productos:
            print(f"\n❌ No se encontraron productos con '{nombre}'\n")
        else:
            print(f"\n{'='*100}")
            print(f"🔍 RESULTADOS DE BÚSQUEDA ({len(productos)} productos)")
            print(f"{'='*100}")
            
            for p in productos:
                estado = '✅ Activo' if p['activo'] else '❌ Inactivo'
                ganancia = float(p['precio_venta']) - float(p['precio_compra'])
                
                print(f"\nID: {p['id']}")
                print(f"Nombre: {p['nombre']}")
                print(f"Descripción: {p['descripcion'] or 'N/A'}")
                print(f"Categoría: {p['categoria'] or 'N/A'}")
                print(f"Precio Compra: ${float(p['precio_compra']):.2f}")
                print(f"Precio Venta: ${float(p['precio_venta']):.2f}")
                print(f"Ganancia: ${ganancia:.2f}")
                print(f"Stock: {p['stock']}")
                print(f"Stock Mínimo: {p['stock_minimo']}")
                print(f"Estado: {estado}")
                print(f"Fecha Agregado: {p['fecha_agregado'].strftime('%d/%m/%Y %H:%M:%S') if p['fecha_agregado'] else 'N/A'}")
                print(f"{'-'*100}")
            
            print()
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def menu_principal():
    """Menú principal"""
    while True:
        print("\n" + "="*70)
        print(" VISUALIZADOR DE DATOS - Sistema de Inventario ")
        print("="*70)
        print("1.  📦 Ver Todos los Productos (Activos e Inactivos)")
        print("2.  ✅ Ver Solo Productos Activos")
        print("3.  ⚠️  Ver Productos con Stock Bajo")
        print("4.  📜 Ver Historial Completo")
        print("5.  💰 Ver Solo Ventas")
        print("6.  📊 Ver Estadísticas Detalladas")
        print("7.  🔍 Buscar Producto")
        print("0.  🚪 Salir")
        print("="*70)
        
        opcion = input("\n👉 Selecciona una opción: ")
        
        if opcion == "1":
            mostrar_todos_los_productos()
        elif opcion == "2":
            mostrar_productos_activos()
        elif opcion == "3":
            mostrar_productos_stock_bajo()
        elif opcion == "4":
            mostrar_historial_completo()
        elif opcion == "5":
            mostrar_solo_ventas()
        elif opcion == "6":
            mostrar_estadisticas_detalladas()
        elif opcion == "7":
            buscar_producto()
        elif opcion == "0":
            print("\n👋 ¡Hasta luego!")
            sys.exit(0)
        else:
            print("❌ Opción no válida")
        
        input("\nPresiona ENTER para continuar...")

if __name__ == "__main__":
    print("\n Visualizador de Datos - Sistema de Inventario \n")
    menu_principal()