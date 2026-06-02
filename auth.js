class AuthSystem {
    constructor() {
        this.apiUrl = window.location.origin;
        this.initializeAuth();
    }

    initializeAuth() {
        // Check if user is already logged in
        const token = localStorage.getItem('authToken');
        const currentPath = window.location.pathname;
        
        if (token && (currentPath.includes('login.html') || currentPath.includes('register.html'))) {
            window.location.href = '/index.html';
            return;
        }
        
        if (token && currentPath.includes('index.html')) {
            this.validateToken(token);
        }

        // Bind form events
        const loginForm = document.getElementById('loginForm');
        const registerForm = document.getElementById('registerForm');

        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }

        if (registerForm) {
            registerForm.addEventListener('submit', (e) => this.handleRegister(e));
        }
    }

    async handleLogin(e) {
        e.preventDefault();
        
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const submitBtn = e.target.querySelector('.auth-btn');

        this.setLoading(submitBtn, true);
        this.clearErrors();

        try {
            const response = await fetch(`${this.apiUrl}/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ email, password })
            });

            const data = await response.json();

            if (data.success) {
                localStorage.setItem('authToken', data.token);
                localStorage.setItem('userName', data.user.name);
                this.showSuccess('Login successful! Redirecting...');
                setTimeout(() => {
                    window.location.href = '/index.html';
                }, 1000);
            } else {
                this.showError('email', data.message || 'Login failed');
            }
        } catch (error) {
            this.showError('email', 'Connection error. Please try again.');
        }

        this.setLoading(submitBtn, false);
    }

    async handleRegister(e) {
        e.preventDefault();
        
        const fullName = document.getElementById('fullName').value;
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirmPassword').value;
        const submitBtn = e.target.querySelector('.auth-btn');

        this.clearErrors();

        // Validate passwords match
        if (password !== confirmPassword) {
            this.showError('confirmPassword', 'Passwords do not match');
            return;
        }

        // Validate password strength
        if (password.length < 6) {
            this.showError('password', 'Password must be at least 6 characters');
            return;
        }

        this.setLoading(submitBtn, true);

        try {
            const response = await fetch(`${this.apiUrl}/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    name: fullName, 
                    email, 
                    password 
                })
            });

            const data = await response.json();

            if (data.success) {
                this.showSuccess('Registration successful! Please login.');
                setTimeout(() => {
                    window.location.href = '/login.html';
                }, 1500);
            } else {
                this.showError('email', data.message || 'Registration failed');
            }
        } catch (error) {
            this.showError('email', 'Connection error. Please try again.');
        }

        this.setLoading(submitBtn, false);
    }

    async validateToken(token) {
        try {
            const response = await fetch(`${this.apiUrl}/validate`, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });

            if (!response.ok) {
                localStorage.removeItem('authToken');
                localStorage.removeItem('userName');
                window.location.href = '/login.html';
            }
        } catch (error) {
            localStorage.removeItem('authToken');
            localStorage.removeItem('userName');
            window.location.href = '/login.html';
        }
    }

    setLoading(button, loading) {
        if (loading) {
            button.classList.add('loading');
            button.disabled = true;
        } else {
            button.classList.remove('loading');
            button.disabled = false;
        }
    }

    showError(fieldId, message) {
        const field = document.getElementById(fieldId);
        const formGroup = field.parentElement;
        
        formGroup.classList.add('error');
        
        let errorElement = formGroup.querySelector('.error-message');
        if (!errorElement) {
            errorElement = document.createElement('div');
            errorElement.className = 'error-message';
            formGroup.appendChild(errorElement);
        }
        
        errorElement.textContent = message;
    }

    clearErrors() {
        const errorGroups = document.querySelectorAll('.form-group.error');
        errorGroups.forEach(group => {
            group.classList.remove('error');
        });
    }

    showSuccess(message) {
        let successElement = document.querySelector('.success-message');
        if (!successElement) {
            successElement = document.createElement('div');
            successElement.className = 'success-message';
            document.querySelector('.auth-form').insertBefore(
                successElement, 
                document.querySelector('.auth-form').firstChild
            );
        }
        
        successElement.textContent = message;
        successElement.classList.add('show');
    }

    logout() {
        localStorage.removeItem('authToken');
        localStorage.removeItem('userName');
        window.location.href = '/login.html';
    }
}

// Initialize auth system
document.addEventListener('DOMContentLoaded', () => {
    new AuthSystem();
});

// Simple token validation
function hasValidToken() {
    return localStorage.getItem('authToken') !== null;
}
// Mouse tracking for wave animation
document.addEventListener('mousemove', (e) => {
    const x = (e.clientX / window.innerWidth - 0.5) * 20;
    const y = (e.clientY / window.innerHeight - 0.5) * 10;
    document.documentElement.style.setProperty('--mouse-x', `${x}px`);
    document.documentElement.style.setProperty('--mouse-y', `${y}px`);
});