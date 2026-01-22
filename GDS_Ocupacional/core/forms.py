from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Usuario, Rol, Empresa, Protocolo, Proyecto

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Usuario'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Contraseña'
    }))

class UsuarioForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['dni', 'nombre', 'correo', 'rol', 'direccion', 'telefono', 'estado']
        widgets = {
            'dni': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'DNI'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre completo'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'rol': forms.Select(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dirección'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Teléfono'}),
            'estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class UsuarioCreateForm(forms.ModelForm):
    """Formulario para crear nuevos usuarios (incluye contraseña)"""
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contraseña'}),
        required=True
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirmar Contraseña'}),
        required=True,
        label='Confirmar Contraseña'
    )
    
    class Meta:
        model = Usuario
        fields = ['dni', 'nombre', 'correo', 'rol', 'direccion', 'telefono', 'estado']
        widgets = {
            'dni': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'DNI', 'maxlength': '8'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre completo'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'rol': forms.Select(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dirección'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Teléfono', 'maxlength': '9'}),
            'estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        error_messages = {
            'dni': {
                'unique': 'Ya existe un usuario con este DNI.',
            },
            'correo': {
                'unique': 'Ya existe un usuario con este correo electrónico.',
            },
        }
    
    def clean_dni(self):
        dni = self.cleaned_data.get('dni')
        if not dni:
            return dni
        if not dni.isdigit():
            raise forms.ValidationError("El DNI debe contener solo números.")
        if len(dni) != 8:
            raise forms.ValidationError("El DNI debe tener exactamente 8 números.")
        return dni

    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        if telefono:
            if not telefono.isdigit():
                raise forms.ValidationError("El teléfono debe contener solo números.")
            if len(telefono) != 9:
                raise forms.ValidationError("El teléfono debe tener exactamente 9 números.")
        return telefono
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        
        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', 'Las contraseñas no coinciden')
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        
        # Solo actualizar contraseña si se proporcionó una nueva
        if password:
            user.set_password(password)
        

class EmpresaForm(forms.ModelForm):
    class Meta:
        model = Empresa
        fields = ['ruc', 'razon_social', 'direccion', 'tarifario', 'tipo_pago', 'estado']
        widgets = {
            'ruc': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'RUC (11 dígitos)', 'maxlength': '11'}),
            'razon_social': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Razón Social'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dirección Fiscal'}),
            'tarifario': forms.Select(attrs={'class': 'form-control'}),
            'tipo_pago': forms.Select(attrs={'class': 'form-control'}),
            'estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        error_messages = {
            'ruc': {
                'unique': 'Ya existe una empresa registrada con este RUC.',
            }
        }

    def clean_ruc(self):
        ruc = self.cleaned_data.get('ruc')
        if not ruc:
            return ruc
        if not ruc.isdigit():
            raise forms.ValidationError("El RUC debe contener solo números.")
        if len(ruc) != 11:
            raise forms.ValidationError("El RUC debe tener exactamente 11 números.")
        return ruc

class PasswordChangeForm(forms.Form):
    """Formulario para cambiar contraseña de un usuario"""
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Nueva Contraseña'}),
        required=True,
        label='Nueva Contraseña'
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirmar Nueva Contraseña'}),
        required=True,
        label='Confirmar Nueva Contraseña'
    )
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError('Las contraseñas no coinciden')
        
        if password and len(password) < 6:
            raise forms.ValidationError('La contraseña debe tener al menos 6 caracteres')
        
        return cleaned_data

class ProtocoloForm(forms.ModelForm):
    class Meta:
        model = Protocolo
        fields = ['empresa', 'nombre', 'descripcion', 'lista_pruebas', 'estado_subida', 'estado']
        widgets = {
            'empresa': forms.Select(attrs={'class': 'form-select'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del protocolo'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descripción'}),
            'lista_pruebas': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Lista de pruebas'}),
            'estado_subida': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class ProyectoForm(forms.ModelForm):
    class Meta:
        model = Proyecto
        fields = ['empresa', 'descripcion', 'estado']
        widgets = {
            'empresa': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descripción del proyecto'}),
            'estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
