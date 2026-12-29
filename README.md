# 星光咖啡馆与死神之蝶 · Ren’Py 复刻模板

**[下载完整模板（含编辑器）](https://github.com/junxiang255/RenPy-CafeStella-Template/archive/refs/heads/main.zip)** · [单独下载编辑器 v1.0.0](https://github.com/junxiang255/RenPy-CafeStella-Template/releases/download/editor-v1.0.0/RenPy-Story-Editor-v1.0.0.zip) · [编辑器使用说明](StoryDesk/使用说明.md) · [宣传片](docs/promo.mp4)

用熟悉的咖啡馆场景写同人剧情，或者让猫妖当店长，来一段抽象喜剧。模板包含标题界面、存读档、系统设置、立绘鉴赏、对话框和快捷菜单，附带简短的开场示例，**不包含原作完整剧情**。

> 本作品为非官方同人二次创作，不做任何盈利。原作角色、美术、音乐等相关素材的权利归各自权利人所有。如有侵权，请通过 [GitHub Issues](https://github.com/junxiang255/RenPy-CafeStella-Template/issues/new) 联系我，我会及时处理。

## 先选下载方式

| 你的情况 | 下载与安装 |
| --- | --- |
| 第一次使用 | 下载上方的**完整模板**并解压。打开能直接看到 `game/` 和 `剧情编辑器.cmd` 的目录。 |
| 已有旧版模板，想保留自己的剧本 | 只下载**编辑器 ZIP**。把 `StoryDesk/` 和 `剧情编辑器.cmd` 放到 `game/` 旁边，不要覆盖自己的 `game/`。 |
| 只想运行游戏 | 用 Ren’Py 8 启动器打开完整模板，不需要启动编辑器。 |

## renpy 剧情编辑器

左侧选择剧情行，中间看舞台，右侧改台词、服装、表情和站位。下面这张图展示了如何给栞那的第一句话加上两个选项。

![renpy 剧情编辑器实机截图：在咖啡馆场景中编辑栞那的对白和两条点单分支](docs/story-editor.png)

**运行环境：** Windows 64 位、Python 3.10+（含 `py` 启动器）、Ren’Py 8 SDK。编辑器适配本仓库的素材和脚本结构。

1. 双击 **剧情编辑器.cmd**，保留命令窗口。浏览器会打开本机编辑页面。
2. 在 `script.rpy` 里选中栞那的第一句对白，改为「今天，想喝点什么？」。
3. 点击 **＋ 分支**，把两个选项改为「来一杯热拿铁」和「想试试今天的特调」。分别选中选项下方的示例对白，写下不同的回答。
4. 按 **Ctrl + S** 保存。编辑器会在副本中运行 Ren’Py Lint，通过后备份原稿，再写入脚本。
5. 打开 Ren’Py 启动器，将项目目录设为模板文件夹的上一级，刷新后启动模板。点击**新游戏**，分别试玩两个选项。

舞台提供静态预览，不会实际运行条件判断、章节跳转和过渡动画。遇到 SDK 未找到、脚本冲突或需要恢复原稿时，请看[编辑器使用说明](StoryDesk/使用说明.md)。

## 想直接写 Ren’Py 代码？

把 [game/script.rpy](game/script.rpy) 中的 `label start:` 和该段内容替换为下面的示例。若已写了自己的剧情，请先备份。

```renpy
label start:
    scene bg cafe_sunset
    show kanna cafe smile at center
    with dissolve
    kanna "今天，想喝点什么？"

    menu:
        "来一杯热拿铁":
            kanna "好的，拉花想要小猫还是小熊？"
        "想试试今天的特调":
            kanna "那就试试我的新配方吧！"

    return
```

## 个性化修改

| 想改什么 | 从哪里开始 |
| --- | --- |
| 剧情、对白和出场顺序 | [script.rpy](game/script.rpy) |
| 背景和时段 | [backgrounds.rpy](game/backgrounds.rpy) |
| 角色、服装、表情和左下角头像 | [characters.rpy](game/characters.rpy) |
| 标题、存读档、系统设置、立绘鉴赏、对话框和快捷菜单 | [screens_new.rpy](game/screens_new.rpy) |
| 编辑器的界面和本地读写逻辑 | [StoryDesk](StoryDesk/) |

如果你有一定的 Ren’Py 和 Python 基础，可以进一步调整界面布局、按钮行为和设置逻辑。仓库公开不代表第三方素材获得了再发布许可，发布自己的作品前请替换为自有或已获授权的素材。

## 宣传片

[![点击观看宣传片](docs/cover.jpg)](docs/promo.mp4)

[查看宣传片](docs/promo.mp4) · 1080p / 约 38 秒 · 配乐：《苦茶子》— Starling8、DRODUMANA、FIVESTAR
