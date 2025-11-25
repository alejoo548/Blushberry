// Contador de caracteres para respuesta
function setupCharacterCounter() {
    const respuestaInput = document.getElementById('respuesta');
    const charCount = document.getElementById('char-count');
    
    if (respuestaInput && charCount) {
        respuestaInput.addEventListener('input', function() {
            charCount.textContent = this.value.length;
        });
    }
}

// Mostrar mensajes flash con SweetAlert
function showFlashMessages(messages) {
    if (!messages || messages.length === 0) return;
    
    messages.forEach(msg => {
        const relevantKeywords = ['respuesta', 'mensaje', 'error'];
        const isRelevant = relevantKeywords.some(keyword => 
            msg.message.toLowerCase().includes(keyword)
        );
        
        if (isRelevant) {
            let icon = 'info';
            let title = 'Información';
            
            if (msg.category === 'success') {
                icon = 'success';
                title = '¡Éxito!';
            } else if (msg.category === 'danger' || msg.category === 'error') {
                icon = 'error';
                title = 'Error';
            }
            
            Swal.fire({
                icon: icon,
                title: title,
                text: msg.message,
                confirmButtonColor: '#d8a48f'
            });
        }
    });
}

// Validación del formulario de respuesta
function setupReplyFormValidation() {
    const replyForm = document.getElementById('reply-form');
    if (!replyForm) return;
    
    replyForm.addEventListener('submit', function(e) {
        const respuesta = document.getElementById('respuesta').value.trim();

        if (!respuesta) {
            e.preventDefault();
            Swal.fire({
                icon: 'warning',
                title: 'Campo Vacío',
                text: 'Por favor escribe una respuesta.',
                confirmButtonColor: '#d8a48f'
            });
            return false;
        }

        if (respuesta.length > 2000) {
            e.preventDefault();
            Swal.fire({
                icon: 'error',
                title: 'Texto muy largo',
                text: 'La respuesta no puede exceder 2000 caracteres.',
                confirmButtonColor: '#d8a48f'
            });
            return false;
        }
    });
}

// Cerrar mensaje
function cerrarMensaje(mensajeId) {
    Swal.fire({
        title: '¿Cerrar este mensaje?',
        text: "El mensaje se marcará como resuelto",
        icon: 'question',
        showCancelButton: true,
        confirmButtonColor: '#d8a48f',
        cancelButtonColor: '#6c757d',
        confirmButtonText: 'Sí, cerrar',
        cancelButtonText: 'Cancelar'
    }).then((result) => {
        if (result.isConfirmed) {
            fetch(`/cerrar_mensaje/${mensajeId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    Swal.fire({
                        icon: 'success',
                        title: '¡Cerrado!',
                        text: 'El mensaje ha sido cerrado exitosamente.',
                        confirmButtonColor: '#d8a48f'
                    }).then(() => {
                        location.reload();
                    });
                } else {
                    Swal.fire({
                        icon: 'error',
                        title: 'Error',
                        text: data.message,
                        confirmButtonColor: '#d8a48f'
                    });
                }
            })
            .catch(error => {
                Swal.fire({
                    icon: 'error',
                    title: 'Error',
                    text: 'Ocurrió un error al cerrar el mensaje.',
                    confirmButtonColor: '#d8a48f'
                });
                console.error('Error:', error);
            });
        }
    });
}

// Inicializar todo cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    // Initialize Lucide icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
    
    // Setup character counter
    setupCharacterCounter();
    
    // Setup form validation
    setupReplyFormValidation();
    
    // Show flash messages if they exist
    if (window.flashMessages) {
        showFlashMessages(window.flashMessages);
    }
});
