const qs = (selector, root = document) => root.querySelector(selector);
const qsa = (selector, root = document) => Array.from(root.querySelectorAll(selector));

function setupCounters() {
  qsa("[maxlength][name]").forEach((field) => {
    const counter = qs(`[data-count-for="${field.name}"]`);
    if (!counter) return;

    const update = () => {
      counter.textContent = `${field.value.length}/${field.maxLength}`;
    };

    field.addEventListener("input", update);
    update();
  });
}

function setupGardenPlaceholders() {
  const textarea = qs(".garden-form textarea[name='content']");
  if (!textarea) return;

  qsa(".garden-form input[name='tag']").forEach((radio) => {
    radio.addEventListener("change", () => {
      if (radio.checked && radio.dataset.placeholder) {
        textarea.placeholder = radio.dataset.placeholder;
      }
    });
  });
}

function setupFortuneDraw() {
  const form = qs("[data-fortune-form]");
  const button = qs("[data-draw-button]");
  if (!form || !button) return;

  const lines = [
    "正在召唤好运...",
    "可乐正在踩奶...",
    "宇宙正在偏心 Vivi...",
  ];

  form.addEventListener("submit", (event) => {
    if (form.dataset.submitting === "true") return;
    event.preventDefault();
    form.dataset.submitting = "true";
    button.classList.add("is-drawing");
    button.disabled = true;

    let index = 0;
    button.textContent = lines[index];
    const timer = window.setInterval(() => {
      index += 1;
      button.textContent = lines[index % lines.length];
    }, 420);

    window.setTimeout(() => {
      window.clearInterval(timer);
      form.submit();
    }, 1350);
  });
}

function setupSecretTitle() {
  const title = qs("#secret-title");
  const message = qs("#secret-message");
  if (!title || !message) return;

  let taps = 0;
  let hideTimer;
  title.addEventListener("click", () => {
    taps += 1;
    if (taps < 5) return;
    taps = 0;
    message.classList.add("is-visible");
    window.clearTimeout(hideTimer);
    hideTimer = window.setTimeout(() => {
      message.classList.remove("is-visible");
    }, 3600);
  });
}

function pickRandom(items) {
  if (!items || !items.length) return "";
  return items[Math.floor(Math.random() * items.length)];
}

function setupRandomCards() {
  qsa("[data-random-card]").forEach((card) => {
    const output = qs("[data-random-output]", card);
    const button = qs("[data-random-button]", card);
    if (!output || !button) return;

    let pool = [];
    try {
      pool = JSON.parse(card.dataset.pool || "[]");
    } catch (_error) {
      pool = [];
    }

    button.addEventListener("click", () => {
      const next = pickRandom(pool);
      if (!next) return;
      output.textContent = next;
      output.animate(
        [
          { transform: "translateY(6px)", opacity: 0 },
          { transform: "translateY(0)", opacity: 1 },
        ],
        { duration: 220, easing: "ease-out" }
      );
    });
  });
}

function setupHeartButton() {
  const button = qs("[data-heart-button]");
  const output = qs("[data-heart-output]");
  const secret = qs("[data-heart-secret]");
  if (!button || !output) return;

  let messages = [];
  try {
    messages = JSON.parse(button.dataset.messages || "[]");
  } catch (_error) {
    messages = [];
  }

  let count = 0;
  button.addEventListener("click", () => {
    count += 1;
    output.textContent = pickRandom(messages) || "Vivi 今日心动值 +1。";
    button.textContent = count % 2 === 0 ? "♡" : "♥";
    button.animate(
      [
        { transform: "scale(0.96)" },
        { transform: "scale(1.06)" },
        { transform: "scale(1)" },
      ],
      { duration: 260, easing: "ease-out" }
    );
    if (count >= 5 && secret) {
      secret.classList.add("is-visible");
    }
  });
}

function setupColaActions() {
  const stage = qs("[data-cola-stage]");
  qsa("[data-cola-action]").forEach((form) => {
    const button = qs("button", form);
    form.addEventListener("submit", (event) => {
      if (form.dataset.submitting === "true") return;
      event.preventDefault();
      form.dataset.submitting = "true";
      if (stage) stage.classList.add("is-playing");
      if (button) button.classList.add("is-drawing");
      window.setTimeout(() => form.submit(), 260);
    });
  });
}

function setupTravelPrompts() {
  const button = qs("[data-travel-prompt-button]");
  const output = qs("[data-travel-prompt-output]");
  if (!button || !output) return;

  let prompts = [];
  try {
    prompts = JSON.parse(button.dataset.prompts || "[]");
  } catch (_error) {
    prompts = [];
  }

  button.addEventListener("click", () => {
    const prompt = pickRandom(prompts);
    if (!prompt) return;
    output.textContent = prompt;
    output.animate(
      [
        { transform: "translateY(6px)", opacity: 0 },
        { transform: "translateY(0)", opacity: 1 },
      ],
      { duration: 220, easing: "ease-out" }
    );
  });
}

function setupTapFeedback() {
  qsa("button, .entry-card, .bottom-nav-item").forEach((item) => {
    item.addEventListener("pointerdown", () => item.classList.add("is-pressing"));
    item.addEventListener("pointerup", () => item.classList.remove("is-pressing"));
    item.addEventListener("pointerleave", () => item.classList.remove("is-pressing"));
  });
}

document.addEventListener("DOMContentLoaded", () => {
  setupCounters();
  setupGardenPlaceholders();
  setupFortuneDraw();
  setupSecretTitle();
  setupRandomCards();
  setupHeartButton();
  setupColaActions();
  setupTravelPrompts();
  setupTapFeedback();
});
