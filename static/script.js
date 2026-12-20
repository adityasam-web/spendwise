document.addEventListener("DOMContentLoaded", () => {
  const date = document.getElementById("tx-date");
  if (date && !date.value) date.value = new Date().toISOString().slice(0, 10);
  document.querySelectorAll(".flash").forEach(el => {
    setTimeout(() => { el.style.opacity = "0"; el.style.transform = "translateY(-5px)"; }, 3500);
    setTimeout(() => el.remove(), 4000);
  });
});
