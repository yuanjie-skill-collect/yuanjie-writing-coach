# 维护说明

## 添加新材料之前

1. 确认新来源允许公开传播。
2. 在 Git 之外记录详细授权和来源位置。
3. 判断是否有原文提示词可以公开。
4. 原始文件、私人链接和学员记录继续保存在仓库之外。

## 脱敏

需要移除或替换：

- 不在公开允许名单内的学员、讲师、维护者和第三方姓名；
- 头像、人脸、账号名称和截图；
- 单位、学校、家庭细节和精确地点；
- 飞书私人链接、会议链接、密码、问卷和评论；
- 单独看普通、组合后可能识别个人身份的信息。

公开示例必须是虚构或已经充分脱敏，并明确说明。

## 新增方法

1. 在 `references/writing-methods.md` 写入脱敏后的方法总结。
2. 在 `references/source-map.md` 添加稳定来源 ID。
3. 如果方法引用了第三方作品，更新 `THIRD-PARTY-NOTICES.md`。
4. 增加或更新验收测试。

## 新增提示词

1. 使用唯一且稳定的 ID，例如 `deepen-change-02`。
2. 将类型设置为 `source`、`adapted` 或 `new`。
3. 写明用途和来源状态。
4. `source` 必须是确认允许公开再分发的原文。
5. `adapted` 和 `new` 不得说成园姐原文。
6. 运行 `python scripts/validate_skill.py`。

不要重命名或重复使用已有提示词 ID。删除条目前，应先在 `CHANGELOG.md` 标记弃用。

## 版本规则

`VERSION` 是版本的唯一事实来源。

- 补丁版本：修正内容，不增加新行为。
- 次版本：新增方法、提示词或兼容的工作流改进。
- 主版本：模式、提示词 ID 或安装方式发生不兼容变化。

更新 `CHANGELOG.md`，运行测试，创建对应 Git 标签，再由 Release 工作流构建发布包。

## 发布前必须执行的检查

```bash
python scripts/validate_skill.py --tag vX.Y.Z
python -m unittest discover -s tests -v
python scripts/package_release.py --output-dir dist
```

同时完成 `docs/acceptance-tests.md` 中的人工验收，包括一次独立前向测试。

## 语言规范

- 面向同学和维护者的文档使用中文。
- 代码标识符、YAML 键、命令、路径、URL 和稳定 ID 保留英文。
- GitHub、Release、Issue、Prompt 等专业术语可以保留英文，首次出现时可加中文解释。
- 正式 MIT 和 CC BY-NC-SA 法律文本保留英文原文，可另附中文说明。

## 授权变化或撤回

如果授权变化或收到更正请求：

1. 停止发布新版本。
2. 替换或移除受影响的方法、提示词、图片或署名。
3. 在 `CHANGELOG.md` 记录变更。
4. 提升版本号并重新运行全部测试。
