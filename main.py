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
    def __init__(self, context: Context, config: dict = None):
        super().__init__(context)
        config = config or {}
        self.beta_config = bool(config.get("beta_config", False))

    async def _append_beta_notice(self, event: AstrMessageEvent, message: str) -> str:
        """按配置附加测试版提示文案。"""
        if not self.beta_config:
            return message

        msg_id = await self.get_kv_data("tarot_now_msg_id", 0) + 1
        await self.put_kv_data("tarot_now_msg_id", msg_id)

        try:
            openid = event.message_obj.raw_message.group_openid
        except AttributeError:
            openid = event.get_sender_id()

        message += f"""
***
> 您当前正在使用测试版本的AL_1S机器人
> 如果您遇到了问题，请点击<qqbot-cmd-input text="/反馈 tarot.{msg_id} [在这里填写你想要反馈的内容]" show="反馈" reference="true" />
> 如果您看到了不良信息，请点击<qqbot-cmd-input text="/举报 tarot.{msg_id} [在这里填写你想要举报的原因]" show="举报" reference="true" />
> 感谢您的支持~
> _测试ID：{openid}_"""
        await self.put_kv_data(f"tarot.{msg_id}originmessage", message)

        return message

    async def _send_markdown_message(self, event: AstrMessageEvent, message: str):
        """使用官方 API 发送 Markdown 消息。"""
        payload = {
            "msg_type": 2,
            "msg_id": event.message_obj.message_id,
            "markdown": {
                "content": message,
            },
            "keyboard": {
                "content": {
                    "rows": [
                        {
                            "buttons": [
                                {
                                    "render_data": {"label": "🔮看看我的", "style": 1},
                                    "action": {
                                        "type": 2,
                                        "permission": {"type": 2},
                                        "data": "/tarot"
                                    }
                                },
                                {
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

        if event.is_private_chat():
            route = Route("POST", f"/v2/users/{event.message_obj.raw_message.author.user_openid}/messages")
            await event.bot.api._http.request(route, json={**payload})
        else:
            await event.bot.api.post_group_message(
                group_openid=event.message_obj.raw_message.group_openid,
                **payload
            )

    async def _reply(self, event: AstrMessageEvent, message: str):
        """统一回复流程：追加测试文案并发送 Markdown 消息。"""
        message = await self._append_beta_notice(event, message)
        await self._send_markdown_message(event, message)

    @filter.command("get_origin_message", alias={"查询原消息", "查询消息"})
    async def get_origin_message(self, event: AstrMessageEvent, message_id: str):
        """[测试] 查询测试文案对应的原始消息。"""

        if "tarot." not in message_id:
            return
        key = message_id
        message = await self.get_kv_data(f"{key}originmessage", None)
        if message is None:
            chain = event.plain_result(f"未找到原始消息内容（ID: {key}）。")
            chain.use_markdown_ = False
            yield chain
            return

        chain = event.plain_result(f"原始消息内容（ID: {key}）：\n\n{message}")
        chain.use_markdown_ = False
        yield chain

    @filter.event_message_type(filter.EventMessageType.ALL)
    async def handle_message(self, event: AstrMessageEvent):
        """记录消息数量"""
        message_count = await self.get_kv_data("tarot_message_count", 0)
        message_count += 1
        await self.put_kv_data("tarot_message_count", message_count)

    @filter.command("get_msg_count")
    async def get_msg_count(self, event: AstrMessageEvent):
        """获取当前消息计数"""
        message_count = await self.get_kv_data("tarot_message_count", 0)
        yield event.plain_result(f"当前消息计数为: {message_count}")

    @filter.command("reset_msg_count")
    async def reset_msg_count(self, event: AstrMessageEvent):
        """重置消息计数"""
        await self.put_kv_data("tarot_message_count", 0)
        yield event.plain_result("消息计数已重置为 0")

    @filter.command("tarot", alias={"塔罗牌", "ba塔罗牌", "tlp", "塔罗"})
    async def tarot(self, event: AstrMessageEvent):
        """抽取今日塔罗牌"""
        
        if event.is_private_chat():     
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

        await self._reply(event, message)
