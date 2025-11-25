// Validación del formulario de contenido
document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('form[action*="contenido"]');

    if (form) {
        form.addEventListener('submit', function (e) {
            const titulo = document.querySelector('input[name="titulo"]')?.value.trim() || '';
            const subtitulo = document.querySelector('input[name="subtitulo"]')?.value.trim() || '';
            const descripcion = document.querySelector('textarea[name="descripcion"]')?.value.trim() || '';

            const regexSeguro = /^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ'\s.,()\-!¿?&]+$/;

            let error = "";

            if (titulo && titulo.length > 500) {
                error = "Título muy largo (máx 500 caracteres).";
            } else if (subtitulo && subtitulo.length > 500) {
                error = "Subtítulo muy largo (máx 500 caracteres).";
            } else if (descripcion && descripcion.length > 1000) {
                error = "Descripción muy larga (máx 1000 caracteres).";
            } else if (titulo && !regexSeguro.test(titulo)) {
                error = "El título contiene caracteres inválidos.";
            } else if (subtitulo && !regexSeguro.test(subtitulo)) {
                error = "El subtítulo contiene caracteres inválidos.";
            } else if (descripcion && !regexSeguro.test(descripcion)) {
                error = "La descripción contiene caracteres inválidos.";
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
