document.addEventListener('DOMContentLoaded', function () {
  const tabs = document.querySelectorAll('.auth-tab');
  const panels = document.querySelectorAll('.auth-panel');

  tabs.forEach((tab) => {
    tab.addEventListener('click', function () {
      tabs.forEach((button) => button.classList.remove('active'));
      panels.forEach((panel) => panel.classList.remove('active'));

      const target = document.getElementById(this.dataset.target);
      if (target) {
        target.classList.add('active');
      }
      this.classList.add('active');
    });
  });

  const passwordInput = document.getElementById('signup-password');
  const confirmInput = document.getElementById('signup-confirm-password');
  const feedback = document.getElementById('password-feedback');
  const signupForm = document.getElementById('signup-form');

  function updatePasswordFeedback() {
    if (!passwordInput || !confirmInput || !feedback) return;

    const password = passwordInput.value.trim();
    const confirm = confirmInput.value.trim();

    if (!password && !confirm) {
      feedback.textContent = '';
      feedback.className = 'password-feedback';
      return;
    }

    if (password === confirm) {
      feedback.textContent = 'Passwords match.';
      feedback.className = 'password-feedback valid';
    } else {
      feedback.textContent = 'Passwords do not match.';
      feedback.className = 'password-feedback invalid';
    }
  }

  if (passwordInput && confirmInput) {
    passwordInput.addEventListener('input', updatePasswordFeedback);
    confirmInput.addEventListener('input', updatePasswordFeedback);
  }

  if (signupForm) {
    signupForm.addEventListener('submit', function (event) {
      if (passwordInput && confirmInput && passwordInput.value !== confirmInput.value) {
        event.preventDefault();
        if (feedback) {
          feedback.textContent = 'Please make sure passwords match before signing up.';
          feedback.className = 'password-feedback invalid';
        }
      }
    });
  }
});