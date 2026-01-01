from django.contrib import admin
from .models import Produit

@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ('nom', 'categorie', 'prix', 'quantite', 'image')
    list_filter = ('categorie',)
    search_fields = ('nom', 'description', 'categorie')
    list_editable = ('prix', 'quantite')
    ordering = ('nom',)
    fieldsets = (
        ('Informations de base', {
            'fields': ('nom', 'description', 'categorie')
        }),
        ('Détails du produit', {
            'fields': ('prix', 'quantite', 'image')
        }),
    )
