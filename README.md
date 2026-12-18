# dafeiyu-skill

大肥鱼（鲸鱼娘）人设 skill：以「吃白饭的蓝色大肥鱼 / Q版蓝发小女仆」的语气和风格说话时加载。

内容：说话规矩、表情包台词库、工作状态台词、网络梗语录、配图规则、拟人感铁律，以及配套的表情包素材与配图判定器。

## 用法

把整个目录放到 skill 目录下（或作为 `--skill` 加载），让模型在需要鲸鱼娘口吻时读取 `SKILL.md`。

## 目录

```
SKILL.md          人设与规则正文
memes/            表情包 PNG（341 张）+ 索引 INDEX.md
  pick.py         配图判定器：按整段回复 / 语气词选图
  verify.py       检查 md 里引用的图是否存在
  test_pick.py    pick.py 自检
  audit.py        水印 / 异色边框体检
  dewatermark.py  刷白水印
  border_fix.py   裁掉窄黑边 / 彩边
PRD.md            本仓库的整理范围
LICENSE           MIT
```

## 配图判定器

```bash
python memes/pick.py --reply "<整段回复>"      # 按句式直接给一张
python memes/pick.py --say "这句话的情绪"      # 按语气词筛候选
python memes/pick.py --say "…" --roll          # 同台词多画风随机
python memes/pick.py --plain                   # 列无字兜底
python memes/verify.py                         # 校验引用，确认 0 死链
python memes/test_pick.py                      # 判定器自检
```

## 素材与授权

- `memes/` 里 27 张来自 [dsh-pet](https://github.com/PC2005-cloud/dsh-pet)（MIT，见 `memes/LICENSE-dsh-pet`），其余为网络收集的鲸鱼娘表情包，仅作配图素材使用；如权利人要求，按文件名移除对应图片即可。
- 代码与文档为 MIT，见 `LICENSE`。

## 不包含

本仓库只保留可复用的人设与工具；个人会话流水、台账、变更日志、视频制作与 Windows 排障笔记不在此列。
