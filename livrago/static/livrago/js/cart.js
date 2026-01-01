document.addEventListener('DOMContentLoaded', function() {
    window.updateCart = function() { 
        fetch('/panier-json/')
            .then(response => response.json())
            .then(data => {
                const cartContent = document.querySelector('.produit-panier');
                const cartEmpty = cartContent.querySelector('.cart-empty-text');
                const cartIllustration = cartContent.querySelector('.cart-illustration');
                const cartTotalRow = cartContent.querySelector('.cart-total-row');
                let cartList = cartContent.querySelector('.cart-list');
                if (!cartList) {
                    cartList = document.createElement('ul');
                    cartList.className = 'cart-list';
                    cartContent.insertBefore(cartList, cartTotalRow);
                }
                cartList.innerHTML = '';
                if (data.items.length === 0) {
                    cartEmpty.style.display = '';
                    cartIllustration.style.display = '';
                    cartList.style.display = 'none';
                    cartTotalRow.innerHTML = '<span>Atteignez <b>60,00 MAD</b> pour économiser <b style="color: #f94a3d;">7,00 MAD</b>!</span>';
                    document.getElementById('valider-commande-btn').style.display = 'none';
                } else {
                    cartEmpty.style.display = 'none';
                    cartIllustration.style.display = 'none';
                    cartList.style.display = '';
                    document.getElementById('valider-commande-btn').style.display = 'block';
                    let total = 0;
                    data.items.forEach(item => {
                        const li = document.createElement('li');
                        li.className = 'cart-item';
                        li.style.marginBottom = '1rem';
                        li.style.padding = '1rem';
                        li.style.borderRadius = '0.8rem';
                        li.style.backgroundColor = '#f8f8f8';
                        li.innerHTML = `
                            <div style="display:flex;align-items:center;justify-content:space-between;gap:0.7rem;">
                                <div style="display:flex;align-items:center;gap:0.7rem;">
                                    <img src="${item.image}" alt="${item.nom}" style="width:38px;height:38px;border-radius:0.5rem;object-fit:cover;background:#f8f8f8;">
                                    <span style="font-weight:600;">${item.nom}</span>
                                </div>
                                <div style="display:flex;align-items:center;gap:0.5rem;">
                                    <button class="btn-decrement-panier" data-produit-id="${item.id}" style="width:24px;height:24px;border-radius:50%;border:1px solid #ddd;background:white;color:var(--primary-color);font-weight:bold;cursor:pointer;display:flex;align-items:center;justify-content:center;">-</button>
                                    <span style="color:#888;font-size:1.3rem;min-width:2rem;text-align:center;">${item.quantite}</span>
                                    <button class="btn-increment-panier" data-produit-id="${item.id}" style="width:24px;height:24px;border-radius:50%;border:1px solid #ddd;background:white;color:var(--primary-color);font-weight:bold;cursor:pointer;display:flex;align-items:center;justify-content:center;">+</button>
                                </div>
                                <span style="font-weight:600; color:var(--primary-color);">${item.sous_total.toFixed(2)} MAD</span>
                            </div>
                        `;
                        cartList.appendChild(li);
                        total += item.sous_total;
                    });
                    cartTotalRow.innerHTML = `<span>Total : <b style="color:var(--primary-color);font-size:1.2em;">${total.toFixed(2)} MAD</b></span>`;
                }
            });
    };

    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Gestion des boutons du panier et du bouton + de la liste des produits
    document.body.addEventListener('click', function(e) {
        // Gestion du bouton + dans la liste des produits
        if (e.target.closest('.btn-plus') && e.target.closest('.produit-card')) {
            const card = e.target.closest('.produit-card');
            const produitId = card && card.dataset.produitId;
            if (!produitId) return;
            
            fetch('/ajouter-au-panier/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: JSON.stringify({ produit_id: produitId, quantite: 1 })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    updateCart();
                }
            });
            return;
        }

        // Gestion du bouton + dans le panier
        if (e.target.closest('.btn-increment-panier')) {
            const btn = e.target.closest('.btn-increment-panier');
            const produitId = btn.dataset.produitId;
            fetch('/ajouter-au-panier/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: JSON.stringify({ produit_id: produitId, quantite: 1 })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    updateCart();
                }
            });
            return;
        }

        // Gestion du bouton - dans le panier
        if (e.target.closest('.btn-decrement-panier')) {
            const btn = e.target.closest('.btn-decrement-panier');
            const produitId = btn.dataset.produitId;
            fetch('/ajouter-au-panier/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: JSON.stringify({ produit_id: produitId, quantite: -1 })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    updateCart();
                }
            });
            return;
        }
    });

    // Ajoute l'attribut data-produit-id sur chaque carte produit (si ce n'est pas déjà fait)
    document.querySelectorAll('.produit-card').forEach(card => {
        if (!card.dataset.produitId && card.getAttribute('data-produit-id')) {
            card.dataset.produitId = card.getAttribute('data-produit-id');
        }
    });

    // Initialisation du panier au chargement
    updateCart();

    // Redirection vers la page checkout lors du clic sur 'Valider la commande'
    const validerBtn = document.getElementById('valider-commande-btn');
    if (validerBtn) {
        validerBtn.addEventListener('click', function() {
            fetch('/panier-json/')
                .then(response => response.json())
                .then(data => {
                    if (data.items.length > 0) {
                        // Vérifier le rôle de l'utilisateur
                        fetch('/check-user-role/')
                            .then(response => response.json())
                            .then(userData => {
                                if (!userData.is_authenticated) {
                                    window.location.href = '/login/';
                                } else if (userData.role === 'livreur') {
                                    window.location.href = '/login/';
                                } else {
                                    window.location.href = '/checkout/';
                                }
                            });
                    } else {
                        alert('Votre panier est vide !');
                    }
                });
        });
    }
}); 