# start.py - Script de inicio rápido del sistema
import os
import sys
import subprocess
import time

def limpiar_pantalla():
    """Limpia la pantalla según el sistema operativo"""
    os.system('cls' if os.name == 'nt' else 'clear')

def verificar_mysql():
    """Verifica si MySQL está corriendo"""
    try:
        import mysql.connector
        config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',
        }
        conn = mysql.connector.connect(**config)
        conn.close()
        return True
    except:
        return False

def verificar_dependencias():
    """Verifica que las dependencias estén instaladas"""
    dependencias = ['flask', 'flask_cors', 'mysql.connector']
    faltantes = []
    
    for dep in dependencias:
        try:
            __import__(dep)
        except ImportError:
            faltantes.append(dep)
    
    return faltantes

def instalar_dependencias():
    """Instala las dependencias faltantes"""
    print("📦 Instalando dependencias...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"])
        print("✅ Dependencias instaladas correctamente\n")
        return True
    except:
        print("❌ Error al instalar dependencias\n")
        return False

def crear_carpeta_uploads():
    """Crea la carpeta uploads si no existe"""
    if not os.path.exists('backend/uploads'):
        os.makedirs('backend/uploads')
        print("✅ Carpeta 'backend/uploads' creada")

def setup_database():
    """Configura la base de datos"""
    print("\n🔧 Configurando base de datos...")
    try:
        sys.path.insert(0, 'backend')
        import database
        
        if database.crear_base_datos():
            print("✅ Base de datos configurada correctamente")
            
            respuesta = input("\n¿Deseas insertar datos de prueba? (s/n): ")
            if respuesta.lower() == 's':
                if database.insertar_datos_prueba():
                    print("✅ Datos de prueba insertados")
            return True
        return False
    except Exception as e:
        print(f"❌ Error al configurar BD: {e}")
        return False

def iniciar_servidor():
    """Inicia el servidor Flask"""
    print("\n" + "="*70)
    print("🚀 Iniciando servidor Flask...")
    print("="*70)
    print("\n💡 Para detener el servidor, presiona CTRL+C")
    print("📍 El frontend estará disponible en: frontend/index.html")
    print("🌐 Abre index.html en tu navegador o usa un servidor local\n")
    print("="*70 + "\n")
    
    try:
        os.chdir('backend')
        subprocess.call([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n\n👋 Servidor detenido. ¡Hasta luego!")
    except Exception as e:
        print(f"\n❌ Error al iniciar servidor: {e}")

def menu_principal():
    """Menú principal del script de inicio"""
    limpiar_pantalla()
    
    print("="*70)
    print("🎃 Sistema de Inventario - Halloween Edition 👻")
    print("       Script de Inicio Rápido")
    print("="*70)
    
    # Verificar MySQL
    print("\n1️⃣  Verificando MySQL...")
    if verificar_mysql():
        print("   ✅ MySQL está corriendo")
    else:
        print("   ❌ MySQL no está corriendo o no es accesible")
        print("   💡 Inicia MySQL primero (XAMPP, WAMP, etc.)")
        input("\nPresiona ENTER para salir...")
        return
    
    # Verificar dependencias
    print("\n2️⃣  Verificando dependencias Python...")
    faltantes = verificar_dependencias()
    
    if faltantes:
        print(f"   ⚠️  Faltan dependencias: {', '.join(faltantes)}")
        respuesta = input("   ¿Deseas instalarlas ahora? (s/n): ")
        if respuesta.lower() == 's':
            if not instalar_dependencias():
                input("\nPresiona ENTER para salir...")
                return
        else:
            print("\n   ❌ No se pueden continuar sin las dependencias")
            input("\nPresiona ENTER para salir...")
            return
    else:
        print("   ✅ Todas las dependencias están instaladas")
    
    # Crear carpeta uploads
    print("\n3️⃣  Verificando estructura de carpetas...")
    crear_carpeta_uploads()
    
    # Configurar BD
    print("\n4️⃣  Verificando base de datos...")
    try:
        sys.path.insert(0, 'backend')
        import database
        
        if database.verificar_conexion():
            print("   ✅ Base de datos lista")
        else:
            respuesta = input("   ⚠️  ¿Deseas configurar la base de datos ahora? (s/n): ")
            if respuesta.lower() == 's':
                if not setup_database():
                    input("\nPresiona ENTER para salir...")
                    return
    except Exception as e:
        print(f"   ❌ Error: {e}")
        respuesta = input("   ¿Deseas intentar configurar la BD? (s/n): ")
        if respuesta.lower() == 's':
            if not setup_database():
                input("\nPresiona ENTER para salir...")
                return
    
    # Todo listo
    print("\n" + "="*70)
    print("✅ SISTEMA LISTO PARA INICIAR")
    print("="*70)
    
    input("\nPresiona ENTER para iniciar el servidor...")
    
    # Iniciar servidor
    iniciar_servidor()

def menu_opciones():
    """Menú de opciones alternativo"""
    while True:
        limpiar_pantalla()
        print("="*70)
        print("🎃 Sistema de Inventario - Menu de Opciones 👻")
        print("="*70)
        print("\n1. 🚀 Iniciar Sistema Completo (Recomendado)")
        print("2. 🔧 Solo Configurar Base de Datos")
        print("3. 📊 Ver Datos en la BD (database.py)")
        print("4. 👁️  Visualizador Avanzado (ver_datos.py)")
        print("5. 📦 Instalar Dependencias")
        print("0. 🚪 Salir")
        print("="*70)
        
        opcion = input("\n👉 Selecciona una opción: ")
        
        if opcion == "1":
            menu_principal()
            break
        elif opcion == "2":
            if verificar_mysql():
                setup_database()
            else:
                print("\n❌ MySQL no está corriendo")
            input("\nPresiona ENTER para continuar...")
        elif opcion == "3":
            try:
                os.chdir('backend')
                subprocess.call([sys.executable, "database.py"])
                os.chdir('..')
            except Exception as e:
                print(f"❌ Error: {e}")
            input("\nPresiona ENTER para continuar...")
        elif opcion == "4":
            try:
                os.chdir('backend')
                subprocess.call([sys.executable, "ver_datos.py"])
                os.chdir('..')
            except Exception as e:
                print(f"❌ Error: {e}")
            input("\nPresiona ENTER para continuar...")
        elif opcion == "5":
            instalar_dependencias()
            input("\nPresiona ENTER para continuar...")
        elif opcion == "0":
            print("\n👋 ¡Hasta luego!")
            break
        else:
            print("❌ Opción no válida")
            time.sleep(1)

if __name__ == "__main__":
    try:
        menu_opciones()
    except KeyboardInterrupt:
        print("\n\n👋 ¡Hasta luego!")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        input("\nPresiona ENTER para salir...")