from django.apps import AppConfig


class LivragoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'livrago'

from django.apps import AppConfig

class LivragoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'livrago'

    def ready(self):
        
        import livrago.signals
