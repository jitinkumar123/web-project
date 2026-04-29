document.addEventListener('DOMContentLoaded', function () {
  const toggle = document.querySelector('.mobile-menu-button');
  const navContainer = document.querySelector('.navbar-container');

  if (!toggle || !navContainer) {
    return;
  }

  toggle.addEventListener('click', function () {
    navContainer.classList.toggle('menu-open');
  });
});