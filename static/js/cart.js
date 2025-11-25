/**
 * Lógica del carrito de compras con persistencia en localStorage
 */

const Cart = {
    items: [],
    
    // Inicializar carrito
    init() {
        // Solo cargar carrito si el usuario está logueado
        if (this.isUserLoggedIn()) {
            const savedCart = localStorage.getItem('blushberry_cart');
            if (savedCart) {
                try {
                    this.items = JSON.parse(savedCart);
                } catch (e) {
                    console.error('Error parsing cart data', e);
                    this.items = [];
                }
            }
        } else {
            // Si no está logueado, limpiar cualquier carrito guardado
            this.items = [];
            localStorage.removeItem('blushberry_cart');
        }
        this.updateUI();
    },

    // Guardar en localStorage
    save() {
        if (this.isUserLoggedIn()) {
            localStorage.setItem('blushberry_cart', JSON.stringify(this.items));
        }
        this.updateUI();
    },

    // Verificar si el usuario está logueado
    isUserLoggedIn() {
        // Verificar si existe el elemento que indica sesión activa
        const userElement = document.querySelector('[data-logged-in="true"]');
        return userElement !== null;
    },

    // Añadir producto
    add(product, quantity = 1) {
        // Verificar si el usuario está logueado
        if (!this.isUserLoggedIn()) {
            // Abrir modal de login
            if (typeof openModal === 'function') {
                openModal('login');
            }
            if (typeof Swal !== 'undefined') {
                Swal.fire({
                    icon: 'info',
                    title: 'Inicia sesión',
                    text: 'Debes iniciar sesión para agregar productos al carrito',
                    showConfirmButton: false,
                    timer: 2000,
                    toast: true,
                    position: 'top-end'
                });
            }
            return;
        }

        const existingItem = this.items.find(item => item.id === product.id);
        
        if (existingItem) {
            existingItem.quantity += quantity;
        } else {
            this.items.push({
                id: product.id,
                nombre: product.nombre,
                precio: parseFloat(product.precio),
                imagen_url: product.imagen_url,
                quantity: quantity
            });
        }
        
        this.save();
        
        // Notificación
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                icon: 'success',
                title: '¡Agregado al carrito!',
                text: `${quantity} x ${product.nombre}`,
                showConfirmButton: false,
                timer: 1500,
                toast: true,
                position: 'top-end',
                background: 'rgba(255, 255, 255, 0.9)',
                color: '#000'
            });
        }
    },

    // Eliminar producto
    remove(index) {
        this.items.splice(index, 1);
        this.save();
    },

    // Limpiar carrito
    clear() {
        this.items = [];
        this.save();
    },

    // Obtener total
    getTotal() {
        return this.items.reduce((total, item) => total + (item.precio * item.quantity), 0);
    },

    // Actualizar UI (contador y drawer)
    updateUI() {
        // Actualizar contador
        const countEl = document.getElementById('cart-count');
        if (countEl) {
            const totalItems = this.items.reduce((sum, item) => sum + item.quantity, 0);
            countEl.innerText = totalItems;
            countEl.style.opacity = totalItems > 0 ? 1 : 0;
        }

        // Actualizar lista en drawer si existe
        const container = document.getElementById('cart-items');
        const totalEl = document.getElementById('cart-total');
        
        if (container && totalEl) {
            if (this.items.length === 0) {
                container.innerHTML = '<div class="text-center text-gray-400 mt-10">Tu bolsa está vacía.</div>';
            } else {
                container.innerHTML = this.items.map((item, index) => `
                    <div class="flex items-center justify-between mb-4 p-2 hover:bg-gray-50 rounded transition">
                        <div class="flex items-center">
                            <img src="${item.imagen_url ? '/static/' + item.imagen_url : 'https://via.placeholder.com/100'}" class="w-12 h-12 object-cover rounded mr-4">
                            <div>
                                <h4 class="text-sm font-bold text-gray-800">${item.nombre}</h4>
                                <span class="text-xs text-gray-500">${item.quantity} x $${item.precio.toFixed(2)}</span>
                            </div>
                        </div>
                        <button onclick="Cart.remove(${index})" class="text-red-400 hover:text-red-600 text-sm p-1">
                            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
                        </button>
                    </div>
                `).join('');
            }
            totalEl.innerText = '$' + this.getTotal().toFixed(2);
        }
    }
};

// Inicializar al cargar
document.addEventListener('DOMContentLoaded', () => {
    Cart.init();
});

// Exponer globalmente para onclicks
window.Cart = Cart;

// Función global para toggle del carrito (usada en nav)
window.toggleCart = function() {
    // Verificar si el usuario está logueado
    const userElement = document.querySelector('[data-logged-in="true"]');
    if (!userElement) {
        // Abrir modal de login si no está logueado
        if (typeof openModal === 'function') {
            openModal('login');
        }
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                icon: 'info',
                title: 'Inicia sesión',
                text: 'Debes iniciar sesión para ver tu carrito',
                showConfirmButton: false,
                timer: 2000,
                toast: true,
                position: 'top-end'
            });
        }
        return;
    }

    const drawer = document.getElementById('cart-drawer');
    const overlay = document.getElementById('overlay');
    if (drawer && overlay) {
        if (drawer.classList.contains('translate-x-full')) {
            drawer.classList.remove('translate-x-full');
            overlay.classList.remove('hidden');
        } else {
            drawer.classList.add('translate-x-full');
            overlay.classList.add('hidden');
        }
    }
};

// Función para ir a checkout con validación
window.goToCheckout = function() {
    // Verificar que haya productos en el carrito
    if (!Cart.items || Cart.items.length === 0) {
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                icon: 'warning',
                title: 'Carrito vacío',
                text: 'No tienes productos en tu carrito',
                confirmButtonText: 'Ir a comprar',
                confirmButtonColor: '#d8a48f'
            }).then(() => {
                // Cerrar el drawer
                const drawer = document.getElementById('cart-drawer');
                const overlay = document.getElementById('overlay');
                if (drawer && overlay) {
                    drawer.classList.add('translate-x-full');
                    overlay.classList.add('hidden');
                }
                // Redirigir al catálogo
                window.location.href = '/coleccion';
            });
        } else {
            alert('No tienes productos en tu carrito');
        }
        return;
    }

    // Si hay productos, ir a checkout
    window.location.href = '/checkout';
};
