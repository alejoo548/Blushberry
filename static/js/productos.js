// Confirmación de eliminación de productos
function confirmDelete(id) {
    Swal.fire({
        title: '¿Estás seguro?',
        text: "Esta acción no se puede deshacer",
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#ef4444',
        cancelButtonColor: '#6b7280',
        confirmButtonText: 'Sí, eliminar',
        cancelButtonText: 'Cancelar'
    }).then((result) => {
        if (result.isConfirmed) {
            window.location.href = `/productos/eliminar/${id}`;
        }
    });
}

// Mostrar mensaje de alerta
function showProductMessage(iconType, message) {
    if (message) {
        Swal.fire({
            icon: iconType,
            title: iconType.charAt(0).toUpperCase() + iconType.slice(1),
            text: message,
            confirmButtonText: 'Aceptar'
        });
    }
}

// Validación de caracteres en tiempo real
function setupCharacterValidation() {
    const regex = /^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ\s.,()'\-!]*$/;

    function validateInput(e) {
        if (!regex.test(e.target.value)) {
            e.target.value = e.target.value.slice(0, -1);
            showWarning('Solo se permiten letras, números y caracteres básicos');
        }
    }

    const productName = document.getElementById('product-name');
    const productDesc = document.getElementById('product-description');

    if (productName) productName.addEventListener('input', validateInput);
    if (productDesc) productDesc.addEventListener('input', validateInput);
}

function showWarning(message) {
    Swal.fire({
        toast: true,
        position: 'top-end',
        icon: 'warning',
        title: message,
        showConfirmButton: false,
        timer: 2000
    });
}

// Validación del formulario antes de enviar
function setupFormValidation() {
    const form = document.querySelector('.product-form');
    if (!form) return;

    form.addEventListener('submit', function(e) {
        const precio = document.getElementById('precio').value;
        const stock = document.getElementById('stock').value;

        if (!precio || parseFloat(precio.replace(/,/g, '')) <= 0) {
            e.preventDefault();
            Swal.fire({
                icon: 'error',
                title: 'Error',
                text: 'El precio debe ser mayor a 0',
            });
            return false;
        }

        if (!stock || parseInt(stock) < 0) {
            e.preventDefault();
            Swal.fire({
                icon: 'error',
                title: 'Error',
                text: 'El stock no puede ser negativo',
            });
            return false;
        }
    });
}

// Inicializar todo cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    // Initialize Dropify
    if (typeof $ !== 'undefined' && $.fn.dropify) {
        $('.dropify').dropify();
    }

    // Initialize Lucide icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }

    // Máscaras de entrada
    if (typeof Cleave !== 'undefined') {
        new Cleave('#precio', {
            numeral: true,
            numeralDecimalMark: '.',
            delimiter: ',',
            numeralDecimalScale: 2,
            numeralPositiveOnly: true,
            rawValueTrimPrefix: true
        });

        new Cleave('#stock', {
            numeral: true,
            numeralDecimalScale: 0,
            numeralPositiveOnly: true,
            delimiter: ''
        });
    }

    // Setup validations
    setupCharacterValidation();
    setupFormValidation();

    // Mostrar mensaje si existe (se pasa desde el HTML)
    if (window.productMessage) {
        showProductMessage(window.productMessage.type, window.productMessage.text);
    }
});
