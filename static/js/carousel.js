// Inicializar Dropify
$(document).ready(function () {
    $('#slide-image').dropify({
        messages: {
            'default': 'Arrastra una imagen aquí o haz clic',
            'replace': 'Arrastra o haz clic para reemplazar',
            'remove': 'Remover',
            'error': 'Error: Verifica los requisitos del archivo.'
        },
        error: {
            'fileExtension': 'Extensión no permitida (solo JPG, JPEG, PNG, GIF).',
            'fileSize': 'Archivo muy grande (máx 5MB).'
        }
    });
});

// Validación del formulario
document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('.carousel-form');

    if (form) {
        form.addEventListener('submit', function (e) {
            const titulo = document.getElementById('titulo').value.trim();
            const subtitulo = document.getElementById('subtitulo').value.trim();
            const regexSeguro = /^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ'\s.,()\-!]+$/;

            let error = "";

            if (!titulo || !subtitulo) {
                error = "Todos los campos son requeridos.";
            } else if (titulo.length > 100) {
                error = "Título muy largo (máx 100 caracteres).";
            } else if (subtitulo.length > 200) {
                error = "Subtítulo muy largo (máx 200 caracteres).";
            } else if (!regexSeguro.test(titulo)) {
                error = "El título contiene caracteres inválidos.";
            } else if (!regexSeguro.test(subtitulo)) {
                error = "El subtítulo contiene caracteres inválidos.";
            }

            if (error) {
                e.preventDefault();
                Swal.fire({
                    icon: 'error',
                    title: 'Error de Validación',
                    text: error,
                    confirmButtonText: 'Aceptar'
                });
            }
        });
    }
});

// Confirmar eliminación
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
            window.location.href = `/carousel/delete/${id}`;
        }
    });
}
