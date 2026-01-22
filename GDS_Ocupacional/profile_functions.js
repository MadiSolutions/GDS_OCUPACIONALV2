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
                            <th style="width: 120px;">Código</th>
                            <th>Descripción</th>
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
        if (!confirm('No has seleccionado ninguna prueba. ¿Deseas continuar?')) {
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
