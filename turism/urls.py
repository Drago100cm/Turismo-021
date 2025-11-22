from django.urls import path
from .views import *
from turism import views

app_name = "turism"  # 👈 esto es obligatorio si vas a usar namespace


urlpatterns = [
    path('site_configuration/', views.site_config, name='site_configuration'),
    path('', HomeView.as_view(), name='home'),
    path('destinos/', desView.as_view(), name='destinos'),
    path('experiencias/', expoView.as_view(), name='experiencias'),
    path('paquetes/', paqueView.as_view(), name='paquetes'),
    path('detalles/', detView.as_view(), name='detalles'),
    
    
    #---------------------Trabajo de clase----------------------
    #------------------Destino turístico----------------------
    path("destinations/", DestinoListView.as_view(), name="destinations"),
    path("destinations_kanban/", DestinoKanbanView.as_view(), name="destinations_kanban"),
    path("destination_create", DestinoCreateView.as_view(), name="destination_create"),
    path("destination_edit/<int:pk>", DestinoUpdateView.as_view(), name="destination_edit"),
    path("destination_delete/<int:pk>", views.delete_destino, name="destination_delete"),
    
    #------------------Producto individual----------------------
    path("products/", ProductoListView.as_view(), name="products"),
    path("product_create", ProductoCreateView.as_view(), name="product_create"),
    path("product_edit/<int:pk>", ProductoUpdateView.as_view(), name="product_edit"),
    path("product_delete/<int:pk>", views.delete_producto, name="product_delete"),
    #------------------Paquete turístico----------------------
    path("packages/", PaqueteListView.as_view(), name="packages"),
    path("kanban_packages/", PaqueteKanbantView.as_view(), name="kanban_packages"),
    path("package_create", PaqueteCreateView.as_view(), name="package_create"),
    path("package_edit/<int:pk>", PaqueteUpdateView.as_view(), name="package_edit"),
    path("package_delete/<int:pk>", views.delete_paquete, name="package_delete"),
    #------------------Reserva de un paquete----------------------
    path("reservations/", ReservaListView.as_view(), name="reservations"),
    path('reserva_user/<int:p_id>/', ReservaKanbanCreateView.as_view(), name='reserva_user'),
    path("reservation_create", ReservaCreateView.as_view(), name="reservation_create"),
    path("reservation_edit/<int:pk>", ReservaUpdateView.as_view(), name="reservation_edit"),
    path("reservation_delete/<int:pk>", views.delete_reserva, name="reservation_delete"),
    
    #------------------Gastronomía----------------------
    path("gastronomies/", GastroListView.as_view(), name="gastronomies"),
    path("gastronomies_kanban/", gastro_list.as_view(), name="gastronomies_kanban"),
    path("gastronomy_create", GastroCreateView.as_view(), name="gastronomy_create"),
    path("gastronomy_edit/<int:pk>", GastroUpdateView.as_view(), name="gastronomy_edit"),
    path("gastronomy_delete/<int:pk>", views.delete_gastro, name="gastronomy_delete"),
    #---------------------Fin Trabajo de clase----------------------
    
    
    
    
    
    path("login/", CustomLoginView.as_view(), name="login"),
    path('logout/', LogoutRedirectView.as_view(), name='logout'),
    path("Registro/", RegisterView.as_view(), name="registro"),
    #---------------------Rol de usuario----------------------
    path("role_create", GrupoCreateView.as_view(), name="role_create"),
    path("roles/", GrupoListView.as_view(), name="roles"),
    
    #---------------------Usuario----------------------
    path("users/", UserListView.as_view(), name="user_list"),
    path("user_create", UserCreateView.as_view(), name="user_create"),
    path("user_edit/<int:pk>", UserUpdateView.as_view(), name="user_edit"),
    path("user_delete/<int:pk>", views.delete_user, name="user_delete"),
    path('profil/<int:pk>/', ProfileView.as_view(), name='profil'),
    #---------------------Fin Usuario----------------------
    
    #----------------------Proyecto----------------------
    path("projects/", ProyectListView.as_view(), name="projects"),
    path("project_create", projectCreateView.as_view(), name="project_create"),
    path("project_edit/<int:pk>", ProjectUpdateView.as_view(), name="project_edit"),
    path("project_delete/<int:pk>", views.delete_proyect, name="project_delete"),
    #----------------------Fin Proyecto----------------------
]