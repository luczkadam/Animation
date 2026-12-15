const pullCord = document.getElementById("pull-cord");
const firefliesContainer = document.getElementById("fireflies-container");
const loginCard = document.getElementById("login-card");
const loginForm = document.getElementById("login-form");
const usernameInput = document.getElementById("username-input");
const passwordInput = document.getElementById("password-input");
const buttonStage = document.getElementById("button-stage");
const loginBtn = document.getElementById("login-btn");
const tetherLine = document.getElementById("tether-line");
const tetherAnchor = document.getElementById("tether-anchor");
const errorMessage = document.getElementById("error-message");

let isOn = false;
let audioCtx = null;
let offsetX = 0;
let offsetY = 0;

// Synthetic click sound for the lamp switch
function playSwitchSound() {
  if (!audioCtx) {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  }
  if (audioCtx.state === "suspended") {
    audioCtx.resume();
  }

  const now = audioCtx.currentTime;
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();

  osc.type = "triangle";
  osc.frequency.setValueAtTime(isOn ? 950 : 680, now);
  osc.frequency.exponentialRampToValueAtTime(140, now + 0.045);

  gain.gain.setValueAtTime(0.28, now);
  gain.gain.exponentialRampToValueAtTime(0.001, now + 0.045);

  osc.connect(gain);
  gain.connect(audioCtx.destination);

  osc.start(now);
  osc.stop(now + 0.05);
}

// Generate floating fireflies
function createFireflies(count = 28) {
  for (let i = 0; i < count; i++) {
    const fly = document.createElement("span");
    fly.className = "firefly";

    const size = (Math.random() * 3 + 2).toFixed(1);
    fly.style.width = `${size}px`;
    fly.style.height = `${size}px`;
    fly.style.left = `${Math.random() * 100}%`;
    fly.style.top = `${Math.random() * 100}%`;

    fly.style.setProperty("--dx", `${(Math.random() - 0.5) * 140}px`);
    fly.style.setProperty("--dy", `${(Math.random() - 0.5) * 140}px`);
    fly.style.animationDuration = `${(Math.random() * 5 + 4).toFixed(1)}s`;
    fly.style.animationDelay = `${(Math.random() * 3).toFixed(1)}s`;

    firefliesContainer.appendChild(fly);
  }
}

// Lamp toggle
function toggleLamp() {
  isOn = !isOn;

  pullCord.classList.add("pulled");
  setTimeout(() => pullCord.classList.remove("pulled"), 180);

  playSwitchSound();
  document.body.classList.toggle("lamp-on", isOn);
  loginCard.setAttribute("aria-hidden", String(!isOn));
}

pullCord.addEventListener("click", toggleLamp);
pullCord.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    toggleLamp();
  }
});

// Count how many inputs have any text entered
function getFilledCount() {
  const hasUser = usernameInput.value.trim().length > 0;
  const hasPass = passwordInput.value.trim().length > 0;
  return (hasUser ? 1 : 0) + (hasPass ? 1 : 0);
}

// Update button lock/unlock state when typing
function updateButtonState() {
  const filled = getFilledCount();
  errorMessage.classList.remove("visible");

  if (filled === 2) {
    offsetX = 0;
    offsetY = 0;
    loginBtn.style.transform = "translate(0px, 0px)";
    loginBtn.classList.add("ready");
    buttonStage.classList.add("unlocked");
  } else {
    loginBtn.classList.remove("ready");
    buttonStage.classList.remove("unlocked");

    if (filled === 1) {
      offsetX *= 0.45;
      offsetY *= 0.45;
      loginBtn.style.transform = `translate(${offsetX}px, ${offsetY}px)`;
    }
  }
}

// Move button away when fields are incomplete
function dodgeButton(e) {
  const filled = getFilledCount();
  if (filled === 2) return;

  if (e) e.preventDefault();

  const maxX = filled === 0 ? 115 : 55;
  const maxY = filled === 0 ? 38 : 20;

  let nextX = offsetX;
  let nextY = offsetY;

  // Ensure the new position jumps far enough from the current cursor position
  for (let attempt = 0; attempt < 10; attempt++) {
    const candidateX = (Math.random() * 2 - 1) * maxX;
    const candidateY = (Math.random() * 2 - 1) * maxY;
    const dist = Math.hypot(candidateX - offsetX, candidateY - offsetY);

    if (dist > 55) {
      nextX = candidateX;
      nextY = candidateY;
      break;
    }
  }

  offsetX = Math.round(nextX);
  offsetY = Math.round(nextY);
  loginBtn.style.transform = `translate(${offsetX}px, ${offsetY}px)`;
}

// Keep the elastic SVG cord connected to the button center at 60fps
function syncTether() {
  const stageRect = buttonStage.getBoundingClientRect();
  const btnRect = loginBtn.getBoundingClientRect();

  const anchorX = stageRect.width / 2;
  const anchorY = stageRect.height / 2;
  const btnX = btnRect.left + btnRect.width / 2 - stageRect.left;
  const btnY = btnRect.top + btnRect.height / 2 - stageRect.top;

  tetherAnchor.setAttribute("cx", anchorX);
  tetherAnchor.setAttribute("cy", anchorY);
  tetherLine.setAttribute("x1", anchorX);
  tetherLine.setAttribute("y1", anchorY);
  tetherLine.setAttribute("x2", btnX);
  tetherLine.setAttribute("y2", btnY);

  requestAnimationFrame(syncTether);
}

usernameInput.addEventListener("input", updateButtonState);
passwordInput.addEventListener("input", updateButtonState);

loginBtn.addEventListener("pointerenter", dodgeButton);
loginBtn.addEventListener("pointerdown", dodgeButton);

// Always show an incorrect credentials message upon submission
loginForm.addEventListener("submit", (e) => {
  e.preventDefault();

  if (getFilledCount() < 2) {
    dodgeButton();
    return;
  }

  errorMessage.textContent = "Incorrect username or password.";
  errorMessage.classList.add("visible");

  // Re-trigger card shake animation on every click
  loginCard.classList.remove("shake");
  void loginCard.offsetWidth;
  loginCard.classList.add("shake");
});

createFireflies();
requestAnimationFrame(syncTether);
