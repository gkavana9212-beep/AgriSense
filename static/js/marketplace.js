/* Farmer Marketplace UI logic (SQLite-backed) */

document.addEventListener("DOMContentLoaded", () => {
  // Modal open/close helpers
  function openModal(id) {
    document.getElementById(id)?.classList.add("open");
  }
  function closeModal(id) {
    document.getElementById(id)?.classList.remove("open");
  }

  document.getElementById("open-post-modal")?.addEventListener("click", () => openModal("post-modal"));
  document.querySelectorAll("[data-close]").forEach((btn) => {
    btn.addEventListener("click", () => closeModal(btn.dataset.close));
  });
  document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) backdrop.classList.remove("open");
    });
  });

  // Search & category filter
  async function loadListings() {
    const search = document.getElementById("mp-search").value.trim();
    const category = document.getElementById("mp-category").value;
    const params = new URLSearchParams({ search, category, status: "available" });
    const { ok, data } = await apiFetch(`/api/marketplace/listings?${params.toString()}`);
    if (!ok) return;

    const grid = document.getElementById("listings-grid");
    const items = data.listings || [];
    if (!items.length) {
      grid.innerHTML = `
        <div class="empty-state" style="grid-column: 1 / -1;">
          <h3>No matching listings found</h3>
          <p class="small mb-0">Try clearing your search or category filter.</p>
        </div>`;
      return;
    }

    const user = window.AGRISENSE_USER;
    grid.innerHTML = items
      .map((item) => {
        const isOwner = user && user.id === item.user_id;
        const phone = user ? (item.contact_phone || item.seller_phone || "") : "";
        let actionHtml = `<a href="/auth?mode=login&next=/marketplace" class="btn btn-secondary btn-sm">Login to Contact</a>`;
        if (isOwner) {
          actionHtml = `<span class="badge badge-green">Your Listing</span>`;
        } else if (user) {
          actionHtml = `<button type="button" class="btn btn-primary btn-sm inquire-btn" data-id="${item.id}" data-crop="${escapeHtml(item.crop_name)}" data-seller="${escapeHtml(item.seller_name)}">Contact Seller</button>`;
        }

        return `
          <div class="card card-hover listing-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:0.5rem;">
              <div>
                <span class="badge badge-forest">${escapeHtml(item.category)}</span>
                <h3 class="card-title mt-1" style="font-size:1.18rem; text-transform:capitalize;">${escapeHtml(item.crop_name)}</h3>
              </div>
              <div style="text-align:right;">
                <div class="listing-price">${formatINR(item.expected_price)}</div>
                <div class="xs text-muted">${escapeHtml(item.price_unit)}</div>
              </div>
            </div>
            <div class="listing-meta">
              <span><strong>Qty:</strong> ${item.quantity} ${escapeHtml(item.unit)}</span>
              <span><strong>Location:</strong> ${escapeHtml(item.location)}</span>
              ${item.quality_grade ? `<span><strong>Grade:</strong> ${escapeHtml(item.quality_grade)}</span>` : ""}
              ${item.harvest_date ? `<span><strong>Harvest:</strong> ${escapeHtml(item.harvest_date)}</span>` : ""}
            </div>
            ${item.description ? `<p class="small text-secondary mb-2">${escapeHtml(item.description)}</p>` : ""}
            <div class="listing-footer">
              <div class="xs text-muted">
                Seller: <strong>${escapeHtml(item.seller_name)}</strong>
                ${phone ? `<br/><span class="font-mono">${escapeHtml(phone)}</span>` : ""}
              </div>
              ${actionHtml}
            </div>
          </div>`;
      })
      .join("");
    bindInquireButtons();
  }

  document.getElementById("mp-filter-btn")?.addEventListener("click", loadListings);
  document.getElementById("mp-category")?.addEventListener("change", loadListings);
  document.getElementById("mp-search")?.addEventListener("keydown", (e) => {
    if (e.key === "Enter") loadListings();
  });

  // Post listing submit
  document.getElementById("post-listing-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const errBox = document.getElementById("post-error");
    errBox.style.display = "none";
    const unit = document.getElementById("mp-unit").value;
    const btn = document.getElementById("post-submit");
    btn.disabled = true;

    const { ok, data } = await apiFetch("/api/marketplace/listings", {
      method: "POST",
      body: JSON.stringify({
        crop_name: document.getElementById("mp-crop-name").value,
        category: document.getElementById("mp-cat").value,
        quantity: document.getElementById("mp-qty").value,
        unit,
        expected_price: document.getElementById("mp-price").value,
        price_unit: `per ${unit}`,
        quality_grade: document.getElementById("mp-grade").value,
        location: document.getElementById("mp-location").value,
        harvest_date: document.getElementById("mp-harvest").value,
        contact_phone: document.getElementById("mp-phone").value,
        description: document.getElementById("mp-desc").value,
      }),
    });

    btn.disabled = false;
    if (!ok || !data.success) {
      errBox.style.display = "flex";
      errBox.textContent = data.error || "Could not create listing.";
      return;
    }
    showToast("Listing published to SQLite!");
    setTimeout(() => window.location.reload(), 500);
  });

  // Contact seller modal binding
  function bindInquireButtons() {
    document.querySelectorAll(".inquire-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.getElementById("inq-listing-id").value = btn.dataset.id;
        document.getElementById("inq-title").textContent = `Contact ${btn.dataset.seller} — ${titleCase(btn.dataset.crop)}`;
        document.getElementById("inq-error").style.display = "none";
        openModal("inquire-modal");
      });
    });
  }
  bindInquireButtons();

  document.getElementById("inquire-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const errBox = document.getElementById("inq-error");
    errBox.style.display = "none";
    const id = document.getElementById("inq-listing-id").value;
    const { ok, data } = await apiFetch(`/api/marketplace/listings/${id}/inquire`, {
      method: "POST",
      body: JSON.stringify({
        offered_price: document.getElementById("inq-price").value,
        buyer_phone: document.getElementById("inq-phone").value,
        message: document.getElementById("inq-message").value,
      }),
    });
    if (!ok || !data.success) {
      errBox.style.display = "flex";
      errBox.textContent = data.error || "Failed to send inquiry.";
      return;
    }
    closeModal("inquire-modal");
    showToast("Buyer inquiry saved!");
    setTimeout(() => window.location.reload(), 500);
  });

  // Toggle listing status
  document.querySelectorAll(".toggle-status-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const { ok, data } = await apiFetch(`/api/marketplace/listings/${btn.dataset.id}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status: btn.dataset.status }),
      });
      if (ok && data.success) {
        showToast("Listing status updated.");
        setTimeout(() => window.location.reload(), 400);
      } else {
        showToast(data.error || "Update failed.", "error");
      }
    });
  });

  // Delete listing
  document.querySelectorAll(".delete-listing-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (!confirm("Delete this marketplace listing?")) return;
      const { ok, data } = await apiFetch(`/api/marketplace/listings/${btn.dataset.id}`, {
        method: "DELETE",
      });
      if (ok && data.success) {
        showToast("Listing deleted.");
        setTimeout(() => window.location.reload(), 400);
      } else {
        showToast(data.error || "Delete failed.", "error");
      }
    });
  });
});
