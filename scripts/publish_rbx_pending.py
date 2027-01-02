"""Upload pending Roblox shorts (#3..#13) to @sovenok_lunya; records ids in youtube_uploaded.json."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__)); import yt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISC = "Неофициальный фанатский ролик, не связан с Roblox Corporation. Видео создано с помощью нейросетей."
WYR = "Что выберешь? Отвечай быстро — у тебя 3 секунды! Пиши свой выбор в комментариях 👇"
EMO = "Угадай Roblox-игру по трём эмодзи! Сколько угадал? 👇"
TAGS = ["roblox", "роблокс", "shorts", "что выберешь", "угадай игру", "roblox shorts"]
P = [("rbx_wyr_03", "Дом или ракета? Что выберешь? 🎮 Roblox Что выберешь #shorts", WYR),
     ("rbx_emoji_04", "Угадаешь игру по эмодзи? 🎮 Roblox Угадай игру #shorts", EMO),
     ("rbx_wyr_05", "Рыцарь или космонавт? 🎮 Roblox Что выберешь #shorts", WYR),
     ("rbx_emoji_06", "Угадай игру за 3 секунды! 🎮 Roblox Угадай по эмодзи #shorts", EMO),
     ("rbx_wyr_07", "Котик или дракончик? 🎮 Roblox Что выберешь #shorts", WYR),
     ("rbx_emoji_08", "Узнаешь игру по 3 эмодзи? 🎮 Roblox Угадай игру #shorts", EMO),
     ("rbx_wyr_09", "Снеговик или санки? Новогодний выбор 🎮 Roblox Что выберешь #shorts", WYR),
     ("rbx_emoji_10", "Только профи угадают все 5! 🎮 Roblox Угадай по эмодзи #shorts", EMO),
     ("rbx_wyr_11", "Свой остров или свой замок? 🎮 Roblox Что выберешь #shorts", WYR),
     ("rbx_emoji_12", "Угадай игру по эмодзи! 🎮 Roblox Угадай игру #shorts", EMO),
     ("rbx_wyr_13", "Волшебная палочка или монеты? 🎮 Roblox Что выберешь #shorts", WYR),
     ("rbx_emoji_14", "Угадаешь все 5 игр? 🎮 Roblox Угадай по эмодзи #shorts", EMO),
     ("rbx_wyr_15", "Санки или коньки? 🎮 Roblox Что выберешь #shorts", WYR),
     ("rbx_emoji_16", "Новогодняя загадка: угадай игру! 🎮 Roblox Угадай по эмодзи #shorts", EMO),
     ("rbx_wyr_17", "Салют или подарок? С Новым годом! 🎮 Roblox Что выберешь #shorts", WYR),
     ("rbx_emoji_18", "Угадай игру по 3 эмодзи! 🎮 Roblox Угадай игру #shorts", EMO)]
log_p = f"{R}/youtube_uploaded.json"; log = json.load(open(log_p)); done = {x["file"] for x in log}
c = yt.channel()["items"][0]["snippet"].get("customUrl", "")
if c.lower() != "@sovenok_lunya": sys.exit(f"WRONG CHANNEL {c}")
for f, title, d in P:
    if f in done: continue
    r = yt.upload(f"{R}/roblox/{f}.mp4", title[:100], f"{d}\n\n{DISC}\n\n#shorts #roblox #роблокс", TAGS)
    vid = r.get("id")
    if not vid: print(f, "ERR", json.dumps(r)[:300], flush=True); break
    log.append({"file": f, "id": vid, "note": "Roblox short"}); json.dump(log, open(log_p, "w"), ensure_ascii=False, indent=1)
    print(f, f"https://youtube.com/shorts/{vid}", flush=True)
