function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.content : '';
}

function handleLogin(event) {
    event.preventDefault();

    const form = document.getElementById('login-form');
    const username = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value.trim();

    if (!username || !password) {
        Swal.fire({
            icon: 'warning',
            title: 'Campos Vacíos',
            text: 'Por favor ingresa tu usuario y contraseña.',
            confirmButtonColor: '#d8a48f'
        });
        return;
    }

    const formData = new FormData(form);
    const csrfToken = getCsrfToken();
    if (csrfToken) {
        formData.append('csrf_token', csrfToken);
    }

    fetch('/login', {
        method: 'POST',
        body: formData
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                Swal.fire({
                    icon: 'success',
                    title: '¡Bienvenida!',
                    text: data.message,
                    confirmButtonColor: '#d8a48f',
                    timer: 2000,
                    showConfirmButton: false
                }).then(() => {
                    if (data.redirect) {
                        window.location.href = data.redirect;
                    } else {
                        window.location.reload();
                    }
                });
            } else {
                Swal.fire({
                    icon: data.icon || 'error',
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
                text: 'Ocurrió un error al procesar tu solicitud.',
                confirmButtonColor: '#d8a48f'
            });
            console.error('Error:', error);
        });
}

function handleRegister(event) {
    event.preventDefault();

    const form = document.getElementById('register-form');
    const name = document.getElementById('cf-name').value.trim();
    const lastname = document.getElementById('cf-lastname').value.trim();
    const username = document.getElementById('cf-username').value.trim();
    const email = document.getElementById('cf-email').value.trim();
    const password = document.getElementById('cf-password').value.trim();
    const confirmPassword = document.getElementById('cf-confirm-password').value.trim();
    const birthdate = document.getElementById('cf-birthdate-register').value;

    const regexText = /^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ'\s.,'!()\-]+$/;
    const dateFormat = /^\d{4}-\d{2}-\d{2}$/;
    const numericFormat = /^\d+$/;
    let error = "";

    const illegalTypes = ["date", "number", "file"];
    ["cf-name", "cf-lastname", "cf-username", "cf-email"].forEach(id => {
        const el = document.getElementById(id);
        if (illegalTypes.includes(el.type)) {
            error = "Entrada inválida detectada: tipo de campo manipulado.";
        }
    });

    if (!birthdate) {
        error = "La fecha de nacimiento es requerida.";
    } else {
        const parts = birthdate.split('/');
        const birth = new Date(parts[2], parts[0] - 1, parts[1]);
        const now = new Date();
        const age = now.getFullYear() - birth.getFullYear() -
            ((now.getMonth() < birth.getMonth() ||
                (now.getMonth() === birth.getMonth() && now.getDate() < birth.getDate())) ? 1 : 0);

        if (birth > now) {
            error = "La fecha de nacimiento no puede estar en el futuro.";
        } else if (age < 13) {
            error = "Debes tener al menos 13 años.";
        } else if (age > 120) {
            error = "Fecha de nacimiento inválida.";
        }
    }

    if (numericFormat.test(name) || dateFormat.test(name)) {
        error = "Caracteres inválidos en Nombre.";
    }
    if (numericFormat.test(lastname) || dateFormat.test(lastname)) {
        error = "Caracteres inválidos en Apellido.";
    }
    if (numericFormat.test(username) || dateFormat.test(username)) {
        error = "Caracteres inválidos en Usuario.";
    }

    if (Array.from(document.querySelectorAll("input"))
        .some(input => input.type === "file")) {
        error = "Carga de archivos detectada. No permitido.";
    }

    if (!error && (name.length > 50 || lastname.length > 50 ||
        username.length > 25 || email.length > 100)) {
        error = "Uno o más campos exceden la longitud máxima permitida.";
    }

    if (!error && !regexText.test(name)) {
        error = "El nombre contiene caracteres inválidos.";
    }
    if (!error && !regexText.test(lastname)) {
        error = "El apellido contiene caracteres inválidos.";
    }
    if (!error && !regexText.test(username)) {
        error = "El usuario contiene caracteres inválidos.";
    }

    const forbidden = /[<>\/]/;
    if (!error && forbidden.test(name + lastname + username)) {
        error = "Caracteres HTML/script detectados.";
    }

    const passStrong = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$/;
    if (!error && !passStrong.test(password)) {
        error = "La contraseña no cumple con los requisitos de seguridad.";
    }

    if (!error && password !== confirmPassword) {
        error = "Las contraseñas no coinciden.";
    }

    if (error) {
        Swal.fire({
            icon: "error",
            title: "Error de Validación",
            text: error,
            confirmButtonColor: '#d8a48f'
        });
        return;
    }

    const formData = new FormData(form);
    const csrfToken = getCsrfToken();
    if (csrfToken) {
        formData.append('csrf_token', csrfToken);
    }

    fetch('/register', {
        method: 'POST',
        body: formData
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                Swal.fire({
                    icon: 'success',
                    title: '¡Registro Exitoso!',
                    text: data.message,
                    confirmButtonColor: '#d8a48f'
                }).then(() => {
                    closeAllModals();
                    form.reset();
                    if (typeof grecaptcha !== 'undefined') {
                        grecaptcha.reset();
                    }
                });
            } else {
                Swal.fire({
                    icon: data.icon || 'error',
                    title: 'Error',
                    text: data.message,
                    confirmButtonColor: '#d8a48f'
                });
                if (typeof grecaptcha !== 'undefined') {
                    grecaptcha.reset();
                }
            }
        })
        .catch(error => {
            Swal.fire({
                icon: 'error',
                title: 'Error',
                text: 'Ocurrió un error al procesar tu solicitud.',
                confirmButtonColor: '#d8a48f'
            });
            console.error('Error:', error);
        });
}

function handleRecovery(event) {
    event.preventDefault();

    const username = document.getElementById('recovery-username').value.trim();

    if (!username) {
        Swal.fire({
            icon: 'warning',
            title: 'Campo Vacío',
            text: 'Por favor ingresa tu nombre de usuario.',
            confirmButtonColor: '#d8a48f',
            background: 'rgba(15, 12, 41, 0.95)',
            color: '#fff'
        });
        return;
    }

    Swal.fire({
        title: 'Enviando...',
        text: 'Por favor espera',
        allowOutsideClick: false,
        allowEscapeKey: false,
        showConfirmButton: false,
        background: 'rgba(15, 12, 41, 0.95)',
        color: '#fff',
        didOpen: () => {
            Swal.showLoading();
        }
    });

    const csrfToken = getCsrfToken();
    const headers = {
        'Content-Type': 'application/json'
    };
    if (csrfToken) {
        headers['X-CSRFToken'] = csrfToken;
    }

    fetch('/recovery', {
        method: 'POST',
        headers: headers,
        body: JSON.stringify({ username: username })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                Swal.fire({
                    icon: 'success',
                    title: '¡Correo Enviado!',
                    html: `
                        <p>${data.message}</p>
                        <p class="text-sm text-gray-400 mt-4">Revisa tu bandeja de entrada y sigue las instrucciones.</p>
                    `,
                    confirmButtonColor: '#d8a48f',
                    background: 'rgba(15, 12, 41, 0.95)',
                    color: '#fff'
                }).then(() => {
                    closeAllModals();
                    document.getElementById('recovery-form').reset();
                });
            } else {
                Swal.fire({
                    icon: 'error',
                    title: 'Error',
                    text: data.message,
                    confirmButtonColor: '#d8a48f',
                    background: 'rgba(15, 12, 41, 0.95)',
                    color: '#fff'
                });
            }
        })
        .catch(error => {
            Swal.fire({
                icon: 'error',
                title: 'Error',
                text: 'Ocurrió un error al procesar tu solicitud. Por favor intenta de nuevo.',
                confirmButtonColor: '#d8a48f',
                background: 'rgba(15, 12, 41, 0.95)',
                color: '#fff'
            });
            console.error('Error:', error);
        });
}
