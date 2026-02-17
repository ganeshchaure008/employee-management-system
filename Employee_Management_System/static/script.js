// Fade-in effect on page load
window.addEventListener("load", () => {
    document.body.style.opacity = "1";
});

// Delete confirmation
function confirmDelete() {
    return confirm("Are you sure you want to delete this employee?");
}

// Auto-hide alerts after 3 seconds
setTimeout(() => {
    const alerts = document.querySelectorAll(".alert");
    alerts.forEach(alert => {
        alert.style.display = "none";
    });
}, 3000);

// Login card 3D hover animation
document.addEventListener("DOMContentLoaded", () => {
    const card = document.querySelector(".login-card");

    if (card) {
        card.addEventListener("mousemove", (e) => {
            const x = e.offsetX;
            const y = e.offsetY;

            card.style.transform =
                `rotateX(${-(y / 20)}deg) rotateY(${x / 20}deg)`;
        });

        card.addEventListener("mouseleave", () => {
            card.style.transform = "rotateX(0) rotateY(0)";
        });
    }

    // Minion eye follow animation
    document.addEventListener("mousemove", function (e) {
        const pupils = document.querySelectorAll(".pupil");

        pupils.forEach(pupil => {
            const rect = pupil.parentElement.getBoundingClientRect();
            const eyeX = rect.left + rect.width / 2;
            const eyeY = rect.top + rect.height / 2;

            const angle = Math.atan2(e.pageX - eyeX, e.pageY - eyeY);
            const moveX = Math.sin(angle) * 10;
            const moveY = Math.cos(angle) * 10;

            pupil.style.transform = `translate(${moveX}px, ${moveY}px)`;
        });
    });

    // Close eyes when typing password
    const passwordInput = document.getElementById("password");

    if (passwordInput) {
        passwordInput.addEventListener("focus", () => {
            document.querySelectorAll(".eye").forEach(eye => {
                eye.style.height = "10px";
            });
        });

        passwordInput.addEventListener("blur", () => {
            document.querySelectorAll(".eye").forEach(eye => {
                eye.style.height = "60px";
            });
        });
    }
});
