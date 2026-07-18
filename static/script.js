/**
 * StadiumGPT AI - Frontend logic
 * Handles chat, navigation, crowd/admin/transport/sustainability dashboards,
 * dark mode, accessibility tools, toasts and small UI animations.
 */

// ---------------------------------------------------------------------------
// Global state
// ---------------------------------------------------------------------------

const state = {
  facilities: [],
  gates: [],
  selectedFilter: "all",
  chatHistory: [],
};

const COLOR_BY_LEVEL = {
  High: "#ff5b6a",
  Medium: "#ffcd3c",
  Low: "#2fe08a",
};

// ---------------------------------------------------------------------------
// Utility: toast notifications
// ---------------------------------------------------------------------------

/** Show a toast notification that auto-dismisses after a few seconds. */
function showToast(message, type = "success") {
  const container = document.getElementById("toast-container");
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);

  setTimeout(() => {
    toast.classList.add("fade-out");
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

/** Toggle the full-screen loading spinner overlay. */
function setLoading(isLoading) {
  document.getElementById("loading-overlay").classList.toggle("hidden", !isLoading);
}

// ---------------------------------------------------------------------------
// Navbar: mobile menu, active link highlighting, dark mode
// ---------------------------------------------------------------------------

function initNavbar() {
  const hamburger = document.getElementById("hamburger-btn");
  const navLinks = document.getElementById("nav-links");

  hamburger.addEventListener("click", () => {
    navLinks.classList.toggle("open");
  });

  document.querySelectorAll(".nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      navLinks.classList.remove("open");
      document.querySelectorAll(".nav-link").forEach((l) => l.classList.remove("active"));
      link.classList.add("active");
    });
  });

  // Highlight nav link based on scroll position
  const sections = document.querySelectorAll("main section[id]");
  const navMap = {};
  document.querySelectorAll(".nav-link").forEach((l) => {
    navMap[l.getAttribute("href").slice(1)] = l;
  });

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          document.querySelectorAll(".nav-link").forEach((l) => l.classList.remove("active"));
          const link = navMap[entry.target.id];
          if (link) link.classList.add("active");
        }
      });
    },
    { rootMargin: "-40% 0px -50% 0px" }
  );
  sections.forEach((s) => observer.observe(s));
}

/** Apply and persist the color theme (dark by default). */
function initDarkMode() {
  const toggle = document.getElementById("dark-mode-toggle");
  const saved = localStorage.getItem("stadiumgpt-theme") || "dark";
  applyTheme(saved);

  toggle.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme") || "dark";
    const next = current === "dark" ? "light" : "dark";
    applyTheme(next);
    localStorage.setItem("stadiumgpt-theme", next);
  });
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  document.getElementById("dark-mode-toggle").textContent = theme === "dark" ? "🌙" : "☀️";
}

// ---------------------------------------------------------------------------
// Global language switcher (navbar globe button)
// ---------------------------------------------------------------------------

/** Wire up the navbar globe button: opens a language popover that drives the chat's language. */
function initLanguageSelector() {
  const btn = document.getElementById("lang-select-btn");
  const popover = document.getElementById("lang-popover");
  const chatLanguageSelect = document.getElementById("chat-language");
  const items = popover.querySelectorAll(".lang-popover-item");

  function setActiveItem(language) {
    items.forEach((item) => item.classList.toggle("active", item.dataset.language === language));
  }

  function closePopover() {
    popover.classList.remove("open");
    btn.setAttribute("aria-expanded", "false");
  }

  btn.addEventListener("click", (e) => {
    e.stopPropagation();
    const isOpen = popover.classList.toggle("open");
    btn.setAttribute("aria-expanded", String(isOpen));
  });

  document.addEventListener("click", (e) => {
    if (!popover.contains(e.target) && e.target !== btn) closePopover();
  });

  items.forEach((item) => {
    item.addEventListener("click", () => {
      const language = item.dataset.language;
      chatLanguageSelect.value = language;
      setActiveItem(language);
      closePopover();
      showToast(`Chat language set to ${language}`, "info");
      document.getElementById("chatbot").scrollIntoView({ behavior: "smooth" });
    });
  });

  // Keep the popover's highlighted language in sync if the user changes
  // the dropdown directly from inside the chat panel.
  chatLanguageSelect.addEventListener("change", () => setActiveItem(chatLanguageSelect.value));
  setActiveItem(chatLanguageSelect.value);
}

// ---------------------------------------------------------------------------
// Animated counters (hero stats)
// ---------------------------------------------------------------------------

function initAnimatedCounters() {
  const counters = document.querySelectorAll(".stat-value");

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          animateCounter(entry.target);
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.5 }
  );

  counters.forEach((el) => observer.observe(el));
}

function animateCounter(el) {
  const target = parseInt(el.dataset.target, 10) || 0;
  const suffix = el.dataset.suffix || "";
  const duration = 1400;
  const start = performance.now();

  function tick(now) {
    const progress = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const value = Math.floor(eased * target);
    el.textContent = value.toLocaleString() + suffix;
    if (progress < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}

// ---------------------------------------------------------------------------
// AI Chat Assistant
// ---------------------------------------------------------------------------

function initChat() {
  const input = document.getElementById("chat-input");
  const sendBtn = document.getElementById("send-btn");
  const messages = document.getElementById("chat-messages");
  const micBtn = document.getElementById("mic-btn");
  const floatingBtn = document.getElementById("floating-chat-btn");

  sendBtn.addEventListener("click", () => sendChatMessage());
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter") sendChatMessage();
  });

  document.querySelectorAll(".suggestion-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      input.value = chip.textContent;
      sendChatMessage();
    });
  });

  floatingBtn.addEventListener("click", () => {
    document.getElementById("chatbot").scrollIntoView({ behavior: "smooth" });
    input.focus();
  });

  initVoiceInput(micBtn, input);
}

/** Append a chat bubble to the message list and auto-scroll to bottom. */
function appendMessage(text, sender) {
  const messages = document.getElementById("chat-messages");
  const wrapper = document.createElement("div");
  wrapper.className = `message message-${sender}`;
  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.textContent = text;
  wrapper.appendChild(bubble);
  messages.appendChild(wrapper);
  messages.scrollTop = messages.scrollHeight;
  return bubble;
}

/** Show an animated typing indicator bubble; returns the wrapper to remove later. */
function showTypingIndicator() {
  const messages = document.getElementById("chat-messages");
  const wrapper = document.createElement("div");
  wrapper.className = "message message-bot";
  wrapper.id = "typing-indicator-wrapper";
  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.innerHTML = '<div class="typing-indicator"><span></span><span></span><span></span></div>';
  wrapper.appendChild(bubble);
  messages.appendChild(wrapper);
  messages.scrollTop = messages.scrollHeight;
  return wrapper;
}

/** Reveal reply text with a lightweight typing animation. */
function typeText(el, text) {
  el.textContent = "";
  let i = 0;
  const speed = Math.max(6, Math.min(18, 800 / text.length));
  const interval = setInterval(() => {
    el.textContent += text[i];
    i += 1;
    const messages = document.getElementById("chat-messages");
    messages.scrollTop = messages.scrollHeight;
    if (i >= text.length) clearInterval(interval);
  }, speed);
}

/** Send the current chat input to the /chat API and render the AI's reply. */
async function sendChatMessage() {
  const input = document.getElementById("chat-input");
  const message = input.value.trim();
  if (!message) return;

  const language = document.getElementById("chat-language").value;

  appendMessage(message, "user");
  input.value = "";

  const typingWrapper = showTypingIndicator();

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, language }),
    });

    if (!response.ok) throw new Error(`Server responded with ${response.status}`);

    const data = await response.json();
    typingWrapper.remove();
    const bubble = appendMessage("", "bot");
    typeText(bubble, data.reply || "Sorry, I couldn't process that.");
  } catch (err) {
    typingWrapper.remove();
    appendMessage("Connection issue - please try again in a moment.", "bot");
    showToast("Chat request failed. Check the server connection.", "error");
    console.error(err);
  }
}

/** Wire up browser SpeechRecognition (voice-to-text) for the chat mic button. */
function initVoiceInput(micBtn, input) {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    micBtn.style.display = "none";
    return;
  }

  const recognition = new SpeechRecognition();
  recognition.continuous = false;
  recognition.interimResults = false;
  recognition.lang = "en-US";

  let listening = false;

  micBtn.addEventListener("click", () => {
    if (listening) {
      recognition.stop();
      return;
    }
    recognition.start();
  });

  recognition.addEventListener("start", () => {
    listening = true;
    micBtn.classList.add("recording");
  });

  recognition.addEventListener("end", () => {
    listening = false;
    micBtn.classList.remove("recording");
  });

  recognition.addEventListener("result", (event) => {
    const transcript = event.results[0][0].transcript;
    input.value = transcript;
    sendChatMessage();
  });

  recognition.addEventListener("error", () => {
    listening = false;
    micBtn.classList.remove("recording");
    showToast("Voice input failed - please try typing instead.", "error");
  });
}

// ---------------------------------------------------------------------------
// Navigation Assistant
// ---------------------------------------------------------------------------

async function initNavigationSection() {
  try {
    const response = await fetch("/navigation");
    const data = await response.json();
    state.gates = data.gates;
    state.facilities = data.facilities;
    renderMap();
    renderFacilityList();
  } catch (err) {
    showToast("Could not load navigation data.", "error");
    console.error(err);
  }

  document.querySelectorAll(".filter-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.querySelectorAll(".filter-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      state.selectedFilter = chip.dataset.filter;
      renderFacilityList();
    });
  });
}

function typeToColor(type) {
  if (type === "Emergency Exit") return "#ff5b6a";
  if (type === "Medical") return "#ffcd3c";
  return "#2fe08a";
}

/** Draw pins for every gate and facility on the stylized stadium map. */
function renderMap() {
  const map = document.getElementById("stadium-map");
  // Remove existing pins (keep field marker)
  map.querySelectorAll(".map-pin").forEach((p) => p.remove());

  const allPoints = [
    ...state.gates.map((g) => ({ ...g, kind: "gate" })),
    ...state.facilities.map((f) => ({ ...f, kind: "facility" })),
  ];

  allPoints.forEach((point) => {
    const pin = document.createElement("div");
    pin.className = "map-pin";
    pin.style.left = `${point.coordinates.x / 4}%`;
    pin.style.top = `${point.coordinates.y / 3.4}%`;
    pin.setAttribute("role", "button");
    pin.setAttribute("tabindex", "0");
    pin.setAttribute("aria-label", `Get directions to ${point.name}`);

    const color = point.kind === "gate" ? COLOR_BY_LEVEL[point.crowd_level] : typeToColor(point.type);
    pin.innerHTML = `
      <div class="map-pin-dot" style="background:${color}"></div>
      <div class="map-pin-label">${point.name}</div>
    `;
    pin.addEventListener("click", () => generateDirections(point));
    pin.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        generateDirections(point);
      }
    });
    map.appendChild(pin);
  });
}

/** Render the filtered list of gates/facilities in the directory panel. */
function renderFacilityList() {
  const list = document.getElementById("facility-list");
  list.innerHTML = "";

  const filter = state.selectedFilter;
  const items = [];

  if (filter === "all" || filter === "gate") {
    state.gates.forEach((g) => items.push({ ...g, kind: "gate" }));
  }
  if (filter === "all" || filter === "restroom") {
    state.facilities.filter((f) => f.type === "Restroom").forEach((f) => items.push({ ...f, kind: "facility" }));
  }
  if (filter === "all" || filter === "medical") {
    state.facilities.filter((f) => f.type === "Medical").forEach((f) => items.push({ ...f, kind: "facility" }));
  }
  if (filter === "all" || filter === "exit") {
    state.facilities.filter((f) => f.type === "Emergency Exit").forEach((f) => items.push({ ...f, kind: "facility" }));
  }
  if (filter === "all") {
    state.facilities
      .filter((f) => !["Restroom", "Medical", "Emergency Exit"].includes(f.type))
      .forEach((f) => items.push({ ...f, kind: "facility" }));
  }

  items.forEach((item) => {
    const row = document.createElement("div");
    row.className = "facility-item";
    const sub = item.kind === "gate" ? `${item.location} - ${item.crowd_level} crowd` : item.type;
    row.innerHTML = `
      <div>
        <div class="facility-item-name">${item.name}</div>
        <div class="facility-item-sub">${sub}</div>
      </div>
      <button class="facility-go-btn">Directions</button>
    `;
    row.querySelector(".facility-go-btn").addEventListener("click", () => generateDirections(item));
    list.appendChild(row);
  });
}

/** Ask the AI chat backend for directions to a given point and display them. */
async function generateDirections(point) {
  const box = document.getElementById("directions-text");
  box.textContent = "Generating directions...";
  document.getElementById("directions-box").scrollIntoView({ behavior: "smooth", block: "nearest" });

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: `Guide me to ${point.name} from the main concourse.` }),
    });
    const data = await response.json();
    box.textContent = data.reply;
  } catch (err) {
    box.textContent = `Head toward ${point.name} following the nearest concourse signage.`;
  }
}

// ---------------------------------------------------------------------------
// Crowd Dashboard
// ---------------------------------------------------------------------------

async function loadCrowdDashboard() {
  try {
    const response = await fetch("/crowd");
    const data = await response.json();
    renderCrowdSummary(data.summary);
    renderCrowdGrid(data.gates);
  } catch (err) {
    showToast("Could not load crowd data.", "error");
    console.error(err);
  }
}

function renderCrowdSummary(summary) {
  const el = document.getElementById("crowd-summary");
  el.innerHTML = `
    <div class="crowd-summary-item">
      <div class="stat-value">${summary.occupancy_percent}%</div>
      <div class="stat-label">Occupancy</div>
    </div>
    <div class="crowd-summary-item">
      <div class="stat-value">${summary.total_fans.toLocaleString()}</div>
      <div class="stat-label">Fans In Stadium</div>
    </div>
    <div class="crowd-summary-item">
      <div class="stat-value">${summary.capacity.toLocaleString()}</div>
      <div class="stat-label">Total Capacity</div>
    </div>
    <div class="crowd-summary-item">
      <div class="stat-value">${summary.overall_level}</div>
      <div class="stat-label">Overall Crowd Level</div>
    </div>
  `;
}

function renderCrowdGrid(gates) {
  const grid = document.getElementById("crowd-grid");
  grid.innerHTML = "";

  gates.forEach((gate) => {
    const levelClass = `level-${gate.crowd_level.toLowerCase()}`;
    const badgeClass = `badge-${gate.crowd_level.toLowerCase()}`;
    const widthPercent = Math.min(100, gate.wait_time_minutes * 3);

    const card = document.createElement("div");
    card.className = `crowd-card ${levelClass}`;
    card.innerHTML = `
      <div class="crowd-card-top">
        <h4>${gate.name}</h4>
        <span class="badge ${badgeClass}">${gate.crowd_level}</span>
      </div>
      <div class="crowd-card-location">${gate.location}</div>
      <div class="wait-bar-track"><div class="wait-bar-fill" style="width:${widthPercent}%"></div></div>
      <div class="wait-time">Estimated wait: ${gate.wait_time_minutes} min</div>
    `;
    grid.appendChild(card);
  });
}

// ---------------------------------------------------------------------------
// Accessibility
// ---------------------------------------------------------------------------

function initAccessibility() {
  const wheelchairBtn = document.getElementById("wheelchair-route-btn");
  const wheelchairOutput = document.getElementById("wheelchair-output");
  const speakBtn = document.getElementById("speak-btn");
  const stopSpeakBtn = document.getElementById("stop-speak-btn");
  const textInput = document.getElementById("voice-text-input");
  const largeTextToggle = document.getElementById("large-text-toggle");

  wheelchairBtn.addEventListener("click", () => {
    wheelchairOutput.textContent =
      "Accessible route: Enter via Gate C (step-free ramp) -> elevator to Level 1 -> " +
      "accessible seating section 114 -> accessible restroom 30m to the left.";
  });

  speakBtn.addEventListener("click", () => {
    if (!("speechSynthesis" in window)) {
      showToast("Speech synthesis is not supported in this browser.", "error");
      return;
    }
    const utterance = new SpeechSynthesisUtterance(textInput.value);
    utterance.rate = 0.95;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
  });

  stopSpeakBtn.addEventListener("click", () => {
    window.speechSynthesis.cancel();
  });

  largeTextToggle.addEventListener("click", () => {
    document.body.classList.toggle("large-text");
    const active = document.body.classList.contains("large-text");
    showToast(active ? "Large text mode enabled." : "Large text mode disabled.", "info");
  });
}

// ---------------------------------------------------------------------------
// Transportation
// ---------------------------------------------------------------------------

function renderTransportation(transportation) {
  const grid = document.getElementById("transport-grid");
  const { parking, metro, bus, recommended_route } = transportation;

  grid.innerHTML = `
    <div class="glass transport-card">
      <h3>🅿️ Parking</h3>
      <div class="transport-row"><span>Capacity</span><span>${parking.capacity_percent_full}% Full</span></div>
      <div class="transport-row"><span>Available Spots</span><span>${parking.available_spots.toLocaleString()}</span></div>
      <div class="transport-row"><span>Total Spots</span><span>${parking.total_spots.toLocaleString()}</span></div>
    </div>
    <div class="glass transport-card">
      <h3>🚇 Metro</h3>
      <div class="transport-row"><span>Status</span><span class="badge badge-green">${metro.status}</span></div>
      <div class="transport-row"><span>Line</span><span>${metro.line}</span></div>
      <div class="transport-row"><span>Next Arrival</span><span>${metro.next_arrival_minutes} min</span></div>
    </div>
    <div class="glass transport-card">
      <h3>🚌 Bus</h3>
      <div class="transport-row"><span>Status</span><span class="badge badge-green">${bus.status}</span></div>
      <div class="transport-row"><span>Route</span><span>${bus.route}</span></div>
      <div class="transport-row"><span>Next Arrival</span><span>${bus.next_arrival_minutes} min</span></div>
    </div>
    <div class="glass route-recommendation">
      <strong>🧭 Best Route Recommendation</strong>
      <p style="margin-top:8px;color:var(--text-secondary)">${recommended_route}</p>
    </div>
  `;
}

// ---------------------------------------------------------------------------
// Sustainability
// ---------------------------------------------------------------------------

function renderSustainability(sustainability) {
  const grid = document.getElementById("sustainability-grid");
  const { recycling_bins, energy_tips, waste_monitoring } = sustainability;

  const binsHtml = recycling_bins
    .map((bin) => {
      const color = bin.fill_level_percent > 70 ? "#ff5b6a" : bin.fill_level_percent > 40 ? "#ffcd3c" : "#2fe08a";
      return `
        <div class="bin-row">
          <span>${bin.location}</span>
          <div class="bin-bar-track"><div class="bin-bar-fill" style="width:${bin.fill_level_percent}%;background:${color}"></div></div>
          <span>${bin.fill_level_percent}%</span>
        </div>`;
    })
    .join("");

  const tipsHtml = energy_tips.map((tip) => `<div class="tip-item">💡 ${tip}</div>`).join("");

  grid.innerHTML = `
    <div class="glass sustain-card">
      <h3>♻️ Recycling Bins</h3>
      ${binsHtml}
    </div>
    <div class="glass sustain-card">
      <h3>⚡ Energy Saving Tips</h3>
      ${tipsHtml}
    </div>
    <div class="glass sustain-card">
      <h3>🗑️ Waste Monitoring</h3>
      <div class="donut-wrap">
        <div class="donut" style="--recycled:${waste_monitoring.recycled_percent}%">
          <span class="donut-label">${waste_monitoring.recycled_percent}%</span>
        </div>
        <div>
          <div class="transport-row"><span>Total Waste Today</span><span>${waste_monitoring.total_waste_kg_today} kg</span></div>
          <div class="transport-row"><span>Recycled</span><span>${waste_monitoring.recycled_percent}%</span></div>
          <div class="transport-row"><span>Landfill</span><span>${waste_monitoring.landfill_percent}%</span></div>
        </div>
      </div>
    </div>
  `;
}

// ---------------------------------------------------------------------------
// Admin Dashboard
// ---------------------------------------------------------------------------

function renderAdminDashboard(admin) {
  const grid = document.getElementById("admin-grid");
  const cards = [
    { icon: "👥", label: "Current Crowd", value: admin.current_crowd, sub: "Live occupancy" },
    { icon: "🅿️", label: "Parking", value: admin.parking, sub: "Across all lots" },
    { icon: "🚑", label: "Medical Alerts", value: admin.medical_alerts, sub: admin.medical_alerts > 0 ? "Active" : "None" },
    { icon: "🛡️", label: "Security Alerts", value: admin.security_alerts, sub: admin.security_alerts > 0 ? "Active" : "None" },
    { icon: "🚌", label: "Transportation", value: admin.transportation, sub: "Metro & Bus" },
    { icon: "🌤️", label: "Weather", value: `${admin.weather.condition}, ${admin.weather.temperature_c}°C`, sub: `${admin.weather.humidity_percent}% humidity` },
    { icon: "🖥️", label: "System Health", value: admin.system_health, sub: "All services" },
  ];

  grid.innerHTML = cards
    .map(
      (c) => `
      <div class="glass admin-card">
        <div class="admin-card-icon">${c.icon}</div>
        <div class="admin-card-label">${c.label}</div>
        <div class="admin-card-value">${c.value}</div>
        <div class="admin-card-sub">${c.sub}</div>
      </div>`
    )
    .join("");
}

// ---------------------------------------------------------------------------
// Dashboard loader (admin + transport + sustainability share one endpoint)
// ---------------------------------------------------------------------------

async function loadDashboard() {
  try {
    const response = await fetch("/dashboard");
    const data = await response.json();
    renderAdminDashboard(data.admin);
    renderTransportation(data.transportation);
    renderSustainability(data.sustainability);
  } catch (err) {
    showToast("Could not load dashboard data.", "error");
    console.error(err);
  }
}

// ---------------------------------------------------------------------------
// Init
// ---------------------------------------------------------------------------

document.addEventListener("DOMContentLoaded", async () => {
  initNavbar();
  initDarkMode();
  initLanguageSelector();
  initAnimatedCounters();
  initChat();
  initAccessibility();

  setLoading(true);
  await Promise.all([initNavigationSection(), loadCrowdDashboard(), loadDashboard()]);
  setLoading(false);

  showToast("StadiumGPT AI is ready to help!", "success");
});
