(() => {
  const items = document.querySelectorAll(".home-faq-item");
  if (!items.length) return;

  const mobile = window.matchMedia("(max-width: 860px)");
  const syncDisclosure = () => {
    items.forEach((item) => {
      item.open = !mobile.matches;
      item.querySelector("summary").tabIndex = mobile.matches ? 0 : -1;
    });
  };

  items.forEach((item) => {
    item.querySelector("summary").addEventListener("click", (event) => {
      if (!mobile.matches) event.preventDefault();
    });
  });

  syncDisclosure();
  mobile.addEventListener("change", syncDisclosure);
})();
