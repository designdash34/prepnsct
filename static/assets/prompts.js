document.addEventListener("click", async (event) => {
  const button = event.target.closest(".prompt-copy");
  if (!button) return;

  const entry = button.closest(".prompt-entry");
  const status = entry.querySelector(".prompt-copy-status");
  const text = entry.querySelector(".prompt-text").textContent;

  if (!navigator.clipboard || !window.isSecureContext) {
    status.textContent = "Clipboard access is unavailable here. Select the prompt text and copy it manually.";
    return;
  }

  button.disabled = true;
  status.textContent = "Copying prompt…";
  try {
    await navigator.clipboard.writeText(text);
    status.textContent = "Prompt copied.";
  } catch (error) {
    status.textContent = "Could not copy the prompt. Select the text and copy it manually.";
    console.error("Could not copy study prompt:", error);
  } finally {
    button.disabled = false;
  }
});
