let products = [];

async function initProducts() {
    const productGrid = document.getElementById('product-grid');
    const nuevasEntradasGrid = document.getElementById('nuevas-entradas-grid');
    const ofertasGrid = document.getElementById('ofertas-grid');
    
    try {
        const response = await fetch('/api/productos');
        const allProducts = await response.json();
        
        // Productos destacados (primeros 3 activos)
        if (productGrid) {
            const activeProducts = allProducts.filter(p => p.estado === 'active');
            products = activeProducts.slice(0, 3);
            products.forEach(product => {
                productGrid.appendChild(createProductCard(product, 'h-80'));
            });
        }
        
        // Nuevas entradas (últimos 4 productos añadidos recientemente - ordenados por ID DESC)
        if (nuevasEntradasGrid) {
            const activeProducts = allProducts.filter(p => p.estado === 'active');
            const nuevasEntradas = activeProducts.slice(0, 4);
            nuevasEntradas.forEach(product => {
                nuevasEntradasGrid.appendChild(createProductCard(product, 'h-72', true));
            });
        }
        
        // Ofertas (productos con descuento REAL desde la base de datos)
        if (ofertasGrid) {
            try {
                const ofertasResponse = await fetch('/api/productos/ofertas');
                const ofertas = await ofertasResponse.json();
                
                if (ofertas && ofertas.length > 0) {
                    ofertas.forEach(product => {
                        ofertasGrid.appendChild(createOfferCard(product));
                    });
                } else {
                    // Si no hay ofertas, mostrar mensaje
                    ofertasGrid.innerHTML = `
                        <div class="col-span-full text-center py-12">
                            <p class="text-gray-400 text-lg">No hay ofertas disponibles en este momento</p>
                            <p class="text-gray-500 text-sm mt-2">¡Vuelve pronto para ver nuestras promociones!</p>
                        </div>
                    `;
                }
            } catch (error) {
                console.error('Error cargando ofertas:', error);
            }
        }
        
    } catch (error) {
        console.error('Error cargando productos:', error);
        if (productGrid) loadFallbackProducts(productGrid);
    }
}

function createProductCard(product, heightClass = 'h-80', compact = false) {
    const card = document.createElement('div');
    card.className = `glass-card rounded-xl overflow-hidden shadow-lg cursor-pointer group reveal ${compact ? 'transform hover:scale-105' : ''}`;
    
    const imageUrl = product.imagen_url ? '/static/' + product.imagen_url : 'https://images.unsplash.com/photo-1620916566398-39f1143ab7be?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80';
    const nombreEscapado = product.nombre.replace(/'/g, "\\'");
    const descripcionCorta = product.descripcion ? (product.descripcion.length > 60 ? product.descripcion.substring(0, 60) + '...' : product.descripcion) : '';
    
    card.innerHTML = `
        <div class="relative overflow-hidden ${heightClass}">
            <img src="${imageUrl}" alt="${product.nombre}" class="w-full h-full object-cover transition duration-700 group-hover:scale-110">
            <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition duration-300"></div>
            ${product.stock < 10 && product.stock > 0 ? '<span class="absolute top-3 left-3 bg-red-500 text-white text-xs px-3 py-1 rounded-full font-semibold">Últimas unidades</span>' : ''}
            ${product.stock === 0 ? '<span class="absolute top-3 left-3 bg-gray-800 text-white text-xs px-3 py-1 rounded-full font-semibold">Agotado</span>' : ''}
            ${compact ? '<span class="absolute top-3 right-3 bg-pink-500 text-white text-xs px-3 py-1 rounded-full font-semibold">✨ Nuevo</span>' : ''}
            <button onclick="event.stopPropagation(); Cart.add({id: ${product.id}, nombre: '${nombreEscapado}', precio: ${product.precio}, imagen_url: '${product.imagen_url || ''}'})" 
                class="absolute bottom-4 left-1/2 transform -translate-x-1/2 translate-y-10 group-hover:translate-y-0 opacity-0 group-hover:opacity-100 bg-white text-black px-6 py-2 rounded-full text-sm font-bold shadow-lg transition duration-300 hover:bg-gray-100 whitespace-nowrap ${product.stock === 0 ? 'hidden' : ''}">
                Añadir al Carrito
            </button>
        </div>
        <div class="p-4 ${compact ? 'p-4' : 'p-6'} text-center">
            <span class="text-xs text-gray-500 uppercase tracking-wider">${product.categoria_nombre || 'Producto'}</span>
            <h3 class="${compact ? 'text-lg' : 'text-xl'} font-serif font-bold my-2 line-clamp-2">${product.nombre}</h3>
            ${!compact && descripcionCorta ? `<p class="text-sm text-gray-600 mb-3 line-clamp-2">${descripcionCorta}</p>` : ''}
            <div class="flex items-center justify-center gap-2">
                <span class="${compact ? 'text-lg' : 'text-xl'} font-bold text-gray-900">$${parseFloat(product.precio).toFixed(2)}</span>
            </div>
            ${product.nombre_negocio ? `<p class="text-xs text-gray-500 mt-2">Por ${product.nombre_negocio}</p>` : ''}
        </div>
    `;
    
    return card;
}

function createOfferCard(product) {
    const card = document.createElement('div');
    card.className = 'glass-card rounded-xl overflow-hidden shadow-lg cursor-pointer group reveal transform hover:scale-105';
    
    const imageUrl = product.imagen_url ? '/static/' + product.imagen_url : 'https://images.unsplash.com/photo-1620916566398-39f1143ab7be?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80';
    const nombreEscapado = product.nombre.replace(/'/g, "\\'");
    
    // Usar descuento REAL de la base de datos
    const descuentoPorcentaje = product.descuento_porcentaje || product.descuento || 0;
    const precioOriginal = parseFloat(product.precio);
    const precioConDescuento = product.precio_oferta ? parseFloat(product.precio_oferta) : precioOriginal * (1 - descuentoPorcentaje / 100);
    
    card.innerHTML = `
        <div class="relative overflow-hidden h-72">
            <img src="${imageUrl}" alt="${product.nombre}" class="w-full h-full object-cover transition duration-700 group-hover:scale-110">
            <div class="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition duration-300"></div>
            
            <!-- Badge de descuento -->
            <div class="absolute top-3 left-3 bg-gradient-to-r from-red-500 to-pink-500 text-white px-4 py-2 rounded-full font-bold shadow-lg">
                -${descuentoPorcentaje}%
            </div>
            
            ${product.stock < 10 && product.stock > 0 ? '<span class="absolute top-3 right-3 bg-yellow-500 text-white text-xs px-3 py-1 rounded-full font-semibold">¡Pocas unidades!</span>' : ''}
            ${product.stock === 0 ? '<span class="absolute top-3 right-3 bg-gray-800 text-white text-xs px-3 py-1 rounded-full font-semibold">Agotado</span>' : ''}
            
            <button onclick="event.stopPropagation(); Cart.add({id: ${product.id}, nombre: '${nombreEscapado}', precio: ${precioConDescuento.toFixed(2)}, imagen_url: '${product.imagen_url || ''}'})" 
                class="absolute bottom-4 left-1/2 transform -translate-x-1/2 translate-y-10 group-hover:translate-y-0 opacity-0 group-hover:opacity-100 bg-gradient-to-r from-pink-500 to-purple-500 text-white px-8 py-3 rounded-full text-sm font-bold shadow-lg transition duration-300 hover:opacity-90 whitespace-nowrap ${product.stock === 0 ? 'hidden' : ''}">
                🛒 Aprovechar Oferta
            </button>
        </div>
        <div class="p-5 text-center bg-gradient-to-b from-white to-pink-50">
            <span class="text-xs text-pink-600 uppercase tracking-wider font-semibold">${product.categoria_nombre || 'Oferta Especial'}</span>
            <h3 class="text-xl font-serif font-bold my-2 line-clamp-2">${product.nombre}</h3>
            
            <!-- Precios -->
            <div class="flex items-center justify-center gap-3 mb-2">
                <span class="text-2xl font-bold text-pink-600">$${precioConDescuento.toFixed(2)}</span>
                <span class="text-lg text-gray-400 line-through">$${precioOriginal.toFixed(2)}</span>
            </div>
            
            <div class="inline-block px-3 py-1 bg-pink-100 text-pink-700 rounded-full text-xs font-semibold">
                Ahorras $${(precioOriginal - precioConDescuento).toFixed(2)}
            </div>
            
            ${product.nombre_negocio ? `<p class="text-xs text-gray-500 mt-3">Por ${product.nombre_negocio}</p>` : ''}
        </div>
    `;
    
    return card;
}

function loadFallbackProducts(container) {
    const fallbackProducts = [
        {
            id: 1,
            nombre: 'Serum Luminoso',
            descripcion: 'Ilumina y revitaliza tu piel',
            precio: 45.00,
            categoria_nombre: 'Serums',
            imagen_url: '',
            stock: 15
        },
        {
            id: 2,
            nombre: 'Crema Hidratante',
            descripcion: 'Hidratación profunda 24h',
            precio: 38.00,
            categoria_nombre: 'Cremas',
            imagen_url: '',
            stock: 20
        },
        {
            id: 3,
            nombre: 'Mascarilla Detox',
            descripcion: 'Purifica y renueva',
            precio: 32.00,
            categoria_nombre: 'Mascarillas',
            imagen_url: '',
            stock: 8
        }
    ];
    
    fallbackProducts.forEach(product => {
        container.appendChild(createProductCard(product));
    });
}

document.addEventListener('DOMContentLoaded', initProducts);
