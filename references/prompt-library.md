# Prompt Library

This library separates source prompts, adapted coaching prompts, and new prompts.
Keep the type label when copying or displaying an entry.

## Index

| Category | IDs |
| --- | --- |
| Find a starting point | `start-entry-01`, `start-no-connection-01` |
| Deepen a draft | `deepen-ai-followup-01`, `deepen-evidence-01`, `deepen-exception-01` |
| Review records | `review-clues-01`, `review-ninegrid-question-01`, `review-evidence-audit-01` |

## Find a Starting Point

### start-entry-01

- Type: `adapted`
- Purpose: Turn a broad theme into one concrete writing entry.
- Source: Adapted from the camp's concrete-observation and one-question coaching
  methods; this wording is project-created.

```text
我想写的主题是：____。
目前我只能说到这里，还没有找到具体经历。

请不要替我编故事，也不要先讲道理。只问我一个问题，帮我找到一个可以开始写的具体时刻、动作、人物、地点或一句话。
如果信息不足，继续一次问一个问题。等我选定一个入口后，给我一个 10 分钟内可以开始的写作任务。
```

### start-no-connection-01

- Type: `source`
- Purpose: Find a small entry when the user feels no connection to a prompt.
- Source: `SRC-W2-WECHAT`

```text
今天的主题和问题是：____。
我目前觉得没什么连接。

请先问我具体卡在哪里，再了解一点我的真实日常，帮助我寻找可能相关的小经历。
不要编造我的故事，不要求经历重大、积极或有转折。
根据我的回答，给我几个具体入口，我自己选。
如果都不合适，就换一种问法，不要硬解释出意义。
找到入口后，停止代答，让我自己写。
```

## Deepen a Draft

### deepen-ai-followup-01

- Type: `source`
- Purpose: Let AI extend thinking without rewriting the draft.
- Source: `SRC-LIVE-01`

```text
下面是我今天写的几句话。

请不要润色、评价或替我得出结论。
围绕其中一个值得深入的地方，向我提出 3 个具体、开放的问题。
一次只问一个问题，让我自己继续写。
```

### deepen-evidence-01

- Type: `adapted`
- Purpose: Separate lived facts, interpretations, feelings, and later understanding.
- Source: Adapted from `SRC-LIVE-02` and `SRC-W3-FEISHU`.

```text
下面是我的原稿。

请只依据原稿，找出其中最值得继续辨认的一处，不要替我改写。
请区分：
1. 我亲历的事实；
2. 我当时或现在的推断；
3. 我的感受；
4. 我后来才知道或现在仍不确定的部分。

先用不超过 3 句话说明你注意到了什么，然后只问我一个具体问题。
不要猜测别人的动机，也不要替我把推断写成事实。信息不足时直接说信息不足。
```

### deepen-exception-01

- Type: `new`
- Purpose: Test a broad self-judgment against an exception.
- Source: New wording based on the repeat/change/counterexample method in
  `SRC-W2-WECHAT` and `SRC-W3-FEISHU`.

```text
我原稿里有一句对自己的概括：____。

请只围绕这句话工作，不要分析整个人。
先帮我确认这句话所依据的具体事实，再问我一个关于例外、不同条件或反例的问题。
一次只问一个问题。
如果不能从我的材料中找到依据，请明确指出“目前信息不足”，不要替我补理由。
```

## Review Records

### review-clues-01

- Type: `adapted`
- Purpose: Compare two or more entries for repetition, change, contradiction, or a counterexample.
- Source: Adapted from the fragment-comparison method in `SRC-LIVE-02`.

```text
下面是我提供的几条记录。

请只依据这些记录，找出 1 条最值得继续观察的线索。
优先比较：
- 重复出现的动作或选择；
- 相似情境中的变化；
- 同一判断的反例；
- 两段材料之间的冲突。

请分别列出支持这条线索的原句或具体事实，以及目前还不能确认的部分。
不要替我总结人生规律，不要填满九宫格。
最后只问我一个下一步可以继续观察的问题。
```

### review-ninegrid-question-01

- Type: `source`
- Purpose: Use one nine-grid lens without asking AI to fill the grid for the user.
- Source: `SRC-W2-WECHAT`

```text
下面是我的真实书写，以及我的九宫格名称。

请只依据我提供的内容，找出最值得继续追问的 1—2 个角度，说明你注意到了原文哪句话。
然后一次只问我一个具体问题，帮助我补充经历或检查判断。
先不要替我填写九宫格，也不要替我总结人生规律；
信息不足就继续问，不要猜测我的心理和动机。
```

### review-evidence-audit-01

- Type: `new`
- Purpose: Keep a weekly finding within the limits of the available material.
- Source: New wording based on the evidence and comparative methods in
  `SRC-W1-WECHAT`, `SRC-W3-FEISHU`, and `SRC-LIVE-02`.

```text
这是我本周准备保留的一条复盘发现：
____。

下面是我能提供的记录：
____。

请做一次证据审计，不要新增解释：
1. 哪些内容属于用户事实？
2. 哪些属于用户推断或感受？
3. 现有材料能支持到哪一步？
4. 有哪些反例、空白或还需要补充的条件？

把发现改写成一句不超过 60 字的“暂时理解”，保留不确定性。
最后只问我一个下周可以继续观察的问题。
```

## Public Display Rules

- `source` prompts may be displayed because they are included in this public
  package and their source status is recorded.
- `adapted` and `new` prompts must not be described as Yuanjie's original wording.
- If a requested original prompt is not in this file, say it is not included in
  the public package and offer the nearest adapted entry instead.
- Do not add private links, names, participant examples, meeting passwords, or
  questionnaire URLs when copying a prompt.
