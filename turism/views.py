from pyexpat.errors import messages
from django.contrib.auth import  login, logout
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.urls import reverse, reverse_lazy
from .forms import *
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, FormView,RedirectView, DetailView
from turism.models import *
from django.contrib import messages

# Create your views here.
def site_config(request):
    # Obtener la configuración del sitio
    site_config = SiteConfiguration.objects.first()

    # Si el formulario se envía
    if request.method == 'POST':
        form = SiteConfigurationForm(request.POST, request.FILES, instance=site_config)
        if form.is_valid():
            form.save()
            return redirect('turism:site_configuration')  # Redirige para evitar reenvío del formulario

    else:
        form = SiteConfigurationForm(instance=site_config)

    return render(request, 'turism/config/config.html', {
        'site_config': site_config,
        'form': form
    })


class detView(TemplateView):
    template_name = "tourism/detalles.html"  # nombre de tu template

class expoView(TemplateView):
    template_name = "tourism/experiencias.html"  # nombre de tu template

class desView(ListView):
    template_name = "tourism/destinos.html"  # nombre de tu template

    def get(self, request):
        
        destination = destino.objects.filter(active=True)

        data = {
            'destination': destination
        }

        permisos = request.user.get_all_permissions()

        return render(request, self.template_name, data)
class gastro_list(ListView):
    template_name = "tourism/gastronomia.html"

    def get(self, request):
        Gastro = gastronomia.objects.all()

        data = {
            'package': Gastro,
        }

        permisos = request.user.get_all_permissions()

        return render(request, self.template_name, data)
class paqueView(ListView):
    template_name = "tourism/paquetes.html"

    def get(self, request):
        package = paquete.objects.all()

        # Contar cuántos tienen disponible=True y disponible=False
        disponibles = package.filter(disponible=True).count()
        no_disponibles = package.filter(disponible=False).count()

        data = {
            'package': package,
            'disponibles': disponibles,
            'no_disponibles': no_disponibles,
        }

        permisos = request.user.get_all_permissions()

        return render(request, self.template_name, data)
    
    
class HomeView(TemplateView):
    template_name = "tourism/tourism.html"  # nombre de tu template
    

class GrupoCreateView(LoginRequiredMixin, CreateView):
    model = Group
    form_class = GroupForm
    template_name = "accounts/user_rol/create.html"
    success_url = reverse_lazy('turism:roles')  # Usar reverse_lazy

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Si es POST, procesar los permisos manualmente
        if self.request.method == 'POST':
            kwargs.update({
                'data': self.request.POST.copy()
            })
        return kwargs

    def form_valid(self, form):
        # Guardar el grupo primero
        self.object = form.save()
        
        # Procesar permisos seleccionados
        permisos_codename = self.request.POST.getlist('permissions')
        print("Permisos seleccionados:", permisos_codename)
        
        for codename in permisos_codename:
            try:
                perm = Permission.objects.get(codename=codename)
                self.object.permissions.add(perm)
            except Permission.DoesNotExist:
                print(f"⚠️ Permiso no encontrado: {codename}")
        
        messages.success(self.request, "✅ Grupo creado correctamente!")
        return redirect(self.success_url)

    def form_invalid(self, form):
        messages.error(self.request, "❌ Error al crear el grupo. Verifica los datos.")
        print("Errores del formulario:", form.errors)
        return super().form_invalid(form)
class GrupoListView(LoginRequiredMixin,ListView):
    template_name = "accounts/user_rol/list.html"

    def get(self, request):
        
        Grupo = Group.objects.all()

        data = {
            'Grupo': Grupo
        }

        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:project")

#---------------------Login----------------------
class CustomLoginView(FormView):
    form_class = CustomAuthenticationForm
    template_name = "accounts/login.html"
    success_url = reverse_lazy('turism:home')

    def dispatch(self, request, *args, **kwargs):
        print("🔹 Entrando a dispatch")
        if request.user.is_authenticated:
            print("✅ Usuario ya autenticado:", request.user)
            return redirect(self.success_url)
        print("❌ Usuario no autenticado, mostrando formulario")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.get_user()
        print("👤 Usuario autenticado:", user)  # debug
        login(self.request, user)
        return super().form_valid(form)

    def get_success_url(self):
        url = self.request.GET.get("next") or self.success_url
        print("📌 get_success_url ->", url)
        return url

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Iniciar sesión'
        print("📝 Contexto agregado:", context)
        return context
#---------------------Logout----------------------
class LogoutRedirectView(RedirectView):
    pattern_name = 'turism:login'  # URL a la que se redirige después de cerrar sesión

    def dispatch(self, request, *args, **kwargs):
        logout(request)
        return super().dispatch(request, *args, **kwargs)
#---------------------Registro----------------------
class RegisterView(CreateView):
    model = CustomUser
    form_class = CustomUserCreationForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("turism:home")

    def form_valid(self, form):
        form.instance.is_active = True
        response = super().form_valid(form)
        # Loguear automáticamente al usuario después del registro
        login(self.request, self.object)
        return response
    def form_invalid(self, form):
        form.instance.is_active = True
        print("❌ Registro inválido")
        print("Errores:", form.errors)
        return super().form_invalid(form)
#---------------------Usuario----------------------
class UserListView(LoginRequiredMixin,ListView):
    #template_name = "logamex/departments/departaments.html"
    template_name = "users/list.html"

    def get(self, request):
        
        list_user = CustomUser.objects.all()

        data = {
            'list_user': list_user
        }

        permisos = request.user.get_all_permissions()

        if "turism.view_customuser" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:home")
            
            
#--------------------Crear usuario -------------------
class UserCreateView(LoginRequiredMixin,CreateView):
    model = CustomUser
    form_class = CustomUserCreationForm
    template_name = "users/create.html"   # 👈 plantilla para crear usuarios
    success_url = reverse_lazy("turism:user_list")
    
    def get_form_kwargs(self):
        kwargs = super(UserCreateView, self).get_form_kwargs()
        return kwargs

    def post(self, request, *args, **kwargs):
        form = CustomUserCreationForm(request.POST or None, request.FILES or None)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ ¡Usuario creado correctamente!")
        else:
            messages.error(request, "❌ Error al crear el usuario. Verifica los datos.")
        return redirect("turism:user_list")
#--------------------Actualizar Usuario -------------------
class UserUpdateView(LoginRequiredMixin,UpdateView):
    model = CustomUser
    form_class = CustomUserUpdateForm
    template_name = "users/update.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["current_user"] = self.request.user   # 👈 se lo pasamos al form
        return kwargs
    
    def form_valid(self, form):
        promesa = self.get_object()
        promesa.save()
        messages.success(self.request, "✅ Usuario actualizado correctamente!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('turism:user_list')

def delete_user(request, pk):
    user = get_object_or_404(CustomUser, id=pk)
    user.delete()
    messages.success(request, "✅ Usuario eliminado correctamente!")
    return redirect('turism:user_list')  # ruta a la lista de clientes

#-----------------perfil usuario----------------------
class ProfileView(LoginRequiredMixin, DetailView):
    model = CustomUser
    template_name = "accounts/profile/profile.html"
    context_object_name = "profile"

    def get_object(self, queryset=None):
        # Siempre devuelve el usuario autenticado
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Reservas del usuario
        reservas = (
            user.reservas
                .select_related("paquete")
                .prefetch_related("paquete__productos__destino")
                .order_by("-fecha_reserva")
        )

        reservas_activas = reservas.filter(estado="confirmada")

        # Destinos visitados (por reservas confirmadas)
        destinos_visitados = (
            destino.objects.filter(
                productos__paquetes__reservas__cliente=user,
                productos__paquetes__reservas__estado="confirmada",
            )
            .distinct()
        )

        # Puntos de fidelidad simple (ejemplo: 100 puntos por reserva confirmada)
        puntos_fidelidad = reservas_activas.count() * 100

        context.update({
            "reservas": reservas,
            "reservas_activas": reservas_activas,
            "reservas_activas_count": reservas_activas.count(),
            "destinos_visitados": destinos_visitados,
            "destinos_visitados_count": destinos_visitados.count(),
            "puntos_fidelidad": puntos_fidelidad,
            # Próximos viajes: reservas pendientes o confirmadas (máx 4)
            "proximas_reservas": reservas.filter(estado__in=["pendiente", "confirmada"])[:4],
        })
        return context
#---------------------Fin Usuario----------------------
#----------------------Proyecto----------------------
class ProyectListView(LoginRequiredMixin,ListView):
    template_name = "turism/proyects/list.html"

    def get(self, request):
        
        proyects = project.objects.all()

        data = {
            'proyects': proyects
        }

        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:project")

#----------------------creacion de proyecto----------------------
class projectCreateView(LoginRequiredMixin, CreateView):
    model = project
    form_class = proyectform
    template_name = "turism/proyects/create.html"
    success_url = reverse_lazy("turism:projects")

    def post(self, request, *args, **kwargs):
        form = proyectform(request.POST or None, request.FILES or None)
        if form.is_valid():
            project = form.save(commit=False)
            project.save()
            print("la informacion es correcta",project)
            messages.success(request, "✅ Proyecto creado correctamente!")
        else:
            messages.error(request, "❌ Error al crear el proyecto. Verifica los datos.")
            print(form.errors)  # 👈 útil para debug
        return redirect("turism:projects")

class ProjectUpdateView(LoginRequiredMixin,UpdateView):
    model = project
    form_class = proyectupdateform
    template_name = "turism/proyects/update.html"

    def form_valid(self, form):
        promesa = self.get_object()
        promesa.save()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('turism:projects')

def delete_proyect(request, pk):
    projecto = get_object_or_404(project, id=pk)
    projecto.delete()
    return redirect('turism:projects') 

#----------------------Fin Proyecto----------------------
#---------------------Trabajo de clase----------------------
# 🌍 Destino turístic o
#----------------------Proyecto----------------------
class DestinoListView(LoginRequiredMixin,ListView):
    template_name = "turism/destination/list.html"

    def get(self, request):
        
        destination = destino.objects.all()

        data = {
            'destination': destination
        }

        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:project")
class DestinoKanbanView(LoginRequiredMixin,ListView):
    template_name = "turism/destination/kanban.html"

    def get(self, request):
        
        destination = destino.objects.all()

        data = {
            'destination': destination
        }

        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:project")

class DestinoCreateView(LoginRequiredMixin, CreateView):
    model = destino
    form_class = destinoform
    template_name = "turism/destination/create.html"
    success_url = reverse_lazy("turism:destinations")

    def post(self, request, *args, **kwargs):
        form = self.get_form()
        if form.is_valid():
            destino = form.save()
            messages.success(request, "✅ Destino creado correctamente!")
            return redirect(self.success_url)
        else:
            messages.error(request, "❌ Error al crear el Destino. Verifica los datos.")
            print(form.errors)
        return redirect("turism:destinations")

class DestinoUpdateView(LoginRequiredMixin,UpdateView):
    model = destino
    form_class = destinoform
    template_name =  "turism/destination/update.html"

    def form_valid(self, form):
        promesa = self.get_object()
        promesa.save()
        messages.success(self.request, "✅ Destino actualizado correctamente!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('turism:destinations')

def delete_destino(request, pk):
    des = get_object_or_404(destino, id=pk)
    des.delete()
    messages.success(request, "✅ Destino eliminado correctamente!")
    return redirect('turism:destinations')


# 🌍 Destino turístic o
#----------------------Producto----------------------
class ProductoListView(LoginRequiredMixin,ListView):
    template_name = "turism/product/list.html"

    def get(self, request):
        
        product = producto.objects.all()

        data = {
            'product': product
        }

        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:project")

class ProductoCreateView(LoginRequiredMixin, CreateView):
    model = producto
    form_class = productoform
    template_name = "turism/product/create.html"
    success_url = reverse_lazy("turism:products")

    def post(self, request, *args, **kwargs):
        form = self.get_form()
        if form.is_valid():
            destino = form.save()
            messages.success(request, "✅ Producto creado correctamente!")
            return redirect(self.success_url)
        else:
            messages.error(request, "❌ Error al crear el producto. Verifica los datos.")
            print(form.errors)
        return redirect("turism:destinations")

class ProductoUpdateView(LoginRequiredMixin,UpdateView):
    model = producto
    form_class = productoform
    template_name =  "turism/product/update.html"

    def form_valid(self, form):
        promesa = self.get_object()
        promesa.save()
        messages.success(self.request, "✅ Producto actualizado correctamente!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('turism:products')

def delete_producto(request, pk):
    pro = get_object_or_404(producto, id=pk)
    pro.delete()
    messages.success(request, "✅ Producto eliminado correctamente!")
    return redirect('turism:products')
#----------------------paquete----------------------
class PaqueteListView(LoginRequiredMixin,ListView):
    template_name = "turism/package/list.html"

    def get(self, request):
        
        package = paquete.objects.all()

        data = {
            'package': package
        }

        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:project")
class PaqueteKanbantView(LoginRequiredMixin, ListView):
    template_name = "turism/package/kanban2.html"

    def get(self, request):
        package = paquete.objects.all()

        # Contar cuántos tienen disponible=True y disponible=False
        disponibles = package.filter(disponible=True).count()
        no_disponibles = package.filter(disponible=False).count()

        data = {
            'package': package,
            'disponibles': disponibles,
            'no_disponibles': no_disponibles,
        }

        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:project")

class PaqueteCreateView(LoginRequiredMixin, CreateView):
    model = paquete
    form_class = paqueteform
    template_name = "turism/package/create.html"
    success_url = reverse_lazy("turism:packages")

    def post(self, request, *args, **kwargs):
        form = self.get_form()
        if form.is_valid():
            destino = form.save()
            messages.success(request, "✅ Paquete creado correctamente!")
            return redirect(self.success_url)
        else:
            messages.error(request, "❌ Error al crear. Verifica los datos.")
            print(form.errors)
        return redirect("turism:packages")

class PaqueteUpdateView(LoginRequiredMixin,UpdateView):
    model = paquete
    form_class = paqueteform
    template_name =  "turism/package/update.html"

    def form_valid(self, form):
        promesa = self.get_object()
        promesa.save()
        messages.success(self.request, "✅ Paquete actualizado correctamente!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('turism:packages')

def delete_paquete(request, pk):
    obj = get_object_or_404(paquete, id=pk)
    nombre = obj.nombre  # opcional, para mostrar el nombre
    obj.delete()
    messages.success(request, f"Paquete «{nombre}» eliminado correctamente.")
    return redirect('turism:packages')
#----------------------Reservacion----------------------
class ReservaListView(LoginRequiredMixin,ListView):
    template_name = "turism/reservation/list.html"

    def get(self, request):
        
        reser = reserva.objects.all()

        data = {
            'reser': reser
        }

        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:project")

class ReservaCreateView(LoginRequiredMixin, CreateView):
    model = reserva
    form_class = reservaform
    template_name = "turism/reservation/create.html"
    success_url = reverse_lazy("turism:reservations")

    def post(self, request, *args, **kwargs):
        form = self.get_form()
        if form.is_valid():
            destino = form.save()
            messages.success(request, "✅ Reservación creado correctamente!")
            return redirect(self.success_url)
        else:
            messages.error(request, "❌ Error al crear. Verifica los datos.")
            print(form.errors)
        return redirect("turism:reservations")

class ReservaUpdateView(LoginRequiredMixin,UpdateView):
    model = reserva
    form_class = reservaform
    template_name =  "turism/reservation/update.html"

    def form_valid(self, form):
        promesa = self.get_object()
        promesa.save()
        messages.success(self.request, "✅ Reserva actualizada correctamente!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('turism:reservations')

def delete_reserva(request, pk):
    pro = get_object_or_404(reserva, id=pk)
    pro.delete()
    messages.success(request, "✅ Reserva eliminada correctamente!")
    return redirect('turism:reservations')


class ReservaKanbanCreateView(LoginRequiredMixin, CreateView):
    model = reserva
    form_class = reservaform
    template_name = "turism/package/reserva_user.html"
    success_url = reverse_lazy("turism:reservations")

    def post(self, request, *args, **kwargs):
        form = self.get_form()
        if form.is_valid():
            reserva_obj = form.save(commit=False)
            # Asignar cliente logueado
            reserva_obj.cliente = request.user
            # Asignar paquete si viene por URL
            p_id = kwargs.get('p_id')
            if p_id:
                reserva_obj.paquete_id = p_id
            reserva_obj.save()

            messages.success(request, "✅ Reserva creada correctamente!")
            return redirect(self.success_url)
        else:
            messages.error(request, "❌ Error al crear la reserva. Verifica los datos.")
            print(form.errors)
            self.object = None  # <--- clave para evitar el error
            return redirect('turism:reservations')


#----------------------Gastronomia----------------------
class GastroListView(LoginRequiredMixin,ListView):
    template_name = "turism/gastro/list.html"
    def get(self, request):
        reser = gastronomia.objects.all()
        data = {
            'reser': reser
        }
        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:gastronomies")
class GastroKanbanView(LoginRequiredMixin,ListView):
    template_name = "turism/gastro/list.html"
    def get(self, request):
        reser = gastronomia.objects.all()
        data = {
            'reser': reser
        }
        permisos = request.user.get_all_permissions()

        if "turism.view_project" in permisos:
            return render(request, self.template_name, data)
        else:
            return redirect("turism:gastronomies")



class GastroCreateView(LoginRequiredMixin, CreateView):
    model = gastronomia
    form_class = gastronomiaform
    template_name = "turism/gastro/create.html"
    success_url = reverse_lazy("turism:gastronomies")

    def post(self, request, *args, **kwargs):
        form = self.get_form()
        if form.is_valid():
            destino = form.save()
            messages.success(request, "✅ Creado correctamente!")
            return redirect(self.success_url)
        else:
            messages.error(request, "❌ Error al crear. Verifica los datos.")
            print(form.errors)
        return redirect("turism:gastronomies")



class GastroUpdateView(LoginRequiredMixin,UpdateView):
    model = gastronomia
    form_class = gastronomiaform
    template_name =  "turism/gastro/update.html"

    def form_valid(self, form):
        promesa = self.get_object()
        promesa.save()
        messages.success(self.request, "✅ Actualizada correctamente!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('turism:gastronomies')



def delete_gastro(request, pk):
    pro = get_object_or_404(gastronomia, id=pk)
    pro.delete()
    messages.success(request, "✅ Eliminada correctamente!")
    return redirect('turism:gastronomies')


