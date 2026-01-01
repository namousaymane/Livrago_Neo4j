// ========== Navbar Toggle ===========
const hamburger = document.querySelector(".hamburger");
const navList = document.querySelector(".nav-list");
const close = document.querySelector(".nav-list .close");

hamburger.addEventListener("click", () => {
    navList.classList.add("show");
});

close.addEventListener("click", () => {
    navList.classList.remove("show");
});

// ========== Sticky Navbar ===========
window.addEventListener("scroll", () => {
    const navbar = document.querySelector(".navbar");
    navbar.classList.toggle("sticky", window.scrollY > 0);
});

// ========== Cart Counter ===========
const cartCounter = document.querySelector(".cart-icon span");
let count = 0;

function updateCartCounter() {
    cartCounter.textContent = count;
}

// Example function to add items to cart
function addToCart() {
    count++;
    updateCartCounter();
}

// ========== Search Form ===========
const searchForm = document.querySelector(".navbar .col form");
const searchInput = document.querySelector(".navbar .col form input");
const searchBtn = document.querySelector(".navbar .col form button");

searchBtn.addEventListener("click", (e) => {
    e.preventDefault();
    const searchTerm = searchInput.value.trim();
    if (searchTerm) {
        // Implement search functionality here
        console.log("Searching for:", searchTerm);
    }
});

// ========== Smooth Scroll ===========
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth'
            });
        }
    });
});

// ========== Form Validation ===========
const forms = document.querySelectorAll('form');

forms.forEach(form => {
    form.addEventListener('submit', (e) => {
        e.preventDefault();
        
        // Basic form validation
        const requiredFields = form.querySelectorAll('[required]');
        let isValid = true;
        
        requiredFields.forEach(field => {
            if (!field.value.trim()) {
                isValid = false;
                field.classList.add('error');
            } else {
                field.classList.remove('error');
            }
        });
        
        if (isValid) {
            // Form is valid, you can submit it here
            console.log('Form is valid, submitting...');
            // form.submit();
        }
    });
});

// ========== Mobile Menu Close on Click Outside ===========
document.addEventListener('click', (e) => {
    if (navList.classList.contains('show') && 
        !e.target.closest('.nav-list') && 
        !e.target.closest('.hamburger')) {
        navList.classList.remove('show');
    }
});

// ========== Add to Cart Animation ===========
function animateCartIcon() {
    const cartIcon = document.querySelector('.cart-icon');
    cartIcon.classList.add('animate');
    setTimeout(() => {
        cartIcon.classList.remove('animate');
    }, 300);
}

// ========== Initialize Swiper for Sliders ===========
if (typeof Swiper !== 'undefined') {
    // Initialize any Swiper sliders here if needed
    // Example:
    // new Swiper('.swiper-container', {
    //     slidesPerView: 1,
    //     spaceBetween: 30,
    //     loop: true,
    //     pagination: {
    //         el: '.swiper-pagination',
    //         clickable: true,
    //     },
    //     navigation: {
    //         nextEl: '.swiper-button-next',
    //         prevEl: '.swiper-button-prev',
    //     },
    // });
}

// ========== Lazy Loading Images ===========
document.addEventListener("DOMContentLoaded", function() {
    const lazyImages = document.querySelectorAll("img[data-src]");
    
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.removeAttribute("data-src");
                observer.unobserve(img);
            }
        });
    });
    
    lazyImages.forEach(img => imageObserver.observe(img));
});

// ========== Back to Top Button ===========
const backToTopBtn = document.createElement('button');
backToTopBtn.innerHTML = '&uarr;';
backToTopBtn.className = 'back-to-top';
document.body.appendChild(backToTopBtn);

window.addEventListener('scroll', () => {
    if (window.pageYOffset > 100) {
        backToTopBtn.classList.add('show');
    } else {
        backToTopBtn.classList.remove('show');
    }
});

backToTopBtn.addEventListener('click', () => {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}); 