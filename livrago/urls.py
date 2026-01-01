from django.urls import path, include
from django.views.generic import RedirectView
from . import views
from django.contrib import admin

app_name = 'livrago'

urlpatterns = [
    # URLs publiques
    path('', views.home, name='home'),
    path('home/', views.home, name='home'),

    path('admin/', admin.site.urls),  
    path('adminpage/', include('adminpage.urls')),

    # URLs pour les clients
    path('produits/', views.ProduitListView.as_view(), name='produit_list'),
    path('recherche-produits/', views.recherche_produits, name='recherche_produits'),
    path('ajouter-au-panier/', views.ajouter_au_panier, name='ajouter_au_panier'),
    path('produit-details/<int:produit_id>/', views.produit_details, name='produit_details'),
    path('panier-json/', views.panier_json, name='panier_json'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/update-username/', views.update_username, name='update_username'),
    path('profile/update-email/', views.update_email, name='update_email'),
    path('profile/update-phone/', views.update_phone, name='update_phone'),
    path('profile/update-password/', views.update_password, name='update_password'),
    path('profile/past-orders/', views.past_orders, name='past_orders'),
    path('annuler-commande/<str:numero_commande>/', views.annuler_commande, name='annuler_commande'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/', views.order_confirmation, name='order_confirmation'),

    # URLs pour les livreurs
    path('livreur', RedirectView.as_view(pattern_name='livrago:livreur_home'), name='livreur_no_slash'),
    path('livreur/', RedirectView.as_view(pattern_name='livrago:livreur_home'), name='livreur'),
    path('livreur/register/', views.livreur_register, name='livreur_register'),
    path('livreur/login/', views.livreur_login, name='livreur_login'),
    path('livreur/dashboard/', views.livreur_dashboard, name='livreur_dashboard'),
    path('livreur/home/', views.livreur_home, name='livreur_home'),
    path('livreur/profile/', views.livreur_profile, name='livreur_profile'),
    path('livreur/profile/update-username/', views.livreur_update_username, name='livreur_update_username'),
    path('livreur/profile/update-email/', views.livreur_update_email, name='livreur_update_email'),
    path('livreur/profile/update-phone/', views.livreur_update_phone, name='livreur_update_phone'),
    path('livreur/profile/update-password/', views.livreur_update_password, name='livreur_update_password'),
    path('livreur/livraisons/', views.livreur_livraisons, name='livreur_livraisons'),
    path('livreur/livraison/<int:livraison_id>/accepter/', views.accepter_livraison, name='accepter_livraison'),
    path('livreur/livraison/<int:livraison_id>/decliner/', views.decliner_livraison, name='decliner_livraison'),
    path('livreur/livraison/<int:livraison_id>/marquer-livree/', views.marquer_livree, name='marquer_livree'),
    path('livreur/toggle-availability/', views.toggle_availability, name='toggle_availability'),
    path('check-user-role/', views.check_user_role, name='check_user_role'),
    path('set-checkout-intent/', views.set_checkout_intent, name='set_checkout_intent'),
] 