document.querySelectorAll("form[data-confirmar]").forEach(form => {
  form.addEventListener("submit", event => {
    if (!window.confirm("Confirma a entrega desta encomenda ao destinatário autorizado?")) {
      event.preventDefault();
    }
  });
});
