// Futuryn AI - Shared UI Scripts (Sidebar toggle, Password reveal, Alert auto-dismiss)

document.addEventListener("DOMContentLoaded", () => {
  // Controlled pull-to-refresh for the login page; no navigation or reload is needed.
  const loginPage = document.body.classList.contains("login-page");
  const refreshIndicator = document.getElementById("pullRefreshIndicator");

  if (loginPage && refreshIndicator) {
    const refreshLabel = refreshIndicator.querySelector(".pull-refresh-label");
    const refreshIcon = refreshIndicator.querySelector(".pull-refresh-icon");
    const refreshThreshold = 72;
    const maxPull = 104;
    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const refreshDuration = prefersReducedMotion ? 0 : 1100;
    let touchStartX = 0;
    let touchStartY = 0;
    let pullDistance = 0;
    let trackingPull = false;
    let refreshing = false;

    const isInputInteraction = (target) => {
      const activeElement = document.activeElement;
      return Boolean(
        target.closest("input, textarea, select, [contenteditable='true']") ||
        (activeElement && activeElement.matches("input, textarea, select, [contenteditable='true']"))
      );
    };

    const setPullOffset = (distance) => {
      document.body.style.setProperty("--ptr-offset", `${distance}px`);
      refreshIndicator.style.transform = `translate3d(-50%, ${distance - 58}px, 0)`;
      if (refreshIcon) {
        refreshIcon.style.setProperty("--ptr-rotation", `${Math.min(distance * 3, 300)}deg`);
      }
    };

    const settlePull = () => {
      trackingPull = false;
      pullDistance = 0;
      document.body.classList.remove("ptr-active", "ptr-refreshing");
      document.body.classList.add("ptr-settling");
      document.body.style.setProperty("--ptr-offset", "0px");
      refreshIndicator.style.transform = "translate3d(-50%, -150%, 0)";
      refreshIndicator.setAttribute("aria-hidden", "true");
      window.setTimeout(() => {
        document.body.classList.remove("ptr-settling");
        if (refreshLabel) refreshLabel.textContent = "Refreshing Futuryn AI...";
      }, 340);
    };

    document.addEventListener("touchstart", (event) => {
      trackingPull = false;
      pullDistance = 0;
      if (refreshing || document.body.classList.contains("ptr-settling")) return;
      if (event.touches.length !== 1 || window.scrollY > 0) return;
      if (isInputInteraction(event.target)) return;

      touchStartX = event.touches[0].clientX;
      touchStartY = event.touches[0].clientY;
      trackingPull = true;
    }, { passive: true });

    document.addEventListener("touchmove", (event) => {
      if (!trackingPull || refreshing || event.touches.length !== 1) return;

      const touch = event.touches[0];
      const deltaX = touch.clientX - touchStartX;
      const deltaY = touch.clientY - touchStartY;
      if (Math.abs(deltaX) > Math.abs(deltaY)) {
        trackingPull = false;
        return;
      }
      if (deltaY <= 0) return;

      event.preventDefault();
      pullDistance = Math.min(deltaY * 0.65, maxPull);
      document.body.classList.add("ptr-active");
      refreshIndicator.setAttribute("aria-hidden", "false");
      setPullOffset(pullDistance);
    }, { passive: false });

    document.addEventListener("touchend", () => {
      if (!trackingPull) return;
      trackingPull = false;
      if (pullDistance < refreshThreshold || refreshing) {
        settlePull();
        return;
      }

      refreshing = true;
      document.body.classList.add("ptr-refreshing");
      document.body.style.setProperty("--ptr-offset", `${refreshThreshold}px`);
      setPullOffset(refreshThreshold);
      if (refreshLabel) refreshLabel.textContent = "Refreshing Futuryn AI...";
      window.setTimeout(() => {
        refreshing = false;
        settlePull();
      }, refreshDuration);
    }, { passive: true });

    document.addEventListener("touchcancel", () => {
      if (trackingPull && !refreshing) settlePull();
    }, { passive: true });
  }

  // Mobile sidebar toggle
  const toggleBtn = document.getElementById("sidebarToggle");
  const sidebar = document.getElementById("fySidebar");
  const backdrop = document.getElementById("sidebarBackdrop");

  if (toggleBtn && sidebar && backdrop) {
    const closeSidebar = () => {
      sidebar.classList.remove("open");
      backdrop.classList.remove("show");
    };
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
      backdrop.classList.toggle("show");
    });
    backdrop.addEventListener("click", closeSidebar);
  }

  // Show/hide password toggle buttons on Auth forms
  document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-toggle-password");
      const input = document.getElementById(targetId);
      const icon = btn.querySelector("i");
      if (!input) return;

      const isHidden = input.type === "password";
      input.type = isHidden ? "text" : "password";
      if (icon) {
        icon.classList.toggle("bi-eye", !isHidden);
        icon.classList.toggle("bi-eye-slash", isHidden);
      }
    });
  });

  // Auto-dismiss success/info flash alerts after 5 seconds
  document.querySelectorAll(".alert[data-auto-dismiss='true']").forEach((alertEl) => {
    setTimeout(() => {
      const alertInstance = bootstrap.Alert.getOrCreateInstance(alertEl);
      alertInstance.close();
    }, 5000);
  });
});
