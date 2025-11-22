"""Context processors para la app `turism`.

Proporciona `site_config` y URLs útiles para usar en templates.
"""
from typing import Dict

from django.conf import settings

from .models import SiteConfiguration


def site_configuration(request) -> Dict:
    """Devuelve la configuración del sitio (logo, logo_dark, favicon) para todas las plantillas.

    - Busca el primer objeto `SiteConfiguration` (esta app lo usa como singleton simple).
    - Expone `site_config` (objeto o None) y claves con URLs para facilitar su uso en templates:
      `SITE_LOGO_URL`, `SITE_LOGO_DARK_URL`, `SITE_FAVICON_URL`.
    """
    cfg = None
    try:
        cfg = SiteConfiguration.objects.first()
    except Exception:
        # Si la base de datos no está lista o no hay migraciones aplicadas,
        # devolvemos valores por defecto vacíos para no romper las plantillas.
        cfg = None

    def url_of(field):
        try:
            val = getattr(cfg, field) if cfg else None
            return val.url if val else ''
        except Exception:
            return ''

    return {
        'site_config': cfg,
        'SITE_LOGO_URL': url_of('logo'),
        'SITE_LOGO_DARK_URL': url_of('logo_dark'),
        'SITE_FAVICON_URL': url_of('favicon'),
    }
