import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Penalty Shootout",
    page_icon="⚽",
    layout="centered"
)

st.markdown("<h2 style='text-align: center;'>⚽ Penalty Shootout</h2>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align: center; color: gray;'>Geser (swipe) bola ke arah gawang atau ketuk sudut gawang untuk menendang!</p>",
    unsafe_allow_html=True
)

game_html = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    user-select: none;
    -webkit-user-select: none;
  }
  body {
    background-color: #1b4d2e;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
    overflow: hidden;
    font-family: 'Segoe UI', Arial, sans-serif;
  }
  canvas {
    background: linear-gradient(to bottom, #1e3c72 0%, #2a5298 35%, #2e8b57 35%, #226b42 100%);
    border: 3px solid #ffffff;
    border-radius: 12px;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.4);
    touch-action: none;
    max-width: 100%;
    max-height: 100%;
  }
</style>
</head>
<body>

<canvas id="penaltyCanvas" width="400" height="620"></canvas>

<script>
const canvas = document.getElementById("penaltyCanvas");
const ctx = canvas.getContext("2d");

// Dimensi Gawang
const goal = {
  x: 60,
  y: 130,
  width: 280,
  height: 110
};

// Kiper
let keeper = {
  x: canvas.width / 2 - 22,
  y: 175,
  width: 44,
  height: 65,
  targetX: canvas.width / 2 - 22,
  targetY: 175,
  state: "idle" // idle, diving
};

// Bola
let ball = {
  x: canvas.width / 2,
  y: 510,
  radius: 18,
  startX: canvas.width / 2,
  startY: 510,
  targetX: canvas.width / 2,
  targetY: 510,
  scale: 1,
  isMoving: false,
  progress: 0
};

// Status Permainan
let shotsTaken = 0;
let maxShots = 5;
let goals = 0;
let shotResults = []; // 'goal', 'miss', 'saved'
let message = "";
let messageColor = "#ffffff";
let messageTimer = 0;
let gameOver = false;

// Kontrol Geser (Swipe)
let swipeStart = null;

function resetBallAndKeeper() {
  ball.x = ball.startX;
  ball.y = ball.startY;
  ball.scale = 1;
  ball.isMoving = false;
  ball.progress = 0;

  keeper.x = canvas.width / 2 - keeper.width / 2;
  keeper.y = 175;
  keeper.targetX = keeper.x;
  keeper.targetY = keeper.y;
  keeper.state = "idle";
}

function resetGame() {
  shotsTaken = 0;
  goals = 0;
  shotResults = [];
  message = "";
  gameOver = false;
  resetBallAndKeeper();
}

function shootBall(targetX, targetY) {
  if (ball.isMoving || gameOver) return;

  // Batasi target agar tetap di sekitar area gawang
  targetX = Math.max(30, Math.min(canvas.width - 30, targetX));
  targetY = Math.max(95, Math.min(245, targetY));

  ball.targetX = targetX;
  ball.targetY = targetY;
  ball.isMoving = true;
  ball.progress = 0;

  // Kiper memilih arah lompatan secara acak (Kiri, Tengah, Kanan)
  const diveChoice = Math.floor(Math.random() * 3);
  keeper.state = "diving";
  if (diveChoice === 0) {
    keeper.targetX = goal.x + 15;
    keeper.targetY = 180;
  } else if (diveChoice === 1) {
    keeper.targetX = canvas.width / 2 - keeper.width / 2;
    keeper.targetY = 175;
  } else {
    keeper.targetX = goal.x + goal.width - keeper.width - 15;
    keeper.targetY = 180;
  }
}

// Input Sentuh (HP) & Mouse (PC)
function getCanvasCoords(clientX, clientY) {
  const rect = canvas.getBoundingClientRect();
  return {
    x: (clientX - rect.left) * (canvas.width / rect.width),
    y: (clientY - rect.top) * (canvas.height / rect.height)
  };
}

canvas.addEventListener("touchstart", (e) => {
  e.preventDefault();
  if (gameOver) {
    resetGame();
    return;
  }
  const pos = getCanvasCoords(e.touches[0].clientX, e.touches[0].clientY);
  swipeStart = pos;
}, { passive: false });

canvas.addEventListener("touchend", (e) => {
  e.preventDefault();
  if (!swipeStart || ball.isMoving || gameOver) return;
  const pos = getCanvasCoords(e.changedTouches[0].clientX, e.changedTouches[0].clientY);
  handleGesture(swipeStart, pos);
  swipeStart = null;
}, { passive: false });

canvas.addEventListener("mousedown", (e) => {
  if (gameOver) {
    resetGame();
    return;
  }
  swipeStart = getCanvasCoords(e.clientX, e.clientY);
});

canvas.addEventListener("mouseup", (e) => {
  if (!swipeStart || ball.isMoving || gameOver) return;
  const pos = getCanvasCoords(e.clientX, e.clientY);
  handleGesture(swipeStart, pos);
  swipeStart = null;
});

function handleGesture(start, end) {
  const dx = end.x - start.x;
  const dy = end.y - start.y;
  const distance = Math.hypot(dx, dy);

  // Jika pengguna mengetuk langsung ke arah gawang (tanpa swipe panjang)
  if (distance < 25) {
    if (end.y < 320) {
      shootBall(end.x, end.y);
    }
    return;
  }

  // Jika pengguna melakukan swipe ke atas
  if (dy < -20) {
    const targetX = ball.startX + dx * 1.3;
    const targetY = Math.max(115, Math.min(235, 240 + dy * 0.45));
    shootBall(targetX, targetY);
  }
}

function evaluateShot() {
  shotsTaken++;

  // Cek apakah bola masuk dalam bingkai gawang
  const inGoalX = ball.x > goal.x + 8 && ball.x < goal.x + goal.width - 8;
  const inGoalY = ball.y > goal.y + 8 && ball.y < goal.y + goal.height;

  // Cek apakah bola ditepis kiper
  const hitKeeper =
    ball.x + ball.radius * 0.6 > keeper.x &&
    ball.x - ball.radius * 0.6 < keeper.x + keeper.width &&
    ball.y + ball.radius * 0.6 > keeper.y &&
    ball.y - ball.radius * 0.6 < keeper.y + keeper.height;

  if (!inGoalX || !inGoalY) {
    message = "MELENCENG!";
    messageColor = "#ff5252";
    shotResults.push("miss");
  } else if (hitKeeper) {
    message = "DITEPIS KIPER!";
    messageColor = "#ffab40";
    shotResults.push("saved");
  } else {
    message = "GOOOOOL! ⚽";
    messageColor = "#69f0ae";
    goals++;
    shotResults.push("goal");
  }

  messageTimer = 75;
}

function update() {
  // Gerakan idle kiper sebelum ditendang
  if (keeper.state === "idle" && !gameOver) {
    keeper.x = (canvas.width / 2 - keeper.width / 2) + Math.sin(Date.now() / 250) * 35;
  }

  // Animasi tendangan bola & lompatan kiper
  if (ball.isMoving) {
    ball.progress += 0.045;
    if (ball.progress >= 1) ball.progress = 1;

    // Gerak melengkung sedikit ke atas
    const arc = Math.sin(ball.progress * Math.PI) * 35;
    ball.x = ball.startX + (ball.targetX - ball.startX) * ball.progress;
    ball.y = ball.startY + (ball.targetY - ball.startY) * ball.progress - arc;
    ball.scale = 1 - ball.progress * 0.42;

    // Gerak kiper menuju target lompatan
    keeper.x += (keeper.targetX - keeper.x) * 0.14;
    keeper.y += (keeper.targetY - keeper.y) * 0.14;

    if (ball.progress === 1) {
      ball.isMoving = false;
      evaluateShot();
    }
  }

  // Timer tampilan pesan setelah menendang
  if (messageTimer > 0) {
    messageTimer--;
    if (messageTimer === 0) {
      message = "";
      if (shotsTaken >= maxShots) {
        gameOver = true;
      } else {
        resetBallAndKeeper();
      }
    }
  }
}

function drawField() {
  // Garis lapangan hijau belang
  ctx.fillStyle = "rgba(255, 255, 255, 0.06)";
  ctx.fillRect(0, 290, canvas.width, 60);
  ctx.fillRect(0, 410, canvas.width, 60);
  ctx.fillRect(0, 530, canvas.width, 60);

  // Kotak Penalti
  ctx.strokeStyle = "rgba(255, 255, 255, 0.7)";
  ctx.lineWidth = 3;
  ctx.strokeRect(25, 240, canvas.width - 50, 320);

  // Titik Putih Penalti
  ctx.fillStyle = "#ffffff";
  ctx.beginPath();
  ctx.arc(ball.startX, ball.startY + 6, 5, 0, Math.PI * 2);
  ctx.fill();

  // Jaring Gawang
  ctx.fillStyle = "rgba(255, 255, 255, 0.18)";
  ctx.fillRect(goal.x, goal.y, goal.width, goal.height);

  ctx.strokeStyle = "rgba(255, 255, 255, 0.35)";
  ctx.lineWidth = 1;
  for (let gx = goal.x; gx <= goal.x + goal.width; gx += 14) {
    ctx.beginPath();
    ctx.moveTo(gx, goal.y);
    ctx.lineTo(gx, goal.y + goal.height);
    ctx.stroke();
  }
  for (let gy = goal.y; gy <= goal.y + goal.height; gy += 14) {
    ctx.beginPath();
    ctx.moveTo(goal.x, gy);
    ctx.lineTo(goal.x + goal.width, gy);
    ctx.stroke();
  }

  // Tiang Gawang
  ctx.strokeStyle = "#ffffff";
  ctx.lineWidth = 7;
  ctx.beginPath();
  ctx.moveTo(goal.x, goal.y + goal.height);
  ctx.lineTo(goal.x, goal.y);
  ctx.lineTo(goal.x + goal.width, goal.y);
  ctx.lineTo(goal.x + goal.width, goal.y + goal.height);
  ctx.stroke();
}

function drawKeeper() {
  // Badan kiper
  ctx.fillStyle = "#ffeb3b";
  ctx.beginPath();
  ctx.roundRect(keeper.x, keeper.y + 16, keeper.width, keeper.height - 16, 8);
  ctx.fill();

  // Kepala kiper
  ctx.fillStyle = "#ffccbc";
  ctx.beginPath();
  ctx.arc(keeper.x + keeper.width / 2, keeper.y + 10, 10, 0, Math.PI * 2);
  ctx.fill();

  // Sarung tangan kiper
  ctx.fillStyle = "#ff5722";
  ctx.beginPath();
  ctx.arc(keeper.x - 4, keeper.y + 28, 7, 0, Math.PI * 2);
  ctx.arc(keeper.x + keeper.width + 4, keeper.y + 28, 7, 0, Math.PI * 2);
  ctx.fill();
}

function drawBall() {
  const r = ball.radius * ball.scale;

  // Bayangan bola
  ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
  ctx.beginPath();
  ctx.ellipse(ball.x, ball.y + r, r * 0.9, r * 0.35, 0, 0, Math.PI * 2);
  ctx.fill();

  // Bola putih
  ctx.fillStyle = "#ffffff";
  ctx.beginPath();
  ctx.arc(ball.x, ball.y, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "#222222";
  ctx.lineWidth = 2;
  ctx.stroke();

  // Motif segilima hitam di tengah bola
  ctx.fillStyle = "#222222";
  ctx.beginPath();
  ctx.arc(ball.x, ball.y, r * 0.4, 0, Math.PI * 2);
  ctx.fill();
}

function drawUI() {
  // Header Papan Skor
  ctx.fillStyle = "rgba(0, 0, 0, 0.55)";
  ctx.fillRect(0, 0, canvas.width, 65);

  ctx.fillStyle = "#ffffff";
  ctx.font = "bold 18px Arial";
  ctx.textAlign = "left";
  ctx.fillText("GOL: " + goals + " / " + maxShots, 18, 38);

  // Indikator 5 Tendangan (Bulatan di kanan atas)
  for (let i = 0; i < maxShots; i++) {
    const cx = canvas.width - 135 + i * 26;
