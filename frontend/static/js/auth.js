// static/js/auth.js

// Password Strength Meter
class PasswordStrength {
    constructor() {
        this.passwordInput = document.getElementById('password');
        this.strengthBars = document.querySelectorAll('.strength-bar');
        this.strengthText = document.querySelector('.strength-text');
        
        if (!this.passwordInput) return;
        
        this.init();
    }
    
    init() {
        this.passwordInput.addEventListener('input', (e) => this.checkStrength(e.target.value));
        this.passwordInput.addEventListener('focus', () => {
            document.querySelector('.password-strength').classList.add('active');
        });
    }
    
    checkStrength(password) {
        let strength = 0;
        
        if (password.length >= 8) strength++;
        if (password.match(/[a-z]/) && password.match(/[A-Z]/)) strength++;
        if (password.match(/\d/)) strength++;
        if (password.match(/[^a-zA-Z\d]/)) strength++;
        
        this.updateUI(strength);
    }
    
    updateUI(strength) {
        const texts = ['Too weak', 'Weak', 'Fair', 'Good', 'Strong'];
        const colors = ['weak', 'weak', 'fair', 'good', 'strong'];
        
        this.strengthBars.forEach((bar, index) => {
            bar.className = 'strength-bar';
            if (index < strength) {
                bar.classList.add(colors[strength - 1]);
            }
        });
        
        this.strengthText.textContent = texts[strength];
        this.strengthText.style.color = strength === 0 ? 'var(--text-muted)' : 
            strength <= 2 ? '#ef4444' : 
            strength === 3 ? '#eab308' : '#10b981';
    }
}

// Password Confirmation
class PasswordConfirmation {
    constructor() {
        this.password = document.getElementById('password');
        this.confirm = document.getElementById('confirm_password');
        
        if (!this.confirm) return;
        
        this.init();
    }
    
    init() {
        this.confirm.addEventListener('input', () => this.validate());
    }
    
    validate() {
        if (this.confirm.value !== this.password.value) {
            this.confirm.style.borderColor = '#ef4444';
        } else {
            this.confirm.style.borderColor = '#10b981';
        }
    }
}

// Initialize Auth Features
document.addEventListener('DOMContentLoaded', () => {
    new PasswordStrength();
    new PasswordConfirmation();
});