/* --- JAVASCRIPT START HERE --- */

document.addEventListener('DOMContentLoaded', function() {
    // Intersection Observer configuration for scroll-triggered animations
    const observerOptions = {
        root: null, // The viewport is the root
        rootMargin: '0px', // No extra margin around the root
        threshold: 0.1 // Trigger when 10% of the element is visible
    };

    // Callback function for the Intersection Observer
    const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                // Add 'is-visible' class when element enters viewport
                entry.target.classList.add('is-visible');
                // Optional: Stop observing after animation if you want elements to animate only once
                // observer.unobserve(entry.target);
            } else {
                // Optional: Remove 'is-visible' class if you want animations to re-trigger on scroll back
                // entry.target.classList.remove('is-visible');
            }
        });
    }, observerOptions);

    // Select all elements that should animate on scroll
    // These classes are consistently applied across your HTML pages
    document.querySelectorAll('.fade-in-on-scroll, .slide-in-left-on-scroll, .slide-in-right-on-scroll, .pop-in-on-scroll').forEach(el => {
        observer.observe(el);
    });

    // Apply staggered animation for grid items (like steps or values)
    // This looks for all containers with `.steps-grid` and observes their children.
    const allStepGrids = document.querySelectorAll('.steps-grid');
    allStepGrids.forEach(grid => {
        const stepItems = grid.querySelectorAll('.step-item');
        stepItems.forEach((item, index) => {
            observer.observe(item);
            // Apply a staggered delay using inline style. This makes each item animate slightly after the previous one.
            item.style.transitionDelay = `${index * 0.1}s`; // 0.1s delay between each item
        });
    });


    // Smooth scrolling for internal navigation links (e.g., #section-id on a single-page layout)
    // Note: For navigating between *different* HTML files (e.g., from index.html to about.html),
    // the browser handles the navigation directly and this script won't apply.
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault(); // Prevent default instant jump

            const targetElement = document.querySelector(this.getAttribute('href'));

            if (targetElement) {
                targetElement.scrollIntoView({
                    behavior: 'smooth' // Smooth scroll animation
                });
            }
        });
    });
});

/* --- JAVASCRIPT END HERE --- */