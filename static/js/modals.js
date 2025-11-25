let flatpickrInstance;

function openModal(type) {
    const overlay = document.getElementById('modal-overlay');
    const loginModal = document.getElementById('login-modal');
    const registerModal = document.getElementById('register-modal');
    loginModal.classList.add('hidden');
    registerModal.classList.add('hidden');
    overlay.classList.remove('hidden');
    setTimeout(() => { overlay.classList.add('active'); }, 10);

    if (type === 'login') {
        loginModal.classList.remove('hidden');
    } else {
        registerModal.classList.remove('hidden');
        setTimeout(initFlatpickr, 100);
    }
}

function closeAllModals() {
    const overlay = document.getElementById('modal-overlay');
    overlay.classList.remove('active');
    setTimeout(() => {
        overlay.classList.add('hidden');
        if (flatpickrInstance) {
            flatpickrInstance.destroy();
            flatpickrInstance = null;
        }
    }, 300);
}

function switchModal(toType) {
    openModal(toType);
}

function toggleUserMenu() {
    const menu = document.getElementById('user-menu');
    menu.classList.toggle('hidden');
}

document.addEventListener('click', function(event) {
    const userMenu = document.getElementById('user-menu');
    const userButton = event.target.closest('button[onclick="toggleUserMenu()"]');
    
    if (userMenu && !userMenu.classList.contains('hidden') && !userButton && !userMenu.contains(event.target)) {
        userMenu.classList.add('hidden');
    }
});

document.addEventListener('keydown', function (event) {
    if (event.key === "Escape") {
        closeAllModals();
        const userMenu = document.getElementById('user-menu');
        if (userMenu) userMenu.classList.add('hidden');
    }
});

function initFlatpickr() {
    const birthdateInput = document.getElementById('cf-birthdate-register');
    if (!birthdateInput || flatpickrInstance) return;

    const today = new Date();
    const maxDate = new Date(today.getFullYear() - 13, today.getMonth(), today.getDate());
    const minDate = new Date(today.getFullYear() - 120, today.getMonth(), today.getDate());

    flatpickrInstance = flatpickr(birthdateInput, {
        dateFormat: "m/d/Y",
        maxDate: maxDate,
        minDate: minDate,
        defaultDate: new Date(2000, 0, 1),
        allowInput: true,
        clickOpens: true,
        disableMobile: true,
        locale: {
            firstDayOfWeek: 0,
            weekdays: {
                shorthand: ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'],
                longhand: ['Domingo', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado']
            },
            months: {
                shorthand: ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'],
                longhand: ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
            }
        },
        onChange: function (selectedDates, dateStr, instance) {
            birthdateInput.value = dateStr;
            birthdateInput.style.color = 'white';

            if (selectedDates.length > 0) {
                const birth = selectedDates[0];
                const now = new Date();
                const age = now.getFullYear() - birth.getFullYear() -
                    ((now.getMonth() < birth.getMonth() ||
                        (now.getMonth() === birth.getMonth() && now.getDate() < birth.getDate())) ? 1 : 0);

                if (age < 13) {
                    Swal.fire({
                        icon: 'warning',
                        title: 'Restricción de Edad',
                        text: 'Debes tener al menos 13 años para registrarte.',
                        confirmButtonColor: '#d8a48f'
                    });
                    instance.clear();
                }
            }
        }
    });

    birthdateInput.addEventListener('click', function () {
        if (flatpickrInstance) flatpickrInstance.open();
    });
}
