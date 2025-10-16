# 🎃 Sistema de Inventario - Halloween Edition 👻

Sistema completo de gestión de inventario con frontend en HTML/CSS/JS y backend en Flask + MySQL.

## 📋 Estructura del Proyecto

```
INVENTARIO/
├── backend/
│   ├── uploads/          # Carpeta para imágenes (crear si no existe)
│   ├── app.py           # Servidor Flask con API REST
│   ├── database.py      # Gestión y configuración de BD
│   └── requirements.txt # Dependencias Python
├── frontend/
│   └── index.html       # Interfaz web del sistema
└── database.sql         # Script de creación de BD
```

## 🚀 Instalación

### 1. Requisitos Previos

- Python 3.8 o superior
- MySQL 8.0 o superior
- Navegador web moderno

### 2. Configurar MySQL

**a) Iniciar el servidor MySQL:**

```bash
# En Windows (XAMPP)
Iniciar XAMPP Control Panel → Start MySQL

# En Linux/Mac
sudo systemctl start mysql
# o
sudo service mysql start
```

**b) Crear la base de datos:**

Opción 1 - Desde MySQL Workbench o phpMyAdmin:
- Ejecutar el archivo `database.sql`

Opción 2 - Desde terminal:
```bash
mysql -u root -p < database.sql
```

Opción 3 - Usando el script Python:
```bash
cd backend
python database.py
# Seleccionar opción 1: Crear/Verificar Base de Datos
```

### 3. Instalar Dependencias Python

```bash
cd backend
pip install -r requirements.txt
```

### 4. Configurar Contraseña de MySQL

Editar los archivos `app.py` y `database.py`:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # ← CAMBIAR AQUÍ por tu contraseña
    'database': 'inventario_db',
    'charset': 'utf8mb4'
}
```

## ▶️ Ejecutar el Proyecto

### 1. Iniciar el Backend (API Flask)

```bash
cd backend
python app.py
```

Deberías ver:
```
🎃 Sistema de Inventario - Halloween Edition 👻
🚀 Servidor iniciado en http://localhost:5000
📊 Base de datos: inventario_db
✅ CORS habilitado para todos los orígenes
```

### 2. Abrir el Frontend

Opción 1 - Doble clic en `frontend/index.html`

Opción 2 - Servidor local (recomendado):
```bash
cd frontend
# Python 3
python -m http.server 8000
# Luego abrir: http://localhost:8000
```

## 🛠️ Scripts Útiles

### Gestión de Base de Datos (`database.py`)

```bash
python backend/database.py
```

Opciones disponibles:
- **1**: Crear/Verificar Base de Datos y Tablas
- **2**: Mostrar Estadísticas Generales
- **3**: Mostrar Todos los Productos
- **4**: Mostrar Historial de Movimientos
- **5**: Insertar Datos de Prueba
- **6**: Verificar Conexión

### Visualizador de Datos (`ver_datos.py`)

```bash
python backend/ver_datos.py
```

Funcionalidades:
- Ver todos los productos (activos e inactivos)
- Ver productos con stock bajo
- Ver historial completo
- Ver solo ventas realizadas
- Estadísticas detalladas
- Buscar productos

## 📡 API Endpoints

### Productos

```http
GET    /api/productos              # Obtener todos los productos
POST   /api/productos              # Crear nuevo producto
PUT    /api/productos/<id>         # Actualizar producto
DELETE /api/productos/<id>         # Eliminar producto (soft delete)
```

### Ventas

```http
POST   /api/ventas                 # Registrar venta
```

**Body ejemplo:**
```json
{
  "producto_id": 1,
  "cantidad": 5
}
```

### Stock

```http
POST   /api/productos/<id>/agregar-stock    # Agregar stock
```

**Body ejemplo:**
```json
{
  "cantidad": 10,
  "tipo": "Reabastecimiento"
}
```

### Historial y Estadísticas

```http
GET    /api/historial              # Obtener historial completo
GET    /api/estadisticas           # Obtener estadísticas del dashboard
GET    /api/health                 # Verificar estado del servidor
```

## 🎨 Características del Frontend

### 🎃 Tema Halloween
- Paleta de colores pastel (morado, rosa, naranja)
- Diseño moderno y responsive
- Animaciones suaves

### 📊 Dashboard
- Total de productos
- Ganancias totales
- Productos vendidos
- Alertas de stock bajo

### ➕ Agregar Productos
- Formulario completo con imagen
- Validación de datos
- Vista previa de imagen

### 📋 Inventario
- Tabla con todos los productos
- Búsqueda en tiempo real
- Acciones: Vender, Agregar Stock, Eliminar

### 📦 Control de Stock
- Alertas de stock bajo
- Reabastecimiento rápido
- Estados visuales

### 📜 Historial
- Registro de todos los movimientos
- Filtros por tipo
- Exportación a Excel

### 📊 Exportación a Excel
- Exportar inventario completo
- Exportar solo ventas
- Exportar historial
- Incluye totales y cálculos

## 🗄️ Estructura de Base de Datos

### Tabla `productos`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INT | ID único (autoincremental) |
| nombre | VARCHAR(255) | Nombre del producto |
| descripcion | TEXT | Descripción detallada |
| categoria | VARCHAR(100) | Categoría del producto |
| precio_compra | DECIMAL(10,2) | Precio de compra |
| precio_venta | DECIMAL(10,2) | Precio de venta |
| stock | INT | Cantidad actual en stock |
| stock_minimo | INT | Stock mínimo para alerta |
| imagen | LONGTEXT | Imagen en base64 |
| fecha_agregado | DATETIME | Fecha de creación |
| activo | BOOLEAN | Estado (soft delete) |

### Tabla `historial`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INT | ID único (autoincremental) |
| producto_id | INT | FK a productos |
| producto_nombre | VARCHAR(255) | Nombre del producto |
| tipo_movimiento | VARCHAR(50) | Tipo: Venta, Reabastecimiento, etc. |
| cantidad | INT | Cantidad del movimiento |
| stock_anterior | INT | Stock antes del movimiento |
| stock_nuevo | INT | Stock después del movimiento |
| fecha | DATETIME | Fecha y hora del movimiento |

## 🔧 Solución de Problemas

### Error de conexión a MySQL

```
❌ Error: Access denied for user 'root'@'localhost'
```

**Solución**: Verifica la contraseña en `DB_CONFIG`

### Puerto 5000 ocupado

```
❌ Error: Address already in use
```

**Solución**: Cambiar puerto en `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Cambiar 5000 por 5001
```

### CORS Error en el navegador

```
❌ Access to fetch has been blocked by CORS policy
```

**Solución**: Verificar que Flask-CORS esté instalado:
```bash
pip install flask-cors
```

### No se cargan los productos

1. Verificar que el backend esté corriendo
2. Abrir consola del navegador (F12) para ver errores
3. Verificar que la URL de API sea correcta en `index.html`

## 📝 Uso del Sistema

### 1. Agregar un Producto

1. Ir a la pestaña "➕ Agregar Producto"
2. Llenar el formulario:
   - Nombre del producto (requerido)
   - Descripción (opcional)
   - Categoría (opcional)
   - Precio de compra (requerido)
   - Precio de venta (requerido)
   - Cantidad inicial (requerido)
   - Stock mínimo (alerta, por defecto 5)
   - Foto del producto (opcional)
3. Click en "Agregar Producto"
4. El producto aparecerá automáticamente en el inventario

### 2. Realizar una Venta

1. Ir a la pestaña "📋 Inventario"
2. Buscar el producto (opcional: usar barra de búsqueda)
3. Click en "🛒 Vender"
4. Ingresar la cantidad a vender
5. Click en "Confirmar Venta"
6. El sistema muestra:
   - Total de la venta
   - Ganancia obtenida
   - Nuevo stock

### 3. Reabastecer Stock

**Opción 1 - Desde Inventario:**
1. Ir a "📋 Inventario"
2. Click en "📦 + Stock" del producto deseado
3. Ingresar cantidad a agregar
4. Click en "✅ Agregar Stock"

**Opción 2 - Desde Control de Stock:**
1. Ir a "📦 Control de Stock"
2. Ver productos con alerta de stock bajo
3. Click en "Reabastecer"
4. Ingresar cantidad
5. Confirmar

### 4. Exportar Datos a Excel

**Exportar Todo:**
1. Ir a "📊 Dashboard"
2. Click en "📊 Exportar Todo a Excel"
3. Se descargará un archivo con 2 hojas:
   - Productos (inventario completo)
   - Historial (todos los movimientos)

**Exportar Solo Ventas:**
1. Ir a "📊 Dashboard" o "📜 Historial"
2. Click en "💰 Exportar Solo Ventas"
3. Se descargará un archivo con:
   - Fecha de cada venta
   - Producto vendido
   - Cantidad
   - Total de venta
   - Ganancia
   - Totales calculados

### 5. Ver Historial de Movimientos

1. Ir a "📜 Historial"
2. Ver lista de todos los movimientos:
   - Ventas
   - Reabastecimientos
   - Productos agregados
   - Productos eliminados
3. Exportar historial completo si es necesario

## 📊 Visualizar Datos en Terminal

### Usando `database.py`

```bash
cd backend
python database.py
```

**Menú de opciones:**

```
🎃 SISTEMA DE GESTIÓN DE INVENTARIO - Base de Datos 👻
============================================================
1. 🔧 Crear/Verificar Base de Datos
2. 📊 Mostrar Estadísticas
3. 📦 Mostrar Productos
4. 📜 Mostrar Historial
5. 🧪 Insertar Datos de Prueba
6. ✅ Verificar Conexión
0. 🚪 Salir
```

**Ejemplo de salida - Estadísticas:**

```
📊 ESTADÍSTICAS DEL INVENTARIO
============================================================
📦 Total de Productos:        15
⚠️  Productos con Stock Bajo:  3
📈 Total Unidades Vendidas:   45
💰 Ganancias Totales:         $1,245.50
💵 Valor Inventario (Compra): $5,600.00
💵 Valor Inventario (Venta):  $8,400.00
```

### Usando `ver_datos.py`

```bash
cd backend
python ver_datos.py
```

**Menú avanzado:**

```
🎃 VISUALIZADOR DE DATOS - Sistema de Inventario 👻
======================================================================
1.  📦 Ver Todos los Productos (Activos e Inactivos)
2.  ✅ Ver Solo Productos Activos
3.  ⚠️  Ver Productos con Stock Bajo
4.  📜 Ver Historial Completo
5.  💰 Ver Solo Ventas
6.  📊 Ver Estadísticas Detalladas
7.  🔍 Buscar Producto
0.  🚪 Salir
```

**Ejemplo de salida - Productos Activos:**

```
✅ PRODUCTOS ACTIVOS (5 productos)
==================================================================================================================
ID    Nombre                    Categoría       P.Compra     P.Venta      Stock    Min    Ganancia  
------------------------------------------------------------------------------------------------------------------
5     Audífonos Sony           Audio           $80.00       $120.00      30       8      $40.00     ✓
4     Monitor 24"              Electrónica     $120.00      $180.00      15       3      $60.00     ✓
3     Teclado Mecánico         Accesorios      $35.00       $55.00       25       5      $20.00     ✓
2     Mouse Logitech           Accesorios      $15.00       $25.00       50       10     $10.00     ✓
1     Laptop HP                Electrónica     $450.00      $650.00      10       3      $200.00    ✓
------------------------------------------------------------------------------------------------------------------
TOTALES                                        $6,850.00     $10,300.00
```

**Ejemplo de salida - Solo Ventas:**

```
💰 VENTAS REALIZADAS (8 ventas)
==================================================================================
ID    Fecha                Producto              Cant     P.Unitario  Total Venta    Ganancia
----------------------------------------------------------------------------------
8     15/10/2024 14:30:00  Mouse Logitech       5        $25.00      $125.00        $50.00
7     15/10/2024 13:15:00  Laptop HP            2        $650.00     $1,300.00      $400.00
6     15/10/2024 11:00:00  Teclado Mecánico     3        $55.00      $165.00        $60.00
----------------------------------------------------------------------------------
TOTALES:                                        10                    $1,590.00      $510.00
```

## 🎯 Casos de Uso

### Caso 1: Pequeño Negocio de Electrónica

**Escenario:** Tienda de accesorios de computadora

1. **Agregar productos** con fotos
2. **Registrar ventas** diarias
3. **Verificar stock bajo** semanalmente
4. **Exportar reporte mensual** para contabilidad

### Caso 2: Bodega de Distribución

**Escenario:** Almacén mayorista

1. **Gestionar inventario** de múltiples categorías
2. **Reabastecer** productos cuando llega nueva mercancía
3. **Ver historial** de movimientos
4. **Generar reportes** para análisis

### Caso 3: Minimarket

**Escenario:** Tienda de barrio

1. **Control de stock** de productos de alta rotación
2. **Alertas automáticas** cuando stock bajo
3. **Registro de ventas** rápido
4. **Análisis de ganancias** diarias

## 🔐 Seguridad

### Recomendaciones:

1. **Cambiar contraseña de MySQL** de producción
2. **No exponer el backend** directamente a internet sin autenticación
3. **Usar HTTPS** en producción
4. **Implementar autenticación** si es para uso multiusuario
5. **Hacer backups** regulares de la base de datos

### Backup de Base de Datos

```bash
# Exportar BD completa
mysqldump -u root -p inventario_db > backup_inventario.sql

# Restaurar desde backup
mysql -u root -p inventario_db < backup_inventario.sql
```

## 🚀 Mejoras Futuras

- [ ] Sistema de usuarios y autenticación
- [ ] Categorías personalizables con CRUD
- [ ] Proveedores y órdenes de compra
- [ ] Reportes en PDF
- [ ] Gráficos de ventas (Chart.js)
- [ ] Notificaciones por email para stock bajo
- [ ] Código de barras / QR
- [ ] App móvil (React Native / Flutter)
- [ ] Multi-tienda / Multi-sucursal
- [ ] Integraciones con sistemas de pago

## 📞 Soporte

### Problemas Comunes

**1. "No se conecta a la base de datos"**
- Verificar que MySQL esté corriendo
- Verificar credenciales en `DB_CONFIG`
- Verificar que la BD `inventario_db` exista

**2. "Error al exportar a Excel"**
- Verificar que la librería XLSX esté cargada en el HTML
- Ver consola del navegador (F12) para errores

**3. "Los cambios no se guardan"**
- Verificar que el backend esté corriendo
- Ver consola del navegador para errores de red
- Verificar que el puerto 5000 no esté bloqueado

**4. "Las imágenes no se cargan"**
- Las imágenes se guardan en base64 en la BD
- Para imágenes grandes (>1MB) considerar usar carpeta `uploads/`

## 📄 Licencia

Este proyecto es de código abierto y puede ser usado libremente para propósitos educativos y comerciales.

## 🎃 Créditos

- **Diseño**: Tema Halloween pastel inspirado en tendencias modernas
- **Stack**: Flask + MySQL + Vanilla JavaScript
- **Librerías**: 
  - Flask & Flask-CORS (Backend)
  - SweetAlert2 (Alertas bonitas)
  - XLSX.js (Exportación a Excel)

---

**¡Feliz Gestión de Inventario! 🎃👻**

*Sistema creado con 💜 para facilitar la gestión de negocios*