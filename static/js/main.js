/**
 * Little Lemon — main.js
 * Handles JWT auth helpers and general UI interactions.
 */

// ─── Token helpers ────────────────────────────────────────────────────────────

const Auth = {
  getAccessToken() {
    return localStorage.getItem("access_token");
  },
  getRefreshToken() {
    return localStorage.getItem("refresh_token");
  },
  setTokens(access, refresh) {
    localStorage.setItem("access_token", access);
    localStorage.setItem("refresh_token", refresh);
  },
  clearTokens() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  },
  isLoggedIn() {
    return !!this.getAccessToken();
  },
};

// ─── Highlight active nav link ────────────────────────────────────────────────

(function highlightNav() {
  const links = document.querySelectorAll(".nav-links a");
  links.forEach((link) => {
    if (link.href === window.location.href) {
      link.style.color = "var(--primary)";
    }
  });
})();

// ─── Set min booking date to today ────────────────────────────────────────────

(function setMinDate() {
  const dateInput = document.getElementById("reservation_date");
  if (dateInput) {
    const today = new Date().toISOString().split("T")[0];
    dateInput.setAttribute("min", today);
  }
})();
