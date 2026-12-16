# Skill 编写约定

每个 skill 应封装一个可以在不同项目中复用的能力。内容要能指导 agent 完成工作，避免只列背景知识、项目历史或无法执行的原则。

## 目录与名称

使用 `skills/<category>/<skill-id>/SKILL.md`。`category` 是宽泛的工作领域，`skill-id` 在仓库内唯一，并与 frontmatter 的 `name` 完全一致。名称仅使用小写字母、数字和连字符，长度控制在 64 个字符以内。

按能力命名，不按原始项目、客户或某次任务命名。若专属上下文确实是技能适用条件，将该条件写进 `description` 和正文。

## SKILL.md

每个 `SKILL.md` 必须以 YAML frontmatter 开始，且包含：

```yaml
---
name: example-skill
description: 说明 skill 的能力，以及 agent 应在什么请求下使用它。
---
```

`description` 应用简洁的一到两句话说明能力和触发场景，避免宽泛表述。正文按任务所需提供流程、判断标准、必要示例和完成条件。先写 agent 需要遵循的内容，将较长或低频材料放入同目录的 `references/`，并在正文中说明何时读取。

## 可移植性与资源

- 假定 skill 将被复制到别的仓库和多种 agent 环境中使用。
- 不要依赖来源项目中的绝对路径、未声明的环境变量或隐含工具。需要特定工具时，说明前置条件和可验证的替代步骤。
- 与单个项目绑定的规则应明确说明适用条件，避免成为通用默认行为。
- 脚本、参考资料、模板和其他必要资源放在 skill 自己的目录中，并使用相对路径引用。
- 不要在 frontmatter 中添加 skills.sh 未要求的字段，除非某个目标 agent 明确需要它。

## 提交前校验

```bash
python3 scripts/validate_skills.py
npx skills add ./skills --list
```

校验脚本检查可发现的 `SKILL.md`、frontmatter 必填字段、名称格式、名称与目录一致性以及仓库内重名。`skills` CLI 的列表命令用于确认发现结果。
