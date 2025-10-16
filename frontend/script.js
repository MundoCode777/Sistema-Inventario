 let products = [];
        let history = [];
        let nextId = 1;

        // Inicializar aplicación
        function init() {
            loadData();
            updateDashboard();
            renderInventory();
            renderStock();
            renderHistory();
        }

        // Cargar datos del localStorage
        function loadData() {
            const savedProducts = localStorage.getItem('products');
            const savedHistory = localStorage.getItem('history');
            
            if (savedProducts) {
                products = JSON.parse(savedProducts);
                nextId = products.length > 0 ? Math.max(...products.map(p => p.id)) + 1 : 1;
            }
            
            if (savedHistory) {
                history = JSON.parse(savedHistory);
            }
        }

        // Guardar datos en localStorage
        function saveData() {
            localStorage.setItem('products', JSON.stringify(products));
            localStorage.setItem('history', JSON.stringify(history));
        }

        // Show sections
        function showSection(sectionId) {
            document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
            document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
            document.getElementById(sectionId).classList.add('active');
            event.target.classList.add('active');

            if (sectionId === 'dashboard') updateDashboard();
            if (sectionId === 'inventory') renderInventory();
            if (sectionId === 'stock') renderStock();
            if (sectionId === 'history') renderHistory();
        }

        // Preview image
        function previewImage(event) {
            const file = event.target.files[0];
            const preview = document.getElementById('imagePreview');
            
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    preview.innerHTML = `<img src="${e.target.result}" alt="Preview">`;
                };
                reader.readAsDataURL(file);
            }
        }

        // Add product
        document.getElementById('productForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const imageFile = document.getElementById('productImage').files[0];
            let imageData = '';
            
            if (imageFile) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    imageData = e.target.result;
                    saveProduct(imageData);
                };
                reader.readAsDataURL(imageFile);
            } else {
                saveProduct('');
            }
        });

        function saveProduct(imageData) {
            const product = {
                id: nextId++,
                name: document.getElementById('productName').value,
                description: document.getElementById('productDescription').value,
                category: document.getElementById('productCategory').value,
                purchasePrice: parseFloat(document.getElementById('purchasePrice').value),
                salePrice: parseFloat(document.getElementById('salePrice').value),
                stock: parseInt(document.getElementById('initialStock').value),
                minStock: parseInt(document.getElementById('minStock').value),
                image: imageData,
                dateAdded: new Date().toISOString()
            };

            products.push(product);
            saveData();

            Swal.fire({
                icon: 'success',
                title: '¡Producto Agregado!',
                text: `${product.name} ha sido agregado al inventario`,
                confirmButtonColor: '#BA87E1',
                timer: 2000,
                showConfirmButton: false
            });
            
            document.getElementById('productForm').reset();
            document.getElementById('imagePreview').innerHTML = '<span>Sin imagen</span>';
            
            updateDashboard();
            renderInventory();
        }

        // Update dashboard
        function updateDashboard() {
            document.getElementById('totalProducts').textContent = products.length;
            
            const salesHistory = history.filter(h => h.type === 'Venta');
            let totalProfits = 0;
            let totalSold = 0;
            
            salesHistory.forEach(sale => {
                const product = products.find(p => p.name === sale.productName);
                if (product) {
                    const profit = (product.salePrice - product.purchasePrice) * sale.quantity;
                    totalProfits += profit;
                    totalSold += sale.quantity;
                }
            });
            
            document.getElementById('totalProfits').textContent = '$' + totalProfits.toFixed(2);
            document.getElementById('totalSold').textContent = totalSold;
            
            const lowStockProducts = products.filter(p => p.stock <= p.minStock);
            document.getElementById('lowStock').textContent = lowStockProducts.length;
        }

        // Render inventory
        function renderInventory() {
            const tbody = document.getElementById('inventoryTable');
            tbody.innerHTML = '';

            products.forEach(product => {
                const profit = (product.salePrice - product.purchasePrice).toFixed(2);
                const row = `
                    <tr>
                        <td><img src="${product.image || 'data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'50\' height=\'50\'%3E%3Crect fill=\'%23ddd\' width=\'50\' height=\'50\'/%3E%3C/svg%3E'}" class="product-img"></td>
                        <td>${product.name}</td>
                        <td>${product.category || ''}</td>
                        <td class="${product.stock <= product.minStock ? 'stock-low' : 'stock-ok'}">${product.stock}</td>
                        <td>$${product.purchasePrice.toFixed(2)}</td>
                        <td>$${product.salePrice.toFixed(2)}</td>
                        <td>$${profit}</td>
                        <td class="action-btns">
                            <button class="btn btn-success" onclick="openSellModal(${product.id})">🛒 Vender</button>
                            <button class="btn btn-warning" onclick="openAddStockModal(${product.id})">📦 + Stock</button>
                            <button class="btn btn-danger" onclick="deleteProduct(${product.id})">🗑️ Eliminar</button>
                        </td>
                    </tr>
                `;
                tbody.innerHTML += row;
            });
        }

        // Filter inventory
        function filterInventory() {
            const search = document.getElementById('searchInventory').value.toLowerCase();
            const rows = document.querySelectorAll('#inventoryTable tr');
            
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(search) ? '' : 'none';
            });
        }

        // Open sell modal
        function openSellModal(productId) {
            const product = products.find(p => p.id === productId);
            
            if (product.stock === 0) {
                Swal.fire({
                    icon: 'warning',
                    title: 'Sin Stock',
                    text: `No hay unidades disponibles de ${product.name}`,
                    confirmButtonColor: '#FFB085'
                });
                return;
            }
            
            document.getElementById('sellProductId').value = productId;
            document.getElementById('sellProductName').textContent = product.name;
            document.getElementById('sellProductStock').textContent = product.stock;
            document.getElementById('sellModal').classList.add('active');
        }

        function closeSellModal() {
            document.getElementById('sellModal').classList.remove('active');
            document.getElementById('sellForm').reset();
        }

        // Sell product
        document.getElementById('sellForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const productId = parseInt(document.getElementById('sellProductId').value);
            const quantity = parseInt(document.getElementById('sellQuantity').value);
            const product = products.find(p => p.id === productId);

            if (quantity > product.stock) {
                Swal.fire({
                    icon: 'error',
                    title: 'Stock Insuficiente',
                    text: `Solo hay ${product.stock} unidades disponibles`,
                    confirmButtonColor: '#FF9B9B'
                });
                return;
            }

            const oldStock = product.stock;
            product.stock -= quantity;

            addToHistory('Venta', product.name, quantity, oldStock, product.stock);
            saveData();

            Swal.fire({
                icon: 'success',
                title: '¡Venta Registrada!',
                html: `
                    <p><strong>Producto:</strong> ${product.name}</p>
                    <p><strong>Cantidad:</strong> ${quantity}</p>
                    <p><strong>Total:</strong> $${(product.salePrice * quantity).toFixed(2)}</p>
                    <p><strong>Ganancia:</strong> $${((product.salePrice - product.purchasePrice) * quantity).toFixed(2)}</p>
                `,
                confirmButtonColor: '#9C89E8'
            });
            
            closeSellModal();
            renderInventory();
            updateDashboard();
        });

        // Render stock
        function renderStock() {
            const tbody = document.getElementById('stockTable');
            tbody.innerHTML = '';

            const lowStockProducts = products.filter(p => p.stock <= p.minStock);
            
            if (lowStockProducts.length > 0) {
                document.getElementById('lowStockAlert').style.display = 'block';
                document.getElementById('lowStockAlert').textContent = 
                    `⚠️ Atención: ${lowStockProducts.length} producto(s) con stock bajo`;
            } else {
                document.getElementById('lowStockAlert').style.display = 'none';
            }

            products.forEach(product => {
                const status = product.stock <= product.minStock ? 
                    '<span class="stock-low">⚠️ Stock Bajo</span>' : 
                    '<span class="stock-ok">✓ Stock OK</span>';
                
                const row = `
                    <tr>
                        <td>${product.name}</td>
                        <td>${product.stock}</td>
                        <td>${product.minStock}</td>
                        <td>${status}</td>
                        <td class="action-btns">
                            <button class="btn btn-primary" onclick="openRestockModal(${product.id})">Reabastecer</button>
                        </td>
                    </tr>
                `;
                tbody.innerHTML += row;
            });
        }

        // Open restock modal
        function openRestockModal(productId) {
            const product = products.find(p => p.id === productId);
            document.getElementById('restockProductId').value = productId;
            document.getElementById('restockProductName').textContent = product.name;
            document.getElementById('restockModal').classList.add('active');
        }

        function closeRestockModal() {
            document.getElementById('restockModal').classList.remove('active');
            document.getElementById('restockForm').reset();
        }

        // Restock product
        document.getElementById('restockForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const productId = parseInt(document.getElementById('restockProductId').value);
            const quantity = parseInt(document.getElementById('restockQuantity').value);
            const product = products.find(p => p.id === productId);

            const oldStock = product.stock;
            product.stock += quantity;

            addToHistory('Reabastecimiento', product.name, quantity, oldStock, product.stock);
            saveData();

            Swal.fire({
                icon: 'success',
                title: '¡Reabastecido!',
                text: `Se agregaron ${quantity} unidades de ${product.name}`,
                confirmButtonColor: '#BA87E1',
                timer: 2000,
                showConfirmButton: false
            });
            
            closeRestockModal();
            renderStock();
            updateDashboard();
        });

        // Open add stock modal
        function openAddStockModal(productId) {
            const product = products.find(p => p.id === productId);
            document.getElementById('addStockProductId').value = productId;
            document.getElementById('addStockProductName').textContent = product.name;
            document.getElementById('addStockProductCurrent').textContent = product.stock;
            document.getElementById('addStockModal').classList.add('active');
        }

        function closeAddStockModal() {
            document.getElementById('addStockModal').classList.remove('active');
            document.getElementById('addStockForm').reset();
        }

        // Add stock from inventory
        document.getElementById('addStockForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const productId = parseInt(document.getElementById('addStockProductId').value);
            const quantity = parseInt(document.getElementById('addStockQuantity').value);
            const product = products.find(p => p.id === productId);

            const oldStock = product.stock;
            product.stock += quantity;

            addToHistory('Agregado de Stock', product.name, quantity, oldStock, product.stock);
            saveData();

            Swal.fire({
                icon: 'success',
                title: '¡Stock Agregado!',
                text: `Se agregaron ${quantity} unidades. Nuevo stock: ${product.stock}`,
                confirmButtonColor: '#FFB085',
                timer: 2000,
                showConfirmButton: false
            });
            
            closeAddStockModal();
            renderInventory();
            updateDashboard();
        });

        // Delete product
        function deleteProduct(productId) {
            const product = products.find(p => p.id === productId);
            
            Swal.fire({
                title: '¿Estás seguro?',
                text: `Se eliminará ${product.name} del inventario`,
                icon: 'warning',
                showCancelButton: true,
                confirmButtonColor: '#FF9B9B',
                cancelButtonColor: '#BA87E1',
                confirmButtonText: 'Sí, eliminar',
                cancelButtonText: 'Cancelar'
            }).then((result) => {
                if (result.isConfirmed) {
                    const productIndex = products.findIndex(p => p.id === productId);
                    
                    addToHistory('Producto Eliminado', product.name, 0, product.stock, 0);
                    
                    products.splice(productIndex, 1);
                    saveData();
                    
                    Swal.fire({
                        icon: 'success',
                        title: 'Eliminado',
                        text: 'El producto ha sido eliminado',
                        confirmButtonColor: '#FF9B9B',
                        timer: 2000,
                        showConfirmButton: false
                    });
                    
                    renderInventory();
                    updateDashboard();
                }
            });
        }

        // Add to history
        function addToHistory(type, productName, quantity, oldStock, newStock) {
            const historyItem = {
                date: new Date().toLocaleString('es-ES'),
                type: type,
                productName: productName,
                quantity: quantity,
                oldStock: oldStock,
                newStock: newStock
            };
            history.push(historyItem);
        }

        // Render history
        function renderHistory() {
            const historyList = document.getElementById('historyList');
            historyList.innerHTML = '';

            if (history.length === 0) {
                historyList.innerHTML = '<p>No hay movimientos registrados</p>';
                return;
            }

            history.slice().reverse().forEach(item => {
                const div = document.createElement('div');
                div.className = 'history-item';
                div.innerHTML = `
                    <strong>${item.type}</strong><br>
                    Producto: ${item.productName}<br>
                    Cantidad: ${item.quantity}<br>
                    Stock anterior: ${item.oldStock} → Stock nuevo: ${item.newStock}<br>
                    <small>Fecha: ${item.date}</small>
                `;
                historyList.appendChild(div);
            });
        }

        // Export to Excel
        function exportToExcel() {
            if (products.length === 0 && history.length === 0) {
                Swal.fire({
                    icon: 'info',
                    title: 'Sin Datos',
                    text: 'No hay datos para exportar',
                    confirmButtonColor: '#E8C4F7'
                });
                return;
            }

            Swal.fire({
                title: 'Exportando...',
                text: 'Generando archivo Excel',
                allowOutsideClick: false,
                didOpen: () => {
                    Swal.showLoading();
                }
            });

            setTimeout(() => {
                const wb = XLSX.utils.book_new();

                // Products sheet
                const productsData = products.map(p => ({
                    'Nombre': p.name,
                    'Categoría': p.category || '',
                    'Descripción': p.description || '',
                    'Precio Compra': p.purchasePrice,
                    'Precio Venta': p.salePrice,
                    'Stock Actual': p.stock,
                    'Stock Mínimo': p.minStock,
                    'Ganancia por Unidad': (p.salePrice - p.purchasePrice).toFixed(2),
                    'Fecha Agregado': new Date(p.dateAdded).toLocaleString('es-ES')
                }));
                const wsProducts = XLSX.utils.json_to_sheet(productsData);
                XLSX.utils.book_append_sheet(wb, wsProducts, 'Productos');

                // History sheet
                const historyData = history.map(h => ({
                    'Fecha': h.date,
                    'Tipo': h.type,
                    'Producto': h.productName,
                    'Cantidad': h.quantity,
                    'Stock Anterior': h.oldStock,
                    'Stock Nuevo': h.newStock
                }));
                const wsHistory = XLSX.utils.json_to_sheet(historyData);
                XLSX.utils.book_append_sheet(wb, wsHistory, 'Historial');

                // Generate file
                XLSX.writeFile(wb, `Inventario_Completo_${new Date().toISOString().split('T')[0]}.xlsx`);
                
                Swal.fire({
                    icon: 'success',
                    title: '¡Exportado Exitosamente!',
                    html: `
                        <p>📄 Se exportaron:</p>
                        <p><strong>${products.length}</strong> productos</p>
                        <p><strong>${history.length}</strong> movimientos</p>
                    `,
                    confirmButtonColor: '#9C89E8',
                    timer: 3000
                });
            }, 500);
        }

        function exportHistoryToExcel() {
            if (history.length === 0) {
                Swal.fire({
                    icon: 'info',
                    title: 'Sin Historial',
                    text: 'No hay movimientos para exportar',
                    confirmButtonColor: '#E8C4F7'
                });
                return;
            }

            Swal.fire({
                title: 'Exportando...',
                text: 'Generando historial en Excel',
                allowOutsideClick: false,
                didOpen: () => {
                    Swal.showLoading();
                }
            });

            setTimeout(() => {
                const wb = XLSX.utils.book_new();
                const historyData = history.map(h => ({
                    'Fecha': h.date,
                    'Tipo': h.type,
                    'Producto': h.productName,
                    'Cantidad': h.quantity,
                    'Stock Anterior': h.oldStock,
                    'Stock Nuevo': h.newStock
                }));
                const ws = XLSX.utils.json_to_sheet(historyData);
                XLSX.utils.book_append_sheet(wb, ws, 'Historial');
                XLSX.writeFile(wb, `Historial_${new Date().toISOString().split('T')[0]}.xlsx`);
                
                Swal.fire({
                    icon: 'success',
                    title: '¡Historial Exportado!',
                    text: `${history.length} movimientos descargados`,
                    confirmButtonColor: '#9C89E8',
                    timer: 2500
                });
            }, 500);
        }

        function exportInventoryToExcel() {
            if (products.length === 0) {
                Swal.fire({
                    icon: 'info',
                    title: 'Sin Productos',
                    text: 'No hay productos en el inventario para exportar',
                    confirmButtonColor: '#E8C4F7'
                });
                return;
            }

            Swal.fire({
                title: 'Exportando...',
                text: 'Generando inventario en Excel',
                allowOutsideClick: false,
                didOpen: () => {
                    Swal.showLoading();
                }
            });

            setTimeout(() => {
                const wb = XLSX.utils.book_new();
                const productsData = products.map(p => ({
                    'Nombre': p.name,
                    'Categoría': p.category || '',
                    'Descripción': p.description || '',
                    'Precio Compra': p.purchasePrice,
                    'Precio Venta': p.salePrice,
                    'Ganancia Unitaria': (p.salePrice - p.purchasePrice).toFixed(2),
                    'Stock Actual': p.stock,
                    'Stock Mínimo': p.minStock,
                    'Valor Total Compra': (p.purchasePrice * p.stock).toFixed(2),
                    'Valor Total Venta': (p.salePrice * p.stock).toFixed(2),
                    'Fecha Agregado': new Date(p.dateAdded).toLocaleString('es-ES')
                }));
                const ws = XLSX.utils.json_to_sheet(productsData);
                XLSX.utils.book_append_sheet(wb, ws, 'Inventario');
                XLSX.writeFile(wb, `Inventario_${new Date().toISOString().split('T')[0]}.xlsx`);
                
                Swal.fire({
                    icon: 'success',
                    title: '¡Inventario Exportado!',
                    text: `${products.length} productos descargados`,
                    confirmButtonColor: '#9C89E8',
                    timer: 2500
                });
            }, 500);
        }

        function exportSalesToExcel() {
            const salesHistory = history.filter(h => h.type === 'Venta');
            
            if (salesHistory.length === 0) {
                Swal.fire({
                    icon: 'info',
                    title: 'Sin Ventas',
                    text: 'No hay ventas registradas para exportar',
                    confirmButtonColor: '#E8C4F7'
                });
                return;
            }

            Swal.fire({
                title: 'Exportando...',
                text: 'Generando reporte de ventas',
                allowOutsideClick: false,
                didOpen: () => {
                    Swal.showLoading();
                }
            });

            setTimeout(() => {
                const wb = XLSX.utils.book_new();
                const salesData = salesHistory.map(h => {
                    const product = products.find(p => p.name === h.productName);
                    const unitProfit = product ? (product.salePrice - product.purchasePrice) : 0;
                    const totalProfit = unitProfit * h.quantity;
                    const totalSale = product ? (product.salePrice * h.quantity) : 0;
                    
                    return {
                        'Fecha': h.date,
                        'Producto': h.productName,
                        'Cantidad Vendida': h.quantity,
                        'Precio Unitario': product ? product.salePrice.toFixed(2) : 'N/A',
                        'Total Venta': totalSale.toFixed(2),
                        'Ganancia Unitaria': unitProfit.toFixed(2),
                        'Ganancia Total': totalProfit.toFixed(2),
                        'Stock Restante': h.newStock
                    };
                });
                
                // Calcular totales
                const totalVentas = salesData.reduce((sum, s) => sum + parseFloat(s['Total Venta']), 0);
                const totalGanancias = salesData.reduce((sum, s) => sum + parseFloat(s['Ganancia Total']), 0);
                
                const ws = XLSX.utils.json_to_sheet(salesData);
                XLSX.utils.book_append_sheet(wb, ws, 'Ventas');
                XLSX.writeFile(wb, `Ventas_${new Date().toISOString().split('T')[0]}.xlsx`);
                
                Swal.fire({
                    icon: 'success',
                    title: '¡Ventas Exportadas!',
                    html: `
                        <p><strong>${salesHistory.length}</strong> ventas descargadas</p>
                        <p>💰 Total Ventas: <strong>${totalVentas.toFixed(2)}</strong></p>
                        <p>📈 Ganancias: <strong>${totalGanancias.toFixed(2)}</strong></p>
                    `,
                    confirmButtonColor: '#E8C4F7',
                    timer: 4000
                });
            }, 500);
        }

        // Initialize
        init();