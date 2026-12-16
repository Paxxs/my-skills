# Paxxs' Agent Skills

个人 Agent Skills 仓库，集中维护从不同项目实践中提炼、可在多个项目复用的工作流程与专业知识。

每个 skill 独立存放在 `skills/` 中，可通过 [skills.sh](https://skills.sh/) 提供的 `skills` CLI 安装到 Codex、Claude Code、Cursor 等支持的 agent。

## 安装

使用 GitHub 仓库 `Paxxs/my-skills` 安装。把 `<skill-id>` 替换成目录中的 skill 名称。

```bash
# 查看仓库中可安装的 skills
npx skills add Paxxs/my-skills --list

# 安装一个 skill
npx skills add Paxxs/my-skills --skill <skill-id>

# 安装多个指定的 skills
npx skills add Paxxs/my-skills --skill <skill-id> --skill <another-skill-id>
```

在 [skills.sh](https://skills.sh/Paxxs/my-skills) 访问仓库页面，也可以搜索具体 skill 名称。公开访问和安装统计取决于仓库可公开访问，以及用户通过 CLI 安装产生的数据。

## 目录结构

```text
skills/
  development/             # 软件开发与工程实践
    swiftui-performance-audit/
      SKILL.md
      scripts/              # 可选，skill 专用脚本
      references/           # 可选，按需阅读的参考资料
      assets/               # 可选，模板或静态资源
  product/                  # 产品与设计工作流
  operations/               # 运维、发布与项目管理
templates/
  SKILL.md.template         # 新 skill 的起始模板
scripts/
  validate_skills.py        # 检查 frontmatter、命名和目录一致性
```

类别用于整理仓库，安装时使用每个 skill 自己的唯一名称。类别目录应保持稳定且数量有限。CLI 可发现 `skills/<skill-id>/SKILL.md` 和 `skills/<category>/<skill-id>/SKILL.md` 等结构。

## 命名

- 目录名和 frontmatter 中的 `name` 使用相同的 kebab-case skill id，例如 `swiftui-performance-audit`。
- 名称应描述可复用的能力或任务，便于用户在命令行选择和在 skills.sh 搜索。
- 名称在整个仓库内唯一。需要表达领域时，将领域放进名称，例如 `medusa-product-import`。
- 类别只表达宽泛领域，不要按来源项目分组。一个 skill 从某项目提炼出来后，应按它能解决的任务归类。

## 新增 skill

1. 根据主要使用场景选择 `skills/` 下的类别。
2. 复制 `templates/SKILL.md.template` 到 `skills/<category>/<skill-id>/SKILL.md`。
3. 将 frontmatter 的 `name` 设为目录名，并写清 skill 的能力与触发场景。
4. 将必要的脚本、参考资料和资源放在该 skill 目录内，避免依赖仓库外部文件。
5. 运行校验脚本和 skills CLI 的发现检查。

```bash
python3 scripts/validate_skills.py
npx skills add ./skills --list
```

详细约定见 [CONTRIBUTING.md](CONTRIBUTING.md)。
