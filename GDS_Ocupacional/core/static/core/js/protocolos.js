/**
 * ========================================
 * GESTIÓN DE PROTOCOLOS - JavaScript
 * ========================================
 */

// ========================================
// FUNCIONES DE MODALES
// ========================================

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'block';
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'none';
    }
}

// ========================================
// MODAL DE EDICIÓN
// ========================================

function openEditModal(button) {
    const id = button.getAttribute('data-id');
    const nombre = button.getAttribute('data-nombre');
    const empresa = button.getAttribute('data-empresa');
    const descripcion = button.getAttribute('data-descripcion');
    const pruebas = button.getAttribute('data-pruebas');
    const subida = button.getAttribute('data-subida') === 'true';
    const estado = button.getAttribute('data-estado') === 'true';

    // Rellenar campos
    document.getElementById('edit_nombre').value = nombre;
    document.getElementById('edit_empresa').value = empresa;
    document.getElementById('edit_descripcion').value = descripcion;
    document.getElementById('edit_pruebas').value = pruebas;

    document.getElementById('edit_subida').checked = subida;
    document.getElementById('edit_estado').checked = estado;

    // Configurar action
    const form = document.getElementById('formEditar');
    form.action = `/dashboard/protocolos/editar/${id}/`;

    openModal('modalEditar');
}

// ========================================
// EVENT LISTENERS
// ========================================

document.addEventListener('DOMContentLoaded', function () {

    // 1. Delegación de eventos para el botón de editar
    document.addEventListener('click', function (event) {
        // Buscar el botón más cercano con la clase .btn-edit
        const btn = event.target.closest('.btn-edit');
        if (btn) {
            openEditModal(btn);
        }
    });

    // 2. Cerrar modales con clic fuera
    window.onclick = function (event) {
        if (event.target.classList.contains('modal')) {
            event.target.style.display = 'none';
        }
    };

    // 3. Cerrar con ESC
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') {
            document.querySelectorAll('.modal').forEach(modal => {
                modal.style.display = 'none';
            });
        }
    });
});
