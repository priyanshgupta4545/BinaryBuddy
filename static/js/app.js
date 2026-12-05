const chatMessagesEl = document.getElementById("chat-messages");
const chatForm = document.getElementById("chat-form");
const learnerInput = document.getElementById("learner-input");
const sendBtn = document.getElementById("send-btn");
const showSolutionBtn = document.getElementById("show-solution-btn");
const newRunBtn = document.getElementById("new-run-btn");

const turnCounterText = document.getElementById("turn-counter-text");
const hintCountText = document.getElementById("hint-count-text");
const clarificationText = document.getElementById("clarification-text");
const hintsContainer = document.getElementById("hints-container");
const runStatusPill = document.getElementById("run-status-pill");

const summaryCard = document.getElementById("summary-card");
const assessmentBadge = document.getElementById("assessment-badge");
const assessmentExplanation = document.getElementById("assessment-explanation");
const nextStepText = document.getElementById("next-step-text");

let isSubmitting = false;

function renderState(state) {
  const turns = state.turn_count || 0;
  const maxTurns = state.max_turns || 3;
  turnCounterText.textContent = `Turn ${turns} of ${maxTurns}`;

  for (let i = 1; i <= 3; i++) {
    const dot = document.getElementById(`step-${i}`);
    dot.classList.remove("completed", "current");
    if (i <= turns) {
      dot.classList.add("completed");
    } else if (!state.run_completed && i === turns + 1) {
      dot.classList.add("current");
    }
  }

  for (let i = 1; i <= 2; i++) {
    const line = document.getElementById(`line-${i}`);
    line.classList.toggle("completed", turns >= i);
  }

  hintCountText.textContent = `${state.hint_count || 0} / ${state.max_hints || 2}`;
  clarificationText.textContent = state.clarification_used ? "Used" : "Available";

  const hints = state.hints_given || [];
  if (hints.length === 0) {
    hintsContainer.innerHTML =
      '<p class="empty-state">No hints unlocked yet. Submit your explanation to get personalized feedback.</p>';
  } else {
    hintsContainer.innerHTML = "";
    hints.forEach((h) => {
      const div = document.createElement("div");
      div.className = "hint-item";
      div.textContent = h.text;
      hintsContainer.appendChild(div);
    });
  }

  chatMessagesEl.innerHTML = "";
  (state.messages || []).forEach((msg) => {
    const row = document.createElement("div");
    row.className = `bubble-row ${msg.role}`;

    const meta = document.createElement("div");
    meta.className = "bubble-meta";
    meta.textContent = msg.role === "learner" ? "You" : "BinaryBuddy";

    if (msg.badge) {
      const badge = document.createElement("span");
      badge.className = "msg-badge";
      badge.textContent = msg.badge;
      meta.appendChild(badge);
    }

    if (msg.fallback) {
      const fbBadge = document.createElement("span");
      fbBadge.className = "msg-badge fallback";
      fbBadge.textContent = "Fallback Mode (AI unavailable)";
      meta.appendChild(fbBadge);
    }

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = msg.content;

    row.appendChild(meta);
    row.appendChild(bubble);
    chatMessagesEl.appendChild(row);
  });
  chatMessagesEl.scrollTop = chatMessagesEl.scrollHeight;

  if (state.run_completed) {
    runStatusPill.textContent = "Run Complete";
    runStatusPill.className = "pill pill-purple";
    learnerInput.disabled = true;
    sendBtn.disabled = true;
    showSolutionBtn.disabled = true;

    summaryCard.classList.remove("hidden");
    const label = state.assessment_label || "Getting Started";
    assessmentBadge.textContent = label;
    assessmentBadge.className = "assessment-badge";
    if (label === "Demonstrated Understanding") {
      assessmentBadge.classList.add("demonstrated");
    } else if (label === "Developing") {
      assessmentBadge.classList.add("developing");
    } else {
      assessmentBadge.classList.add("getting-started");
    }

    assessmentExplanation.textContent = state.assessment_explanation || "";
    nextStepText.textContent = state.next_step || "";
  } else {
    runStatusPill.textContent = "Active Run";
    runStatusPill.className = "pill pill-green";
    learnerInput.disabled = false;
    sendBtn.disabled = false;
    showSolutionBtn.disabled = false;
    summaryCard.classList.add("hidden");
  }
}

async function fetchInitialState() {
  const res = await fetch("/api/state");
  const state = await res.json();
  renderState(state);
}

async function submitExplanation(message) {
  if (isSubmitting) return;
  isSubmitting = true;
  sendBtn.disabled = true;
  sendBtn.textContent = "Evaluating...";

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const state = await res.json();
    learnerInput.value = "";
    renderState(state);
  } finally {
    isSubmitting = false;
    sendBtn.textContent = "Send Explanation";
    if (!learnerInput.disabled) {
      sendBtn.disabled = false;
      learnerInput.focus();
    }
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  submitExplanation(learnerInput.value);
});

learnerInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    submitExplanation(learnerInput.value);
  }
});

showSolutionBtn.addEventListener("click", async () => {
  const res = await fetch("/api/show-solution", { method: "POST" });
  const state = await res.json();
  renderState(state);
});

newRunBtn.addEventListener("click", async () => {
  const res = await fetch("/api/reset", { method: "POST" });
  const state = await res.json();
  learnerInput.value = "";
  renderState(state);
});

function initLivelyWallpaper() {
  const particlesEl = document.getElementById("bg-particles");
  const wrapEl = document.querySelector(".bg-wallpaper-wrap");
  if (!particlesEl || !wrapEl) return;

  for (let i = 0; i < 22; i++) {
    const mote = document.createElement("span");
    mote.className = i % 2 === 0 ? "pixel-mote" : "pixel-mote gold";
    mote.style.left = `${Math.random() * 100}%`;
    mote.style.top = `${25 + Math.random() * 70}%`;
    mote.style.animationDuration = `${6 + Math.random() * 7}s`;
    mote.style.animationDelay = `${Math.random() * 6}s`;
    particlesEl.appendChild(mote);
  }

  window.addEventListener("mousemove", (e) => {
    const xRatio = (e.clientX / window.innerWidth - 0.5) * -14;
    const yRatio = (e.clientY / window.innerHeight - 0.5) * -10;
    wrapEl.style.transform = `translate3d(${xRatio}px, ${yRatio}px, 0) scale(1.03)`;
  });
}

initLivelyWallpaper();
fetchInitialState();
