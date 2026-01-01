from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from livrago.models import Produit, Commande, LigneCommande, User, Livraison
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.db import transaction
from .forms import ProduitForm
from django.utils import timezone
from datetime import datetime
from django.db.models import Q
from django.http import JsonResponse

def is_admin(user):
    return user.is_staff or user.is_superuser

# Create your views here.

@never_cache
def login_view(request):
    # Si l'utilisateur est connecté mais n'est pas admin, le déconnecter
    if request.user.is_authenticated and not (request.user.is_staff or request.user.is_superuser):
        logout(request)
        messages.error(request, "Vous n'avez pas les permissions d'administrateur.")

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_staff or user.is_superuser:
                login(request, user)
                messages.success(request, "Connexion réussie!")
                return redirect('admin_dashboard')
            else:
                messages.error(request, "Vous n'avez pas les permissions d'administrateur.")
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
    
    return render(request, 'adminpage/login.html')

@never_cache
@login_required
def admin_dashboard(request):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    # Vérifier si l'utilisateur est authentifié
    if not request.user.is_authenticated:
        messages.error(request, "Veuillez vous connecter pour accéder au tableau de bord.")
        return redirect('admin_login')
    
    # Récupérer les paramètres de filtrage
    search_query = request.GET.get('search', '')
    category_filter = request.GET.get('category', '')
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    
    # Filtrer les produits
    produits = Produit.objects.all()
    
    if search_query:
        produits = produits.filter(nom__icontains=search_query)
    
    if category_filter:
        produits = produits.filter(categorie=category_filter)
    
    if price_min:
        produits = produits.filter(prix__gte=price_min)
    
    if price_max:
        produits = produits.filter(prix__lte=price_max)
    
    # Récupérer toutes les catégories uniques pour le filtre
    categories = Produit.objects.values_list('categorie', flat=True).distinct()
    
    # Statistiques
    total_produits = Produit.objects.count()
    total_commandes = Commande.objects.count()
    total_livraisons = Livraison.objects.count()
    total_users = User.objects.filter(is_superuser=False).count()
    
    response = render(request, 'adminpage/dashboard.html', {
        'produits': produits,
        'total_produits': total_produits,
        'total_commandes': total_commandes,
        'total_livraisons': total_livraisons,
        'total_users': total_users,
        'categories': categories,
        'search_query': search_query,
        'category_filter': category_filter,
        'price_min': price_min,
        'price_max': price_max,
    })
    
    # Ajouter des en-têtes pour empêcher la mise en cache
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response

@login_required
def produit_list(request):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    # Récupérer les paramètres de filtrage
    search_query = request.GET.get('search', '')
    category_filter = request.GET.get('category', '')
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    
    # Filtrer les produits
    produits = Produit.objects.all()
    
    if search_query:
        produits = produits.filter(nom__icontains=search_query)
    
    if category_filter:
        produits = produits.filter(categorie=category_filter)
    
    if price_min:
        try:
            price_min = float(price_min)
            produits = produits.filter(prix__gte=price_min)
        except ValueError:
            messages.error(request, "Prix minimum invalide")
    
    if price_max:
        try:
            price_max = float(price_max)
            produits = produits.filter(prix__lte=price_max)
        except ValueError:
            messages.error(request, "Prix maximum invalide")
    
    # Récupérer toutes les catégories uniques pour le filtre
    categories = Produit.objects.values_list('categorie', flat=True).distinct()
    
    context = {
        'produits': produits,
        'categories': categories,
        'search_query': search_query,
        'category_filter': category_filter,
        'price_min': price_min,
        'price_max': price_max,
    }
    
    return render(request, 'adminpage/produit_list.html', context)

@login_required
def produit_create(request):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    if request.method == 'POST':
        nom = request.POST.get('nom')
        description = request.POST.get('description')
        prix = request.POST.get('prix')
        quantite = request.POST.get('quantite')
        categorie = request.POST.get('categorie')
        image = request.FILES.get('image')

        if all([nom, description, prix, quantite, categorie, image]):
            produit = Produit.objects.create(
                nom=nom,
                description=description,
                prix=prix,
                quantite=quantite,
                categorie=categorie,
                image=image
            )
            messages.success(request, 'Produit créé avec succès!')
            return redirect('produit_list')
        else:
            messages.error(request, 'Veuillez remplir tous les champs.')
    
    return render(request, 'adminpage/produit_create.html')

@login_required
def produit_edit(request, pk):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    produit = get_object_or_404(Produit, pk=pk)
    
    if request.method == 'POST':
        produit.nom = request.POST.get('nom')
        produit.description = request.POST.get('description')
        produit.prix = request.POST.get('prix')
        produit.quantite = request.POST.get('quantite')
        produit.categorie = request.POST.get('categorie')
        
        if 'image' in request.FILES:
            produit.image = request.FILES['image']
        
        produit.save()
        messages.success(request, 'Produit mis à jour avec succès!')
        return redirect('admin_dashboard')
    
    return render(request, 'adminpage/produit_edit.html', {'produit': produit})

@login_required
def produit_delete(request, pk):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    produit = get_object_or_404(Produit, pk=pk)
    if request.method == 'POST':
        try:
            produit.delete()
            messages.success(request, 'Produit supprimé avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur lors de la suppression du produit: {str(e)}')
        return redirect('produit_list')
    
    return redirect('produit_list')

@never_cache
@require_http_methods(["POST"])
def logout_view(request):
    if request.user.is_authenticated:
        # Déconnecter l'utilisateur
        logout(request)
        # Effacer complètement la session
        request.session.flush()
        # Effacer tous les cookies de session
        request.session.delete()
        messages.success(request, "Vous avez été déconnecté avec succès.")
    
    response = redirect('admin_login')
    # Ajouter des en-têtes pour empêcher la mise en cache
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response

@login_required
def admin_profile(request):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')
        
        # Vérifier l'ancien mot de passe
        if not request.user.check_password(old_password):
            messages.error(request, "L'ancien mot de passe est incorrect.")
            return redirect('admin_profile')
        
        # Vérifier que les nouveaux mots de passe correspondent
        if new_password1 != new_password2:
            messages.error(request, "Les nouveaux mots de passe ne correspondent pas.")
            return redirect('admin_profile')
        
        # Vérifier la complexité du mot de passe
        if len(new_password1) < 8:
            messages.error(request, "Le mot de passe doit contenir au moins 8 caractères.")
            return redirect('admin_profile')
        
        try:
            # Mettre à jour le mot de passe
            request.user.set_password(new_password1)
            request.user.save()
            
            # Mettre à jour la session pour éviter la déconnexion
            update_session_auth_hash(request, request.user)
            
            messages.success(request, "Votre mot de passe a été mis à jour avec succès.")
            return redirect('admin_profile')
        except Exception as e:
            messages.error(request, f"Une erreur est survenue lors de la mise à jour du mot de passe : {str(e)}")
            return redirect('admin_profile')
    
    return render(request, 'adminpage/profile.html')

@login_required
def commandes_list(request):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    # Récupérer les paramètres de filtrage
    date_filter = request.GET.get('date')
    statut_filter = request.GET.get('statut')
    
    # Filtrer les commandes
    commandes = Commande.objects.all().order_by('-date_commande')
    
    if date_filter:
        try:
            date = datetime.strptime(date_filter, '%Y-%m-%d')
            commandes = commandes.filter(date_commande__date=date)
        except ValueError:
            messages.error(request, "Format de date invalide")
    
    if statut_filter:
        commandes = commandes.filter(statut=statut_filter)
    
    context = {
        'commandes': commandes,
        'date': date_filter,
        'statut_filter': statut_filter,
    }
    
    return render(request, 'adminpage/commandes_list.html', context)

@login_required
def commande_detail(request, commande_id):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    commande = get_object_or_404(Commande, id=commande_id)
    lignes = LigneCommande.objects.filter(commande=commande)
    # Calculer le sous_total pour chaque ligne
    for ligne in lignes:
        ligne.sous_total = ligne.quantite * ligne.produit.prix
    return render(request, 'adminpage/commande_detail.html', {
        'commande': commande,
        'lignes': lignes
    })

    

@login_required
def commande_update(request, commande_id):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    commande = get_object_or_404(Commande, id=commande_id)
    
    if request.method == 'POST':
        statut = request.POST.get('statut')
        paiement_statut = request.POST.get('paiement_statut')
        adresse_livraison = request.POST.get('adresse_livraison', commande.adresse_livraison)
        
        with transaction.atomic():
            if statut in ['En préparation', 'En livraison', 'Livrée', 'Annulée']:
                # Si le statut passe à "En livraison" et qu'il n'y a pas encore de livraison associée
                if statut == 'En livraison' and not hasattr(commande, 'livraison'):
                    # Vérifier que l'adresse de livraison est disponible
                    if adresse_livraison:
                        # Mettre à jour l'adresse_livraison dans la commande
                        commande.adresse_livraison = adresse_livraison
                        commande.save()
                        # Créer une entrée dans la table Livraison
                        Livraison.objects.create(
                            commande=commande,
                            statut='EnAttenteAffectation'
                        )
                        messages.success(request, 'Livraison créée automatiquement pour la commande.')
                    else:
                        messages.error(request, 'Une adresse de livraison est requise pour créer une livraison.')
                        return redirect('commande_detail', commande_id=commande.id)
                
                commande.statut = statut
            
            if paiement_statut in ['EnAttente', 'Paye', 'Refuse']:
                commande.paiement_statut = paiement_statut
            
            commande.save()
            messages.success(request, 'Statut de la commande mis à jour avec succès!')
    
    return redirect('commande_detail', commande_id=commande.id)

@login_required
def commande_delete(request, commande_id):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    commande = get_object_or_404(Commande, id=commande_id)
    if request.method == 'POST':
        try:
            # Vérifier si la commande a une livraison associée
            if hasattr(commande, 'livraison'):
                messages.error(request, 'Impossible de supprimer cette commande car elle a une livraison associée.')
                return redirect('commandes_list')
            
            # Supprimer d'abord les lignes de commande associées
            LigneCommande.objects.filter(commande=commande).delete()
            
            # Puis supprimer la commande
            commande.delete()
            messages.success(request, 'Commande supprimée avec succès!')
        except Exception as e:
            messages.error(request, f'Erreur lors de la suppression de la commande: {str(e)}')
        return redirect('commandes_list')
    
    return redirect('commandes_list')

@login_required
def users_list(request):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    # Récupérer les paramètres de filtrage
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    status_filter = request.GET.get('status', '')
    
    # Filtrer les utilisateurs (inclure tous les utilisateurs)
    users = User.objects.all().order_by('username')
    
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    if role_filter:
        users = users.filter(role=role_filter)
    
    if status_filter:
        users = users.filter(is_active=(status_filter == 'active'))
    
    # Récupérer tous les rôles uniques pour le filtre
    roles = User.objects.values_list('role', flat=True).distinct()
    
    context = {
        'users': users,
        'roles': roles,
        'search_query': search_query,
        'role_filter': role_filter,
        'status_filter': status_filter,
    }
    
    return render(request, 'adminpage/users_list.html', context)

@login_required
def user_add(request):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        is_staff = request.POST.get('is_staff') == 'on'
        is_superuser = request.POST.get('is_superuser') == 'on'
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
            return redirect('user_add')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Cet email est déjà utilisé.")
            return redirect('user_add')
        
        # Définir le rôle en fonction des permissions
        role = 'admin' if is_superuser else ('admin' if is_staff else 'client')
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            is_staff=is_staff,
            is_superuser=is_superuser,
            role=role  # Ajouter le rôle ici
        )
        
        messages.success(request, f"L'utilisateur {username} a été créé avec succès.")
        return redirect('users_list')
    
    return render(request, 'adminpage/user_add.html')

@login_required
def user_edit(request, user_id):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        is_staff = request.POST.get('is_staff') == 'on'
        is_superuser = request.POST.get('is_superuser') == 'on'
        new_password = request.POST.get('new_password')
        
        # Vérifier si le nom d'utilisateur existe déjà
        if User.objects.filter(username=username).exclude(id=user_id).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
            return redirect('user_edit', user_id=user_id)
        
        # Vérifier si l'email existe déjà
        if User.objects.filter(email=email).exclude(id=user_id).exists():
            messages.error(request, "Cet email est déjà utilisé.")
            return redirect('user_edit', user_id=user_id)
        
        user.username = username
        user.email = email
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        
        # Mettre à jour le rôle en fonction des permissions
        user.role = 'admin' if is_superuser else 'client'
        
        if new_password:
            user.set_password(new_password)
        
        user.save()
        messages.success(request, f"L'utilisateur {username} a été mis à jour avec succès.")
        return redirect('users_list')
    
    return render(request, 'adminpage/user_edit.html', {'user': user})

@login_required
@user_passes_test(is_admin)
def user_delete(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    # Vérifier si l'utilisateur n'est pas un administrateur
    if user.role == 'admin' and not request.user.is_superuser:
        messages.error(request, "Impossible de supprimer un administrateur.")
        return redirect('users_list')
    
    if request.method == 'POST':
        try:
            user.delete()
            messages.success(request, "L'utilisateur a été supprimé avec succès.")
        except Exception as e:
            messages.error(request, f"Erreur lors de la suppression : {str(e)}")
        return redirect('users_list')
    
    return render(request, 'adminpage/user_confirm_delete.html', {'user': user})

@login_required
def livraisons_list(request):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    # Récupérer les paramètres de filtrage
    date_filter = request.GET.get('date')
    statut_filter = request.GET.get('statut')
    
    # Filtrer les livraisons
    livraisons = Livraison.objects.all().order_by('-commande__date_livraison')
    
    if date_filter:
        try:
            date = datetime.strptime(date_filter, '%Y-%m-%d')
            livraisons = livraisons.filter(commande__date_livraison__date=date)
        except ValueError:
            messages.error(request, "Format de date invalide")
    
    if statut_filter:
        livraisons = livraisons.filter(statut=statut_filter)
    
    context = {
        'livraisons': livraisons,
        'date': date_filter,
        'statut_filter': statut_filter,
    }
    
    return render(request, 'adminpage/livraisons_list.html', context)

@login_required
def livraison_detail(request, livraison_id):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    livraison = get_object_or_404(Livraison, id=livraison_id)
    livreurs = User.objects.filter(role='livreur')
    return render(request, 'adminpage/livraison_detail.html', {
        'livraison': livraison,
        'livreurs': livreurs
    })

@login_required
def assigner_livreur(request, livraison_id):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    livraison = get_object_or_404(Livraison, id=livraison_id)
    
    if request.method == 'POST':
        livreur_id = request.POST.get('livreur')
        if livreur_id:
            livreur = get_object_or_404(User, id=livreur_id, role='livreur')
            livraison.livreur = livreur
            livraison.statut = 'EnCours'
            livraison.save()
            messages.success(request, f'Livreur {livreur.username} assigné avec succès!')
        else:
            messages.error(request, 'Veuillez sélectionner un livreur.')
    
    return redirect('livraison_detail', livraison_id=livraison.id)

@login_required
def update_livraison_status(request, livraison_id):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    livraison = get_object_or_404(Livraison, id=livraison_id)
    
    if request.method == 'POST':
        nouveau_statut = request.POST.get('statut')
        if nouveau_statut in ['EnCours', 'Livree', 'Echouee']:
            livraison.statut = nouveau_statut
            if nouveau_statut == 'Livree':
                livraison.date_livraison = timezone.now()
            livraison.save()
            messages.success(request, 'Statut de la livraison mis à jour avec succès!')
        else:
            messages.error(request, 'Statut invalide.')
    
    return redirect('livraison_detail', livraison_id=livraison.id)

@login_required
def creer_livraison(request, commande_id):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    commande = get_object_or_404(Commande, id=commande_id)
    
    # Vérifier si une livraison existe déjà pour cette commande
    if hasattr(commande, 'livraison'):
        messages.error(request, 'Une livraison existe déjà pour cette commande.')
        return redirect('commande_detail', commande_id=commande.id)
    
    if request.method == 'POST':
        adresse_livraison = request.POST.get('adresse_livraison')
        if adresse_livraison:
            livraison = Livraison.objects.create(
                commande=commande,
                adresse_livraison=adresse_livraison,
                statut='EnAttenteAffectation'
            )
            messages.success(request, 'Livraison créée avec succès!')
            return redirect('livraison_detail', livraison_id=livraison.id)
        else:
            messages.error(request, 'Veuillez fournir une adresse de livraison.')
    
    return render(request, 'adminpage/creer_livraison.html', {'commande': commande})

@login_required
def dashboard(request):
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas les permissions nécessaires.")
        return redirect('admin_login')
    
    # Récupérer les paramètres de filtrage
    date_debut = request.GET.get('date_debut')
    date_fin = request.GET.get('date_fin')
    categorie = request.GET.get('categorie')
    
    # Filtrer les données en fonction des paramètres
    if date_debut and date_fin:
        date_debut = datetime.strptime(date_debut, '%Y-%m-%d')
        date_fin = datetime.strptime(date_fin, '%Y-%m-%d')
        
        if categorie == 'commandes':
            total_commandes = Commande.objects.filter(date_commande__range=[date_debut, date_fin]).count()
            total_livraisons = Livraison.objects.filter(commande__date_commande__range=[date_debut, date_fin]).count()
            total_produits = Produit.objects.count()
            total_users = User.objects.count()
        elif categorie == 'livraisons':
            total_commandes = Commande.objects.count()
            total_livraisons = Livraison.objects.filter(date_livraison__range=[date_debut, date_fin]).count()
            total_produits = Produit.objects.count()
            total_users = User.objects.count()
        elif categorie == 'produits':
            total_commandes = Commande.objects.count()
            total_livraisons = Livraison.objects.count()
            total_produits = Produit.objects.filter(date_creation__range=[date_debut, date_fin]).count()
            total_users = User.objects.count()
        elif categorie == 'utilisateurs':
            total_commandes = Commande.objects.count()
            total_livraisons = Livraison.objects.count()
            total_produits = Produit.objects.count()
            total_users = User.objects.filter(date_joined__range=[date_debut, date_fin]).count()
        else:
            # Si aucune catégorie n'est sélectionnée, filtrer toutes les données
            total_commandes = Commande.objects.filter(date_commande__range=[date_debut, date_fin]).count()
            total_livraisons = Livraison.objects.filter(date_livraison__range=[date_debut, date_fin]).count()
            total_produits = Produit.objects.filter(date_creation__range=[date_debut, date_fin]).count()
            total_users = User.objects.filter(date_joined__range=[date_debut, date_fin]).count()
    else:
        # Si aucune date n'est sélectionnée, afficher toutes les données
        total_commandes = Commande.objects.count()
        total_livraisons = Livraison.objects.count()
        total_produits = Produit.objects.count()
        total_users = User.objects.count()
    
    context = {
        'total_commandes': total_commandes,
        'total_livraisons': total_livraisons,
        'total_produits': total_produits,
        'total_users': total_users,
        'date_debut': date_debut.strftime('%Y-%m-%d') if date_debut else '',
        'date_fin': date_fin.strftime('%Y-%m-%d') if date_fin else '',
        'categorie': categorie,
    }
    
    return render(request, 'adminpage/dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def livreurs_list(request):
    livreurs = User.objects.filter(role='livreur')
    
    # Récupérer les paramètres de filtrage
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    # Appliquer les filtres
    if search_query:
        livreurs = livreurs.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    # Appliquer le filtre de statut uniquement si status_filter est valide
    if status_filter in ['1', '0']:  # Vérifier les valeurs valides
        is_available = status_filter == '1'  # True pour "1", False pour "0"
        livreurs = livreurs.filter(is_available=is_available)
    
    # Si c'est une requête AJAX, retourner les données en JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        livreurs_data = [{
            'id': livreur.id,
            'username': livreur.username,
            'first_name': livreur.first_name,
            'last_name': livreur.last_name,
            'email': livreur.email,
            'phone': livreur.phone or '-',
            'is_available': livreur.is_available,  # Inclure is_available
            'date_joined': livreur.date_joined.strftime('%d/%m/%Y')
        } for livreur in livreurs]
        return JsonResponse({'livreurs': livreurs_data})
    
    return render(request, 'adminpage/livreurs_list.html', {'livreurs': livreurs})

@login_required
@user_passes_test(is_admin)
def livreur_add(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')

        print(f"Données reçues : username={username}, email={email}, phone={phone}")

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Ce nom d\'utilisateur existe déjà.')
            return redirect('livreur_add')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Cet email est déjà utilisé.')
            return redirect('livreur_add')

        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role='livreur'
            )
            # Sauvegarder le numéro de téléphone
            user.phone = phone
            user.save()

            print(f"Livreur créé avec succès : id={user.id}, phone={user.phone}")

            messages.success(request, 'Livreur ajouté avec succès!')
            return redirect('livreurs_list')
        except Exception as e:
            print(f"Erreur lors de la création du livreur : {str(e)}")
            messages.error(request, f'Une erreur est survenue : {str(e)}')
            return redirect('livreur_add')

    return render(request, 'adminpage/livreur_add.html')

@login_required
@user_passes_test(is_admin)
def livreur_edit(request, livreur_id):
    livreur = get_object_or_404(User, id=livreur_id, role='livreur')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        is_active = request.POST.get('is_active') == 'on'
        new_password = request.POST.get('new_password')

        if email != livreur.email and User.objects.filter(email=email).exists():
            messages.error(request, 'Cet email est déjà utilisé.')
            return redirect('livreur_edit', livreur_id=livreur.id)

        livreur.email = email
        livreur.first_name = first_name
        livreur.last_name = last_name
        livreur.phone = phone
        livreur.is_active = is_active

        if new_password:
            livreur.set_password(new_password)

        livreur.save()
        messages.success(request, 'Livreur modifié avec succès!')
        return redirect('livreurs_list')

    return render(request, 'adminpage/livreur_edit.html', {'livreur': livreur})

@login_required
@user_passes_test(is_admin)
def livreur_delete(request, livreur_id):
    livreur = get_object_or_404(User, id=livreur_id, role='livreur')
    
    if request.method == 'POST':
        # Vérifier si le livreur a des livraisons en cours
        livraisons_en_cours = Livraison.objects.filter(livreur=livreur, statut='EnCours').exists()
        
        if livraisons_en_cours:
            messages.error(request, 'Impossible de supprimer ce livreur car il a des livraisons en cours.')
            return redirect('livreurs_list')
        
        # Supprimer le livreur
        livreur.delete()
        messages.success(request, 'Livreur supprimé avec succès!')
        return redirect('livreurs_list')
    
    return render(request, 'adminpage/livreur_delete.html', {'livreur': livreur})

@login_required
@user_passes_test(is_admin)
def livreur_detail(request, livreur_id):
    livreur = get_object_or_404(User, id=livreur_id, role='livreur')
    livraisons = Livraison.objects.filter(livreur=livreur)
    
    # Statistiques
    total_livraisons = livraisons.count()
    livraisons_livrees = livraisons.filter(statut='Livree').count()
    livraisons_en_cours = livraisons.filter(statut='EnCours').count()
    livraisons_echouees = livraisons.filter(statut='Echouee').count()
    
    context = {
        'livreur': livreur,
        'livraisons': livraisons,
        'total_livraisons': total_livraisons,
        'livraisons_livrees': livraisons_livrees,
        'livraisons_en_cours': livraisons_en_cours,
        'livraisons_echouees': livraisons_echouees,
    }
    
    return render(request, 'adminpage/livreur_detail.html', context)
