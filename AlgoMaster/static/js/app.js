document.addEventListener('DOMContentLoaded', () => {
  // Variables for elements
  const toggleButton = document.querySelector('.toggle-btn');
  const bigWrapper = document.querySelector('.big-wrapper');
  const getStartedButton = document.querySelector('.get-started-btn');
  const resultsButton = document.querySelector('.results-btn');
  const hamburgerMenu = document.querySelector('.hamburger-menu');
  const overlay = document.querySelector('.overlay');

  // Function to handle theme toggle
  function handleThemeToggle() {
    bigWrapper.classList.toggle('dark');
    localStorage.setItem('theme', bigWrapper.classList.contains('dark') ? 'dark' : '');
  }

  // Function to navigate with fade-in effect
  function navigateWithFade(button, url) {
    button.classList.add('fade-in');
    setTimeout(() => {
      window.location.href = url;
    }, 500); // Match the duration of the CSS transition
  }

  // Initialize theme based on local storage
  if (localStorage.getItem('theme') === 'dark') {
    bigWrapper.classList.add('dark');
  }

  // Event listeners
  if (toggleButton) {
    toggleButton.addEventListener('click', handleThemeToggle);
  }

  if (getStartedButton) {
    getStartedButton.addEventListener('click', () => navigateWithFade(getStartedButton, 'input.html'));
  }

  if (resultsButton) {
    resultsButton.addEventListener('click', () => navigateWithFade(resultsButton, 'results.html'));
  }

  if (hamburgerMenu) {
    hamburgerMenu.addEventListener('click', () => {
      bigWrapper.classList.toggle('active');
    });
  }

  if (overlay) {
    overlay.addEventListener('click', () => {
      bigWrapper.classList.remove('active');
    });
  }
});
