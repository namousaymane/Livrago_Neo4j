from django.urls import path, include
from django.shortcuts import redirect
from . import views

def redirect_to_login(request):
    return redirect('admin_login')

urlpatterns = [
  # Ton panel admin personnalisé
    path('', redirect_to_login),
    path('login/', views.login_view, name='admin_login'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('produits/', views.produit_list, name='produit_list'),
    path('produits/create/', views.produit_create, name='produit_create'),
    path('produits/<int:pk>/edit/', views.produit_edit, name='produit_edit'),
    path('produits/<int:pk>/delete/', views.produit_delete, name='produit_delete'),
    path('commandes/', views.commandes_list, name='commandes_list'),
    path('commandes/<int:commande_id>/', views.commande_detail, name='commande_detail'),
    path('commandes/<int:commande_id>/update/', views.commande_update, name='commande_update'),
    path('commandes/<int:commande_id>/delete/', views.commande_delete, name='commande_delete'),
    path('logout/', views.logout_view, name='admin_logout'),
    path('profile/', views.admin_profile, name='admin_profile'),
    
    # URLs pour la gestion des utilisateurs
    path('users/', views.users_list, name='users_list'),
    path('users/add/', views.user_add, name='user_add'),
    path('users/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:user_id>/delete/', views.user_delete, name='user_delete'),
    
    # Gestion des livraisons
    path('livraisons/', views.livraisons_list, name='livraisons_list'),
    path('livraisons/<int:livraison_id>/', views.livraison_detail, name='livraison_detail'),
    path('livraisons/<int:livraison_id>/assigner/', views.assigner_livreur, name='assigner_livreur'),
    path('livraisons/<int:livraison_id>/status/', views.update_livraison_status, name='update_livraison_status'),
    path('commandes/<int:commande_id>/creer-livraison/', views.creer_livraison, name='creer_livraison'),
    
    # Gestion des livreurs
    path('livreurs/', views.livreurs_list, name='livreurs_list'),
    path('livreurs/add/', views.livreur_add, name='livreur_add'),
    path('livreurs/<int:livreur_id>/', views.livreur_detail, name='livreur_detail'),
    path('livreurs/<int:livreur_id>/edit/', views.livreur_edit, name='livreur_edit'),
    path('livreurs/<int:livreur_id>/delete/', views.livreur_delete, name='livreur_delete'),
] 