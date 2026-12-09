import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Penalty Shootout", page_icon="⚽", layout="centered")
st.markdown("<h2 style='text-align:center;'>⚽ Penalty Shootout</h2>", unsafe_allow_html=True)

game_html = """<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
  body { background: #1b4d2e; display: flex; justify-content: center; align-items: center; height: 100vh; overflow: hidden; font-family: Arial, sans-serif; }
  canvas { background: linear-gradient(to bottom, #1e3c72 0%, #2a5298 35%, #2e8b57 35%, #226b42 100%); border: 3px solid #fff; border-radius: 12px; touch-action: none; max-width: 100%; max-height: 100%; }
</style>
</head>
<body>
<canvas id="c" width="400" height="620"></canvas>
<script>
const canvas = document.getElementById("c"), ctx = canvas.getContext("2d");
const goal = { x: 60, y: 130, width: 280, height: 110 };
let keeper = { x: 178, y: 175, width: 44, height: 65, targetX: 178, targetY: 175, state: "idle" };
let ball = { x: 200, y: 510, radius: 18, startX: 200, startY: 510, targetX: 200, targetY: 510, scale: 1, isMoving: false, progress: 0 };
let shotsTaken = 0, maxShots = 5, goals = 0, shotResults = [], message = "", messageColor = "#fff", messageTimer = 0, gameOver = false, swipeStart = null;

function resetBallAndKeeper() {
  ball.x = ball.startX; ball.y = ball.startY; ball.scale = 1; ball.isMoving = false; ball.progress = 0;
  keeper.x = 178; keeper.y = 175; keeper.targetX = 178; keeper.targetY = 175; keeper.state = "idle";
}

function resetGame() {
  shotsTaken = 0; goals = 0; shotResults = []; message = ""; gameOver = false; resetBallAndKeeper();
}

function shootBall(tx, ty) {
  if (ball.isMoving || gameOver) return;
  ball.targetX = Math.max(30, Math.min(370, tx));
  ball.targetY = Math.max(95, Math.min(245, ty));
  ball.isMoving = true; ball.progress = 0;
  const dive = Math.floor(Math.random() * 3);
  keeper.state = "diving";
  keeper.targetX = dive === 0 ? 75 : (dive === 1 ? 178 : 281);
  keeper.targetY = dive === 1 ? 175 : 180;
}

function getPos(cx, cy) {
  const r = canvas.getBoundingClientRect();
  return { x: (cx - r.left) * (400 / r.width), y: (cy - r.top) * (620 / r.height) };
}

canvas.addEventListener("touchstart", e => { e.preventDefault(); if (gameOver) return resetGame(); swipeStart = getPos(e.touches[0].clientX, e.touches[0].clientY); }, { passive: false });
canvas.addEventListener("touchend", e => { e.preventDefault(); if (!swipeStart || ball.isMoving || gameOver) return; handleGesture(swipeStart, getPos(e.changedTouches[0].clientX, e.changedTouches[0].clientY)); swipeStart = null; }, { passive: false });
canvas.addEventListener("mousedown", e => { if (gameOver) return resetGame(); swipeStart = getPos(e.clientX, e.clientY); });
canvas.addEventListener("mouseup", e => { if (!swipeStart || ball.isMoving || gameOver) return; handleGesture(swipeStart, getPos(e.clientX, e.clientY)); swipeStart = null; });

function handleGesture(s, e) {
  const dx = e.x - s.x, dy = e.y - s.y;
  if (Math.hypot(dx, dy) < 25) { if (e.y < 320) shootBall(e.x, e.y); return; }
  if (dy < -20) shootBall(ball.startX + dx * 1.3, Math.max(115, Math.min(235, 240 + dy * 0.45)));
}

function evaluateShot() {
  shotsTaken++;
  const inGoal = ball.x > 68 && ball.x < 332 && ball.y > 138 && ball.y < 240;
  const hitKeeper = ball.x + 10 > keeper.x && ball.x - 10 < keeper.x + 44 && ball.y + 10 > keeper.y && ball.y - 10 < keeper.y + 65;
  if (!inGoal) { message = "MELENCENG!"; messageColor = "#ff5252"; shotResults.push("miss"); }
  else if (hitKeeper) { message = "DITEPIS KIPER!"; messageColor = "#ffab40"; shotResults.push("saved"); }
  else { message = "GOOOOOL!"; messageColor = "#69f0ae"; goals++; shotResults.push("goal"); }
  messageTimer = 75;
}

function update() {
  if (keeper.state === "idle" && !gameOver) keeper.x = 178 + Math.sin(Date.now() / 250) * 35;
  if (ball.isMoving) {
    ball.progress = Math.min(1, ball.progress + 0.045);
    ball.x = ball.startX + (ball.targetX - ball.startX) * ball.progress;
    ball.y = ball.startY + (ball.targetY - ball.startY) * ball.progress - Math.sin(ball.progress * Math.PI) * 35;
    ball.scale = 1 - ball.progress * 0.42;
    keeper.x += (keeper.targetX - keeper.x) * 0.14; keeper.y += (keeper.targetY - keeper.y) * 0.14;
    if (ball.progress === 1) { ball.isMoving = false; evaluateShot(); }
  }
  if (messageTimer > 0 && --messageTimer === 0) {
    message = "";
    if (shotsTaken >= maxShots) gameOver = true; else resetBallAndKeeper();
  }
}

function draw() {
  ctx.clearRect(0, 0, 400, 620);
  ctx.fillStyle = "rgba(255,255,255,0.06)"; ctx.fillRect(0, 290, 400, 60); ctx.fillRect(0, 410, 400, 60); ctx.fillRect(0, 530, 400, 60);
  ctx.strokeStyle = "rgba(255,255,255,0.7)"; ctx.lineWidth = 3; ctx.strokeRect(25, 240, 350, 320);
  ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(200, 516, 5, 0, 6.28); ctx.fill();
  ctx.fillStyle = "rgba(255,255,255,0.2)"; ctx.fillRect(60, 130, 280, 110);
  ctx.strokeStyle = "#fff"; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(60, 240); ctx.lineTo(60, 130); ctx.lineTo(340, 130); ctx.lineTo(340, 240); ctx.stroke();

  ctx.fillStyle = "#ffeb3b"; ctx.fillRect(keeper.x, keeper.y + 16, 44, 49);
  ctx.fillStyle = "#ffccbc"; ctx.beginPath(); ctx.arc(keeper.x + 22, keeper.y + 10, 10, 0, 6.28); ctx.fill();
  ctx.fillStyle = "#ff5722"; ctx.beginPath(); ctx.arc(keeper.x - 4, keeper.y + 28, 7, 0, 6.28); ctx.arc(keeper.x + 48, keeper.y + 28, 7, 0, 6.28); ctx.fill();

  const r = ball.radius * ball.scale;
  ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(ball.x, ball.y, r, 0, 6.28); ctx.fill();
  ctx.strokeStyle = "#222"; ctx.lineWidth = 2; ctx.stroke();
  ctx.fillStyle = "#222"; ctx.beginPath(); ctx.arc(ball.x, ball.y, r * 0.4, 0, 6.28); ctx.fill();

  ctx.fillStyle = "rgba(0,0,0,0.55)"; ctx.fillRect(0, 0, 400, 65);
  ctx.fillStyle = "#fff"; ctx.font = "bold 18px Arial"; ctx.textAlign = "left"; ctx.fillText("GOL: " + goals + " / 5", 18, 38);
  for (let i = 0; i < 5; i++) {
    ctx.beginPath(); ctx.arc(265 + i * 26, 32, 9, 0, 6.28);
    ctx.fillStyle = shotResults[i] === "goal" ? "#00e676" : (shotResults[i] ? "#ff5252" : "rgba(255,255,255,0.25)");
    ctx.fill(); ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.5; ctx.stroke();
  }
  if (shotsTaken === 0 && !ball.isMoving && !gameOver && !message) {
    ctx.fillStyle = "#fff"; ctx.font = "bold 16px Arial"; ctx.textAlign = "center"; ctx.fillText("Geser bola ke gawang untuk menendang", 200, 430);
  }
  if (message) {
    ctx.fillStyle = "rgba(0,0,0,0.7)"; ctx.fillRect(65, 285, 270, 55);
    ctx.fillStyle = messageColor; ctx.font = "bold 26px Arial"; ctx.textAlign = "center"; ctx.fillText(message, 200, 321);
  }
  if (gameOver) {
    ctx.fillStyle = "rgba(0,0,0,0.82)"; ctx.fillRect(0, 0, 400, 620);
    ctx.fillStyle = goals >= 3 ? "#69f0ae" : "#ff5252"; ctx.font = "bold 36px Arial"; ctx.textAlign = "center"; ctx.fillText(goals >= 3 ? "MENANG!" : "KALAH!", 200, 265);
    ctx.fillStyle = "#fff"; ctx.font = "bold 22px Arial"; ctx.fillText("Skor Akhir: " + goals + " dari 5 Gol", 200, 315);
    ctx.fillStyle = "#ffeb3b"; ctx.font = "bold 18px Arial"; ctx.fillText("Ketuk Layar untuk Main Lagi", 200, 365);
  }
}

function loop() { draw(); update(); requestAnimationFrame(loop); }
loop();
</script>
</body>
</html>"""

components.html(game_html, height=650)
