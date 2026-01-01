from django.core.management.base import BaseCommand
from livrago.models import LigneCommande
from livrago.nodes import ClientNode, ProduitNode, CategorieNode

class Command(BaseCommand):
    help = 'Envoie tout l\'historique MySQL vers Neo4j'

    def handle(self, *args, **options):
        self.stdout.write("Synchronisation en cours...")
        
        # On prend toutes les lignes de commande de l'historique
        lignes = LigneCommande.objects.all().select_related('commande__client', 'produit')
        count = 0

        for ligne in lignes:
            try:
                # Récupération données
                user = ligne.commande.client
                produit = ligne.produit
                
                # Création Noeuds (get_or_create évite les doublons)
                c_node = ClientNode.get_or_create({'mysql_id': user.id, 'username': user.username})[0]
                
                cat_nom = produit.categorie.strip().title() if produit.categorie else "Autre"
                cat_node = CategorieNode.get_or_create({'nom': cat_nom})[0]
                
                p_node = ProduitNode.get_or_create({'mysql_id': produit.id, 'nom': produit.nom})[0]
                
                # Relations
                if not p_node.categorie.is_connected(cat_node):
                    p_node.categorie.connect(cat_node)
                
                if not c_node.achats.is_connected(p_node):
                    c_node.achats.connect(p_node)
                    count += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Erreur sur ligne {ligne.id}: {e}"))

        self.stdout.write(self.style.SUCCESS(f'Terminé ! {count} relations achat créées.'))