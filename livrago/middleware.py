from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages

class SessionRoleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Liste des URLs qui nécessitent un rôle spécifique
        client_urls = ['/checkout/', '/panier/', '/panier-json/']
        livreur_urls = ['/livreur/dashboard/', '/livreur/livraisons/', '/livreur/profile/']
        
        path = request.path
        
        if request.user.is_authenticated:
            # Vérifier si l'URL nécessite un rôle spécifique
            if any(path.startswith(url) for url in client_urls) and request.user.role != 'client':
                messages.warning(request, "Vous avez été déconnecté de votre session client. Veuillez vous reconnecter.")
                return redirect('livrago:login')
            elif any(path.startswith(url) for url in livreur_urls) and request.user.role != 'livreur':
                messages.warning(request, "Vous avez été déconnecté de votre session livreur. Veuillez vous reconnecter.")
                return redirect('livrago:livreur_login')

        response = self.get_response(request)
        return response 