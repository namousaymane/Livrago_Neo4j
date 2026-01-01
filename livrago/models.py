from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('client', 'Client'),
        ('livreur', 'Livreur'),
        ('admin', 'Administrateur'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20, blank=True)
    is_available = models.BooleanField(null=True, blank=True, default=None)

class Produit(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    quantite = models.PositiveIntegerField()
    image = models.ImageField(upload_to='produits/')
    categorie = models.CharField(max_length=100)

    def __str__(self):
        return self.nom

class Commande(models.Model):
    numero_commande = models.CharField(max_length=20, unique=True, null=True, blank=True)
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='commandes')
    date_commande = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=30, default='Nouvelle')
    paiement_statut = models.CharField(max_length=30, default='EnAttente')
    montant_total = models.DecimalField(max_digits=10, decimal_places=2)
    adresse_livraison = models.CharField(max_length=255, null=True, blank=True)
    date_livraison = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Commande {self.numero_commande} - {self.client.username}"

class Livraison(models.Model):
    commande = models.OneToOneField(Commande, on_delete=models.CASCADE, related_name='livraison')
    livreur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'livreur'})
    statut = models.CharField(max_length=30, default='EnAttenteAffectation')

    def __str__(self):
        return f"Livraison {self.id} - {self.commande.client.username}"

class LigneCommande(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='lignes')
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.quantite} x {self.produit.nom}"
