# yuanjie-writing-coach

一个面向中文个人书写的 Codex Skill：从具体经历开始写，继续深化已有原稿，或把多篇记录整理成有依据的周复盘。它保护你的表达所有权：AI 的责任是把角度和问题想得更活，而不是替你写文章。

## 园姐授权说明

本项目由园姐写作营学员基于训练营中的写作方法与 AI 提示词整理开发，并已获得园姐本人授权发布。项目由学员独立制作和维护，并非园姐本人制作，也不代表写作营官方运营。

如果你对园姐的写作营感兴趣，欢迎关注她的公众号。

<p align="center">
  <img src="assets/yuanjie-wechat-official-account.jpg" width="200" alt="园姐公众号二维码">
</p>

<p align="center">微信扫码关注园姐公众号</p>

## 它能做什么

### 1. 开始写

当你只有一个模糊主题，例如“今年”“时间”“我和身体”，但不知道从哪里落笔，它会先主动给少量多角度探索方向。线索只是普通可能，不是假设你的经历；你可以选一个、反驳，或说都不像。选定后再一次只问一个具体问题。

例如面对“关于钱，我有多少决定权”说“我不会写”，它可能从这些不同方向启发：

- 能支付却先觉得不该花
- 一笔需要商量或报备的支出
- 自己主动让对方决定，为了省心或关系稳定
- 收入不多却在某件事上有发言权
- 没有决定权反而感到安心的反例
- 如果多一点支配权，最想改变哪件小事

菜单是探索工具，不是故事范文或文章提纲。

### 2. 深化原稿

粘贴一段原稿后，它不会直接替你重写或给成稿句，而会找出最值得继续辨认的一处：模糊结论、缺失细节、事实与推断混淆、变化、矛盾或反例。你卡住时，它会从时间前后、身体反应、对方视角、例外、代价等不同角度给探索方向。

### 3. 周复盘

提供一到多篇记录后，它会根据材料量调整：

- 没有记录：先帮助回忆具体经历
- 只有一篇：比较其中的两个时刻、动作或反应
- 多篇记录：寻找重复、变化、矛盾和反例
- 辅助九宫格，但不要求填满九格

看不出联系时，它会提供重复、变化、矛盾、反例、时间、关系、价值等比较镜头由你选择，不代写总结或填九宫格。

### 4. 编辑反馈、指定成文与创意拓展

这三种能力有严格门槛：

- **教练模式**（开始写、深化、周复盘）：只提问、观察和启发；不生成可直接粘贴到你文章中的句子、段落、标题或提纲。
- **编辑反馈**：必须是你确认的自写完整初版，并明确请求。它只诊断结构、顺序、重复、跳跃和证据，不给可直接用的标题、句子或段落，也不替你换词。
- **具体成文建议**：必须在已有完整初版的基础上，每轮明确点名一种类型。限标题、小标题、开头、结尾、过渡句、金句、总结段七类；每轮只处理一类，标题/小标题最多3个备选、其他最多2个，全部是“编辑备选”。
- **创意拓展**：独立、显式请求，不自动附赠。标明“AI新增”；情绪、动机、因果等不能写成你的真实结论，只能是待确认假设问句。
- **不设字数硬上限**：用简洁自然、保留你的声音、不注水、不堆砌修辞、不强行升高等风格约束；不提供普通正文段落或整篇重写。
- AI 提出的探索角度和比喻不会被当作你的事实。只有你的亲历陈述或明确事实更正能作为事实依据；认可一种解释也只是用户立场，不是独立证明。

## 使用示例

```text
用 $yuanjie-writing-coach 帮我写“今年”，但我不知道从哪里开始。
```

```text
用 $yuanjie-writing-coach 看这段原稿：
今天带孩子很累，我感觉自己没有一点属于自己的时间。

不要替我改写，先找出最值得继续追问的一处。
```

```text
用 $yuanjie-writing-coach 比较这两篇记录，看看有没有重复、变化或反例。
不要替我总结人生规律。
```

```text
用 $yuanjie-writing-coach。“关于钱，我有多少决定权”这个题目我不会写。
请先给几种不同的探索方向，不要写文章，也不要只问哪一次花钱。
```

```text
下面是我自己写完的完整初版：
____

模式：编辑反馈。只分析结构和顺序，不要写标题、开头、过渡、结尾或帮我换词。
```

```text
下面是我自己写完的完整初版：
____

模式：具体成文建议；对象：仅标题。不要改正文。
```

## 安装

推荐通过最新稳定 Release 安装。下面的示例版本是 `v0.2.0`。

### 让 Codex 自动安装

把下面这段指令发给有终端权限的 Codex：

```text
请从 https://github.com/yuanjie-skill-collect/yuanjie-writing-coach
安装最新稳定 Release 到 Codex Skills 目录，目录名为 yuanjie-writing-coach。
优先使用 CODEX_HOME/skills，未设置 CODEX_HOME 时使用 ~/.codex/skills。
安装后运行 scripts/validate_skill.py --tag v0.2.0，并报告版本。不要修改其他 Skill。
```

### Git 克隆

Windows PowerShell：

```powershell
$skills = if ($env:CODEX_HOME) {
  Join-Path $env:CODEX_HOME 'skills'
} else {
  Join-Path $HOME '.codex\skills'
}
New-Item -ItemType Directory -Force $skills | Out-Null
git clone --branch v0.2.0 --depth 1 `
  https://github.com/yuanjie-skill-collect/yuanjie-writing-coach.git `
  (Join-Path $skills 'yuanjie-writing-coach')
python (Join-Path $skills 'yuanjie-writing-coach\scripts\validate_skill.py') --tag v0.2.0
```

macOS / Linux：

```bash
SKILLS_DIR="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$SKILLS_DIR"
git clone --branch v0.2.0 --depth 1 \
  https://github.com/yuanjie-skill-collect/yuanjie-writing-coach.git \
  "$SKILLS_DIR/yuanjie-writing-coach"
python "$SKILLS_DIR/yuanjie-writing-coach/scripts/validate_skill.py" --tag v0.2.0
```

### Release ZIP

1. 从 GitHub Releases 下载 `yuanjie-writing-coach-v0.2.0.zip` 和对应的 `.sha256` 文件。
2. 校验 SHA-256。
3. 解压后，将顶层 `yuanjie-writing-coach/` 放入 `$CODEX_HOME/skills`；若未设置 `CODEX_HOME`，放入 `~/.codex/skills`。
4. 运行 `python scripts/validate_skill.py --tag v0.2.0`。

PowerShell 校验示例：

```powershell
Get-FileHash .\yuanjie-writing-coach-v0.2.0.zip -Algorithm SHA256
```

macOS / Linux 校验示例：

```bash
sha256sum -c yuanjie-writing-coach-v0.2.0.zip.sha256
```

## 升级

只检查版本，不修改安装目录：

```bash
python scripts/upgrade_skill.py --check
```

确认要更新后，请在**新的 Codex 会话或外部终端**手动执行：

```bash
python scripts/upgrade_skill.py --apply
```

更新只接受已发布、非草稿、非预发布的最新 SemVer Release tag。Git 安装会记录旧版本，验证失败时自动回滚。ZIP 安装不会被自动覆盖，需要按新版 Release 重新校验和安装。

## 查看提示词与方法

Skill 内部会按需读取：

- [提示词库](references/prompt-library.md)
- [写作方法](references/writing-methods.md)
- [写作边界与固定使用边界包](references/writing-boundaries.md)
- [公开来源索引](references/source-map.md)

在对话中可以直接说：

```text
给我看“深化原稿”的提示词索引。
```

```text
解释一下四层书写法，并标出哪些是原文方法、哪些是项目适配。
```

默认回答只展示当前需要的部分，避免一次输出整个资料库。

## 隐私与边界

- Skill 不主动读取、创建或保存你的本地写作文件。
- 对话内容仍由运行 Codex 的底层模型服务处理，并受相应数据政策约束。
- 不要把真实姓名、私人原稿、飞书链接、账号凭据或其他敏感信息发到公开 Issue。
- 它不是心理治疗、危机干预、事实调查或通用商业写作工具。

详见 [隐私说明](docs/privacy.md)。

## 反馈与修改

- 接受 Issue：问题报告和脱敏后的内容建议。
- 不接受 Pull Request；可以 Fork 后自行修改。
- Fork 不要求加入本仓库，也不会自动获得官方背书。

## 许可证

| 内容 | 许可证 |
| --- | --- |
| `scripts/` 中的可执行代码 | MIT，见 [LICENSE](LICENSE) |
| README、方法文档、提示词说明、来源索引等非代码内容 | CC BY-NC-SA 4.0，见 [LICENSE-DOCS](LICENSE-DOCS) |
| 第三方名称、作品和原始资料 | 各自权利人所有，见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) |

授权关系和公开范围见 [RIGHTS.md](RIGHTS.md)。
