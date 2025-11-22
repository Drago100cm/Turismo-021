from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import *
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import authenticate
from django_quill.forms import QuillFormField
from django.contrib.auth.models import Group, Permission

class GroupForm(forms.ModelForm):
    # Cambiar a CharField para aceptar codenames
    permission_codenames = forms.MultipleChoiceField(
        required=False,
        widget=forms.CheckboxSelectMultiple,
        choices=[]  # Se llenará en __init__
    )

    class Meta:
        model = Group
        fields = ['name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Obtener todos los permisos disponibles y crear choices
        permissions = Permission.objects.all()
        self.fields['permission_codenames'].choices = [
            (perm.codename, f"{perm.content_type.app_label}.{perm.codename}") 
            for perm in permissions
        ]

    def save(self, commit=True):
        group = super().save(commit=commit)
        if commit:
            # Limpiar permisos existentes y agregar nuevos
            group.permissions.clear()
            codenames = self.cleaned_data['permission_codenames']
            for codename in codenames:
                try:
                    perm = Permission.objects.get(codename=codename)
                    group.permissions.add(perm)
                except Permission.DoesNotExist:
                    pass
        return group
#----------------Login-------------------
class CustomAuthenticationForm(forms.Form):
    email = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        email = self.cleaned_data.get("email")
        password = self.cleaned_data.get("password")

        if email and password:
            user = authenticate(self.request, username=email, password=password)
            if user is None:
                raise forms.ValidationError("Correo o contraseña incorrectos.")
            if not user.is_active:
                raise forms.ValidationError("Esta cuenta está inactiva.")
            self.user = user
        return self.cleaned_data

    def get_user(self):
        return self.user
#--------------------Crear usuario -------------------
class CustomUserCreationForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['avatar'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['groups'].widget.attrs.update({
            'class': 'form-control selectpicker',
            'data-live-search': 'true',
        })
        self.fields['email'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['username'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['first_name'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['last_name'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['phone'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['password1'].widget.attrs.update({   
            'class': 'form-control'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control'
        })
    class Meta:
        model = CustomUser
        fields = ["avatar","email", "username", "first_name", "last_name", "phone", "password1", "password2", "is_staff", "is_active","groups"]

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("Este correo ya está registrado.")
        return email
    
#--------------------Actualizar Usuario -------------------
class CustomUserUpdateForm(forms.ModelForm):   # 👈 Cambié a ModelForm
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("current_user", None)
        super().__init__(*args, **kwargs)

        self.fields['email'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['username'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['first_name'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['last_name'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['phone'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['cover'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['avatar'].widget.attrs.update({
            'class': 'form-control'
        })
        if "is_staff" in self.fields:
            self.fields["is_staff"].widget.attrs.update({"class": "form-check-input"})

        # Si no es superusuario, quítale is_staff e is_active del form
        if user is not None and not user.is_superuser:
            self.fields.pop("is_staff", None)
            self.fields.pop("is_active", None)
        # Ojo: normalmente en un update no editas password aquí
        # si quieres mantener password1 y password2 deberías heredar de UserCreationForm
        # y definir fields = (...)
        
    class Meta:
        model = CustomUser
        fields = ("email", "username", "first_name", "last_name", "phone", "is_staff", "is_active","cover","avatar")
        

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ("email", "username", "first_name", "last_name", "phone", "is_staff", "is_active")


class SiteConfigurationForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['logo'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['logo_dark'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['favicon'].widget.attrs.update({
            'class': 'form-control'
        })

    class Meta:
        model = SiteConfiguration
        fields = "__all__"





#--------------------Formulario de proyecto -------------------
class proyectform(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['title'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['fecha_inicio'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['fecha_final'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['descripcion'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['status'].widget.attrs.update({   
            'class': 'form-control'
        })

    class Meta:
        model = project
        fields = "__all__"
        exclude = ['users']  # Excluir el campo users si no quieres que se edite desde el formulario
class proyectupdateform(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['title'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['users'].widget.attrs.update({
            'class': 'form-control selectpicker',
            'data-live-search': 'true',
        })
        self.fields['fecha_inicio'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['fecha_final'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['descripcion'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['status'].widget.attrs.update({   
            'class': 'form-control'
        })

    class Meta:
        model = project
        fields = "__all__"

#--------------------Formulario de destino turístico -------------------
class destinoform(forms.ModelForm):
    content = QuillFormField()  # Esto reemplaza tu widget 'form-control
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['nombre'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['pais'].widget.attrs.update({
            'class': 'form-control selectpicker',
            'data-live-search': 'true',
        })
        self.fields['descripcion'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['imagen'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['active'].widget.attrs.update({
            'class': 'form-check-input'
        })

    class Meta:
        model = destino
        fields = "__all__"
class productoform(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['nombre'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['destino'].widget.attrs.update({
            'class': 'form-control selectpicker',
            'data-live-search': 'true',
        })
        self.fields['tipo'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['precio'].widget.attrs.update({
            'class': 'form-control'
        })

    class Meta:
        model = producto
        fields = "__all__"
class paqueteform(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['nombre'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['image'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['productos'].widget.attrs.update({
            'class': 'selectpicker',  # ✅ Corregido: selectpicker
            'data-live-search': 'true',
            'title': 'Selecciona productos',
            'multiple': 'true',
        })
        self.fields['descripcion'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['precio_total'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['disponible'].widget.attrs.update({
            'class': 'form-check-input'
        })
        self.fields['duracion_dias'].widget.attrs.update({
            'class': 'form-control'
        })

    class Meta:
        model = paquete
        fields = "__all__"
        
class reservaform(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['cliente'].widget.attrs.update({
            'class': 'form-control selectpicker',
            'data-live-search': 'true',
        })
        self.fields['paquete'].widget.attrs.update({
            'class': 'form-control selectpicker',
            'data-live-search': 'true',
        })

        self.fields['metodo_pago'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['estado'].widget.attrs.update({
            'class': 'form-control'
        })

    class Meta:
        model = reserva
        fields = "__all__"

#-----------------gastronomia---------------------
class gastronomiaform(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['nombre'].widget.attrs.update({
            'class': 'form-control'
        })

        self.fields['descripcion'].widget.attrs.update({
            'class': 'form-control'
        })
        self.fields['imagen'].widget.attrs.update({
            'class': 'form-control'
        })

    class Meta:
        model = gastronomia
        fields = "__all__"