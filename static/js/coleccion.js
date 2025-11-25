function toggleUserMenu() {
    const menu = document.getElementById('user-menu');
    menu.classList.toggle('hidden');
}

// Cerrar menú al hacer clic fuera
document.addEventListener('click', function(event) {
    const menu = document.getElementById('user-menu');
    const button = event.target.closest('button');
    if (!button && menu && !menu.contains(event.target)) {
        menu.classList.add('hidden');
    }
});

// Cargar productos
let allProducts = [];
let productsLoaded = false;

async function loadProducts() {
    const loadingEl = document.getElementById('loading-products');
    const gridEl = document.getElementById('products-grid');
    
    try {
        const response = await fetch('/api/productos');
        allProducts = await response.json();
        productsLoaded = true;
        
        // Ocultar loading
        if (loadingEl) loadingEl.classList.add('hidden');
        if (gridEl) gridEl.classList.remove('hidden');
        
        displayProducts(allProducts);
    } catch (error) {
        console.error('Error cargando productos:', error);
        if (loadingEl) {
            loadingEl.innerHTML = '<p class="text-red-400">Error al cargar productos. Por favor, recarga la página.</p>';
        }
    }
}

function displayProducts(products) {
    const grid = document.getElementById('products-grid');
    const noResults = document.getElementById('no-results');
    const productCount = document.getElementById('product-count');

    productCount.textContent = products.length;

    if (products.length === 0) {
        grid.innerHTML = '';
        noResults.classList.remove('hidden');
        return;
    }

    noResults.classList.add('hidden');
    
    grid.innerHTML = products.map(product => `
        <div class="glass-card rounded-2xl overflow-hidden reveal cursor-pointer group" onclick="openProductModal(${product.id})">
            <div class="h-64 overflow-hidden bg-gray-200 relative">
                <img src="${product.imagen_url ? '/static/' + product.imagen_url : 'https://via.placeholder.com/400x400?text=Producto'}" 
                    alt="${product.nombre}" 
                    class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500">
                <div class="absolute inset-0 bg-black/0 group-hover:bg-black/10 transition-all duration-300"></div>
                <div class="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                    <span class="bg-white text-black px-6 py-2 rounded-full font-bold text-sm shadow-lg">Ver Detalles</span>
                </div>
            </div>
            <div class="p-6">
                <p class="text-xs uppercase tracking-wider text-gray-500 mb-2">${product.marca_nombre || 'Blushberry'}</p>
                <h3 class="text-xl font-serif mb-2 text-gray-900">${product.nombre}</h3>
                <p class="text-xs text-gray-500 mb-2 uppercase tracking-wide">
                    Vendido por: <span class="text-pink-600 font-medium">${product.nombre_negocio || 'Blushberry'}</span>
                </p>
                <p class="text-sm text-gray-600 mb-4 line-clamp-2">${product.descripcion || ''}</p>
                <div class="flex justify-between items-center">
                    <span class="text-2xl font-bold text-gray-900">$${parseFloat(product.precio).toFixed(2)}</span>
                    <button onclick="event.stopPropagation(); quickAddToCart(${product.id})" class="px-4 py-2 bg-black text-white rounded-full text-sm hover:bg-gray-800 transition">
                        Agregar
                    </button>
                </div>
            </div>
        </div>
    `).join('');

    // Reactivar animaciones reveal
    observeElements();
}

function applyFilters() {
    let filtered = [...allProducts];

    // Filtro de búsqueda
    const searchTerm = document.getElementById('search-input').value.toLowerCase();
    if (searchTerm) {
        filtered = filtered.filter(p => 
            p.nombre.toLowerCase().includes(searchTerm) ||
            (p.descripcion && p.descripcion.toLowerCase().includes(searchTerm))
        );
    }

    // Filtro de categorías
    const checkedCategories = Array.from(document.querySelectorAll('.category-filter:checked'))
        .map(cb => cb.value);
    
    if (!checkedCategories.includes('all')) {
        filtered = filtered.filter(p => checkedCategories.includes(String(p.categoria_id)));
    }

    // Filtro de precio
    const minPrice = parseFloat(document.getElementById('price-min').value) || 0;
    const maxPrice = parseFloat(document.getElementById('price-max').value) || Infinity;
    filtered = filtered.filter(p => p.precio >= minPrice && p.precio <= maxPrice);

    // Ordenamiento
    const sortBy = document.getElementById('sort-select').value;
    switch(sortBy) {
        case 'price-asc':
            filtered.sort((a, b) => a.precio - b.precio);
            break;
        case 'price-desc':
            filtered.sort((a, b) => b.precio - a.precio);
            break;
        case 'name':
            filtered.sort((a, b) => a.nombre.localeCompare(b.nombre));
            break;
        case 'newest':
        default:
            filtered.sort((a, b) => b.id - a.id);
    }

    displayProducts(filtered);
}

function clearFilters() {
    document.getElementById('search-input').value = '';
    document.getElementById('price-min').value = '';
    document.getElementById('price-max').value = '';
    document.getElementById('sort-select').value = 'newest';
    document.querySelectorAll('.category-filter').forEach(cb => {
        cb.checked = cb.value === 'all';
    });
    applyFilters();
}

function observeElements() {
    const reveals = document.querySelectorAll('.reveal');
    reveals.forEach(el => {
        if (el.getBoundingClientRect().top < window.innerHeight - 150) {
            el.classList.add('active');
        }
    });
}

// Modal de producto
let currentProduct = null;

function openProductModal(productId) {
    currentProduct = allProducts.find(p => p.id === productId);
    if (!currentProduct) return;

    // Llenar datos del modal
    document.getElementById('modal-product-image').src = currentProduct.imagen_url ? '/static/' + currentProduct.imagen_url : 'https://via.placeholder.com/600x600?text=Producto';
    document.getElementById('modal-product-image').alt = currentProduct.nombre;
    document.getElementById('modal-product-brand').textContent = currentProduct.marca_nombre || 'Blushberry';
    document.getElementById('modal-product-name').textContent = currentProduct.nombre;
    document.getElementById('modal-product-category').textContent = currentProduct.categoria_nombre || '';
    document.getElementById('modal-product-seller').textContent = currentProduct.nombre_negocio ? `Vendido por: ${currentProduct.nombre_negocio}` : 'Vendido por: Blushberry';
    document.getElementById('modal-product-description').textContent = currentProduct.descripcion || 'Producto de alta calidad para tu cuidado personal.';
    document.getElementById('modal-product-price').textContent = '$' + parseFloat(currentProduct.precio).toFixed(2);
    
    // Stock
    const stock = currentProduct.stock || 0;
    const stockElement = document.getElementById('modal-product-stock');
    if (stock > 10) {
        stockElement.innerHTML = '<span class="text-green-600">✓ En stock</span>';
    } else if (stock > 0) {
        stockElement.innerHTML = `<span class="text-orange-600">⚠ Solo quedan ${stock} unidades</span>`;
    } else {
        stockElement.innerHTML = '<span class="text-red-600">✗ Agotado</span>';
    }

    // Resetear cantidad
    document.getElementById('product-quantity').value = 1;
    document.getElementById('product-quantity').max = stock;

    // Mostrar modal con animación
    const modal = document.getElementById('product-modal');
    const modalContent = document.getElementById('product-modal-content');
    modal.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
    
    setTimeout(() => {
        modalContent.style.transform = 'scale(1)';
        modalContent.style.opacity = '1';
    }, 10);
}

function closeProductModal(event) {
    if (event && event.target.id !== 'product-modal') return;
    
    const modal = document.getElementById('product-modal');
    const modalContent = document.getElementById('product-modal-content');
    
    modalContent.style.transform = 'scale(0.95)';
    modalContent.style.opacity = '0';
    
    setTimeout(() => {
        modal.classList.add('hidden');
        document.body.style.overflow = 'auto';
        currentProduct = null;
    }, 300);
}

function increaseQuantity() {
    const input = document.getElementById('product-quantity');
    const max = parseInt(input.max) || 999;
    const current = parseInt(input.value) || 1;
    if (current < max) {
        input.value = current + 1;
    }
}

function decreaseQuantity() {
    const input = document.getElementById('product-quantity');
    const current = parseInt(input.value) || 1;
    if (current > 1) {
        input.value = current - 1;
    }
}

function addToCartFromModal() {
    if (!currentProduct) return;
    
    const quantity = parseInt(document.getElementById('product-quantity').value) || 1;
    
    Cart.add({
        id: currentProduct.id,
        nombre: currentProduct.nombre,
        precio: currentProduct.precio,
        imagen_url: currentProduct.imagen_url
    }, quantity);
    
    closeProductModal();
}

function buyNow() {
    if (!currentProduct) return;
    
    const quantity = parseInt(document.getElementById('product-quantity').value) || 1;
    
    Cart.add({
        id: currentProduct.id,
        nombre: currentProduct.nombre,
        precio: currentProduct.precio,
        imagen_url: currentProduct.imagen_url
    }, quantity);
    
    window.location.href = '/checkout';
}

function quickAddToCart(productId) {
    const product = allProducts.find(p => p.id === productId);
    if (!product) return;
    
    Cart.add({
        id: product.id,
        nombre: product.nombre,
        precio: product.precio,
        imagen_url: product.imagen_url
    });
}

// Event listeners
document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('search-input');
    const sortSelect = document.getElementById('sort-select');
    
    if (searchInput) searchInput.addEventListener('input', applyFilters);
    if (sortSelect) sortSelect.addEventListener('change', applyFilters);
    
    document.querySelectorAll('.category-filter').forEach(cb => {
        cb.addEventListener('change', applyFilters);
    });

    // Cerrar modal con ESC
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeProductModal({ target: { id: 'product-modal' } });
        }
    });

    // Cargar productos al iniciar
    loadProducts();
});
