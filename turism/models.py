from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin, Group, Permission
from django_quill.fields import QuillField
from config import settings
from .storage_backends import StaticStorage

PAGO_CHOICES = (
    ("tranferencia", "transferencia"),
    ("tarjeta", "tarjeta"),
    ("efectivo", "efectivo"),
)


class CustomUserManager(BaseUserManager):
    def create_user(self, email, username, first_name, last_name, phone=None, password=None, **extra_fields):
        if not email:
            raise ValueError("Users must have an email address")
        if not username:
            raise ValueError("Users must have a username")

        email = self.normalize_email(email)
        user = self.model(
            email=email,
            username=username,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            is_active=True,  # 👈 Muy importante
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, first_name, last_name, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        return self.create_user(
            email=email,
            username=username,
            first_name=first_name,
            last_name=last_name,
            password=password,
            **extra_fields
        )
        
class SiteConfiguration(models.Model):
    logo = models.ImageField(upload_to='logo/', blank=True, null=True, storage=StaticStorage())
    logo_dark = models.ImageField(upload_to='logo_dark/', blank=True, null=True, storage=StaticStorage())
    favicon = models.ImageField(upload_to='favicon/', blank=True, null=True, storage=StaticStorage())
    
    def __str__(self):
        return "Configuración del sitio"

class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)  # login field
    username = models.CharField(max_length=50, unique=False)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=15, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    birthdate = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    cover = models.ImageField(upload_to='turism/user/profile/', null=True, blank=True)
    avatar = models.ImageField(upload_to='turism/user/avatar/', null=True, blank=True)
    # Evitar conflictos con auth.User
    groups = models.ManyToManyField(Group,related_name="customuser_set",blank=True,help_text="The groups this user belongs to.",verbose_name="groups",)
    user_permissions = models.ManyToManyField(Permission,related_name="customuser_set",blank=True,help_text="Specific permissions for this user.",verbose_name="user permissions",)

    objects = CustomUserManager()

    USERNAME_FIELD = "email"  # login con email
    REQUIRED_FIELDS = ["username","first_name", "last_name"]

    def __str__(self):
        return self.email

# Create your models here.
class tasks(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('canceled', 'Canceled'),
    ]

    #collaborators = models.ManyToManyField(User, related_name="tasks")
    title= models.CharField(max_length=200,null=True, blank=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)   # automatically set on creation
    finished_at = models.DateTimeField(null=True, blank=True)  
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"Task: {self.description[:30]} - {self.status}"
    
#-------------project-----------------
STATUS_CHOICES = ( 
    ("pendiente", "Pendiente"), 
    ("en_progreso", "En progreso"), 
    ("finalizado", "Finalizado"), )

class project(models.Model): 
    users = models.ManyToManyField( settings.AUTH_USER_MODEL, related_name="projects", verbose_name="Usuarios" ) 
    title = models.CharField(max_length=255, verbose_name="Título") 
    fecha_inicio = models.DateField(verbose_name="Fecha de inicio") 
    fecha_final = models.DateField(verbose_name="Fecha final") 
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción") 
    status = models.CharField( max_length=20, choices=STATUS_CHOICES, default="pendiente", verbose_name="Estado" ) 
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self): 
        return self.title
#-----------------trabajo de clase---------------------

# 🌍 Destino turístico
class destino(models.Model):
    nombre = models.CharField(max_length=100)
    pais = models.CharField(max_length=100)
    active = models.BooleanField(default=True)
    descripcion = models.TextField(blank=True, null=True)
    imagen = models.ImageField(upload_to="turism/destinos", blank=True, null=True)
    content = QuillField(blank=True, null=True)  # Campo enriquecido con Quill
    def __str__(self):
        return f"{self.nombre} - {self.pais}"


# 🏨 Producto individual (ej: vuelo, hotel, tour)
class producto(models.Model):
    TIPOS = [
        ("vuelo", "Vuelo"),
        ("hotel", "Hotel"),
        ("tour", "Tour"),
    ]
    nombre = models.CharField(max_length=150)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    destino = models.ForeignKey(destino, on_delete=models.CASCADE, related_name="productos")

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"


# 🎁 Paquete turístico (agrupa varios productos)
class paquete(models.Model):
    nombre = models.CharField(max_length=150)
    image= models.ImageField(upload_to="turism/paquetes/", blank=True, null=True)
    descripcion = models.TextField(blank=True, null=True)
    productos = models.ManyToManyField(producto, related_name="paquetes")
    precio_total = models.DecimalField(max_digits=12, decimal_places=2)
    duracion_dias = models.PositiveIntegerField(default=1)
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} - ${self.precio_total}"


# 📅 Reserva de un paquete
class reserva(models.Model):
    ESTADOS = [
        ("pendiente", "Pendiente"),
        ("confirmada", "Confirmada"),
        ("cancelada", "Cancelada"),
    ]
    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservas",null=True, blank=True)
    paquete = models.ForeignKey(paquete, on_delete=models.CASCADE, related_name="reservas")
    fecha_reserva = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="confirmada")
    metodo_pago = models.CharField(max_length=20, choices=PAGO_CHOICES, default="tranferencia")

    def __str__(self):
        return f"Reserva de {self.paquete.nombre} ({self.estado})"


# 📝 Interacción con el cliente
class interaccion(models.Model):
    TIPOS = [
        ("llamada", "Llamada"),
        ("email", "Email"),
        ("reunion", "Reunión"),
    ]
    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interacciones",null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    notas = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.fecha.strftime('%Y-%m-%d')}"
    
class gastronomia(models.Model):
    nombre = models.CharField(max_length=100)
    pais_origen = models.CharField(max_length=100,null=True, blank=True)
    descripcion = models.TextField(blank=True, null=True)
    imagen= models.ImageField(upload_to="turism/gastronomia", blank=True, null=True)

    def __str__(self):
        return f"{self.nombre} - {self.pais_origen}"