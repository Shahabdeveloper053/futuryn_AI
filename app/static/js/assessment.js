// Futuryn AI - 5-Step Career Assessment Wizard Controller

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("assessmentForm");
  if (!form) return;

  const steps = Array.from(form.querySelectorAll(".wizard-step"));
  const totalSteps = steps.length;
  const backBtn = document.getElementById("wizardBackBtn");
  const nextBtn = document.getElementById("wizardNextBtn");
  const submitBtn = document.getElementById("wizardSubmitBtn");
  const stepLabel = document.getElementById("wizardStepLabel");
  const stepPercent = document.getElementById("wizardStepPercent");
  const progressBar = document.getElementById("wizardProgressBar");
  const errorBox = document.getElementById("wizardError");
  const interestCountEl = document.getElementById("interestCount");
  const skillCountEl = document.getElementById("skillCount");

  let currentStep = 0;

  const showError = (msg) => {
    if (!errorBox) return;
    if (!msg) {
      errorBox.classList.add("d-none");
      errorBox.textContent = "";
    } else {
      errorBox.textContent = msg;
      errorBox.classList.remove("d-none");
    }
  };

  const syncSelectedStyles = () => {
    form.querySelectorAll(".option-tile, .skill-chip-toggle").forEach((label) => {
      const input = label.querySelector("input");
      if (!input) return;
      label.classList.toggle("selected", input.checked);
    });

    const intChecked = form.querySelectorAll("input[name='interest_ids']:checked").length;
    if (interestCountEl) interestCountEl.textContent = `${intChecked} / 3 selected`;

    const skChecked = form.querySelectorAll("input[name='skill_ids']:checked").length;
    if (skillCountEl) skillCountEl.textContent = `${skChecked} selected`;
  };

  const renderStep = () => {
    steps.forEach((step, idx) => step.classList.toggle("active", idx === currentStep));
    const humanStep = currentStep + 1;
    const pct = Math.round((humanStep / totalSteps) * 100);
    if (stepLabel) stepLabel.textContent = `Step ${humanStep} of ${totalSteps}`;
    if (stepPercent) stepPercent.textContent = `${pct}%`;
    if (progressBar) progressBar.style.width = `${pct}%`;

    backBtn.disabled = currentStep === 0;
    const isLast = currentStep === totalSteps - 1;
    nextBtn.classList.toggle("d-none", isLast);
    submitBtn.classList.toggle("d-none", !isLast);
    showError("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const validateCurrentStep = () => {
    const stepNum = currentStep + 1;
    if (stepNum === 1) {
      const count = form.querySelectorAll("input[name='interest_ids']:checked").length;
      if (count < 1) {
        showError("Please select at least 1 area of interest to continue.");
        return false;
      }
      if (count > 3) {
        showError("You can select up to 3 interests.");
        return false;
      }
    } else if (stepNum === 3) {
      if (!form.querySelector("input[name='education_id']:checked")) {
        showError("Please select your current education level.");
        return false;
      }
    } else if (stepNum === 4) {
      if (!form.querySelector("input[name='workstyle_id']:checked")) {
        showError("Please pick your preferred work style.");
        return false;
      }
    } else if (stepNum === 5) {
      if (!form.querySelector("input[name='goal_id']:checked")) {
        showError("Please choose your primary career goal.");
        return false;
      }
    }
    showError("");
    return true;
  };

  // Enforce max 3 interests immediately on click
  form.querySelectorAll("input[name='interest_ids']").forEach((checkbox) => {
    checkbox.addEventListener("change", () => {
      const checked = form.querySelectorAll("input[name='interest_ids']:checked");
      if (checked.length > 3) {
        checkbox.checked = false;
        showError("You can select up to 3 interests maximum.");
      } else {
        showError("");
      }
      syncSelectedStyles();
    });
  });

  form.querySelectorAll("input[type='radio'], input[name='skill_ids']").forEach((input) => {
    input.addEventListener("change", () => {
      showError("");
      syncSelectedStyles();
    });
  });

  backBtn.addEventListener("click", () => {
    if (currentStep > 0) {
      currentStep -= 1;
      renderStep();
    }
  });

  nextBtn.addEventListener("click", () => {
    if (validateCurrentStep() && currentStep < totalSteps - 1) {
      currentStep += 1;
      renderStep();
    }
  });

  form.addEventListener("submit", (e) => {
    if (!validateCurrentStep()) {
      e.preventDefault();
    }
  });

  syncSelectedStyles();
  renderStep();
});
