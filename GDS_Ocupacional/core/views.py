from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .forms import LoginForm

def login_view(request):
    if request.user.is_authenticated:
        # Redireccionar según el rol (con o sin tilde)
        if request.user.rol and ('médico' in request.user.rol.nombre.lower() or 'medico' in request.user.rol.nombre.lower()):
            return redirect('dashboard_medico')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            # Redireccionar según el rol
            if user.rol and ('médico' in user.rol.nombre.lower() or 'medico' in user.rol.nombre.lower()):
                return redirect('dashboard_medico')
            
            return redirect('dashboard')
    else:
        form = LoginForm()
    
    return render(request, 'core/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

def home_view(request):
    """
    Vista de inicio: Redirige siempre al login.
    La vista de login se encargará de redirigir al dashboard si el usuario ya está autenticado.
    """
    return redirect('login')

@login_required
def dashboard_view(request):
    return render(request, 'core/dashboard.html', {'title': 'Dashboard'})

@login_required
def dashboard_medico_view(request):
    return render(request, 'core/dashboard_medico.html', {'title': 'Dashboard Médico', 'module': 'Médico'})


@login_required
def perfil_view(request):
    return render(request, 'core/list_placeholder.html', {'title': 'Perfiles', 'module': 'Perfil'})


@login_required
def administrativo_view(request):
    return render(request, 'core/list_placeholder.html', {'title': 'Administrativos', 'module': 'Administrativo'})

@login_required
def usuarios_view(request):
    """Vista para listar y crear usuarios"""
    from .models import Usuario
    from .forms import UsuarioCreateForm
    from django.contrib import messages
    from django.db.models import Q
    from django.core.paginator import Paginator
    
    search_query = request.GET.get('q', '')
    
    # Restringir acceso a médicos
    if request.user.rol and ('médico' in request.user.rol.nombre.lower() or 'medico' in request.user.rol.nombre.lower()):
        messages.error(request, 'No tiene permisos para acceder a esta sección.')
        return redirect('dashboard_medico')
    
    if request.method == 'POST':
        form = UsuarioCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Usuario creado exitosamente')
            return redirect('usuarios')
        else:
            # Mostrar errores específicos
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, error)
                    else:
                        messages.error(request, f"{field}: {error}")
            messages.error(request, 'Error al crear usuario. Verifica los datos.')
    else:
        form = UsuarioCreateForm()
    
    usuarios_list = Usuario.objects.select_related('rol').all().order_by('-id_usuario')
    
    if search_query:
        usuarios_list = usuarios_list.filter(
            Q(dni__icontains=search_query) |
            Q(nombre__icontains=search_query) |
            Q(correo__icontains=search_query)
        )
    
    # Paginación (10 usuarios por página)
    paginator = Paginator(usuarios_list, 10)
    page_number = request.GET.get('page')
    usuarios = paginator.get_page(page_number)
    
    return render(request, 'core/usuarios/list.html', {
        'title': 'Usuarios',
        'usuarios': usuarios,
        'form': form,
        'search_query': search_query
    })

@login_required
def usuario_edit(request, usuario_id):
    """Vista para editar un usuario existente"""
    from .models import Usuario
    from .forms import UsuarioForm
    from django.contrib import messages
    from django.shortcuts import get_object_or_404
    
    usuario = get_object_or_404(Usuario, id_usuario=usuario_id)
    
    # Restringir acceso a médicos
    if request.user.rol and ('médico' in request.user.rol.nombre.lower() or 'medico' in request.user.rol.nombre.lower()):
        messages.error(request, 'No tiene permisos para realizar esta acción.')
        return redirect('dashboard_medico')
    
    if request.method == 'POST':
        form = UsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, f'Usuario {usuario.nombre} actualizado exitosamente')
            return redirect('usuarios')
        else:
            messages.error(request, 'Error al actualizar usuario. Verifica los datos.')
    else:
        form = UsuarioForm(instance=usuario)
    
    return render(request, 'core/usuarios/edit.html', {
        'title': 'Editar Usuario',
        'form': form,
        'usuario': usuario
    })

@login_required
def usuario_delete(request, usuario_id):
    """Vista para eliminar un usuario"""
    from .models import Usuario
    from django.contrib import messages
    from django.shortcuts import get_object_or_404
    
    usuario = get_object_or_404(Usuario, id_usuario=usuario_id)
    
    # Restringir acceso a médicos
    if request.user.rol and ('médico' in request.user.rol.nombre.lower() or 'medico' in request.user.rol.nombre.lower()):
        messages.error(request, 'No tiene permisos para realizar esta acción.')
        return redirect('dashboard_medico')
    
    # Evitar que el usuario se elimine a sí mismo
    if usuario.id_usuario == request.user.id_usuario:
        messages.error(request, 'No puedes eliminar tu propia cuenta')
        return redirect('usuarios')
    
    if request.method == 'POST':
        nombre = usuario.nombre
        usuario.delete()
        messages.success(request, f'Usuario {nombre} eliminado exitosamente')
        return redirect('usuarios')
    
    return render(request, 'core/usuarios/delete.html', {
        'title': 'Eliminar Usuario',
        'usuario': usuario
    })

@login_required
def usuario_change_password(request, usuario_id):
    """Vista para cambiar la contraseña de un usuario"""
    from .models import Usuario
    from .forms import PasswordChangeForm
    from django.contrib import messages
    from django.shortcuts import get_object_or_404
    
    usuario = get_object_or_404(Usuario, id_usuario=usuario_id)
    
    # Restringir acceso a médicos
    if request.user.rol and ('médico' in request.user.rol.nombre.lower() or 'medico' in request.user.rol.nombre.lower()):
        messages.error(request, 'No tiene permisos para realizar esta acción.')
        return redirect('dashboard_medico')
    
    if request.method == 'POST':
        form = PasswordChangeForm(request.POST)
        if form.is_valid():
            password = form.cleaned_data['password']
            usuario.set_password(password)
            usuario.save()
            messages.success(request, f'Contraseña de {usuario.nombre} actualizada exitosamente')
            return redirect('usuarios')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = PasswordChangeForm()
    
    return render(request, 'core/usuarios/change_password.html', {
        'title': 'Cambiar Contraseña',
        'form': form,
        'usuario': usuario
    })

@login_required
@login_required
def mi_perfil_view(request):
    return render(request, 'core/perfil.html', {
        'title': 'Mi Perfil',
        'usuario': request.user
    })



# ==========================================
@login_required
def empresas_view(request):
    from .models import Empresa
    from .forms import EmpresaForm
    from django.core.paginator import Paginator
    from django.db.models import Q
    from django.contrib import messages
    
    search_query = request.GET.get('q', '')
    
    if request.method == 'POST':
        form = EmpresaForm(request.POST)
        if form.is_valid():
            empresa = form.save(commit=False)
            
            # Process dynamic contacts handling non-sequential indices
            import re
            contactos = []
            
            # Find all keys starting with contact_nombre_ to get indices
            contact_indices = set()
            for key in request.POST:
                match = re.match(r'contact_nombre_(\d+)', key)
                if match:
                    contact_indices.add(int(match.group(1)))
            
            for i in contact_indices:
                nombre = request.POST.get(f'contact_nombre_{i}', '').strip()
                email = request.POST.get(f'contact_email_{i}', '').strip()
                telefono = request.POST.get(f'contact_telefono_{i}', '').strip()
                cargo = request.POST.get(f'contact_cargo_{i}', '').strip()
                
                # Save contact if it has at least name OR email OR (new requirement) is not effectively empty
                if nombre or email or telefono or cargo:
                    contactos.append({
                        'nombre': nombre,
                        'email': email,
                        'telefono': telefono,
                        'cargo': cargo
                    })
            
            empresa.contactos = contactos
            empresa.save()
            messages.success(request, 'Empresa creada exitosamente')
            return redirect('empresas')
        else:
            print("Form errors:", form.errors) # Debug log
            messages.error(request, f'Error al crear empresa: {form.errors}')

    else:
        form = EmpresaForm()
    
    empresas_list = Empresa.objects.prefetch_related('proyectos').all().order_by('-id_empresa')
    
    if search_query:
        empresas_list = empresas_list.filter(
            Q(ruc__icontains=search_query) |
            Q(razon_social__icontains=search_query)
        )
    
    # Paginación (10 por página)
    paginator = Paginator(empresas_list, 10)
    page_number = request.GET.get('page')
    empresas = paginator.get_page(page_number)
    
    return render(request, 'core/empresas/list.html', {
        'title': 'Empresas',
        'empresas': empresas,
        'form': form,
        'search_query': search_query
    })

@login_required
def empresa_edit(request, empresa_id):
    from .models import Empresa
    from .forms import EmpresaForm
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    
    empresa = get_object_or_404(Empresa, id_empresa=empresa_id)
    
    if request.method == 'POST':
        form = EmpresaForm(request.POST, instance=empresa)
        if form.is_valid():
            empresa = form.save(commit=False)
            
            # Process dynamic contacts regex
            import re
            contactos = []
            contact_indices = set()
            for key in request.POST:
                match = re.match(r'contact_nombre_(\d+)', key)
                if match:
                    contact_indices.add(int(match.group(1)))
            
            for i in contact_indices:
                nombre = request.POST.get(f'contact_nombre_{i}', '').strip()
                email = request.POST.get(f'contact_email_{i}', '').strip()
                telefono = request.POST.get(f'contact_telefono_{i}', '').strip()
                cargo = request.POST.get(f'contact_cargo_{i}', '').strip()
                
                if nombre or email or telefono or cargo:
                    contactos.append({
                        'nombre': nombre,
                        'email': email,
                        'telefono': telefono,
                        'cargo': cargo
                    })

            empresa.contactos = contactos
            empresa.save()
            messages.success(request, f'Empresa {empresa.razon_social} actualizada exitosamente')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            messages.error(request, 'Error al actualizar empresa.')
            
    return redirect('empresas')

@login_required
@login_required
def empresa_delete(request, empresa_id):
    from .models import Empresa
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    
    empresa = get_object_or_404(Empresa, id_empresa=empresa_id)
    
    if request.method == 'POST':
        nombre = empresa.razon_social
        empresa.estado = False
        empresa.save()
        messages.success(request, f'Empresa {nombre} eliminada exitosamente')
        return redirect('empresas')
        
    return render(request, 'core/empresas/delete.html', {'empresa': empresa})

@login_required
def company_contacts_api(request, empresa_id):
    from .models import Empresa
    from django.http import JsonResponse
    from django.shortcuts import get_object_or_404
    
    empresa = get_object_or_404(Empresa, id_empresa=empresa_id)
    return JsonResponse({'contactos': empresa.contactos or []})

# ==========================================
# GESTIÓN DE PROTOCOLOS
# ==========================================
@login_required
def protocolos_view(request):
    from .models import Protocolo
    from .forms import ProtocoloForm
    from django.core.paginator import Paginator
    from django.db.models import Q
    from django.contrib import messages
    
    search_query = request.GET.get('q', '')
    
    if request.method == 'POST':
        form = ProtocoloForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Protocolo creado exitosamente')
            return redirect('protocolos')
        else:
             # Mostrar errores específicos
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, error)
                    else:
                        messages.error(request, f"{field.upper()}: {error}")
            messages.error(request, 'Error al crear protocolo. Verifica los datos.')
    else:
        form = ProtocoloForm()
    
    protocolos_list = Protocolo.objects.select_related('empresa').all().order_by('-id_protocolo')
    
    if search_query:
        protocolos_list = protocolos_list.filter(
            Q(nombre__icontains=search_query) |
            Q(empresa__razon_social__icontains=search_query)
        )
    
    # Paginación (10 por página)
    paginator = Paginator(protocolos_list, 10)
    page_number = request.GET.get('page')
    protocolos = paginator.get_page(page_number)
    
    return render(request, 'core/protocolos/list.html', {
        'title': 'Protocolos',
        'protocolos': protocolos,
        'form': form,
        'search_query': search_query
    })

@login_required
def protocolo_edit(request, protocolo_id):
    from .models import Protocolo
    from .forms import ProtocoloForm
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    
    protocolo = get_object_or_404(Protocolo, id_protocolo=protocolo_id)
    
    if request.method == 'POST':
        form = ProtocoloForm(request.POST, instance=protocolo)
        if form.is_valid():
            form.save()
            messages.success(request, f'Protocolo {protocolo.nombre} actualizado exitosamente')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            messages.error(request, 'Error al actualizar protocolo.')
            
    return redirect('protocolos')

@login_required
def protocolo_delete(request, protocolo_id):
    from .models import Protocolo
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    
    protocolo = get_object_or_404(Protocolo, id_protocolo=protocolo_id)
    
    if request.method == 'POST':
        nombre = protocolo.nombre
        protocolo.delete()
        messages.success(request, f'Protocolo {nombre} eliminado exitosamente')
        return redirect('protocolos')
        
    return render(request, 'core/protocolos/delete.html', {'protocolo': protocolo})

# ==========================================
# GESTIÓN DE PROYECTOS
# ==========================================
@login_required
def proyectos_view(request):
    from .models import Proyecto
    from .forms import ProyectoForm
    from django.core.paginator import Paginator
    from django.db.models import Q
    from django.contrib import messages
    
    search_query = request.GET.get('q', '')
    
    if request.method == 'POST':
        form = ProyectoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proyecto creado exitosamente')
            return redirect('proyectos')
        else:
             # Mostrar errores específicos
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, error)
                    else:
                        messages.error(request, f"{field.upper()}: {error}")
            messages.error(request, 'Error al crear proyecto. Verifica los datos.')
    else:
        form = ProyectoForm()
    
    proyectos_list = Proyecto.objects.select_related('empresa').all().order_by('-id_proyecto')
    
    if search_query:
        proyectos_list = proyectos_list.filter(
            Q(descripcion__icontains=search_query) |
            Q(empresa__razon_social__icontains=search_query)
        )
    
    # Paginación (10 por página)
    paginator = Paginator(proyectos_list, 10)
    page_number = request.GET.get('page')
    proyectos = paginator.get_page(page_number)
    
    return render(request, 'core/proyectos/list.html', {
        'title': 'Proyectos',
        'proyectos': proyectos,
        'form': form,
        'search_query': search_query
    })

@login_required
def proyecto_edit(request, proyecto_id):
    from .models import Proyecto
    from .forms import ProyectoForm
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    
    proyecto = get_object_or_404(Proyecto, id_proyecto=proyecto_id)
    
    if request.method == 'POST':
        form = ProyectoForm(request.POST, instance=proyecto)
        if form.is_valid():
            form.save()
            messages.success(request, f'Proyecto actualizado exitosamente')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            messages.error(request, 'Error al actualizar proyecto.')
            
    return redirect('proyectos')

@login_required
def proyecto_delete(request, proyecto_id):
    from .models import Proyecto
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    
    proyecto = get_object_or_404(Proyecto, id_proyecto=proyecto_id)
    
    if request.method == 'POST':
        proyecto.delete()
        messages.success(request, f'Proyecto eliminado exitosamente')
        return redirect('proyectos')
        
    return render(request, 'core/proyectos/delete.html', {'proyecto': proyecto})

# ==========================================
# API PROYECTOS (JSON)
# ==========================================
@login_required
def project_list_api(request, empresa_id):
    from .models import Proyecto
    from django.http import JsonResponse
    
    proyectos = Proyecto.objects.filter(empresa_id=empresa_id).order_by('-id_proyecto')
    data = [{
        'id': p.id_proyecto,
        'descripcion': p.descripcion,
        'estado': p.estado
    } for p in proyectos]
    
    return JsonResponse({'proyectos': data})

@login_required
def project_create_api(request):
    from .models import Proyecto, Empresa
    from django.http import JsonResponse
    import json
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            empresa_id = data.get('empresa_id')
            descripcion = data.get('descripcion')
            estado = data.get('estado', True)
            
            empresa = Empresa.objects.get(id_empresa=empresa_id)
            proyecto = Proyecto.objects.create(
                empresa=empresa,
                descripcion=descripcion,
                estado=estado
            )
            
            return JsonResponse({
                'success': True,
                'proyecto': {
                    'id': proyecto.id_proyecto,
                    'descripcion': proyecto.descripcion,
                    'estado': proyecto.estado
                }
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
            
    return JsonResponse({'success': False, 'error': 'Method not allowed'}, status=405)

@login_required
def project_update_api(request, proyecto_id):
    from .models import Proyecto
    from django.http import JsonResponse
    from django.shortcuts import get_object_or_404
    import json
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            proyecto = get_object_or_404(Proyecto, id_proyecto=proyecto_id)
            
            proyecto.descripcion = data.get('descripcion', proyecto.descripcion)
            if 'estado' in data:
                proyecto.estado = data.get('estado')
            
            proyecto.save()
            
            return JsonResponse({
                'success': True,
                'proyecto': {
                    'id': proyecto.id_proyecto,
                    'descripcion': proyecto.descripcion,
                    'estado': proyecto.estado
                }
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
            
    return JsonResponse({'success': False, 'error': 'Method not allowed'}, status=405)

@login_required
def project_delete_api(request, proyecto_id):
    from .models import Proyecto
    from django.http import JsonResponse
    from django.shortcuts import get_object_or_404
    
    if request.method == 'POST':
        try:
            proyecto = get_object_or_404(Proyecto, id_proyecto=proyecto_id)
            proyecto.estado = False
            proyecto.save()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
            
    return JsonResponse({'success': False, 'error': 'Method not allowed'}, status=405)
# API Views for Profile Management
# Add these to core/views.py

@login_required
def api_pruebas_grouped(request):
    """Get all tests grouped by specialty for profile modal tabs"""
    from .models import Prueba, Especialidad
    from django.http import JsonResponse
    from collections import defaultdict
    
    # Group tests by specialty
    grouped = defaultdict(list)
    pruebas = Prueba.objects.select_related('especialidad').filter(estado=True).order_by('especialidad__especialidad', 'cod_interno')
    
    for prueba in pruebas:
        esp_name = prueba.especialidad.especialidad if prueba.especialidad else 'Sin Especialidad'
        grouped[esp_name].append({
            'id': prueba.id_prueba,
            'cod_interno': prueba.cod_interno or '',
            'descripcion': prueba.descripcion or '',
            'fam': prueba.fam or ''
        })
    
    # Convert to list format for easier frontend handling
    result = [{'especialidad': esp, 'pruebas': tests} for esp, tests in grouped.items()]
    
    return JsonResponse({'grupos': result})

@login_required
def api_perfil_create(request):
    """Create or update a profile with its test details"""
    from .models import PerfilLaboral, DetallePerfilLaboral, Empresa, Prueba
    from django.http import JsonResponse
    import json
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        empresa_id = data.get('empresa_id')
        perfil_id = data.get('perfil_id')  # For updates
        nombre = data.get('nombre', '').strip()
        descripcion = data.get('descripcion', '').strip()
        pruebas_activas = data.get('pruebas_activas', [])  # List of prueba IDs
        
        # Validation
        if not nombre:
            return JsonResponse({'success': False, 'error': 'El nombre es requerido'})
        
        if not empresa_id:
            return JsonResponse({'success': False, 'error': 'Empresa no especificada'})
        
        empresa = Empresa.objects.get(id_empresa=empresa_id)
        
        # Create or update profile
        if perfil_id:
            perfil = PerfilLaboral.objects.get(id_perfil=perfil_id, empresa=empresa)
            perfil.nombre = nombre
            perfil.descripcion = descripcion
            perfil.save()
            # Delete existing details
            DetallePerfilLaboral.objects.filter(perfil=perfil).delete()
        else:
            perfil = PerfilLaboral.objects.create(
                empresa=empresa,
                nombre=nombre,
                descripcion=descripcion
            )
        
        # Create details for active tests
        for prueba_id in pruebas_activas:
            try:
                prueba = Prueba.objects.get(id_prueba=prueba_id)
                DetallePerfilLaboral.objects.create(
                    perfil=perfil,
                    prueba=prueba,
                    activo=True
                )
            except Prueba.DoesNotExist:
                continue
        
        return JsonResponse({
            'success': True,
            'perfil': {
                'id': perfil.id_perfil,
                'nombre': perfil.nombre,
                'descripcion': perfil.descripcion,
                'total_pruebas': len(pruebas_activas)
            }
        })
        
    except Empresa.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Empresa no encontrada'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
def api_perfil_list(request, empresa_id):
    """Get list of profiles for a company"""
    from .models import PerfilLaboral
    from django.http import JsonResponse
    
    perfiles = PerfilLaboral.objects.filter(empresa_id=empresa_id, estado=True).order_by('-fecha_creacion')
    
    data = [{
        'id': p.id_perfil,
        'nombre': p.nombre,
        'descripcion': p.descripcion or '',
        'fecha_creacion': p.fecha_creacion.strftime('%Y-%m-%d %H:%M'),
        'total_pruebas': p.detalles.filter(activo=True).count()
    } for p in perfiles]
    
    return JsonResponse({'perfiles': data})

@login_required
def api_perfil_detail(request, perfil_id):
    """Get profile details including active tests"""
    from .models import PerfilLaboral, DetallePerfilLaboral
    from django.http import JsonResponse
    from django.shortcuts import get_object_or_404
    
    perfil = get_object_or_404(PerfilLaboral, id_perfil=perfil_id)
    
    # Get active test IDs
    pruebas_activas = list(
        DetallePerfilLaboral.objects.filter(perfil=perfil, activo=True)
        .values_list('prueba_id', flat=True)
    )
    
    return JsonResponse({
        'perfil': {
            'id': perfil.id_perfil,
            'empresa_id': perfil.empresa_id,
            'nombre': perfil.nombre,
            'descripcion': perfil.descripcion or '',
            'pruebas_activas': pruebas_activas
        }
    })
