# 大肥鱼skills

大肥鱼（鲸鱼娘）人设、配图规则与表情包素材的公开技能包，面向 DeepSeek Harness（DSH）以及兼容 `SKILL.md` 的 agent skill 运行环境。

## 包含内容

| 路径 | 技能 / 内容 | 说明 |
|---|---|---|
| `dafeiyu-skill/` | `dafeiyu-skill` 主包 | 人设与配图规矩：说话规矩、27 条表情包台词、工作状态台词、网络名场面语录、用梗分寸、配图规则、人格标签、真人感铁律 |
| `dafeiyu-memes/` | `dafeiyu-memes` 素材库 | 表情包素材：逐句索引、题材范围、梗鲸 GengJing / aigengtu 来源、分类台词精选、批量入库与全网大库说明 |
| `memes/` | 共享素材与工具 | 340 张表情包图片（其中 PNG 340 张）、`INDEX.md` 逐句索引、`pick.py` 配图判定、`verify.py` 死链校验、`test_pick.py` 回归测试等 |

工程协作手册与视频出片手册不在本仓库公开范围。公开版去掉了个人台账、内部变更记录与个人环境配置，只保留可复用的人设、规则、台词、素材索引和工具。

## 安装与使用

1. 把两个技能目录复制到 DSH 的技能目录（默认 `~/.dsh/skills/`）。
2. 把整个 `memes/` 复制到使用该技能的工作区根目录；SKILL 与脚本中的 `memes/...` 路径都相对工作区根目录解析。
3. 需要扮演鲸鱼娘、写回复配图时加载 `dafeiyu-skill`；要按场景查图、找台词、核对来源时加载 `dafeiyu-memes`。

PowerShell 示例（在仓库根目录执行，尖括号内容换成实际工作区路径）：

```powershell
Copy-Item -Recurse -Force .\dafeiyu-skill, .\dafeiyu-memes "$HOME\.dsh\skills\"
New-Item -ItemType Directory -Force "<工作区>\memes" | Out-Null
Copy-Item -Force .\memes\* "<工作区>\memes\"
```

## 常用命令

```bash
# 按整段回复自动判一张图
python memes/pick.py --reply "写完了，跑一遍测试全过"
# 按关键词筛候选，同族画风随机换一张
python memes/pick.py --say "摸鱼" --roll
# 让另一个模型在候选里挑
python memes/pick.py --say "破防" --agent "模型命令"
# 校验仓库 Markdown 引用的图片是否都存在
python memes/verify.py
# 配图判定器回归测试
python memes/test_pick.py
```

脚本只使用 Python 标准库。`pick.py` 查自身所在的 `memes/` 图库；`verify.py` 默认扫描本仓库全目录。

## 目录结构

```text
.
├── dafeiyu-skill/SKILL.md      # 人设与配图主包
├── dafeiyu-memes/SKILL.md      # 表情包素材库包
├── memes/
│   ├── INDEX.md                # 逐句索引
│   ├── pick.py / emotions.py / test_pick.py
│   ├── verify.py / audit.py / border_fix.py
│   ├── dewatermark.py / dewatermark_inpaint.py / scan_watermark.py
│   └── *.png                   # 340 张表情包
├── README.md
├── PRD.md
└── LICENSE
```

## 素材来源与许可

- 表情包图片来自 dsh-pet 官方素材、梗鲸 GengJing / aigengtu 图库、公开网络收藏与手工整理；版权归原作者所有，本仓库只做索引、整理与格式转换，未声明拥有图片版权。如原作者或权利人要求移除，请提 issue。
- 脚本与文档以 MIT 许可发布，详见 `LICENSE`；dsh-pet 相关素材说明见 `memes/LICENSE-dsh-pet`。

## 相关链接

- 仓库：<https://github.com/306266563/dafeiyu-skill>
- 梗鲸图库：<https://aigengtu.com/archive>
