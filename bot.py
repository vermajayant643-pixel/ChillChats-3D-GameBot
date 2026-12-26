import os
import random
import sqlite3
import threading
from io import BytesIO
from flask import Flask, render_template_string
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from PIL import Image, ImageDraw, ImageFont

# ================= CONFIG =================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9086914290:AAFwLc7pU0cMuP_cqtBVYrpf7u_Um_hieHo")
BOT_USERNAME = "Itzsimmibot"
OWNER_USERNAME = "jayantuu"
OWNER_ID = int(os.environ.get("OWNER_ID", "6789796189"))
GROUP_NAME = "Chill Chats ✨"
SUPPORT_GROUP_LINK = "https://t.me/+VvLtUq00M4o1Yjc1"
# Render par live hone ke baad apna HTTPS URL yahan daalna:
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://your-app-name.onrender.com/games")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
app = Flask(__name__)

# ================= DATABASE =================
conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)")
conn.commit()

def save_user(user_id):
    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()

# ================= 3D MINI APP HTML/CSS/JS =================
GAME_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>3D Game Arena • @jayantuu</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=Poppins:wght@500;700;900&display=swap');
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
  body {
    background: radial-gradient(circle at center, #1b2838 0%, #090d16 100%);
    color: #fff; font-family: 'Poppins', sans-serif;
    min-height: 100vh; overflow-x: hidden; position: relative;
    display: flex; flex-direction: column; align-items: center;
  }
  /* Watermark Background */
  .bg-watermark {
    position: fixed; inset: 0; display: flex; flex-direction: column;
    justify-content: center; align-items: center; pointer-events: none; z-index: 0;
    opacity: 0.08; transform: rotate(-18deg);
  }
  .bg-watermark span {
    font-family: 'Cinzel', serif; font-size: clamp(2.5rem, 8vw, 6rem);
    font-weight: 700; letter-spacing: 8px;
    background: linear-gradient(90deg, #00f2fe, #ff007f, #ffd700);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  }
  .container { position: relative; z-index: 2; width: 100%; max-width: 960px; padding: 12px; }
  .header {
    display: flex; justify-content: space-between; align-items: center;
    background: rgba(255,255,255,0.06); backdrop-filter: blur(10px);
    padding: 10px 18px; border-radius: 14px; border: 1px solid rgba(0,242,254,0.3);
    margin-bottom: 12px; box-shadow: 0 8px 25px rgba(0,0,0,0.5);
  }
  .brand { font-weight: 900; font-size: 1.05rem; color: #00f2fe; letter-spacing: 1px; }
  .owner-tag { font-size: 0.78rem; background: linear-gradient(90deg,#ff007f,#ff6a00); padding: 4px 10px; border-radius: 20px; font-weight: 700; }

  .tabs { display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; margin-bottom: 14px; }
  .tab-btn {
    padding: 8px 16px; border: none; border-radius: 12px; cursor: pointer;
    background: rgba(255,255,255,0.08); color: #ddd; font-weight: 700; transition: 0.25s;
    border: 1px solid rgba(255,255,255,0.12);
  }
  .tab-btn.active {
    background: linear-gradient(135deg, #00f2fe, #4facfe); color: #000;
    transform: translateY(-2px); box-shadow: 0 6px 18px rgba(0,242,254,0.45);
  }
  .panel { display: none; }
  .panel.active { display: block; animation: fadeIn 0.35s ease; }
  @keyframes fadeIn { from { opacity: 0; transform: scale(0.97); } to { opacity: 1; transform: scale(1); } }

  /* 3D UNO TABLE */
  .uno-table {
    background: radial-gradient(ellipse at center, #0f5132 0%, #072617 80%);
    border: 6px solid #c59b27; border-radius: 28px; padding: 18px;
    box-shadow: inset 0 0 60px rgba(0,0,0,0.8), 0 15px 40px rgba(0,0,0,0.7);
    perspective: 1000px; text-align: center; position: relative;
  }
  .bot-area { display: flex; justify-content: center; gap: 4px; margin-bottom: 14px; min-height: 55px; }
  .card-back {
    width: 38px; height: 56px; background: linear-gradient(135deg,#111,#333);
    border: 2px solid #fff; border-radius: 7px; display: flex; align-items: center;
    justify-content: center; font-size: 9px; font-weight: 900; color: #ff3b30;
    box-shadow: 0 4px 10px rgba(0,0,0,0.6); transform: rotateX(15deg);
  }
  .center-pile { display: flex; justify-content: center; align-items: center; gap: 28px; margin: 14px 0; }
  .uno-card {
    width: 68px; height: 102px; border-radius: 12px; border: 3px solid #fff;
    display: inline-flex; flex-direction: column; justify-content: center; align-items: center;
    font-weight: 900; font-size: 1.55rem; color: #fff; cursor: pointer;
    box-shadow: 0 10px 20px rgba(0,0,0,0.55); position: relative;
    transition: transform 0.25s cubic-bezier(.17,.67,.83,.67), box-shadow 0.25s;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
  }
  .uno-card::before {
    content: ""; position: absolute; width: 82%; height: 68%;
    background: rgba(255,255,255,0.18); border-radius: 50%; transform: rotate(-28deg);
  }
  .uno-card:hover { transform: translateY(-16px) rotateX(10deg) scale(1.08); z-index: 10; box-shadow: 0 18px 30px rgba(0,0,0,0.7); }
  .c-red { background: linear-gradient(145deg, #ff416c, #b31217); }
  .c-blue { background: linear-gradient(145deg, #2193b0, #0b486b); }
  .c-green { background: linear-gradient(145deg, #56ab2f, #1d5b1f); }
  .c-yellow { background: linear-gradient(145deg, #f7b733, #c47f00); }
  .c-wild { background: conic-gradient(#ff416c, #f7b733, #56ab2f, #2193b0, #ff416c); }

  .player-hand { display: flex; justify-content: center; flex-wrap: wrap; gap: 8px; margin-top: 16px; min-height: 112px; }
  .status-bar { font-size: 0.92rem; font-weight: 700; margin: 10px 0; color: #ffd700; min-height: 24px; }
  .action-btn {
    background: linear-gradient(90deg, #ff007f, #ff6a00); color: #fff; border: none;
    padding: 9px 18px; border-radius: 25px; font-weight: 700; cursor: pointer;
    box-shadow: 0 5px 15px rgba(255,0,127,0.4); margin: 4px;
  }
  .color-picker {
    display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.8);
    z-index: 50; justify-content: center; align-items: center; flex-direction: column;
  }
  .color-picker.show { display: flex; }
  .cp-grid { display: grid; grid-template-columns: repeat(2, 95px); gap: 12px; margin-top: 14px; }
  .cp-box { height: 70px; border-radius: 14px; border: 3px solid #fff; cursor: pointer; font-weight: 900; display:flex; align-items:center; justify-content:center; }

  .shuffle-anim { animation: shuffle 0.55s ease-in-out 2; }
  @keyframes shuffle {
    0% { transform: translateX(0) rotate(0deg); }
    25% { transform: translateX(-25px) rotate(-12deg); }
    50% { transform: translateX(25px) rotate(12deg); }
    100% { transform: translateX(0) rotate(0deg); }
  }

  /* 3D TIC TAC TOE */
  .ttt-board { display: grid; grid-template-columns: repeat(3, 92px); gap: 10px; justify-content: center; margin: 18px auto; perspective: 600px; }
  .ttt-cell {
    width: 92px; height: 92px; background: rgba(255,255,255,0.07);
    border: 2px solid #00f2fe; border-radius: 16px; display: flex; align-items: center;
    justify-content: center; font-size: 2.5rem; cursor: pointer;
    box-shadow: 0 8px 18px rgba(0,0,0,0.5); transition: 0.2s;
  }
  .ttt-cell:hover { transform: scale(1.06) rotateX(8deg); background: rgba(0,242,254,0.18); }

  /* 3D FLIP CARD (TOD / QUIZ) */
  .glass-card {
    background: rgba(255,255,255,0.08); backdrop-filter: blur(12px);
    border: 2px solid rgba(255,215,0,0.5); border-radius: 22px; padding: 26px;
    max-width: 520px; margin: 16px auto; text-align: center;
    box-shadow: 0 15px 35px rgba(0,0,0,0.6);
  }
  .big-text { font-size: 1.2rem; font-weight: 700; margin: 18px 0; min-height: 60px; }
</style>
</head>
<body>
  <div class="bg-watermark">
    <span>OWNER</span>
    <span>@JAYANTUU</span>
  </div>

  <div class="container">
    <div class="header">
      <div class="brand">🎮 CHILL CHATS 3D ARENA</div>
      <div class="owner-tag">👑 @jayantuu</div>
    </div>

    <div class="tabs">
      <button class="tab-btn active" onclick="switchTab('uno', this)">🃏 3D UNO</button>
      <button class="tab-btn" onclick="switchTab('ttt', this)">❌⭕ 3D Tic-Tac-Toe</button>
      <button class="tab-btn" onclick="switchTab('tod', this)">🎭 Truth & Dare</button>
    </div>

    <!-- UNO PANEL -->
    <div id="uno" class="panel active">
      <div class="uno-table">
        <div style="font-size:0.8rem; color:#ccc;">🤖 AI Bot Cards (<span id="botCount">0</span>)</div>
        <div class="bot-area" id="botHand"></div>

        <div class="center-pile">
          <div class="uno-card c-wild" onclick="drawPlayerCard()" title="Draw Card" style="font-size:0.85rem;">DRAW<br>+1</div>
          <div id="topCard" class="uno-card c-red">0</div>
        </div>

        <div class="status-bar" id="unoStatus">Click "Shuffle & Start" to play!</div>
        <div>
          <button class="action-btn" onclick="initUNO()">🔄 Shuffle & Start</button>
        </div>

        <div class="player-hand" id="playerHand"></div>
      </div>
    </div>

    <!-- TTT PANEL -->
    <div id="ttt" class="panel">
      <div class="glass-card">
        <h3>❌⭕ 3D Neon Tic-Tac-Toe</h3>
        <div class="status-bar" id="tttStatus">Your turn (❌)</div>
        <div class="ttt-board" id="tttBoard"></div>
        <button class="action-btn" onclick="initTTT()">🔄 New Match</button>
      </div>
    </div>

    <!-- TOD PANEL -->
    <div id="tod" class="panel">
      <div class="glass-card">
        <h3>🎭 Classic Truth or Dare</h3>
        <div class="big-text" id="todText">Pick Truth or Dare below!</div>
        <button class="action-btn" style="background:linear-gradient(90deg,#2193b0,#6dd5ed);" onclick="pickTOD('T')">🔵 Truth</button>
        <button class="action-btn" onclick="pickTOD('D')">🔴 Dare</button>
      </div>
    </div>
  </div>

  <!-- +4 / WILD COLOR PICKER -->
  <div class="color-picker" id="colorPicker">
    <h2>🌈 Choose Next Color</h2>
    <div class="cp-grid">
      <div class="cp-box c-red" onclick="setWildColor('red')">RED</div>
      <div class="cp-box c-blue" onclick="setWildColor('blue')">BLUE</div>
      <div class="cp-box c-green" onclick="setWildColor('green')">GREEN</div>
      <div class="cp-box c-yellow" onclick="setWildColor('yellow')">YELLOW</div>
    </div>
  </div>

<script>
  const tg = window.Telegram?.WebApp;
  if (tg) { tg.expand(); }

  function switchTab(id, btn) {
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(id).classList.add('active');
    btn.classList.add('active');
  }

  // ===== 3D UNO LOGIC (+4, WILD, +2, SKIP, REVERSE, SHUFFLE) =====
  const colors = ['red', 'blue', 'green', 'yellow'];
  const values = ['0','1','2','3','4','5','6','7','8','9','+2','🚫','🔄'];
  let playerHand = [], botHand = [], topCard = null, activeColor = 'red', waitingWild = false;

  function makeCard() {
    if (Math.random() < 0.16) return { color: 'wild', val: Math.random() < 0.5 ? '+4' : 'WILD' };
    return { color: colors[Math.floor(Math.random()*colors.length)], val: values[Math.floor(Math.random()*values.length)] };
  }

  function initUNO() {
    const table = document.querySelector('.uno-table');
    table.classList.add('shuffle-anim');
    setTimeout(() => table.classList.remove('shuffle-anim'), 1100);
    playerHand = Array.from({length: 7}, makeCard);
    botHand = Array.from({length: 7}, makeCard);
    topCard = { color: colors[Math.floor(Math.random()*4)], val: String(Math.floor(Math.random()*10)) };
    activeColor = topCard.color;
    document.getElementById('unoStatus').innerText = "Shuffled! Your Turn — Play a card!";
    renderUNO();
  }

  function renderUNO() {
    document.getElementById('botCount').innerText = botHand.length;
    document.getElementById('botHand').innerHTML = botHand.map(() => `<div class="card-back">UNO</div>`).join('');
    const tc = document.getElementById('topCard');
    tc.className = `uno-card c-${activeColor}`;
    tc.innerText = topCard.val;

    document.getElementById('playerHand').innerHTML = playerHand.map((c, i) => `
      <div class="uno-card c-${c.color}" onclick="playCard(${i})">${c.val}</div>
    `).join('');
  }

  function canPlay(card) {
    return card.color === 'wild' || card.color === activeColor || card.val === topCard.val;
  }

  function playCard(i) {
    if (waitingWild) return;
    const card = playerHand[i];
    if (!canPlay(card)) {
      document.getElementById('unoStatus').innerText = `❌ Match ${activeColor.toUpperCase()} or ${topCard.val}!`;
      return;
    }
    playerHand.splice(i, 1);
    topCard = card;
    if (playerHand.length === 0) {
      document.getElementById('unoStatus').innerText = "🏆🎉 YOU WON! Beat the AI Bot!";
      renderUNO(); return;
    }
    if (card.color === 'wild') {
      if (card.val === '+4') { for(let k=0;k<4;k++) botHand.push(makeCard()); }
      waitingWild = true;
      document.getElementById('colorPicker').classList.add('show');
      renderUNO(); return;
    }
    activeColor = card.color;
    if (card.val === '+2') { botHand.push(makeCard(), makeCard()); document.getElementById('unoStatus').innerText = "💥 Bot drew +2! Your turn again!"; renderUNO(); return; }
    if (card.val === '🚫' || card.val === '🔄') { document.getElementById('unoStatus').innerText = "🔥 Bot skipped! Your turn again!"; renderUNO(); return; }
    renderUNO();
    setTimeout(botTurn, 650);
  }

  function setWildColor(col) {
    activeColor = col;
    waitingWild = false;
    document.getElementById('colorPicker').classList.remove('show');
    document.getElementById('unoStatus').innerText = `🌈 Color changed to ${col.toUpperCase()}!`;
    renderUNO();
    setTimeout(botTurn, 650);
  }

  function drawPlayerCard() {
    if (waitingWild) return;
    playerHand.push(makeCard());
    document.getElementById('unoStatus').innerText = "📥 Drew 1 card! Bot's turn...";
    renderUNO();
    setTimeout(botTurn, 650);
  }

  function botTurn() {
    const idx = botHand.findIndex(c => canPlay(c));
    if (idx === -1) {
      botHand.push(makeCard());
      document.getElementById('unoStatus').innerText = "🤖 Bot drew a card! Your turn!";
    } else {
      const card = botHand.splice(idx, 1)[0];
      topCard = card;
      activeColor = card.color === 'wild' ? colors[Math.floor(Math.random()*4)] : card.color;
      if (card.val === '+4') { for(let k=0;k<4;k++) playerHand.push(makeCard()); }
      if (card.val === '+2') { playerHand.push(makeCard(), makeCard()); }
      document.getElementById('unoStatus').innerText = botHand.length === 0 ? "🤖 AI Bot Won! Click Shuffle & Start." : `🤖 Bot played ${card.val} (${activeColor.toUpperCase()})!`;
    }
    renderUNO();
  }

  // ===== 3D TIC TAC TOE =====
  let tttBoard = Array(9).fill('');
  function initTTT() { tttBoard = Array(9).fill(''); document.getElementById('tttStatus').innerText = "Your turn (❌)"; renderTTT(); }
  function renderTTT() {
    document.getElementById('tttBoard').innerHTML = tttBoard.map((v, i) => `<div class="ttt-cell" onclick="moveTTT(${i})">${v}</div>`).join('');
  }
  function checkTTT() {
    const wins = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
    for (const [a,b,c] of wins) if (tttBoard[a] && tttBoard[a]===tttBoard[b] && tttBoard[a]===tttBoard[c]) return tttBoard[a];
    return tttBoard.includes('') ? null : 'DRAW';
  }
  function moveTTT(i) {
    if (tttBoard[i] || checkTTT()) return;
    tttBoard[i] = '❌';
    let res = checkTTT();
    if (!res) {
      const empty = tttBoard.map((v,idx)=>v===''?idx:-1).filter(x=>x!==-1);
      if (empty.length) tttBoard[empty[Math.floor(Math.random()*empty.length)]] = '⭕';
      res = checkTTT();
    }
    renderTTT();
    if (res === '❌') document.getElementById('tttStatus').innerText = "🏆 You Won! 🔥";
    else if (res === '⭕') document.getElementById('tttStatus').innerText = "🤖 AI Bot Won!";
    else if (res === 'DRAW') document.getElementById('tttStatus').innerText = "🤝 Match Draw!";
  }

  // ===== TRUTH OR DARE =====
  const truths = ["Apne crush ka pehla letter kya hai? 👀","Aakhri baar kisse jhoot bola tha? 🤥","Sabse funny bachpan ka kissa sunao! 😂","Group mein sabse chill member kaun hai? ✨"];
  const dares = ["Bio mein 1 ghanta 'I love Chill Chats' likho! 🔥","Kisi ek dost ke liye 2 line shayari likho! 🌹","Apna sabse funny emoji combo bhejo! 🤡","Text mein 3 baar 'Main Pro Hoon' likho! 😎"];
  function pickTOD(type) {
    const arr = type === 'T' ? truths : dares;
    document.getElementById('todText').innerText = arr[Math.floor(Math.random()*arr.length)];
  }

  initUNO();
  initTTT();
</script>
</body>
</html>
"""

# ================= WELCOME CARD =================
def generate_welcome_card(name, username):
    width, height = 900, 450
    img = Image.new("RGB", (width, height), (10, 10, 28))
    draw = ImageDraw.Draw(img)
    for y in range(height):
        draw.line([(0, y), (width, y)], fill=(int(15+y/height*45), int(10+y/height*20), int(40+y/height*90)))
    draw.rectangle([12, 12, width-12, height-12], outline=(0, 255, 220), width=6)
    draw.rectangle([24, 24, width-24, height-24], outline=(255, 0, 160), width=3)
    try:
        fb = ImageFont.truetype("/system/fonts/Roboto-Bold.ttf", 52)
        fm = ImageFont.truetype("/system/fonts/Roboto-Regular.ttf", 32)
        fs = ImageFont.truetype("/system/fonts/Roboto-Regular.ttf", 24)
    except:
        fb = fm = fs = ImageFont.load_default()
    draw.text((48, 55), f"WELCOME TO {GROUP_NAME.upper()}", fill=(0, 255, 220), font=fm)
    draw.text((48, 155), name[:20], fill=(255, 255, 255), font=fb)
    if username:
        draw.text((48, 230), f"@{username}", fill=(255, 110, 199), font=fm)
    draw.text((48, 350), "3D UNO (+4) • Tic-Tac-Toe • Truth/Dare | @jayantuu", fill=(210, 210, 230), font=fs)
    bio = BytesIO()
    bio.name = "welcome.png"
    img.save(bio, "PNG")
    bio.seek(0)
    return bio

def main_menu_kb():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("🎮 PLAY 3D UNO (+4) & GAMES", web_app=WebAppInfo(url=WEBAPP_URL)))
    kb.add(
        InlineKeyboardButton("➕ Add to Group", url=f"https://t.me/{BOT_USERNAME}?startgroup=true"),
        InlineKeyboardButton("📢 Add to Channel", url=f"https://t.me/{BOT_USERNAME}?startchannel=true")
    )
    kb.add(
        InlineKeyboardButton("💬 Join Chill Chats", url=SUPPORT_GROUP_LINK),
        InlineKeyboardButton("👤 Help / Owner", url=f"https://t.me/{OWNER_USERNAME}")
    )
    return kb

# ================= BOT HANDLERS =================
@bot.message_handler(commands=["start", "help"])
def send_welcome(message):
    save_user(message.from_user.id)
    card = generate_welcome_card(message.from_user.first_name, message.from_user.username)
    caption = (
        f"✨ <b>Hey {message.from_user.first_name}!</b> ✨\n\n"
        f"<b>3D Game Arena</b> ab live hai — Real 3D <b>UNO (+4, +2, Wild, Shuffle)</b>, "
        f"<b>Neon Tic-Tac-Toe</b> aur <b>Truth & Dare</b> full-screen landscape view mein!\n\n"
        f"👑 Owner: <b>@{OWNER_USERNAME}</b>"
    )
    bot.send_photo(message.chat.id, card, caption=caption, reply_markup=main_menu_kb())

@bot.message_handler(commands=["broadcast"])
def broadcast_msg(message):
    if message.from_user.id != OWNER_ID:
        return bot.reply_to(message, "❌ Sirf Owner (@jayantuu) ke liye!")
    text = message.text.replace("/broadcast", "", 1).strip()
    if not text:
        return bot.reply_to(message, "Usage: <code>/broadcast Aapka promotion message</code>")
    cursor.execute("SELECT user_id FROM users")
    sent = 0
    for (uid,) in cursor.fetchall():
        try:
            bot.send_message(uid, text)
            sent += 1
        except:
            pass
    bot.reply_to(message, f"✅ Promotion <b>{sent}</b> users ko DM ho gaya!")

@bot.message_handler(content_types=["new_chat_members"])
def welcome_member(message):
    for m in message.new_chat_members:
        if m.is_bot: continue
        save_user(m.id)
        card = generate_welcome_card(m.first_name, m.username)
        bot.send_photo(
            message.chat.id, card,
            caption=f"🎉 <b>Welcome {m.first_name}!</b>\n<b>{GROUP_NAME}</b> mein masti karo aur <b>3D UNO</b> khelo! 🔥",
            reply_markup=main_menu_kb()
        )

# ================= FLASK ROUTES =================
@app.route("/")
def home():
    return "Chill Chats 3D Game Bot by @jayantuu is Running!"

@app.route("/games")
def games_page():
    return render_template_string(GAME_HTML)

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    print("3D Game Bot is running...")
    bot.infinity_polling()
