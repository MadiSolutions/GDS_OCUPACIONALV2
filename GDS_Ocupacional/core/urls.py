from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),
    # Dashboard placeholders

    path('dashboard/administrativos/', views.administrativo_view, name='administrativos'),
    
    # Dashboard Médico
    path('medico/', views.dashboard_medico_view, name='dashboard_medico'),
    
    # Usuarios
    path('dashboard/usuarios/', views.usuarios_view, name='usuarios'),
    path('dashboard/usuarios/editar/<int:usuario_id>/', views.usuario_edit, name='usuario_edit'),
    path('dashboard/usuarios/eliminar/<int:usuario_id>/', views.usuario_delete, name='usuario_delete'),
    path('dashboard/usuarios/cambiar-password/<int:usuario_id>/', views.usuario_change_password, name='usuario_change_password'),
    path('dashboard/admin-perfil/', views.mi_perfil_view, name='perfil'),
    
    # URLs de Empresas
    path('dashboard/empresas/', views.empresas_view, name='empresas'),
    path('dashboard/empresas/editar/<int:empresa_id>/', views.empresa_edit, name='empresa_edit'),
    path('dashboard/empresas/eliminar/<int:empresa_id>/', views.empresa_delete, name='empresa_delete'),
    
    # API Empresas
    path('api/empresas/contactos/<int:empresa_id>/', views.company_contacts_api, name='api_company_contacts'),

    # URLs de Protocolos
    path('dashboard/protocolos/', views.protocolos_view, name='protocolos'),
    path('dashboard/protocolos/editar/<int:protocolo_id>/', views.protocolo_edit, name='protocolo_edit'),
    path('dashboard/protocolos/eliminar/<int:protocolo_id>/', views.protocolo_delete, name='protocolo_delete'),

    # API Proyectos
    path('api/proyectos/list/<int:empresa_id>/', views.project_list_api, name='api_project_list'),
    path('api/proyectos/create/', views.project_create_api, name='api_project_create'),
    path('api/proyectos/update/<int:proyecto_id>/', views.project_update_api, name='api_project_update'),
    path('api/proyectos/delete/<int:proyecto_id>/', views.project_delete_api, name='api_project_delete'),

    # URLs de Proyectos
    path('dashboard/proyectos/', views.proyectos_view, name='proyectos'),
    path('dashboard/proyectos/editar/<int:proyecto_id>/', views.proyecto_edit, name='proyecto_edit'),
    path('dashboard/proyectos/eliminar/<int:proyecto_id>/', views.proyecto_delete, name='proyecto_delete'),

    # API Perfiles
    path('api/pruebas/grouped/', views.api_pruebas_grouped, name='api_pruebas_grouped'),
    path('api/perfiles/create/', views.api_perfil_create, name='api_perfil_create'),
    path('api/perfiles/list/<int:empresa_id>/', views.api_perfil_list, name='api_perfil_list'),
    path('api/perfiles/detail/<int:perfil_id>/', views.api_perfil_detail, name='api_perfil_detail'),
]
