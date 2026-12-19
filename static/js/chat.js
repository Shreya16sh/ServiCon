(function () {
  const root = document.getElementById("sc-chat");
  if (!root) return;
  const panel = root.querySelector(".sc-chat-panel"), log = root.querySelector(".sc-chat-log"),
        form = root.querySelector("form"), input = form.querySelector("input[type=text]"),
        token = form.querySelector("[name=csrfmiddlewaretoken]").value, history = [];
  const render = t => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/\[#(\d+)\]/g, '<a href="/services/$1/">view</a>').replace(/\n/g, "<br>");
  function add(role, text) {
    const d = document.createElement("div"); d.className = "sc-msg " + role;
    if (role === "bot") d.innerHTML = render(text); else d.textContent = text;
    log.appendChild(d); log.scrollTop = log.scrollHeight; return d;
  }
  async function send(text) {
    add("user", text); history.push({ role: "user", text });
    const wait = add("bot", "…");
    try {
      const r = await fetch(root.dataset.url, { method: "POST", headers: { "Content-Type": "application/json", "X-CSRFToken": token },
        body: JSON.stringify({ message: text, history }) });
      const j = await r.json(); wait.innerHTML = render(j.reply || j.error || "Sorry, something went wrong.");
      history.push({ role: "assistant", text: j.reply || "" });
    } catch (e) { wait.textContent = "I can't connect right now. Please try again."; }
    log.scrollTop = log.scrollHeight;
  }
  root.querySelector(".sc-chat-fab").addEventListener("click", () => {
    panel.classList.toggle("open");
    if (panel.classList.contains("open") && !log.children.length) add("bot", "Hi! Ask me to find a service, compare prices, or explain how booking works.");
    input.focus();
  });
  root.querySelector(".sc-chat-close").addEventListener("click", () => panel.classList.remove("open"));
  form.addEventListener("submit", e => { e.preventDefault(); const t = input.value.trim(); if (t) { input.value = ""; send(t); } });
  root.querySelectorAll("[data-q]").forEach(b => b.addEventListener("click", () => { panel.classList.add("open"); send(b.dataset.q); }));
})();
