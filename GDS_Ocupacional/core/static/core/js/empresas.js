// Funciones generales de modal
function openModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Cerrar modales si se hace clic fuera
window.onclick = function (event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
}

document.addEventListener('DOMContentLoaded', function () {
    // Manejar botones de ediciÃ³n
    const editButtons = document.querySelectorAll('.btn-edit');
    editButtons.forEach(button => {
        button.addEventListener('click', function () {
            const id = this.dataset.id;
            const ruc = this.dataset.ruc;
            const razon = this.dataset.razon;
            const direccion = this.dataset.direccion;
            const tarifario = this.dataset.tarifario;
            const tipo = this.dataset.tipo;
            const estado = this.dataset.estado === 'true';

            // Llenar el formulario base
            const form = document.getElementById('formEditar');
            form.action = `/dashboard/empresas/editar/${id}/`;

            document.getElementById('edit_ruc').value = ruc;
            document.getElementById('edit_razon_social').value = razon;
            document.getElementById('edit_direccion').value = direccion;
            document.getElementById('edit_tarifario').value = tarifario;
            document.getElementById('edit_tipo_pago').value = tipo;
            document.getElementById('edit_estado').checked = estado;

            // Cargar contactos existentes via API
            loadEditContacts(id);

            openModal('modalEditar');
        });
    });

    // Inicializar primer contacto en crear
    // Si no hay contactos (carga inicial), asegurar que hay al menos uno vacÃ­o si es requerido
    // Pero como es dinÃ¡mico, podemos dejarlo vacÃ­o o con uno por defecto.
    // Dejaremos el que ya estÃ¡ en el HTML por defecto.
});

// --- DYNAMIC CONTACTS FUNCTIONS ---
let contactCounters = { 'create': 1, 'edit': 0 };

function addContact(type = 'create') {
    const containerId = type === 'create' ? 'contacts-container' : 'edit-contacts-container';
    const container = document.getElementById(containerId);
    const index = contactCounters[type]++;

    const div = document.createElement('div');
    div.className = 'contact-row';
    div.dataset.index = index;

    div.innerHTML = `
        <div class="form-row">
            <div class="form-group">
                <label>Nombre</label>
                <input type="text" name="contact_nombre_${index}" class="form-control" placeholder="Nombre completo">
            </div>
            <div class="form-group">
                <label>Email</label>
                <input type="email" name="contact_email_${index}" class="form-control" placeholder="email@ejemplo.com">
            </div>
        </div>
        <div class="form-row">
            <div class="form-group">
                <label>TelÃ©fono</label>
                <input type="text" name="contact_telefono_${index}" class="form-control" placeholder="TelÃ©fono">
            </div>
            <div class="form-group">
                <label>Cargo</label>
                <input type="text" name="contact_cargo_${index}" class="form-control" placeholder="Cargo">
            </div>
        </div>
        <button type="button" class="btn-remove-contact" onclick="removeContact(this)">
            <i class="fas fa-times"></i> Eliminar
        </button>
    `;

    container.appendChild(div);
}

function removeContact(btn) {
    if (confirm('Â¿Eliminar este contacto?')) {
        btn.closest('.contact-row').remove();
    }
}

function loadEditContacts(empresaId) {
    const container = document.getElementById('edit-contacts-container');
    container.innerHTML = '<div style="text-align:center; padding:10px;">Cargando contactos...</div>';

    fetch(`/api/empresas/contactos/${empresaId}/`)
        .then(r => r.json())
        .then(data => {
            container.innerHTML = '';
            contactCounters['edit'] = 0; // Reset counter

            if (data.contactos && data.contactos.length > 0) {
                data.contactos.forEach(c => {
                    addEditContactRow(container, c);
                });
            } else {
                // Agregar uno vacÃ­o por defecto si no hay contactos
                // addContact('edit'); 
                // Mejor no agregar nada si no hay, dejar que el usuario agregue.
            }
        })
        .catch(e => {
            console.error(e);
            container.innerHTML = '<div style="color:red; padding:10px;">Error al cargar contactos</div>';
        });
}

function addEditContactRow(container, contact) {
    const index = contactCounters['edit']++;
    const div = document.createElement('div');
    div.className = 'contact-row';

    div.innerHTML = `
        <div class="form-row">
            <div class="form-group">
                <label>Nombre</label>
                <input type="text" name="contact_nombre_${index}" class="form-control" value="${contact.nombre || ''}" placeholder="Nombre completo">
            </div>
            <div class="form-group">
                <label>Email</label>
                <input type="email" name="contact_email_${index}" class="form-control" value="${contact.email || ''}" placeholder="email@ejemplo.com">
            </div>
        </div>
        <div class="form-row">
            <div class="form-group">
                <label>TelÃ©fono</label>
                <input type="text" name="contact_telefono_${index}" class="form-control" value="${contact.telefono || ''}" placeholder="TelÃ©fono">
            </div>
            <div class="form-group">
                <label>Cargo</label>
                <input type="text" name="contact_cargo_${index}" class="form-control" value="${contact.cargo || ''}" placeholder="Cargo">
            </div>
        </div>
        <button type="button" class="btn-remove-contact" onclick="removeContact(this)">
            <i class="fas fa-times"></i> Eliminar
        </button>
    `;
    container.appendChild(div);
}

// Manejar botones de ver proyectos
const projectButtons = document.querySelectorAll('.view-projects');
projectButtons.forEach(button => {
    button.addEventListener('click', function () {
        const companyName = this.dataset.companyName;
        const companyId = this.dataset.id;

        document.getElementById('project_company_name').textContent = companyName;
        document.getElementById('project_empresa_id').value = companyId;

        loadProjects(companyId);
        openModal('modalProyectos');
    });
});

// Manejar botones de ver contactos
const contactButtons = document.querySelectorAll('.view-contacts');
contactButtons.forEach(button => {
    button.addEventListener('click', function () {
        const companyName = this.dataset.companyName;
        const companyId = this.dataset.id;

        document.getElementById('contact_company_name').textContent = companyName;
        loadContacts(companyId);
        openModal('modalContactos');
    });
});




// --- CONTACT MANAGEMENT FUNCTIONS ---

function loadContacts(companyId) {
    const tbody = document.getElementById('contacts_list');
    tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;">Cargando...</td></tr>';

    fetch(`/api/empresas/contactos/${companyId}/`)
        .then(response => response.json())
        .then(data => {
            tbody.innerHTML = '';
            if (data.contactos && data.contactos.length > 0) {
                data.contactos.forEach(c => {
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td>${c.nombre || '-'}</td>
                        <td>${c.email || '-'}</td>
                        <td>${c.telefono || '-'}</td>
                        <td>${c.cargo || '-'}</td>
                    `;
                    tbody.appendChild(tr);
                });
            } else {
                tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;padding:20px;color:#888;">No hay contactos registrados</td></tr>';
            }
        })
        .catch(error => {
            console.error('Error:', error);
            tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:#e74c3c;">Error al cargar contactos</td></tr>';
        });
}

// --- PROJECT MANAGEMENT FUNCTIONS ---

function loadProjects(companyId) {
    const list = document.getElementById('projects_list');
    list.innerHTML = '<li style="text-align:center;">Cargando...</li>';

    fetch(`/api/proyectos/list/${companyId}/`)
        .then(response => response.json())
        .then(data => {
            list.innerHTML = '';
            if (data.proyectos.length === 0) {
                list.innerHTML = '<li class="no-projects">No hay proyectos registrados.</li>';
            } else {
                data.proyectos.forEach(p => {
                    const li = document.createElement('li');
                    li.innerHTML = `
                        <div class="project-item">
                            <div class="project-info">
                                <span class="project-name">${p.descripcion}</span>
                                <span class="project-status ${p.estado ? 'active' : 'inactive'}">
                                    ${p.estado ? 'Activo' : 'Inactivo'}
                                </span>
                            </div>
                            <div class="project-actions">
                                <button class="btn-icon-small edit" onclick='editProject(${JSON.stringify(p)})'>
                                    <i class="fas fa-edit"></i>
                                </button>
                                <button class="btn-icon-small delete" onclick="deleteProject(${p.id})">
                                    <i class="fas fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    `;
                    list.appendChild(li);
                });
            }
        })
        .catch(error => {
            console.error('Error:', error);
            list.innerHTML = '<li class="error">Error al cargar proyectos</li>';
        });
}

function showProjectForm(project = null) {
    document.getElementById('project_list_view').style.display = 'none';
    document.getElementById('project_form_view').style.display = 'block';

    if (project) {
        document.getElementById('project_id').value = project.id;
        document.getElementById('project_descripcion').value = project.descripcion;
        document.getElementById('project_estado').checked = project.estado;
    } else {
        document.getElementById('project_id').value = '';
        document.getElementById('project_descripcion').value = '';
        document.getElementById('project_estado').checked = true;
    }
}

function hideProjectForm() {
    document.getElementById('project_form_view').style.display = 'none';
    document.getElementById('project_list_view').style.display = 'block';
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function saveProject() {
    const id = document.getElementById('project_id').value;
    const empresa_id = document.getElementById('project_empresa_id').value;
    const descripcion = document.getElementById('project_descripcion').value;
    const estado = document.getElementById('project_estado').checked;

    if (!descripcion) {
        alert('Por favor ingrese una descripciÃ³n');
        return;
    }

    const url = id ? `/api/proyectos/update/${id}/` : '/api/proyectos/create/';
    const data = {
        empresa_id: empresa_id,
        descripcion: descripcion,
        estado: estado
    };

    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify(data)
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                hideProjectForm();
                loadProjects(empresa_id);
            } else {
                alert('Error al guardar: ' + data.error);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error de conexiÃ³n');
        });
}

function editProject(project) {
    showProjectForm(project);
}

function deleteProject(id) {
    if (!confirm('Â¿EstÃ¡ seguro de eliminar este proyecto?')) return;

    const empresa_id = document.getElementById('project_empresa_id').value;

    fetch(`/api/proyectos/delete/${id}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                loadProjects(empresa_id);
            } else {
                alert('Error al eliminar: ' + data.error);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error de conexiÃ³n');
        });
}


// Profile Modal Event Delegation
document.addEventListener('click', function (e) {
    const btn = e.target.closest('.view-profiles');
    if (btn) {
        e.preventDefault();
        const empresaId = btn.dataset.id;
        const empresaNombre = btn.dataset.companyName;
        openProfileModal(empresaId, empresaNombre);
    }
});


// --- FUNCIONES DE ELIMINACIÓN (MODAL) ---
function confirmDeleteEmpresa(id, nombre, ruc) {
    document.getElementById('delete_empresa_id').value = id;
    document.getElementById('delete_empresa_nombre').textContent = nombre;
    document.getElementById('delete_empresa_ruc').textContent = ruc ? '(RUC: ' + ruc + ')' : '';
    openModal('modalEliminar');
}

function executeDeleteEmpresa() {
    const id = document.getElementById('delete_empresa_id').value;
    if (!id) return;

    fetch('/dashboard/empresas/eliminar/' + id + '/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                closeModal('modalEliminar');
                const btn = document.querySelector('button[onclick*=\x22confirmDeleteEmpresa(' + id + '\x22]');
                if (btn) {
                    const tr = btn.closest('tr');
                    if (tr) {
                        tr.style.opacity = '0';
                        setTimeout(() => tr.remove(), 500);
                    } else { location.reload(); }
                } else { location.reload(); }
                alert(data.message || 'Eliminado correctamente');
            } else {
                alert('Error: ' + (data.error || 'Desconocido'));
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error al procesar la solicitud');
        });
}
// ===== PROFILE MANAGEMENT FUNCTIONS =====
// Add these functions to empresas.js

let currentProfileTests = []; // Store loaded tests globally

function openProfileModal(empresaId, empresaNombre) {
    // Reset form
    document.getElementById('profile_empresa_id').value = empresaId;
    document.getElementById('profile_perfil_id').value = '';
    document.getElementById('profile_nombre').value = '';
    document.getElementById('profile_descripcion').value = '';
    document.getElementById('profile_company_name').textContent = empresaNombre;

    // Show form section, hide list
    document.getElementById('profile_form_section').style.display = 'block';
    document.getElementById('profile_list_section').style.display = 'none';

    // Load tests grouped by specialty
    loadPruebasForProfile();

    // Open modal
    openModal('modalPerfiles');
}

function loadPruebasForProfile() {
    fetch('/api/pruebas/grouped/')
        .then(response => response.json())
        .then(data => {
            currentProfileTests = data.grupos;
            renderProfileTabs(data.grupos);
        })
        .catch(error => {
            console.error('Error loading tests:', error);
            alert('Error al cargar las pruebas');
        });
}

function renderProfileTabs(grupos) {
    const tabsContainer = document.getElementById('profile_tabs');
    const contentContainer = document.getElementById('profile_tab_content');

    tabsContainer.innerHTML = '';
    contentContainer.innerHTML = '';

    if (!grupos || grupos.length === 0) {
        contentContainer.innerHTML = '<p style="text-align: center; padding: 20px; color: #999;">No hay pruebas disponibles</p>';
        return;
    }

    // Create tabs and content
    grupos.forEach((grupo, index) => {
        // Create tab button
        const tabBtn = document.createElement('button');
        tabBtn.className = 'profile-tab' + (index === 0 ? ' active' : '');
        tabBtn.textContent = grupo.especialidad;
        tabBtn.onclick = () => switchProfileTab(index);
        tabsContainer.appendChild(tabBtn);

        // Create tab content
        const tabContent = document.createElement('div');
        tabContent.className = 'profile-tab-pane' + (index === 0 ? ' active' : '');
        tabContent.id = `tab-content-${index}`;

        // Build table
        let tableHTML = `
            <div class="table-container" style="max-height: 300px; overflow-y: auto;">
                <table>
                    <thead>
                        <tr>
                            <th style="width: 60px;">Activo</th>
                            <th style="width: 120px;">CÃ³digo</th>
                            <th>DescripciÃ³n</th>
                            <th style="width: 150px;">Familia</th>
                        </tr>
                    </thead>
                    <tbody>
        `;

        grupo.pruebas.forEach(prueba => {
            tableHTML += `
                <tr>
                    <td style="text-align: center;">
                        <input type="checkbox" class="prueba-checkbox" data-prueba-id="${prueba.id}" value="${prueba.id}">
                    </td>
                    <td>${prueba.cod_interno || '-'}</td>
                    <td>${prueba.descripcion || '-'}</td>
                    <td>${prueba.fam || '-'}</td>
                </tr>
            `;
        });

        tableHTML += `
                    </tbody>
                </table>
            </div>
        `;

        tabContent.innerHTML = tableHTML;
        contentContainer.appendChild(tabContent);
    });
}

function switchProfileTab(tabIndex) {
    // Update tab buttons
    const tabs = document.querySelectorAll('.profile-tab');
    tabs.forEach((tab, idx) => {
        if (idx === tabIndex) {
            tab.classList.add('active');
        } else {
            tab.classList.remove('active');
        }
    });

    // Update tab content
    const panes = document.querySelectorAll('.profile-tab-pane');
    panes.forEach((pane, idx) => {
        if (idx === tabIndex) {
            pane.classList.add('active');
        } else {
            pane.classList.remove('active');
        }
    });
}

function saveProfile() {
    const empresaId = document.getElementById('profile_empresa_id').value;
    const perfilId = document.getElementById('profile_perfil_id').value;
    const nombre = document.getElementById('profile_nombre').value.trim();
    const descripcion = document.getElementById('profile_descripcion').value.trim();

    // Validation
    if (!nombre) {
        alert('El nombre del perfil es requerido');
        document.getElementById('profile_nombre').focus();
        return;
    }

    // Collect checked tests
    const checkboxes = document.querySelectorAll('.prueba-checkbox:checked');
    const pruebasActivas = Array.from(checkboxes).map(cb => parseInt(cb.value));

    if (pruebasActivas.length === 0) {
        if (!confirm('No has seleccionado ninguna prueba. Â¿Deseas continuar?')) {
            return;
        }
    }

    // Prepare data
    const data = {
        empresa_id: empresaId,
        perfil_id: perfilId || null,
        nombre: nombre,
        descripcion: descripcion,
        pruebas_activas: pruebasActivas
    };

    // Send to API
    fetch('/api/perfiles/create/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify(data)
    })
        .then(response => response.json())
        .then(result => {
            if (result.success) {
                alert(`Perfil "${result.perfil.nombre}" guardado exitosamente con ${result.perfil.total_pruebas} pruebas`);
                closeProfileModal();
            } else {
                alert('Error: ' + result.error);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error al guardar el perfil');
        });
}

function closeProfileModal() {
    closeModal('modalPerfiles');
    // Reset form
    document.getElementById('profile_nombre').value = '';
    document.getElementById('profile_descripcion').value = '';
    document.getElementById('profile_empresa_id').value = '';
    document.getElementById('profile_perfil_id').value = '';

    // Uncheck all checkboxes
    document.querySelectorAll('.prueba-checkbox').forEach(cb => cb.checked = false);
}

// Optional: Load existing profiles list
function loadProfilesList(empresaId) {
    fetch(`/api/perfiles/list/${empresaId}/`)
        .then(response => response.json())
        .then(data => {
            const tbody = document.getElementById('profiles_list');
            tbody.innerHTML = '';

            if (data.perfiles.length === 0) {
                tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; padding: 20px; color: #888;">No hay perfiles registrados</td></tr>';
                return;
            }

            data.perfiles.forEach(perfil => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${perfil.nombre}</td>
                    <td>${perfil.descripcion || '-'}</td>
                    <td>${perfil.total_pruebas}</td>
                    <td>${perfil.fecha_creacion}</td>
                    <td>
                        <button class="action-btn btn-edit" onclick="editProfile(${perfil.id})" title="Editar">
                            <i class="fas fa-edit"></i>
                        </button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(error => {
            console.error('Error:', error);
        });
}

function showProfileForm() {
    document.getElementById('profile_form_section').style.display = 'block';
    document.getElementById('profile_list_section').style.display = 'none';
}

function editProfile(perfilId) {
    fetch(`/api/perfiles/detail/${perfilId}/`)
        .then(response => response.json())
        .then(data => {
            const perfil = data.perfil;
            document.getElementById('profile_perfil_id').value = perfil.id;
            document.getElementById('profile_nombre').value = perfil.nombre;
            document.getElementById('profile_descripcion').value = perfil.descripcion;

            // Check the active tests
            document.querySelectorAll('.prueba-checkbox').forEach(cb => {
                cb.checked = perfil.pruebas_activas.includes(parseInt(cb.value));
            });

            showProfileForm();
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Error al cargar el perfil');
        });
}



// ===== FIX: Profile Modal Trigger (UPDATED) =====
document.addEventListener('DOMContentLoaded', function () {
    document.body.addEventListener('click', function (e) {
        if (e.target.closest('.view-profiles')) {
            e.preventDefault();
            const btn = e.target.closest('.view-profiles');
            const empresaId = btn.dataset.id;
            const empresaNombre = btn.dataset.companyName;
            if (typeof openProfileModal === 'function') {
                openProfileModal(empresaId, empresaNombre);
            } else {
                console.error('openProfileModal function not found');
            }
        }
    });
});
// ===== PROFILE MANAGEMENT FUNCTIONS =====
