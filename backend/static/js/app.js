document.addEventListener('DOMContentLoaded', () => {
  const flashMessages = document.querySelectorAll('.flash');
  flashMessages.forEach((item) => {
    item.style.opacity = '0.95';
  });
});
