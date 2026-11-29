document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("year").textContent = new Date().getFullYear();

  const toggle = document.querySelector(".nav-toggle");
  const links = document.querySelector(".nav-links");
  toggle.addEventListener("click", () => {
    const open = links.classList.toggle("open");
    toggle.classList.toggle("open", open);
    toggle.setAttribute("aria-expanded", String(open));
  });
  links.querySelectorAll("a").forEach((a) =>
    a.addEventListener("click", () => {
      links.classList.remove("open");
      toggle.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
    })
  );

  const form = document.getElementById("contact-form");
  const status = document.getElementById("form-status");
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const data = new FormData(form);
    const name = String(data.get("name") || "").trim();
    const email = String(data.get("email") || "").trim();
    const business = String(data.get("business") || "").trim();
    const message = String(data.get("message") || "").trim();

    if (!name || !email) {
      status.textContent = "Please fill in your name and email.";
      status.className = "form-status err";
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      status.textContent = "Please enter a valid email address.";
      status.className = "form-status err";
      return;
    }

    const subject = encodeURIComponent(
      "Tour request" + (business ? ` — ${business}` : "") + ` (from ${name})`
    );
    const body = encodeURIComponent(
      `Name: ${name}\nEmail: ${email}\nBusiness: ${business}\n\n${message}`
    );
    window.location.href = `mailto:hello@fullstarsreview.com?subject=${subject}&body=${body}`;
    status.textContent = "Opening your email app… Thank you!";
    status.className = "form-status ok";
    form.reset();
  });

  const pano = document.getElementById("panorama");
  if (pano) {
    let dragging = false;
    let startX = 0;
    let offset = 0;
    pano.addEventListener("pointerdown", (e) => {
      dragging = true;
      startX = e.clientX - offset;
      pano.setPointerCapture(e.pointerId);
    });
    pano.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      offset = e.clientX - startX;
      const hue = (offset / 3) % 360;
      pano.style.filter = `hue-rotate(${hue < 0 ? hue + 360 : hue}deg)`;
    });
    const stop = () => (dragging = false);
    pano.addEventListener("pointerup", stop);
    pano.addEventListener("pointercancel", stop);
  }
});
