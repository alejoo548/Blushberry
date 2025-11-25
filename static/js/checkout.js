// Checkout con PayPal para Blushberry
// Carga los productos del carrito desde localStorage y maneja el pago

document.addEventListener('DOMContentLoaded', function() {
    loadCheckoutItems();
});

function loadCheckoutItems() {
    // Cargar carrito desde localStorage
    const savedCart = localStorage.getItem('blushberry_cart');
    let cart = [];
    
    if (savedCart) {
        try {
            cart = JSON.parse(savedCart);
        } catch (e) {
            console.error('Error parsing cart:', e);
            cart = [];
        }
    }
    
    const checkoutItemsContainer = document.getElementById('checkout-items');
    const subtotalElement = document.getElementById('checkout-subtotal');
    const totalElement = document.getElementById('checkout-total');
    
    if (!cart || cart.length === 0) {
        checkoutItemsContainer.innerHTML = `
            <div class="text-center text-gray-400 py-8">
                <p>Tu carrito está vacío</p>
                <a href="/coleccion" class="text-pink-300 hover:text-white underline mt-4 inline-block">
                    Ir a comprar
                </a>
            </div>
        `;
        return;
    }
    
    // Cargar productos con descuentos desde el servidor
    fetch('/api/productos')
        .then(response => response.json())
        .then(allProducts => {
            const productMap = {};
            allProducts.forEach(p => {
                productMap[p.id] = p;
            });
            
            let subtotal = 0;
            let itemsHTML = '';
            
            for (const item of cart) {
                const productInfo = productMap[item.id];
                let precioFinal = item.precio;
                let tieneDescuento = false;
                let descuentoPorcentaje = 0;
                let precioOriginal = item.precio;
                
                // Verificar si el producto tiene descuento activo
                if (productInfo && productInfo.descuento > 0) {
                    const ahora = new Date();
                    const fechaInicio = productInfo.fecha_inicio_oferta ? new Date(productInfo.fecha_inicio_oferta) : null;
                    const fechaFin = productInfo.fecha_fin_oferta ? new Date(productInfo.fecha_fin_oferta) : null;
                    
                    const ofertaActiva = (!fechaInicio || fechaInicio <= ahora) && (!fechaFin || fechaFin >= ahora);
                    
                    if (ofertaActiva) {
                        tieneDescuento = true;
                        descuentoPorcentaje = productInfo.descuento;
                        precioOriginal = parseFloat(productInfo.precio);
                        precioFinal = precioOriginal * (1 - descuentoPorcentaje / 100);
                    }
                }
                
                const itemTotal = precioFinal * item.quantity;
                subtotal += itemTotal;
                
                const imagePath = item.imagen_url ? `/static/${item.imagen_url}` : 'https://via.placeholder.com/100';
                
                itemsHTML += `
                    <div class="flex items-center gap-4 p-4 bg-white/5 rounded-lg">
                        <img src="${imagePath}" alt="${item.nombre}" 
                             class="w-20 h-20 object-cover rounded-lg">
                        <div class="flex-1">
                            <h3 class="font-semibold">${item.nombre}</h3>
                            <p class="text-sm text-gray-400">Cantidad: ${item.quantity}</p>
                            ${tieneDescuento ? `<span class="text-xs bg-red-500/20 text-red-300 px-2 py-1 rounded-full mt-1 inline-block">-${descuentoPorcentaje}% OFF</span>` : ''}
                        </div>
                        <div class="text-right">
                            <p class="font-semibold text-pink-300">$${itemTotal.toFixed(2)}</p>
                            ${tieneDescuento ? `
                                <p class="text-xs text-gray-500 line-through">$${(precioOriginal * item.quantity).toFixed(2)}</p>
                                <p class="text-xs text-green-400">$${precioFinal.toFixed(2)} c/u</p>
                            ` : `
                                <p class="text-sm text-gray-400">$${precioFinal.toFixed(2)} c/u</p>
                            `}
                        </div>
                    </div>
                `;
            }
            
            checkoutItemsContainer.innerHTML = itemsHTML;
            subtotalElement.textContent = `$${subtotal.toFixed(2)}`;
            totalElement.textContent = `$${subtotal.toFixed(2)}`;
        })
        .catch(error => {
            console.error('Error cargando productos:', error);
            // Fallback sin descuentos
            let subtotal = 0;
            let itemsHTML = '';
            
            for (const item of cart) {
                const itemTotal = item.precio * item.quantity;
                subtotal += itemTotal;
                
                const imagePath = item.imagen_url ? `/static/${item.imagen_url}` : 'https://via.placeholder.com/100';
                
                itemsHTML += `
                    <div class="flex items-center gap-4 p-4 bg-white/5 rounded-lg">
                        <img src="${imagePath}" alt="${item.nombre}" 
                             class="w-20 h-20 object-cover rounded-lg">
                        <div class="flex-1">
                            <h3 class="font-semibold">${item.nombre}</h3>
                            <p class="text-sm text-gray-400">Cantidad: ${item.quantity}</p>
                        </div>
                        <div class="text-right">
                            <p class="font-semibold">$${itemTotal.toFixed(2)}</p>
                            <p class="text-sm text-gray-400">$${item.precio.toFixed(2)} c/u</p>
                        </div>
                    </div>
                `;
            }
            
            checkoutItemsContainer.innerHTML = itemsHTML;
            subtotalElement.textContent = `$${subtotal.toFixed(2)}`;
            totalElement.textContent = `$${subtotal.toFixed(2)}`;
        });
}

// Función para verificar si el pago fue exitoso
function checkPaymentSuccess() {
    const paymentData = localStorage.getItem('paypal_payment_success');
    
    if (paymentData) {
        try {
            const data = JSON.parse(paymentData);
            console.log('Pago exitoso detectado:', data);
            
            // Limpiar el flag
            localStorage.removeItem('paypal_payment_success');
            
            // Limpiar carrito
            localStorage.removeItem('blushberry_cart');
            
            // Mostrar éxito y redirigir
            Swal.fire({
                icon: 'success',
                title: '¡Pago Exitoso!',
                text: 'Tu pedido ha sido procesado correctamente',
                confirmButtonColor: '#d8a48f',
                allowOutsideClick: false,
                timer: 2000,
                timerProgressBar: true
            }).then(() => {
                window.location.href = `/order-confirmation/${data.paypalOrderId}`;
            });
            
            return true;
        } catch (e) {
            console.error('Error parseando datos de pago:', e);
        }
    }
    return false;
}

// Verificar al cargar la página
document.addEventListener('DOMContentLoaded', function() {
    checkPaymentSuccess();
});

// Verificar periódicamente mientras el popup está abierto
let paymentCheckInterval = null;

// Escuchar mensajes del popup de PayPal (backup)
window.addEventListener('message', function(event) {
    console.log('Mensaje recibido:', event.data);
    
    // Verificar que el mensaje viene de nuestro dominio
    if (event.origin !== window.location.origin) {
        console.log('Mensaje de origen diferente, ignorando');
        return;
    }
    
    if (event.data.type === 'PAYPAL_SUCCESS') {
        console.log('PostMessage de éxito recibido');
        
        // Limpiar carrito
        localStorage.removeItem('blushberry_cart');
        
        Swal.fire({
            icon: 'success',
            title: '¡Pago Exitoso!',
            text: 'Tu pedido ha sido procesado correctamente',
            confirmButtonColor: '#d8a48f',
            allowOutsideClick: false,
            timer: 2000,
            timerProgressBar: true
        }).then(() => {
            window.location.href = `/order-confirmation/${event.data.paypalOrderId}`;
        });
    } else if (event.data.type === 'PAYPAL_ERROR') {
        console.log('PostMessage de error recibido');
        
        Swal.fire({
            icon: 'error',
            title: 'Error en el Pago',
            text: event.data.error || 'Hubo un problema procesando tu pago',
            confirmButtonColor: '#d8a48f'
        });
    }
});

async function handlePayPalCheckout() {
    try {
        // Cargar carrito desde localStorage
        const savedCart = localStorage.getItem('blushberry_cart');
        let cart = [];
        
        if (savedCart) {
            try {
                cart = JSON.parse(savedCart);
            } catch (e) {
                console.error('Error parsing cart:', e);
            }
        }
        
        if (!cart || cart.length === 0) {
            Swal.fire({
                icon: 'warning',
                title: 'Carrito Vacío',
                text: 'Tu carrito está vacío. Agrega productos antes de continuar.',
                confirmButtonColor: '#d8a48f'
            });
            return;
        }
        
        // Convertir carrito a formato que espera el backend
        const carritoParaBackend = {};
        cart.forEach(item => {
            carritoParaBackend[item.id] = item.quantity;
        });
        
        // Mostrar loading
        Swal.fire({
            title: 'Procesando...',
            text: 'Creando orden de PayPal',
            allowOutsideClick: false,
            didOpen: () => {
                Swal.showLoading();
            }
        });
        
        // Crear orden en el backend
        const response = await fetch('/create-paypal-order', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ carrito: carritoParaBackend })
        });
        
        const data = await response.json();
        
        if (data.success && data.approval_url) {
            // Abrir PayPal en ventana popup
            const paypalWindow = window.open(
                data.approval_url,
                'PayPal',
                'width=500,height=700,scrollbars=yes,resizable=yes'
            );
            
            // Cerrar el loading
            Swal.close();
            
            // Verificar si el popup se abrió correctamente
            if (!paypalWindow || paypalWindow.closed) {
                Swal.fire({
                    icon: 'warning',
                    title: 'Popup Bloqueado',
                    html: `
                        <p>Tu navegador bloqueó el popup de PayPal.</p>
                        <p class="mt-4">Por favor permite popups y <a href="${data.approval_url}" target="_blank" class="text-blue-500 underline">haz clic aquí</a> para continuar.</p>
                    `,
                    confirmButtonColor: '#d8a48f'
                });
                return;
            }
            
            // Mostrar mensaje de espera
            Swal.fire({
                title: 'Completa tu pago en PayPal',
                html: `
                    <p>Se abrió una ventana de PayPal. Completa tu pago allí.</p>
                    <p class="text-sm text-gray-500 mt-4">Si no ves la ventana, <a href="${data.approval_url}" target="_blank" class="text-blue-500 underline">haz clic aquí</a></p>
                `,
                icon: 'info',
                showConfirmButton: false,
                allowOutsideClick: false
            });
            
            // Iniciar verificación periódica de localStorage
            paymentCheckInterval = setInterval(() => {
                if (checkPaymentSuccess()) {
                    clearInterval(paymentCheckInterval);
                }
            }, 1000);
            
        } else {
            throw new Error(data.message || 'Error creando orden de PayPal');
        }
        
    } catch (error) {
        console.error('Error en checkout:', error);
        Swal.fire({
            icon: 'error',
            title: 'Error',
            text: error.message || 'Hubo un error procesando tu pago. Intenta nuevamente.',
            confirmButtonColor: '#d8a48f'
        });
    }
}
