# livrago/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import LigneCommande
from .nodes import ClientNode, ProduitNode, CategorieNode

@receiver(post_save, sender=LigneCommande)
def sync_panier_vers_neo4j(sender, instance, created, **kwargs):
    
    if created:
        try:
            # 1. Récupérer les données MySQL
            # instance est l'objet LigneCommande
            commande = instance.commande
            produit_mysql = instance.produit
            client_mysql = commande.client # Ton modèle User

            # 2. Gérer le Nœud Client
            client_node = ClientNode.get_or_create(
                {'mysql_id': client_mysql.id, 'username': client_mysql.username}
            )[0]

            # 3. Gérer le Nœud Catégorie (Nettoyage du texte)
            nom_cat = produit_mysql.categorie.strip().title() if produit_mysql.categorie else "Autre"
            cat_node = CategorieNode.get_or_create({'nom': nom_cat})[0]

            # 4. Gérer le Nœud Produit
            produit_node = ProduitNode.get_or_create(
                {'mysql_id': produit_mysql.id, 'nom': produit_mysql.nom}
            )[0]

            # 5. Créer les relations
            # Produit -> Categorie
            if not produit_node.categorie.is_connected(cat_node):
                produit_node.categorie.connect(cat_node)
            
            # Client -> Produit (L'achat)
            if not client_node.achats.is_connected(produit_node):
                client_node.achats.connect(produit_node)
                
        except Exception as e:
            print(f"Erreur de synchro Neo4j : {e}")