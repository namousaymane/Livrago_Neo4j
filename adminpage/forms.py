from django import forms
from livrago.models import Produit

class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = ['nom', 'description', 'prix', 'quantite', 'categorie', 'image']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'prix': forms.NumberInput(attrs={'step': '0.01'}),
            'quantite': forms.NumberInput(attrs={'min': '0'}),
        } 