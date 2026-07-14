# 每日塔罗牌

一个基于 [AstrBot](https://github.com/AstrBotDevs/AstrBot) 的塔罗牌占卜插件，每日为用户随机抽取一张塔罗牌，包含正位/逆位解读。

## 特性

- 🎴 **每日固定结果** — 以当天 UTC+8 0 点时间戳和用户标识作为随机种子，同人同天结果固定，跨日自动刷新
- ✨ **正位 / 逆位随机** — 每次抽牌随机决定正位或逆位，给出对应解读
- 🖼️ **卡片图片展示** — 搭配远程塔罗牌图片（配合 Markdown / 按钮使用）
- 📖 **双解读系统** — 包含塔罗牌经典解读（`tarotOrigin.json`）与碧蓝档案角色风格解读（`tarotBA.json`）

## 命令

| 命令 | 别名 | 说明 |
|------|------|------|
| `/tarot` | `塔罗牌`、`ba塔罗牌`、`tlp`、`塔罗` | 抽取今日塔罗牌 |

## 功能说明

### 抽牌机制

- 使用 **UTC+8 当日 0 点时间戳 + 用户/群 ID** 作为随机种子
- 种子相同则 `random.Random` 结果完全一致 → 同人同天看到的牌固定
- 换日或换人 → 种子变化 → 结果不同

### 数据来源

- `tarotOrigin.json` — 22 张大阿卡纳的经典塔罗解读（中英文名、正位/逆位释义）
- `tarotBA.json` — 将每张牌与《碧蓝档案》角色对应的趣味二次元解读

### 图片资源

抽牌图片从远程 CDN 获取：`https://als.cn-nb1.rains3.com/tarot/{size}_{index}.png`

- `size=0` 正位 / `size=1` 逆位
- `index=0~21` 对应 22 张大阿卡纳

## 安装

在 AstrBot 插件市场搜索 **每日塔罗牌** 或使用 pip：

```bash
pip install astrbot_plugin_tarot
```

或手动克隆到 `data/plugins` 目录：

```bash
cd data/plugins
git clone https://github.com/xingkuangye/astrbot_plugin_tarot.git
```

## 依赖

- AstrBot >= v4.26
- botpy（QQ 官方 bot SDK，用于 Markdown & 按钮消息）

## 配置文件

无需额外配置，安装即用。

## 开发

插件结构：

```
astrbot_plugin_tarot/
├── main.py              # 插件主逻辑
├── tarotOrigin.json     # 经典塔罗解读数据
├── tarotBA.json         # BA 角色风格解读数据
├── metadata.yaml        # 插件元信息
├── LICENSE
└── README.md
```

## License

MIT
