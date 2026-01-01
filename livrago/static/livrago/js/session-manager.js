class SessionManager {
    static requiredRole = null;
    static checkInterval = null;

    static init(requiredRole) {
        this.requiredRole = requiredRole;
        this.startChecking();
        this.createDisconnectPopup();
    }

    static startChecking() {
        // Vérifier immédiatement au chargement
        this.checkRole();
        
        // Vérifier toutes les 5 secondes
        this.checkInterval = setInterval(() => this.checkRole(), 5000);
    }

    static stopChecking() {
        if (this.checkInterval) {
            clearInterval(this.checkInterval);
        }
    }

    static checkRole() {
        fetch('/check-user-role/')
            .then(response => response.json())
            .then(data => {
                if (!data.is_authenticated || data.role !== this.requiredRole) {
                    this.showDisconnectPopup();
                }
            })
            .catch(error => console.error('Erreur lors de la vérification du rôle:', error));
    }

    static createDisconnectPopup() {
        // Créer la popup si elle n'existe pas déjà
        if (!document.getElementById('disconnectPopup')) {
            const popup = document.createElement('div');
            popup.id = 'disconnectPopup';
            popup.className = 'custom-popup-overlay';
            popup.style.display = 'none';
            
            popup.innerHTML = `
                <div class="custom-popup">
                    <div class="custom-popup-title">Session expirée</div>
                    <div class="custom-popup-message">
                        Vous avez été déconnecté de votre session ${this.requiredRole}. 
                        Veuillez vous reconnecter pour continuer.
                    </div>
                    <div class="custom-popup-buttons">
                        <a href="/${this.requiredRole === 'client' ? 'login' : 'livreur/login'}/" 
                           class="custom-popup-btn custom-popup-btn-confirm">
                            Se reconnecter
                        </a>
                    </div>
                </div>
            `;
            
            document.body.appendChild(popup);
        }
    }

    static showDisconnectPopup() {
        const popup = document.getElementById('disconnectPopup');
        if (popup) {
            popup.style.display = 'flex';
        }
    }

    static hideDisconnectPopup() {
        const popup = document.getElementById('disconnectPopup');
        if (popup) {
            popup.style.display = 'none';
        }
    }
} 