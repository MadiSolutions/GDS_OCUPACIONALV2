/**
 * ========================================
 * GESTIÓN DE PROYECTOS - JavaScript
 * ========================================
 */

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

function openEditModal(button) {
    const id = button.getAttribute('data-id');
    const empresa = button.getAttribute('data-empresa');
    const descripcion = button.getAttribute('data-descripcion');
    const subida = button.getAttribute('data-subida') === 'true';
    const estado = button.getAttribute('data-estado') === 'true';

    // Rellenar campos
    document.getElementById('edit_empresa').value = empresa;
    document.getElementById('edit_descripcion').value = descripcion;

    document.getElementById('edit_subida').checked = subida;
    document.getElementById('edit_estado').checked = estado;

    // Configurar action
    const form = document.getElementById('formEditar');
    form.action = `/dashboard/proyectos/editar/${id}/`;

    openModal('modalEditar');
}

document.addEventListener('DOMContentLoaded', function () {
    document.addEventListener('click', function (event) {
        const btn = event.target.closest('.btn-edit');
        if (btn) {
            openEditModal(btn);
        }
    });

    window.onclick = function (event) {
        if (event.target.classList.contains('modal')) {
            event.target.style.display = 'none';
        }
    };

    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') {
            document.querySelectorAll('.modal').forEach(modal => {
                modal.style.display = 'none';
            });
        }
    });
});
