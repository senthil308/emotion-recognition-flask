// static/js/main.js

// Custom Cursor
class CustomCursor {
    constructor() {
        this.cursor = document.getElementById('cursor');
        this.trail = document.getElementById('cursorTrail');
        
        if (!this.cursor || window.matchMedia('(pointer: coarse)').matches) return;
        
        this.pos = { x: 0, y: 0 };
        this.trailPos = { x: 0, y: 0 };
        this.isActive = true;
        
        this.init();
    }
    
    init() {
        document.addEventListener('mousemove', (e) => {
            this.pos.x = e.clientX;
            this.pos.y = e.clientY;
        });
        
        this.animate();
        this.addHoverEffects();
    }
    
    animate() {
        if (!this.isActive) return;
        
        // Smooth trail following
        this.trailPos.x += (this.pos.x - this.trailPos.x) * 0.15;
        this.trailPos.y += (this.pos.y - this.trailPos.y) * 0.15;
        
        this.cursor.style.left = this.pos.x + 'px';
        this.cursor.style.top = this.pos.y + 'px';
        this.trail.style.left = this.trailPos.x + 'px';
        this.trail.style.top = this.trailPos.y + 'px';
        
        requestAnimationFrame(() => this.animate());
    }
    
    addHoverEffects() {
        const interactiveElements = document.querySelectorAll('a, button, input, .nav-item, .stat-card');
        
        interactiveElements.forEach(el => {
            el.addEventListener('mouseenter', () => this.cursor.classList.add('hover'));
            el.addEventListener('mouseleave', () => this.cursor.classList.remove('hover'));
            el.addEventListener('mousedown', () => this.cursor.classList.add('click'));
            el.addEventListener('mouseup', () => this.cursor.classList.remove('click'));
        });
    }
}

// Toast Notifications
class ToastManager {
    constructor() {
        this.container = document.getElementById('toastContainer');
    }
    
    show(message, type = 'info', duration = 3000) {
        if (!this.container) return;
        
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icons = {
            success: 'check-circle',
            error: 'exclamation-circle',
            warning: 'exclamation-triangle',
            info: 'info-circle'
        };
        
        toast.innerHTML = `
            <i class="fas fa-${icons[type]}"></i>
            <span>${message}</span>
        `;
        
        this.container.appendChild(toast);
        
        setTimeout(() => {
            toast.classList.add('hide');
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }
}

// Particle System
class ParticleSystem {
    constructor() {
        this.container = document.getElementById('particles');
        if (!this.container) return;
        
        this.particles = [];
        this.maxParticles = 50;
        
        this.init();
    }
    
    init() {
        this.createParticles();
        this.animate();
    }
    
    createParticles() {
        for (let i = 0; i < this.maxParticles; i++) {
            const particle = document.createElement('div');
            particle.className = 'particle';
            particle.style.cssText = `
                position: absolute;
                width: ${Math.random() * 4 + 1}px;
                height: ${Math.random() * 4 + 1}px;
                background: rgba(255, 255, 255, ${Math.random() * 0.5 + 0.1});
                border-radius: 50%;
                pointer-events: none;
            `;
            
            const x = Math.random() * 100;
            const y = Math.random() * 100;
            const speedX = (Math.random() - 0.5) * 0.5;
            const speedY = (Math.random() - 0.5) * 0.5;
            
            this.container.appendChild(particle);
            this.particles.push({ element: particle, x, y, speedX, speedY });
        }
    }
    
    animate() {
        this.particles.forEach(p => {
            p.x += p.speedX;
            p.y += p.speedY;
            
            if (p.x < 0 || p.x > 100) p.speedX *= -1;
            if (p.y < 0 || p.y > 100) p.speedY *= -1;
            
            p.element.style.left = p.x + '%';
            p.element.style.top = p.y + '%';
        });
        
        requestAnimationFrame(() => this.animate());
    }
}

// Form Handling
class FormHandler {
    constructor() {
        this.forms = document.querySelectorAll('form');
        this.init();
    }
    
    init() {
        this.forms.forEach(form => {
            form.addEventListener('submit', (e) => this.handleSubmit(e));
        });
    }
    
    handleSubmit(e) {
        const form = e.target;
        const submitBtn = form.querySelector('button[type="submit"]');
        
        if (submitBtn) {
            submitBtn.classList.add('loading');
            submitBtn.disabled = true;
        }
        
        // Form will submit normally, this is just for UX
        return true;
    }
}

// Utility Functions
function togglePassword(inputId, btn) {
    const input = document.getElementById(inputId);
    const icon = btn.querySelector('i');
    
    if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('fa-eye');
        icon.classList.add('fa-eye-slash');
    } else {
        input.type = 'password';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    new CustomCursor();
    new ParticleSystem();
    new FormHandler();
    
    window.toast = new ToastManager();
    
    // Add smooth reveal animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);
    
    document.querySelectorAll('.stat-card, .activity-item, .feature-item').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
});