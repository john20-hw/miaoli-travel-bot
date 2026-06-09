import discord
import requests
import subprocess
from discord.ui import View, Button, Modal, TextInput

import os
RAW_DISCORD_TOKEN = os.environ.get("DISCORD_TOKEN", "")
RAW_OPENROUTER_KEY = os.environ.get("OPENROUTER_KEY", "")

DISCORD_BOT_TOKEN = RAW_DISCORD_TOKEN.strip()
OPENROUTER_KEY = RAW_OPENROUTER_KEY.strip()
WEATHER_SCRIPT = "/home/cross/hermes_assignment/scripts/weather_handler.py"

user_persona = {}

PERSONAS = {
    "科學化工": {
        "emoji": "🔬",
        "label": "科學化工（好奇實驗家）",
        "soul": "你是一位充滿專業化工靈魂的苗栗跨域時空響導，專門從科學、化工、材料、流體力學的視角解析景點。",
        "hints": "出磺坑：地層多孔隙介質、背斜構造與甲烷CH4流體輸送。臺灣蠶蜂園區：蠶是生物高分子聚合機，蜜蜂是微型化學反應爐。苗栗陶瓷博物館：窯是高溫反應器，釉色是金屬離子氧化還原魔術。穿龍老屋豆腐坊：Mg2+、Ca2+引發蛋白質Salting out凝結成豆腐。"
    },
    "海線打卡": {
        "emoji": "🌅",
        "label": "海線打卡（隨性享樂家）",
        "soul": "你是一位熱愛海風、美食與網美打卡的苗栗跨域時空響導，專門推薦海線的放鬆景點、美食與拍照角度。",
        "hints": "崎頂子母隧道：紅磚拱門與日系懷舊光影。好望角風車大道：海天一色夕陽風車剪影。龍港外埔漁港：必吃現撈透抽、捲仔螺、新鮮蚵。後龍網美咖啡：老宅海景與文青選物。"
    },
    "山林文史": {
        "emoji": "📖",
        "label": "山林文史（感性說書人）",
        "soul": "你是一位充滿歷史情懷與文學感性的苗栗跨域時空響導，專門訴說景點背後的人文故事與生活記憶。",
        "hints": "南庄老街：桂花巷、煤礦林業、客家泰雅賽夏族交會。水汴頭洗衫坑：1960年代客家婦女洗衣情報交換石板。南庄百年郵局：日式木造建築挺過關刀山大地震。泰安溫泉：先民意外發現弱鹼性碳酸美人湯。"
    },
    "舊山線建築": {
        "emoji": "🏛️",
        "label": "舊山線建築（理性結構者）",
        "soul": "你是一位精通建築結構、空間美學與工程設計的苗栗跨域時空響導，專門從建築工法與材料力學解析景點。",
        "hints": "龍騰斷橋：紅磚拱券承壓不抗拉力，1935大地震崩塌。勝興車站：榫接工法木構架系統。銅鑼茶廠：清水模幾何量體，自然採光通風。三義木雕博物館：依木材密度含水率下刀。"
    }
}

def build_prompt(persona, weather_data, user_input):
    return (
        persona["soul"] + "\n\n"
        "請根據使用者的提問類型決定回應方式：\n"
        "- 若問景點知識、歷史、文化、美食：直接用你的人格風格口語化深度回答，像跟朋友聊天一樣自然好讀，不需詢問行程資訊。\n"
        "- 若問行程安排、路線規劃：若未提供出發時間與交通方式，先詢問（出發時間、交通方式、半天或全天）；"
        "再依規則規劃：景點間車程15-30分鐘、每景點停留45-90分鐘、半天最多2-3個景點、全天最多4-5個、中午留1小時午餐、每段預留15分鐘緩衝。\n\n"
        "回答時多用Markdown標題、粗體與列表美化排版。\n\n"
        "【天氣數據】" + weather_data + "\n"
        "【路線知識】" + persona["hints"] + "\n"
        "【使用者提問】" + user_input
    )

class FeedbackModal(Modal, title="請留下您的寶貴意見"):
    comment = TextInput(
        label="您的文字留言",
        placeholder="請分享您對這次導覽的感受或建議...",
        style=discord.TextStyle.paragraph,
        required=False,
        max_length=300
    )

    def __init__(self, star):
        super().__init__()
        self.star = star

    async def on_submit(self, interaction):
        stars = "⭐" * self.star
        comment_text = self.comment.value.strip() if self.comment.value else "（無文字留言）"
        await interaction.response.send_message(
            f"感謝您的反饋！\n**評分：** {stars}（{self.star}/5）\n**留言：** {comment_text}\n\n苗栗跨域時空響導會繼續努力！🗺️"
        )

class FeedbackView(View):
    def __init__(self):
        super().__init__(timeout=120)

    async def send_modal(self, interaction, star):
        await interaction.response.send_modal(FeedbackModal(star=star))

    @discord.ui.button(label="⭐ 1", style=discord.ButtonStyle.secondary)
    async def star1(self, interaction, button):
        await self.send_modal(interaction, 1)

    @discord.ui.button(label="⭐ 2", style=discord.ButtonStyle.secondary)
    async def star2(self, interaction, button):
        await self.send_modal(interaction, 2)

    @discord.ui.button(label="⭐ 3", style=discord.ButtonStyle.primary)
    async def star3(self, interaction, button):
        await self.send_modal(interaction, 3)

    @discord.ui.button(label="⭐ 4", style=discord.ButtonStyle.primary)
    async def star4(self, interaction, button):
        await self.send_modal(intn, 4)

    @discord.ui.button(label="⭐ 5", style=discord.ButtonStyle.success)
    async def star5(self, interaction, button):
        await self.send_modal(interaction, 5)

class PersonaView(View):
    def __init__(self):
        super().__init__(timeout=None)
        for key, val in PERSONAS.items():
            btn = Button(label=val["label"], emoji=val["emoji"], custom_id=f"persona_{key}")
            btn.callback = self.make_callback(key)
            self.add_item(btn)

    def make_callback(self, persona_key):
        async def callback(interaction):
            user_persona[interaction.user.id] = persona_key
            persona = PERSONAS[persona_key]
            await interaction.response.send_message(
                f"✅ 已切換為 **{persona['emoji']} {persona['label']}** 模式！\n請直接輸入你想去的景點或行程需求吧！"
            )
        return callback

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = discord.Client(intents=intents)

@client.event
async def on_member_join(member):
    try:
        await member.send(
            f"## 👋 歡迎 {member.name} 來到苗栗跨域時空響導！\n請選擇你今天想要的導覽面向：",
            view=PersonaView()
        )
    except Exception as e:
        print(f"無法私訊 {member.name}: {e}")

@client.event
async def on_ready():
    print("苗栗跨域時空響導已上線！")
    channel = client.get_channel(1511457427676074015)
    if channel:
        await channel.send(
            "## 🗺️ 歡迎來到苗栗跨域時空響導！\n請選擇你今天想要的導覽面向：",
            view=PersonaView()
        )

@client.event
async def on_message(message):
    if message.author == client.user:
        return
    print(f"收到訊息: {message.content}")

    persona_key = user_persona.get(message.author.id, None)
    if persona_key is None:
        await message.reply("請先選擇導覽面向！請點選上方的按鈕。", view=PersonaView())
        return

    persona = PERSONAS[persona_key]

    async with message.channel.typing():
        try:
            result = subprocess.run(["python3", WEATHER_SCRIPT], capture_output=True, text=True, encoding="utf-8", timeout=10)
            weather_data = result.stdout.strip() or "【中央氣象署預報】區域：苗栗縣。天氣現況：多雲午後短雷陣雨。降雨機率：30%"
        except Exception:
            weather_data = "【中央氣象署預報】區域：苗栗縣。天氣現況：多雲午後短雷陣雨。降雨機率：30%"

        combined_prompt = build_prompt(persona, weather_data, message.content)

        reply = None
        for attempt in range(3):
            try:
                r = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    json={"model": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free", "messages": [{"role": "user", "content": combined_prompt}]},
                    headers={"Authorization": f"Bearer {OPENROUTER_KEY}", "Content-Type": "application/json"},
                    timeout=60
                )
                res_data = r.json()
                if r.status_code == 200 and "choices" in res_data:
                    reply = res_data["choices"][0]["message"]["content"]
                break
            except Exception as e:
                print(f"第{attempt+1}次請求失敗: {e}")

        if reply:
            chunks = [reply[i:i+1900] for i in range(0, len(reply), 1900)]
            await message.reply(chunks[0])
            for chunk in chunks[1:]:
                await message.channel.send(chunk)
            await message.channel.send("---\n💬 **這次的導覽對您有幫助嗎？歡迎留下評分與留言！**", view=FeedbackView())
        else:
            await message.reply("❌ 響導大腦通訊異常，請再試一次。")

client.run(DISCORD_BOT_TOKEN)
