import random
from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult
from astrbot.api.star import Context, Star, register
from datetime import datetime, timezone, timedelta
from astrbot.api import logger
from botpy.http import Route
import json
import os

@register("tarot", "星星旁の旷野", "一个简单的塔罗牌插件", "1.0.0")
class MyPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)

    
    @filter.command("tarot",alice = {"塔罗牌", "ba塔罗牌", "tlp", "塔罗"})
    async def tarot(self, event: AstrMessageEvent):
        """抽取今日塔罗牌"""
        
        if event.is_private_chat:     
            user_id = event.message_obj.raw_message.author.user_openid
            openid = user_id
        else:
            user_id = event.message_obj.raw_message.author.member_openid
            openid = event.message_obj.raw_message.group_openid
        
        today_time = int(datetime.now(timezone(timedelta(hours=8))).replace(hour=0, minute=0, second=0, microsecond=0).timestamp())

        # 以 0 点时间戳 + 用户标识 作为随机种子，同人同天结果固定
        seed = f"{today_time}|{openid}"
        rng = random.Random(seed)
        tarot_index = rng.randint(0, 21)
        tarot_size = rng.randint(0, 1)  # 0 正位，1 逆位
        
        tarot_url = f"https://als.cn-nb1.rains3.com/tarot/{tarot_size}_{tarot_index}.png"

        current_dir = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(current_dir, "tarotBA.json"), "r", encoding="utf-8") as f:
            data_BA = json.load(f)
        cards_BA = data_BA["cards"]       # 所有卡牌列表
        card_BA = cards_BA[tarot_index]   # 按之前随机的索引取牌
        name_cn = card_BA["name_cn"]   # "愚人"
        character = card_BA["character"]  # "日富美"
        upright_BA = card_BA["upright"]      # 正位解读
        reversed_BA = card_BA["reversed"]   # 逆位解读

        current_dir = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(current_dir, "tarotOrigin.json"), "r", encoding="utf-8") as f:
            data_origin = json.load(f)
        cards_origin = data_origin["cards"]       # 所有卡牌列表
        card_origin = cards_origin[tarot_index]   # 按之前随机的索引取牌
        name = card_origin["name"]
        name_cn = card_origin["name_cn"]
        upright = card_origin["upright"]
        reversed = card_origin["reversed"]

        if tarot_size == 0:
            summery = upright
            summary_BA = upright_BA
            word = "正位"
        else:
            summery = reversed
            summary_BA = reversed_BA
            word = "逆位"

        message = f"""## 今日塔罗牌
<***{name} · {name_cn} | {word}***>
![img #100px #147px]({tarot_url})
```塔罗牌
{summery}
```
> _{summary_BA}_
"""
        
        payload = {
            "msg_type": 2,
            "msg_id": event.message_obj.message_id,
            "markdown": {
                "content": message
            },
            "keyboard": {
                "content": {
                    # 🔮看看我的 📋 菜单
                    "rows": [
                        {
                            "buttons": [
                                {
                                    # 指令按钮：🔮看看我的 -> /塔罗牌
                                    # 使用权限：所有人
                                    "render_data": {"label": "🔮看看我的", "style": 1},
                                    "action": {
                                        "type": 2,
                                        "permission": {"type": 2},
                                        "data": "/tarot"
                                    }
                                },
                                {
                                    # 指令按钮：📋菜单 -> /菜单
                                    # 使用权限：所有人
                                    "render_data": {"label": "📋菜单", "style": 1},
                                    "action": {
                                        "type": 2,
                                        "permission": {"type": 2},
                                        "data": "/菜单"
                                    }
                                }
                            ]
                        }
                    ]
                }
            }
        }

        # 直接调用QQ官方API发送，不使用 Astrbot 封装的消息发送函数
        # 这样可以确保消息中包含按钮和 Markdown 格式
        if event.is_private_chat():
            # 私聊 - 用 api._http.request 发送 POST 请求
            route = Route("POST", f"/v2/users/{event.message_obj.raw_message.user_openid}/messages")
            await event.bot.api._http.request(
                route, 
                json={
                    **payload
                }
            )
        else:
            # 群聊 - 用 api.post_group_message 发送 POST 请求
            await event.bot.api.post_group_message(
                group_openid=event.message_obj.raw_message.group_openid,
                **payload
            )
