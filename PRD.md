# PRD：dafeiyu-skill 开源版清理与发布

- 日期：2026-12-18
- 依据：原 `dafeiyu-skill\PRD-开源清理.md`（已核对）
- 目标：把个人 skill 包整理成可公开分发的开源仓库

## 背景

原始技能包 180 KB 的正文里混了四类东西：
1. 可复用的**人设与配图规则**（前八节、二十节、三十三至三十五节）
2. 个人运行记录（`LEDGER.md` 419 条、`CHANGELOG.md`、41 个 `.bak*`）
3. 与本技能无关的视频制作笔记（§24–§31，约 900 行）
4. 本机专用排障（§32）与设备相关的凭据/代理配置（§16）

## 成功标准

- 公开版 `SKILL.md` 只保留人设、语录与配图规则，去掉全部个人路径、用户称呼、m 号与台账。
- `memes/` 去掉与本技能无关的插图，脚本路径改为相对仓库根。
- `verify.py` 与 `test_pick.py` 在全新检出目录下可独立跑通，不依赖 `~/.dsh`。
- `README.md` 面向外部读者，不含「本鱼」「用户」「m 号」等内部叫法。
- 仓库带有 `LICENSE`（MIT）与 `.gitignore`，`git status` 干净。
- 推送到 GitHub 公开仓库，默认分支 `main`。

## 范围（不做）

- 不删除原 `~/.dsh/skills/dafeiyu-skill/` 任何内容，原样保留。
- 不移动原工作区 `memes/` 里的图片。
- 不发布 `LEDGER.md`、`CHANGELOG.md`、备份文件。
- 不发布与表情包无关的大段视频/出片教程（§24–§31）与个人排障（§16、§32、§18 个人流程）。
- 不对外宣称图片版权归仓库作者所有；README 中注明来源。

## 开发计划

1. 生成公开版 `SKILL.md`（脚本拼接保留节，替换路径）。
2. 复制 `memes/pick.py`、`emotions.py`、`test_pick.py`、`verify.py`，改路径逻辑。
3. 生成 `memes/INDEX.md` 只列公开保留的图；按需修剪无关图。
4. 写 `README.md`、`LICENSE`、`.gitignore`。
5. 本地 `git init`、提交；`gh repo create --public --source . --push`。
