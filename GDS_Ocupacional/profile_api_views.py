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
