import json, os, threading
from flask import Flask, request, jsonify
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, ChatJoinRequestHandler, CommandHandler, MessageHandler, filters
from telegram.constants import ParseMode

BOT_TOKEN = "8922115451:AAFSgVC-rsKfgsLhRBQfvYaSuweuFnVJgms"
ADMIN_ID = 8804570605
CONFIG_FILE = "config.json"

app_flask = Flask(__name__)
@app_flask.route('/')
def home(): return "OK"
@app_flask.route('/get_config')
def get(): return jsonify(load_config())
@app_flask.route('/save_config', methods=['POST'])
def save():
    data = request.json
    config = load_config()
    for k in ['welcome_text','video_text','buttons','file_text','voice_text','gif_text']:
        if k in data: config[k]=data[k]
    save_config(config)
    return {"status":"ok"}

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f: return json.load(f)
    return {"welcome_text":"Hello {name}","buttons":[{"text":"A","url":"https://a.com"},{"text":"B","url":"https://b.com"},{"text":"C","url":"https://c.com"},{"text":"D","url":"https://d.com"},{"text":"E","url":"https://e.com"}],"video_file_id":None,"file_id":None,"voice_id":None,"gif_id":None,"video_text":"","file_text":"","voice_text":"","gif_text":""}
def save_config(c): 
    with open(CONFIG_FILE,'w') as f: json.dump(c,f)

def build_kb(btns):
    kb=[]; row=[]
    for b in btns:
        if not b.get('url'): continue
        row.append(InlineKeyboardButton(b['text'], url=b['url']))
        if len(row)==2: kb.append(row); row=[]
    if row: kb.append(row)
    return InlineKeyboardMarkup(kb) if kb else None

async def send_seq(bot, cid, cfg, name):
    txt = cfg['welcome_text'].replace('{name}',name)
    await bot.send_message(cid, txt, parse_mode=ParseMode.HTML)
    kb1 = build_kb(cfg['buttons'][:3])
    if cfg.get('video_file_id'):
        await bot.send_video(cid, cfg['video_file_id'], caption=cfg.get('video_text',''), reply_markup=kb1)
    elif kb1: await bot.send_message(cid, '👇', reply_markup=kb1)
    if cfg.get('gif_id'): await bot.send_animation(cid, cfg['gif_id'], caption=cfg.get('gif_text',''))
    if cfg.get('file_id'): await bot.send_document(cid, cfg['file_id'], caption=cfg.get('file_text',''))
    if cfg.get('voice_id'): 
        await bot.send_voice(cid, cfg['voice_id'])
        if cfg.get('voice_text'): await bot.send_message(cid, cfg['voice_text'])
    kb2 = build_kb(cfg['buttons'][3:5])
    if kb2: await bot.send_message(cid, '🔗 Links', reply_markup=kb2)

async def panel(update, context):
    if update.effective_user.id != ADMIN_ID: return
    # 🔴🔴🔴 YAHAN NETLIFY URL DAALO (baad me milega) 🔴🔴🔴
    url = "https://your-app.netlify.app"
    await update.message.reply_text("Admin Panel", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Open", web_app=WebAppInfo(url=url))]]))

async def preview(update, c): 
    if update.effective_user.id == ADMIN_ID: await send_seq(c.bot, update.effective_chat.id, load_config(), 'Admin')

async def join_req(update, c):
    req = update.chat_join_request
    await send_seq(c.bot, req.from_user.id, load_config(), req.from_user.first_name)
    await c.bot.approve_chat_join_request(req.chat.id, req.from_user.id)

def run():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(ChatJoinRequestHandler(join_req))
    app.add_handler(CommandHandler('panel', panel))
    app.add_handler(CommandHandler('preview', preview))
    threading.Thread(target=lambda: app_flask.run(host='0.0.0.0', port=8080), daemon=True).start()
    app.run_polling()

if __name__ == "__main__": run()