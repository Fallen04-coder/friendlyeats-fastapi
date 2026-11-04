function showMessage(text, ok) {
  const el = document.getElementById("message");
  if (!el) return;
  el.textContent = text;
  el.hidden = false;
  el.className = "flash " + (ok ? "ok" : "error");
}

// FastAPI devuelve detail como texto (400/404) o como lista (422).
function formatError(error) {
  const detail = error && error.detail;
  if (Array.isArray(detail)) {
    return detail.map((d) => `${(d.loc || []).slice(1).join(".")}: ${d.msg}`).join(" | ");
  }
  return detail || "Error al guardar";
}

const form = document.getElementById("restaurant-form");
if (form) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const isEdit = form.dataset.mode === "edit";
    const data = Object.fromEntries(new FormData(form));
    data.price = Number(data.price);
    if (!data.photoUrl) data.photoUrl = null;

    const url = isEdit ? `/api/v1/restaurants/${form.dataset.id}` : "/api/v1/restaurants";
    try {
      const response = await fetch(url, {
        method: isEdit ? "PATCH" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      const body = await response.json().catch(() => ({}));
      if (response.ok) {
        showMessage(isEdit ? "Restaurante actualizado correctamente" : "Restaurante creado correctamente", true);
        setTimeout(() => (window.location.href = `/restaurants/${body.id}`), 900);
      } else {
        showMessage(formatError(body), false);
      }
    } catch (err) {
      showMessage("No se pudo conectar con el servidor", false);
    }
  });
}

document.querySelectorAll("[data-delete-id]").forEach((button) => {
  button.addEventListener("click", async () => {
    const name = button.dataset.deleteName || "este restaurante";
    if (!confirm(`¿Eliminar "${name}"? Esta acción no se puede deshacer.`)) return;
    try {
      const response = await fetch(`/api/v1/restaurants/${button.dataset.deleteId}`, { method: "DELETE" });
      if (response.status === 204) {
        window.location.href = "/?deleted=1";
      } else {
        showMessage(formatError(await response.json().catch(() => ({}))), false);
      }
    } catch (err) {
      showMessage("No se pudo conectar con el servidor", false);
    }
  });
});
