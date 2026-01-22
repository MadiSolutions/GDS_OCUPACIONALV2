/**
 * ========================================
 * GESTIÓN DE USUARIOS - JavaScript
 * ========================================
 * Funciones para manejar modales y formularios
 */

// ========================================
// DATOS DE USUARIOS
// ========================================

/**
 * Carga los datos de usuarios desde los atributos data del HTML
 * @returns {Object} Objeto con datos de usuarios indexados por ID
 */
function cargarDatosUsuarios() {
    const usuariosData = {};
    const elementos = document.querySelectorAll('.usuario-data');

    elementos.forEach(elemento => {
        const id = elemento.getAttribute('data-id');
        usuariosData[id] = {
            dni: elemento.getAttribute('data-dni'),
            nombre: elemento.getAttribute('data-nombre'),
            correo: elemento.getAttribute('data-correo'),
            rol: elemento.getAttribute('data-rol') !== 'null' ? parseInt(elemento.getAttribute('data-rol')) : null,
            telefono: elemento.getAttribute('data-telefono'),
            direccion: elemento.getAttribute('data-direccion'),
            estado: elemento.getAttribute('data-estado') === 'true'
        };
    });

    return usuariosData;
}

// Cargar datos al inicio
let usuariosData = {};

// ========================================
// FUNCIONES DE MODALES
// ========================================

/**
 * Abre un modal por su ID
 * @param {string} modalId - ID del modal a abrir
 */
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'block';
    }
}

/**
 * Cierra un modal por su ID
 * @param {string} modalId - ID del modal a cerrar
 */
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'none';
    }
}

// ========================================
// MODAL DE EDICIÓN
// ========================================

/**
 * Abre el modal de edición con los datos del usuario
 * @param {number} usuarioId - ID del usuario a editar
 */
function openEditModal(usuarioId) {
    const usuario = usuariosData[usuarioId];

    if (!usuario) {
        console.error('Usuario no encontrado:', usuarioId);
        return;
    }

    // Rellenar campos del formulario
    document.getElementById('edit_usuario_id').value = usuarioId;
    document.getElementById('edit_dni').value = usuario.dni;
    document.getElementById('edit_nombre').value = usuario.nombre;
    document.getElementById('edit_correo').value = usuario.correo;
    document.getElementById('edit_rol').value = usuario.rol || '';
    document.getElementById('edit_telefono').value = usuario.telefono || '';
    document.getElementById('edit_direccion').value = usuario.direccion || '';
    document.getElementById('edit_estado').checked = usuario.estado;

    // Configurar action del formulario
    const form = document.getElementById('formEditar');
    form.action = `/dashboard/usuarios/editar/${usuarioId}/`;

    // Abrir modal
    openModal('modalEditar');
}

// ========================================
// MODAL DE CAMBIO DE CONTRASEÑA
// ========================================

/**
 * Abre el modal de cambio de contraseña
 * @param {number} usuarioId - ID del usuario
 */
function openPasswordModal(usuarioId) {
    const usuario = usuariosData[usuarioId];

    if (!usuario) {
        console.error('Usuario no encontrado:', usuarioId);
        return;
    }

    // Configurar modal
    document.getElementById('pass_usuario_id').value = usuarioId;
    document.getElementById('pass_usuario_nombre').textContent = usuario.nombre;
    document.getElementById('pass_password').value = '';
    document.getElementById('pass_password_confirm').value = '';

    // Configurar action del formulario
    const form = document.getElementById('formPassword');
    form.action = `/dashboard/usuarios/cambiar-password/${usuarioId}/`;

    // Abrir modal
    openModal('modalPassword');
}

// ========================================
// EVENT LISTENERS
// ========================================

/**
 * Cerrar modal al hacer clic fuera de él
 */
window.onclick = function (event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
};

/**
 * Cerrar modales con la tecla ESC
 */
document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
        const modals = document.querySelectorAll('.modal');
        modals.forEach(modal => {
            if (modal.style.display === 'block') {
                modal.style.display = 'none';
            }
        });
    }
});

// ========================================
// VALIDACIÓN DE FORMULARIOS
// ========================================

/**
 * Validar que las contraseñas coincidan
 */
document.addEventListener('DOMContentLoaded', function () {
    // Cargar datos de usuarios
    usuariosData = cargarDatosUsuarios();

    // VALIDACIÓN ESTRICTA DE ENTRADA (SOLO NÚMEROS)
    // Para campos generados por Django (Create) y HTML manual (Edit)
    const dniInputs = document.querySelectorAll('input[name="dni"]');
    const telInputs = document.querySelectorAll('input[name="telefono"]');

    dniInputs.forEach(input => {
        input.setAttribute('maxlength', '8');
        input.addEventListener('input', function (e) {
            // Eliminar no numéricos
            this.value = this.value.replace(/[^0-9]/g, '');
            // Cortar si excede 8
            if (this.value.length > 8) this.value = this.value.slice(0, 8);
        });
    });

    telInputs.forEach(input => {
        input.setAttribute('maxlength', '9');
        input.addEventListener('input', function (e) {
            // Eliminar no numéricos
            this.value = this.value.replace(/[^0-9]/g, '');
            // Cortar si excede 9
            if (this.value.length > 9) this.value = this.value.slice(0, 9);
        });
    });

    // Event delegation para botones de editar y cambiar contraseña
    document.addEventListener('click', function (event) {
        // Botón de editar
        if (event.target.closest('.btn-edit')) {
            const button = event.target.closest('.btn-edit');
            const usuarioId = button.getAttribute('data-id');
            openEditModal(parseInt(usuarioId));
        }

        // Botón de cambiar contraseña
        if (event.target.closest('.btn-password')) {
            const button = event.target.closest('.btn-password');
            const usuarioId = button.getAttribute('data-id');
            openPasswordModal(parseInt(usuarioId));
        }
    });

    const formPassword = document.getElementById('formPassword');

    if (formPassword) {
        formPassword.addEventListener('submit', function (event) {
            const password = document.getElementById('pass_password').value;
            const passwordConfirm = document.getElementById('pass_password_confirm').value;

            if (password !== passwordConfirm) {
                event.preventDefault();
                alert('Las contraseñas no coinciden');
                return false;
            }

            if (password.length < 6) {
                event.preventDefault();
                alert('La contraseña debe tener al menos 6 caracteres');
                return false;
            }
        });
    }
});
