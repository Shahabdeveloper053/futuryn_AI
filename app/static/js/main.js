// Futuryn AI - Shared UI Scripts (Sidebar toggle, Password reveal, Alert auto-dismiss)

document.addEventListener("DOMContentLoaded", () => {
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
