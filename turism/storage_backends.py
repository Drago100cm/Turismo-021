# storage_backends.py
from django.conf import settings
from django.core.files.storage import FileSystemStorage
import os

class StaticStorage(FileSystemStorage):
    def __init__(self, *args, **kwargs):
        # Definir la ruta donde quieres almacenar los archivos
        kwargs['location'] = os.path.join(settings.BASE_DIR, 'static', 'images')  # Ruta a la carpeta 'static/images'
        kwargs['base_url'] = '/static/images/'  # La URL pública para acceder a estos archivos
        super().__init__(*args, **kwargs)
