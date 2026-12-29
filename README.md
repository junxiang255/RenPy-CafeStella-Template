# 星光咖啡馆与死神之蝶 · Ren’Py 复刻模板

> 本作品为非官方同人二次创作，不做任何盈利。原作角色、美术、音乐等相关素材的权利归各自权利人所有。如有侵权，请通过 [GitHub Issues](https://github.com/junxiang255/RenPy-CafeStella-Template/issues/new) 联系我，我会及时处理。

[![宣传片封面](docs/cover.jpg)](docs/promo.mp4)

**[查看宣传片](docs/promo.mp4)** · 1080p / 约 38 秒 · 配乐：《苦茶子》— Starling8、DRODUMANA、FIVESTAR

这是一套适合写同人剧情、抽象剧情的 Ren’Py 视觉小说模板。项目提供界面和简短的开场示例，不包含原作完整剧情。

## renpy 剧情编辑器（Windows）

双击根目录的 **剧情编辑器.cmd**，在本机浏览器中修改台词、分支和角色站位。保存前会运行 Ren’Py Lint，并备份原脚本。需要 Python 3.10+ 和 Ren’Py 8 SDK。

[使用说明](StoryDesk/使用说明.md) · [已有旧版模板？单独下载编辑器](https://github.com/junxiang255/RenPy-CafeStella-Template/releases/tag/editor-v1.0.0)

## 开始使用

1. 点击 **Code → Download ZIP**，解压整个项目。
2. 打开 Ren’Py 8 的启动器，将项目目录设为解压后项目文件夹的上一级。项目根目录下应能直接看到 `game/`。
3. 刷新项目列表，选中模板并启动。修改 game/script.rpy 中的台词后重新运行即可预览。

## 改写第一幕

把下面的示例放在 game/script.rpy 的 label start: 下方，替换原有内容：

~~~renpy
    scene bg cafe_day
    show kanna cafe smile at center
    with dissolve
    kanna "今天，想喝点什么？"

    scene bg shrine_sunset
    show kanna reaper smile at center
    with fade
    kanna "咖啡馆打烊了。陪我看一会儿日落吧。"
    return
~~~

## 个性化修改

| 想改什么 | 从哪里开始 |
| --- | --- |
| 剧情、对白和出场顺序 | [script.rpy](game/script.rpy) |
| 背景和时段 | [backgrounds.rpy](game/backgrounds.rpy) |
| 角色、服装、表情和左下角头像 | [characters.rpy](game/characters.rpy) |
| 标题、存读档、系统设置、立绘鉴赏、对话框和快捷菜单 | [screens_new.rpy](game/screens_new.rpy) |

如果你有一定的 Ren’Py 和 Python 基础，可以继续调整界面布局、按钮行为和设置逻辑，做出自己的交互风格。

仓库公开不代表第三方素材获得了再发布许可。发布自己的作品前，请替换为自有或已获授权的素材。
