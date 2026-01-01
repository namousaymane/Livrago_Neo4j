# livrago/nodes.py
from neomodel import StructuredNode, StringProperty, IntegerProperty, RelationshipTo

class CategorieNode(StructuredNode):
    nom = StringProperty(unique_index=True) # Ex: "Fruits", "Boissons"

class ProduitNode(StructuredNode):
    mysql_id = IntegerProperty(unique_index=True) # L'ID de ta table MySQL Produit
    nom = StringProperty()
    
    # Relation : Le produit est dans une catégorie
    categorie = RelationshipTo(CategorieNode, 'EST_DANS')

class ClientNode(StructuredNode):
    mysql_id = IntegerProperty(unique_index=True) # L'ID de ta table MySQL User
    username = StringProperty()
    
    # Relation : Le client A ACHETÉ un produit
    achats = RelationshipTo(ProduitNode, 'A_ACHETE')