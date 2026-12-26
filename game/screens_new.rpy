# 1920 × 1080；在模板 screens.rpy（offset -1）之后注册。
define config.window_title = "星光咖啡馆与死神之蝶"
define stella_art = ("kan", "mei", "nat", "noz")
default persistent.stella_index = 0

screen main_menu():
    tag menu
    add "stella/title_bg3_%s_cn.png" % stella_art[persistent.stella_index]
    $ resume_game = Continue() if renpy.newest_slot() else Notify("还没有存档，请先开始新游戏。")
    $ entries = ((406, "新游戏", ss_ask("start","开始新游戏？",Start())), (440, "获取存档", ShowMenu("load")), (486, "继续游戏", resume_game), (378, "流程图", Show("stella_info", topic="流程图")), (448, "鉴赏模式", ShowMenu("stella_gallery")), (305, "后日谈", Show("stella_info", topic="后日谈")), (454, "系统设置", ShowMenu("preferences")), (468, "结束游戏", Quit(confirm=persistent.ss_confirm.get("quit",True))), (0, "Simplified Chinese", Show("stella_info", topic="语言")))
    for i, (asset, caption, command) in enumerate(entries):
        button:
            style "empty"
            pos (1410, 435 + i * 61)
            xysize (384, 61)
            background "stella/b9.png"
            hover_background "stella/b8.png"
            action command
            alt caption
            if asset:
                add "stella/t%d.png" % asset align (0.5, 0.5) yoffset -2
            else:
                fixed:
                    text "Language:" font "DejaVuSans.ttf" size 12 pos (32, 5) color "#fff" outlines [(1, "#513756", 0, 1)]
                    text caption font "DejaVuSans.ttf" bold True size 22 align (0.5, 0.5) color "#fff" outlines [(2, "#513756", 0, 1)]
    button:
        style "empty"
        pos (1788, 978)
        xysize (118, 40)
        alt "切换标题"
        action ss_ask("art","切换标题背景？",[SetField(persistent, "stella_index", (persistent.stella_index + 1) % 4), With(Dissolve(0.25))])
        background Composite((118,40), (2,13), "stella/t97.png", (78,0), "stella/b1.png", (84,8), "stella/b0.png")
        hover_background Composite((118,40), (2,13), "stella/t97.png", (78,0), "stella/b2.png", (84,8), "stella/b0.png")
screen stella_info(topic):
    modal True
    zorder 100
    key "game_menu" action Hide("stella_info")
    add Solid("#27173388")
    frame:
        align (0.5, 0.5)
        background Solid("#e6ccaa")
        padding (4, 4)
        frame:
            background Solid("#fffaf5")
            padding (84, 48)
            vbox:
                xalign 0.5
                spacing 28
                text topic size 44 color "#794d85" xalign 0.5
                if topic == "流程图":
                    text "序章   →   示例对话   →   结束" color "#644956" xalign 0.5
                    textbutton "从序章开始" action ss_ask("flow","从序章开始？",Start()) xalign 0.5 text_color "#764982" text_hover_color "#da647e"
                elif topic == "语言":
                    text "简体中文（当前项目仅提供此语言）" color "#644956"
                else:
                    text "当前项目还没有后日谈章节。" color "#644956"
                textbutton "返回标题" action Hide("stella_info") xalign 0.5 text_color "#764982" text_hover_color "#da647e"

# ── EXTRA / 立绘鉴赏 ──────────────────────────────────────────────
default persistent.stand_layout = None
init python:
    import json as st_json
    with renpy.file("stella_stand/catalog.json") as st_manifest:
        st_cast = st_json.loads(st_manifest.read().decode("utf-8"))
    st_scenes = (("花瓣",1),("咖啡厅",4),("店门前",3),("车站",3),("神社",3),("大学",2),("游乐园",2))

    def st_ui(n):
        return "stella_stand/u%d.png" % n

    def st_parts(a):
        c = st_cast[a["id"]]
        costume,poses = c["outfits"][a["dress"]]
        variant,body = poses[a["pose"]]
        return c,costume,poses,body,c["v"][variant]

    def st_sprite(a):
        c,outfit,poses,body,v = st_parts(a)
        layers = v["layers"]
        face = v["faces"][a["face"]]
        seq = body[:1] + ([v["blush"]] if a["red"] and v["blush"] else []) + face + body[1:]
        _,x,y,w,h = layers[body[0]]
        pieces = []
        for k in seq:
            path,l,t,bw,bh = layers[k]
            pieces.extend(((l-x,t-y),Transform("stella_stand/"+path,xysize=(bw,bh))))
        return Composite((w,h),*pieces)

    def st_new(i,x=960):
        return dict(id=i,dress=0,pose=0,face=0,red=False,scale=87,x=x,y=42)

    class StandStudio:
        def __init__(self):
            self.stack = []
            self.active = -1
            self.bg = self.hour = 0
            self.front = True
            self.fade = self.sort = self.clean = self.capture = False
            self.pick = ""
            self.rev = 0
            self.custom = ""
            self.extras = [p for p in renpy.list_files() if p.startswith("stand_custom/") and p.lower().endswith((".jpg",".png",".webp",".jpeg"))]

        @property
        def a(self):
            return next((a for a in self.stack if a["id"]==self.active),None)

        def select(self,i):
            self.active = i
            if self.front and self.a:
                a=self.a
                self.stack.remove(a)
                self.stack.append(a)
            self.pick=""

        def add(self,i):
            if not any(a["id"]==i for a in self.stack):
                self.stack.append(st_new(i,(960,1290,630,1480,440,1120,800,550,1380)[len(self.stack)]))
            self.select(i)
            self.rev+=1

        def delete(self):
            if self.a:
                self.stack.remove(self.a)
            self.active = self.stack[-1]["id"] if self.stack else -1
            self.rev+=1

        def clicked(self,drag):
            self.select(int(drag.drag_name.split(":")[0]))
            renpy.restart_interaction()

        def moved(self,drags,drop):
            d=drags[0]
            self.select(int(d.drag_name.split(":")[0]))
            self.a["x"]=int(d.x+d.w/2)
            self.a["y"]=int(d.y)
            renpy.restart_interaction()

        def options(self,kind):
            if kind=="角色": return [c["name"] for c in st_cast]
            if kind=="背景": return [n for n,_ in st_scenes]
            if kind=="时间": return ["时段 %02d"%(i+1) for i in range(st_scenes[self.bg][1])]
            if kind=="自选": return [p.split("/")[-1] for p in self.extras]
            if not self.a:return []
            c,name,poses,body,v=st_parts(self.a)
            if kind=="服装":return [d[0] for d in c["outfits"]]
            if kind=="姿势":return ["姿势 %02d"%(i+1) for i in range(len(poses))]
            return ["表情 %02d"%(i+1) for i in range(len(v["faces"]))]

        def choose(self,kind,n):
            n %= len(self.options(kind))
            self.pick=""
            if kind=="角色":self.add(n)
            elif kind=="自选":self.custom=self.extras[n]
            elif kind=="背景":self.bg,self.hour,self.custom=n,0,""
            elif kind=="时间":self.hour=n
            elif kind=="服装":
                self.a["dress"]=n
                self.a["pose"]%=len(st_cast[self.active]["outfits"][n][1])
            elif kind=="姿势":self.a["pose"]=n
            elif kind=="表情":self.a["face"]=n
            if self.a:
                self.a["face"]%=len(st_parts(self.a)[4]["faces"])
            self.rev+=1

        def reset(self):
            old=self.rev
            self.__init__()
            self.rev=old+1

        def save(self):
            persistent.stand_layout=st_json.dumps([self.stack,self.active,self.bg,self.hour,self.custom,self.front,self.fade,self.sort])
            renpy.save_persistent()
            renpy.notify("立绘状态已保存。")

        def restore(self):
            if not persistent.stand_layout:
                renpy.notify("还没有保存的立绘状态。")
                return
            self.stack,self.active,self.bg,self.hour,self.custom,self.front,self.fade,self.sort=st_json.loads(persistent.stand_layout)
            if self.custom not in self.extras:self.custom=""
            self.rev+=1

        def shot(self):
            import os,datetime
            name="Stand-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".png"
            try:
                folder=os.path.join(config.basedir,"stand_shots")
                os.makedirs(folder,exist_ok=True)
                ok=renpy.screenshot(os.path.join(folder,name))
            except OSError:
                ok=False
            self.capture=False
            renpy.notify("图片已保存到 stand_shots / "+name if ok else "保存失败，请检查项目目录写入权限。")

style st_label is default:
    size 18
    color "#fff"
    outlines [(1,"#12191baa",1,1)]

style st_button is empty
style st_button_text is st_label:
    align (.5,.5)
    hover_color "#ffdfb0"
    selected_color "#ffaab7"
    insensitive_color "#b3b3ad"

screen st_selector(s,title,x,y,idx):
    $ enabled = idx is not None
    $ opts = s.options(title)
    $ can = enabled and len(opts)>1
    add st_ui(62) pos (x,y)
    text title style "st_label" pos (x+39,y+4)
    imagebutton:
        pos (x+97,y+3)
        idle st_ui(21)
        hover st_ui(19)
        insensitive Transform(st_ui(21),alpha=.45)
        action (SetField(s,"pick",title) if enabled else None)
        tooltip ("选择"+title)
    for off,step,pic in [(129,-1,3),(222,1,4)]:
        button:
            style "empty"
            pos (x+off,y)
            xysize (34,34)
            action (Function(s.choose,title,idx+step) if can else None)
            add Transform(st_ui(pic),alpha=1. if can else .35) align (.5,.45)
            tooltip (opts[idx] if enabled else "请先添加角色。")
    text ("%02d"%(idx+1) if enabled else "--") size 17 color "#a6bcb4" pos (x+188,y+16) anchor (.5,.5)

screen st_picker(s):
    modal True
    zorder 150
    $ kind=s.pick
    $ opts=s.options(kind)
    key "game_menu" action [SetField(s,"pick",""),Hide("st_picker")]
    add Solid("#21171ec0")
    frame:
        align (.5,.5)
        background Solid("#20363d")
        padding (36,32)
        vbox:
            spacing 18
            hbox:
                xsize 1010
                text ("追加角色" if kind=="角色" else "选择"+kind) style "st_label" size 30
                textbutton "关闭 ×" style "st_button" xalign 1.0 action [SetField(s,"pick",""),Hide("st_picker")]
            viewport:
                xysize (1010,min(620,((len(opts)+4)//5)*210))
                draggable True
                mousewheel True
                scrollbars "vertical"
                vscrollbar_unscrollable "hide"
                vpgrid:
                    cols 5
                    spacing 12
                    for i,item in enumerate(opts):
                        button:
                            style "empty"
                            xysize (184,198)
                            background Solid("#354f55")
                            hover_background Solid("#9c667a")
                            action [Function(s.choose,kind,i),Hide("st_picker")]
                            fixed:
                                if kind in ("背景","自选"):
                                    add Transform(s.extras[i] if kind=="自选" else "stella_stand/bg%d0.png"%i,xysize=(180,103)) pos (2,28)
                                else:
                                    $ sample = st_new(i) if kind=="角色" else dict(s.a or st_new(0))
                                    if kind=="服装":
                                        $ sample.update(dress=i,pose=0,face=0)
                                    elif kind=="姿势":
                                        $ sample.update(pose=i,face=0)
                                    elif kind=="表情":
                                        $ sample["face"]=i
                                    $ _,_,_,ww,hh=st_parts(sample)[4]["layers"][st_parts(sample)[3][0]]
                                    if kind in ("角色","表情"):
                                        $ _,_,_,parts_,var_=st_parts(sample)
                                        $ fx,fy,fw,fh=var_["layers"][var_["faces"][sample["face"]][0]][1:]
                                        $ bx,by=var_["layers"][parts_[0]][1:3]
                                        $ side=min(ww,hh,430 if sample["id"]!=8 else 495)
                                        $ x0=max(0,min(ww-side,fx-bx+fw//2-side//2))
                                        $ y0=max(0,min(hh-side,fy-by+fh//2-side//2))
                                        add Transform(st_sprite(sample),crop=(x0,y0,side,side),xysize=(156,156)) pos (14,2)
                                    else:
                                        add Transform(st_sprite(sample),zoom=min(180./ww,154./hh),xanchor=.5) pos (92,3)
                                add Solid("#14262cfb") pos (0,159) xysize (184,39)
                                text item style "st_label" pos (92,178) anchor (.5,.5) xmaximum 180 substitute False

screen stella_gallery():
    tag menu
    default s = StandStudio()
    $ a=s.a
    $ quiet=s.clean or s.capture
    $ leave=ShowMenu("main_menu")
    key "game_menu" action (SetField(s,"clean",False) if s.clean else leave)
    key "K_h" action ToggleField(s,"clean")
    if s.custom:
        add Transform(s.custom,xysize=(1920,1080),fit="cover")
    elif s.bg:
        add Transform("stella_stand/bg%d%d.png"%(s.bg,s.hour),xysize=(1920,1080),fit="cover")
    else:
        add "stella_stand/bg00.png"
    if s.clean:
        button:
            style "empty"
            xfill True
            yfill True
            action SetField(s,"clean",False)
    $ ordered=sorted(s.stack,key=lambda v:v["scale"]) if s.sort else s.stack
    for person index (person["id"],s.rev,person["scale"]) in ordered:
        $ who_,dress_,poses_,body_,v_=st_parts(person)
        $ w_,h_=v_["layers"][body_[0]][3:]
        $ scale_=person["scale"]*0.01*(min(.61,1070./h_) if person["id"]!=8 else .69)
        $ px_,py_=int(person["x"]-w_*scale_*.5),int(person["y"])
        $ art_=Transform(st_sprite(person),zoom=scale_,alpha=.37 if not quiet and s.fade and a!=person else 1.)
        if quiet:
            add art_ pos (px_,py_)
        else:
            drag:
                drag_name ("%d:%d:%s"%(person["id"],s.rev,person["scale"]))
                draggable True
                droppable False
                drag_raise s.front
                drag_offscreen (95,120)
                pos (px_,py_)
                focus_mask True
                clicked s.clicked
                dragged s.moved
                add art_
    if s.capture:
        timer .02 action Hide("notify",immediately=True)
        timer .52 action Function(s.shot)
    if not quiet:
        if s.pick:
            timer .01 action Show("st_picker",s=s)
        add "stella_files/header.png" pos (10,10)
        text "EXTRA" font "DejaVuSans-Bold.ttf" kerning 3 size 30 color "#fff" pos (84,30)
        for xx,heading in [(43,"角色设定"),(1514,"背景设定")]:
            add st_ui(34) pos (xx,117)
            text heading style "st_label" pos (xx+51,124) size 21
        button:
            style "empty"
            pos (69,169)
            xysize (311,204)
            background st_ui(79)
            action SetField(s,"pick","角色")
            tooltip "点击选择角色；已添加的角色可以直接选中。"
            if a:
                fixed:
                    $ c,dress,poses,body,v=st_parts(a)
                    $ fw,fh=v["layers"][body[0]][3:]
                    $ z=min(299./fw,190./(fh*.24))
                    add Transform(st_sprite(a),zoom=z,crop=(0,0,fw,min(fh,int(190/z)))) xpos 155 xanchor .5 ypos 4
                    add Solid("#162d35d9") pos (6,157) xysize (297,39)
                    text (c["name"]+"  /  "+dress) style "st_label" pos (155,175) anchor (.5,.5)
        if a:
            imagebutton:
                pos (344,175)
                idle st_ui(10)
                hover Transform(st_ui(10),zoom=1.15)
                action Function(s.delete)
                tooltip "移除当前角色。"
            key "K_LEFT" action Function(s.choose,"表情",a["face"]-1)
            key "K_RIGHT" action Function(s.choose,"表情",a["face"]+1)
        for j,(title,k) in enumerate((("服装","dress"),("姿势","pose"),("表情","face"))):
            use st_selector(s,title,43,389+42*j,a[k] if a else None)
        add Transform(st_ui(68),xysize=(106,36)) pos (303,473)
        textbutton "脸红" style "st_button" pos (331,471) xysize (72,36) action (ToggleDict(a,"red") if a and v["blush"] else None)
        if a:
            imagebutton:
                idle ss_img("c1" if a["red"] else "c0")
                pos (304,473)
                action (ToggleDict(a,"red") if v["blush"] else None)
        else:
            add ss_img("c0") pos (304,473)
        add st_ui(68) pos (43,515)
        text "大小" style "st_label" pos (82,518)
        add st_ui(2) pos (196,525)
        if a:
            bar:
                pos (191,516)
                xysize (185,30)
                left_bar Null()
                right_bar Null()
                thumb st_ui(24)
                hover_thumb st_ui(23)
                value DictValue(a,"scale",140,offset=40,step=5)
        else:
            add st_ui(24) pos (268,516)
        for xx,step,pic in [(165,-5,3),(375,5,4)]:
            button:
                style "empty"
                pos (xx,515)
                xysize (30,34)
                action (SetDict(a,"scale",max(40,min(180,a["scale"]+step))) if a else None)
                add st_ui(pic) align (.5,.5)
        use st_selector(s,"背景",1570,179,None if s.custom else s.bg)
        use st_selector(s,"时间",1570,221,None if s.custom else s.hour)
        $ custom_act=SetField(s,"custom","") if s.custom else (SetField(s,"pick","自选") if s.extras else Notify("请将 PNG、JPG 或 WebP 放入 game/stand_custom 后重启项目。"))
        for j,(txt,act,tip) in enumerate((("隐藏按键",SetField(s,"clean",True),"点击画面或按 H 恢复界面。"),("初始化",Confirm("清空当前画布？已保存的状态不会删除。",Function(s.reset)),"恢复空白画布。"),("保存图片",[Hide("notify",immediately=True),SetField(s,"capture",True)],"不含界面，保存到项目目录下的 stand_shots 文件夹。"),("内置背景" if s.custom else "读取背景图片",custom_act,"从 game/stand_custom 文件夹选择背景。"),("保存立绘状态",ss_ask("gallery","保存当前布局并替换已有布局？",Function(s.save)),"保存角色、位置、大小、表情和背景。"),("读取立绘状态",Function(s.restore),"恢复上次保存的布局。"))):
            textbutton txt:
                style "st_button"
                pos (1536+170*(j%2),283+68*(j//2))
                xysize (156,58)
                background st_ui(61)
                hover_background st_ui(58)
                text_size 15
                action act
                tooltip tip
        textbutton ("按添加顺序排序" if s.sort else "更改为按照大小排序") style "st_button" background Transform(st_ui(48),alpha=.65) pos (50,780) xysize (158,42) text_size 15 action ToggleField(s,"sort")
        add st_ui(65) pos (22,825)
        textbutton "追加角色" style "st_button" pos (22,819) xysize (189,56) text_size 21 action SetField(s,"pick","角色")
        imagebutton:
            pos (200,807)
            idle st_ui(57)
            hover st_ui(59)
            action SetField(s,"pick","角色")
        for j,(field,txt) in enumerate((("front","选择时移动至最前方"),("fade","选择时保持其他透明"))):
            button:
                style "empty"
                pos (29,898+37*j)
                xysize (360,37)
                action ToggleField(s,field)
                fixed:
                    add st_ui(37 if getattr(s,field) else 29)
                    text txt style "st_label" pos (83,4)
        add "stella_system/c6.png" pos (1590,981)
        textbutton "返回标题画面" style "st_button" pos (1590,981) xysize (302,61) text_size 20 hover_background ss_img("c8") action leave
        add Transform(st_ui(78),xysize=(316,67)) pos (862,977)
        add "stella_system/ring.svg" pos (932,980)
        text "立绘鉴赏" style "st_label" size 22 pos (1020,1010) anchor (.5,.5)

        add Solid("#291d1b99") pos (60,977) xysize (762,67)
        $ hint=GetTooltip() or ("拖动立绘调整位置，方向键切换表情。按 H 隐藏界面。" if a else "点击左下角的「追加角色」开始。")
        text hint style "st_label" size 17 pos (77,1010) yanchor .5 xmaximum 730




# ── 存档与读档：右侧 4×3，左侧悬停预览 ──
default persistent.sf_notes = {}
default persistent.sf_chapter = True
default persistent.sf_hold = False
default persistent.sf_page = 1
default sf_chapter = "PROLOGUE"

init python:
    def sf_metadata(data):
        data["stella_chapter"] = sf_chapter
        history = getattr(renpy.store, "_history_list", None)
        if history:
            data["stella_line"] = renpy.filter_text_tags(history[-1].what, allow=[])[:100]

    config.save_json_callbacks.append(sf_metadata)

    def sf_key(slot):
        return (slot, FileJson(slot, "_ctime", slot=True))

    def sf_note(slot):
        info = FileJson(slot, slot=True) or {}
        return persistent.sf_notes.get(sf_key(slot)) or info.get("_save_name") or info.get("stella_line") or ""

    def sf_clean(s, length):
        s = " ".join(s.split())
        return (s[:length] + ("…" if len(s)>length else "")).replace("{", "{{")

    def sf_write(slot, note):
        persistent.sf_notes[sf_key(slot)] = note.strip()
        renpy.save_persistent()

    def sf_transfer(src, dst, swap):
        if not renpy.can_load(src) or src == dst:
            return
        occupied = renpy.can_load(dst)
        old = persistent.sf_notes.get(sf_key(dst), "")
        new = persistent.sf_notes.get(sf_key(src), "")
        if swap and occupied:
            tmp = "_stella_exchange"
            if renpy.can_load(tmp):
                renpy.notify("上次交换未完成，已保留备份。")
                return
            renpy.copy_save(dst, tmp)
            if not renpy.can_load(tmp):
                return
            renpy.copy_save(src, dst)
            renpy.copy_save(tmp, src)
            renpy.unlink_save(tmp)
        elif swap:
            renpy.rename_save(src, dst)
        else:
            renpy.copy_save(src, dst)
        sf_write(dst, new)
        if swap and occupied:
            sf_write(src, old)
        renpy.notify("已交换存档" if swap else "已复制存档")

    def sf_img(i):
        return "stella_files/%d.png" % i

style sf_text is default:
    color "#fff"
    size 20
    outlines [(1, "#142029aa", 1, 1)]

style sf_button is empty
style sf_button_text is sf_text:
    align (0.5, 0.5)
    hover_color "#ffdfae"
    selected_color "#ffabb7"
    insensitive_color "#a3a4aa"

screen save():
    tag menu
    default page = persistent.sf_page
    default focus_slot = 1
    default edit = ""
    default source = ""
    use sf_files(True, page, focus_slot, edit, source)

screen load():
    tag menu
    default page = persistent.sf_page
    default focus_slot = 1
    default edit = ""
    default source = ""
    use sf_files(False, page, focus_slot, edit, source)

screen sf_quick_load():
    tag menu
    default page = "quick"
    default focus_slot = 1
    default edit = ""
    default source = ""
    use sf_files(False, page, focus_slot, edit, source)

screen sf_files(saving, page, focus_slot, edit, source):
    $ special = page in ("auto", "quick")
    $ p = str(page)
    $ page_id = ("Q" if p=="quick" else "A") if special else ("%03d" % page)
    $ num = persistent.sf_page if special else page
    $ back = ShowMenu("main_menu") if main_menu else Return()
    $ finish = [SetScreenVariable("source", ""), SetScreenVariable("edit", edit if persistent.sf_hold else "")]
    key "game_menu" action (finish + [SetScreenVariable("edit", "")] if edit else back)
    add sf_img(75 if saving else 74)
    add "stella_files/header.png" pos (10, 43)
    text ("D A T A   S A V E" if saving else "D A T A   L O A D") style "sf_text" font "DejaVuSans-Bold.ttf" size 27 pos (85, 66)
    add sf_img(37) pos (595, 70)
    add sf_img(42) pos (592+(num-1)*21, 65)
    for j in range(10):
        button:
            style "empty"
            pos (605+j*21, 64)
            xysize (21, 40)
            action [SetScreenVariable("page", j+1), SetField(persistent, "sf_page", j+1)]
    for x, icon, delta in [(496,24,-100),(528,19,-10),(560,4,-1),(841,9,1),(873,26,10),(905,30,100),(962,0,-1),(1081,22,1)]:
        $ target = max(1, min(10, num+delta))
        $ turn = [SetScreenVariable("page", target), SetField(persistent, "sf_page", target)]
        button:
            style "empty"
            pos (x, 70)
            xysize (32,28)
            background sf_img(38)
            hover_background sf_img(39)
            action turn
            add sf_img(icon) align (0.45,0.45)
        if x == 560:
            key "save_page_prev" action turn
        if x == 841:
            key "save_page_next" action turn
    add sf_img(33) pos (994, 70)
    text (("QUICK" if p=="quick" else "AUTO") if special else "%04d/0010" % num) size 15 color "#cbe6da" pos (1035,83) anchor (0.5,0.5)
    add sf_img(36) pos (1148, 61)
    for j, label_name in enumerate(("复制数据", "交换数据", "编辑备注", "删除数据")):
        textbutton label_name:
            style "sf_button"
            pos (1150+j*181, 61)
            xysize (179,44)
            text_size 23
            selected edit==label_name
            action [SetScreenVariable("source", ""), SetScreenVariable("edit", "" if edit==label_name else label_name)]
    for x, txt, field in [(96,"显示章节与信息","sf_chapter"),(450,"保留编辑按键","sf_hold")]:
        button:
            style "empty"
            pos (x,151)
            xysize (295,44)
            action ToggleField(persistent,field)
            fixed:
                text ("●" if getattr(persistent,field) else "○") font "DejaVuSans.ttf" size 31 color "#e3cfae" ypos 1
                text txt style "sf_text" pos (38,8)
    $ current = "%s-%d" % (p,focus_slot)
    $ has_data = renpy.can_load(current)
    $ number = "No. %s-%02d" % (page_id, focus_slot)
    add sf_img(72 if saving else 70) pos (114,207)
    if has_data and persistent.ss_thumb:
        add FileScreenshot(current, slot=True) pos (137,230) xysize (586,330)
        add sf_img(46) pos (137,230)
        text number style "sf_text" size 16 pos (714,550) anchor (1.0,1.0)
    for j, title_en in enumerate(("DATE", "CHAPTER", "COMMENT")):
        text title_en font "DejaVuSans.ttf" size 14 color "#fff" pos (231,623+j*64) anchor (0.5,0.5)
    $ details = [FileTime(current, format="%Y/%m/%d %H:%M",slot=True), FileJson(current,"stella_chapter",missing="—",slot=True), sf_clean(sf_note(current),35)] if has_data else ["—","—","空存档位"]
    for j, detail in enumerate(details):
        text detail color "#50352d" bold True size 28 pos (302,602+64*j) xmaximum 396 substitute False
    for n in range(1,13):
        $ slot = "%s-%d" % (p,n)
        $ info = FileJson(slot, slot=True)
        $ exists = info is not None
        $ code = "No. %s-%02d" % (page_id,n)
        $ cmd = Notify("这是空存档位。")
        if edit in ("复制数据","交换数据") and source:
            if slot==source:
                $ cmd = SetScreenVariable("source","")
            elif not special:
                $ cmd = ss_ask("swap" if edit=="交换数据" else "copy","确认%s到 %s？" % (edit, code), [Function(sf_transfer, source, slot, edit=="交换数据")] + finish)
            else:
                $ cmd = Notify("请选择普通存档页作为目标。")
        elif edit and exists:
            if edit=="编辑备注":
                $ cmd = ss_ask("memo","编辑此存档备注？",[Show("sf_memo", target=slot)] + finish)
            elif edit=="删除数据":
                $ cmd = [FileDelete(slot,slot=True,confirm=persistent.ss_confirm.get("delete",True))] + finish
            else:
                $ cmd = SetScreenVariable("source",slot)
        elif not edit:
            if saving:
                $ cmd = ss_ask("overwrite" if exists else "save",("覆盖" if exists else "写入")+code+"？", FileSave(slot, slot=True, confirm=False, action=Notify("已保存至 "+code)))
            elif exists:
                $ cmd = ss_ask("quick" if p=="quick" else "load","载入"+code+"？",FileLoad(slot,slot=True,confirm=False))
        button:
            style "empty"
            pos (775+260*((n-1)%4), 168+257*((n-1)//4))
            xysize (249,246)
            background sf_img((64 if saving else 62) if slot==source else (60 if saving else 58))
            hover_background sf_img(64 if saving else 62)
            hovered SetScreenVariable("focus_slot", n)
            action (Function(ss_click,slot,cmd) if persistent.ss_double and not edit else cmd)
            alt code
            fixed:
                text code style "sf_text" pos (22,10) size 15
                if exists:
                    if persistent.sf_chapter:
                        text info.get("stella_chapter","") style "sf_text" size 15 pos (226,10) xanchor 1.0 xmaximum 124 substitute False
                    if persistent.ss_thumb:
                        add FileScreenshot(slot, slot=True) pos (21,38) xysize (204,115)
                    if persistent.sf_chapter:
                        text sf_clean(sf_note(slot),20) style "sf_text" size 19 pos (16,156) xmaximum 218 substitute False
                    text FileTime(slot, format="%Y/%m/%d %H:%M",slot=True) size 18 bold True color "#241914" pos (12,211)
                    key "save_delete" action FileDelete(slot,slot=True,confirm=persistent.ss_confirm.get("delete",True))
                else:
                    add sf_img(45) pos (23,41)
                    text "空存档位" style "sf_text" pos (123,180) anchor (0.5,0.5) color "#c6c7c6"
    $ tip = ("请选择目标位置，再次点击源位置取消。" if source else "请选择要"+edit+"的存档。") if edit else (("保存至 " if saving else "载入存档 ")+number if has_data or saving else "请选择存档。")
    text tip style "sf_text" pos (77,1010) yanchor 0.5 size 19
    $ nav = [("存档", None if main_menu else ShowMenu("save"),saving),("读档",ShowMenu("load") if saving else SetScreenVariable("page",persistent.sf_page),not saving and not special),("自动读档" if p=="quick" else "快速读档", [SetScreenVariable("page","auto" if p=="quick" else "quick")] if not saving else ShowMenu("sf_quick_load"),special),("返回标题画面",ShowMenu("main_menu") if main_menu else MainMenu(confirm=persistent.ss_confirm.get("title",True)),False),("回到游戏",back,False)]
    for j, (caption, act, chosen) in enumerate(nav):
        $ base = 52 if j<3 else 55
        textbutton caption:
            style "sf_button"
            pos ((676,888,1100,1312,1575)[j],981)
            xysize (202 if j<3 else 253,61)
            background sf_img(base+1 if chosen else base)
            hover_background sf_img(base+2)
            insensitive_background Transform(sf_img(base), alpha=0.5)
            selected False
            action act


screen sf_memo(target):
    modal True
    zorder 150
    default note = sf_note(target)[:36]
    key "game_menu" action Hide("sf_memo")
    add Solid("#101925ad")
    frame:
        align (0.5,0.5)
        background Solid("#203940")
        padding (46,38)
        vbox:
            spacing 26
            text "编辑备注" style "sf_text" size 32
            frame:
                background Solid("#e6daca")
                padding (18,14)
                input value ScreenVariableInputValue("note") length 36 pixel_width 750 xsize 760 color "#432f29" size 27 exclude "{}[]"
            hbox:
                xalign 1.0
                spacing 40
                textbutton "取消" style "sf_button" action Hide("sf_memo")
                textbutton "保存" style "sf_button" action [Function(sf_write,target,note),Hide("sf_memo")]





# ── 系统设置 / SYSTEM SETTING ──────────────────────────────────────
define ss_tabs = ("简易设定","显示设定","游戏设定 1","游戏设定 2","文本设定","声音设定","确认设定")
define ss_cast = (("明月 栞那","kan",192),("四季 夏目","nat",186),("墨染 希","noz",190),("火打谷 爱衣","mei",191),("汐山 凉音","suz",184),("御帝","mik",182),("汐山 宏人","hir",180),("高岭 昂晴","kou",185),("其他女性","female",167),("其他男性","male",165))
define ss_checks = (("保存存档","save"),("覆盖存档","overwrite"),("读取存档","load"),("快速读档","quick"),("返回标题画面","title"),("删除存档","delete"),("交换存档","swap"),("复制存档","copy"),("编辑备注","memo"),("流程图开始游戏","flow"),("切换标题背景","art"),("保存立绘状态","gallery"),("初始化系统设置","reset"),("结束游戏","quit"),("开始新游戏","start"))
default persistent.ss_confirm = {k:k in ("overwrite","load","quick","title","delete","swap","copy","reset","quit") for _,k in ss_checks}
default persistent.ss_alpha = 100
default persistent.ss_hsv = {0:(0.,0.,1.),1:(0.75,32.0/254.0,254.0/255.0)}
default persistent.ss_thumb = True
default persistent.ss_side = True
default persistent.ss_delay = 95
default persistent.ss_hide = 30
default persistent.ss_ratio = 1
default persistent.ss_size = 37
default persistent.ss_afm = 25
default persistent.ss_box = {0:0,1:0,2:0}
default persistent.ss_double = False

init python:
    if not renpy.music.channel_defined("movie"):
        renpy.music.register_channel("movie","movie",False,stop_on_mute=False,movie=True)

    def ss_img(i):
        return "stella_system/%s.png" % i

    def ss_ask(key, msg, act):
        return Confirm(msg,act) if persistent.ss_confirm.get(key,False) else act

    def ss_size_window(r):
        w,h = renpy.get_physical_size()
        w = min(w, int(renpy.get_renderer_info().get("max_window_size",(1920,1080))[1]*(16/9 if r else 4/3)))
        persistent.ss_ratio = r
        renpy.set_physical_size((w, round(w*(9/16 if r else 3/4))))

    def ss_color(idx):
        import colorsys
        return "#%02x%02x%02x" % tuple(round(c*255) for c in colorsys.hsv_to_rgb(*persistent.ss_hsv[idx]))

    def ss_marker(h,s,v):
        import math
        f = s*v
        return [(1626+int(103*math.cos(h*math.tau)),378-int(103*math.sin(h*math.tau))), (1583+int(124*f),307+int(71*f+142*(1-v)))]

    def ss_pick(idx):
        import math
        x,y = renpy.get_mouse_pos()
        x,y = x-1626,y-378
        h,s,v = persistent.ss_hsv[idx]
        if x*x+y*y > 85**2:
            h = (-math.atan2(y,x)/(2*math.pi))%1
        else:
            f = min(1.,max(0.,(x+43)/124.))
            v = min(1.,max(f,(71-y)/142.+f*.5))
            s = f/v if v else 0.
        persistent.ss_hsv[idx] = (h,s,v)

    def ss_sync():
        config.skip_delay = max(1,100-int(persistent.ss_delay))
        config.mouse_hide_time = persistent.ss_hide or None
        config.afm_bonus = int(persistent.ss_afm)

    def ss_reset():
        persistent.ss_confirm = {k:k in ("overwrite","load","quick","title","delete","swap","copy","reset","quit") for _,k in ss_checks}
        persistent.ss_alpha = 100
        persistent.ss_hsv = {0:(0.,0.,1.),1:(0.75,32.0/254.0,254.0/255.0)}
        persistent.ss_thumb = persistent.ss_side = True
        persistent.ss_delay, persistent.ss_hide, persistent.ss_ratio = 95,30,1
        persistent.ss_size, persistent.ss_afm = 37,25
        persistent.ss_box = {0:0,1:0,2:0}
        persistent.ss_double = False
        for name,tag,pic in ss_cast:
            persistent._character_volume[tag] = 1.
            persistent._voice_mute.discard(tag)
        ss_sync()

    def ss_percent(m):
        b = MixerValue(m).get_adjustment()
        return int(round(100*b.value/b.range))

    def ss_click(slot,cmd):
        import time
        t = time.monotonic()
        if getattr(ss_click,"last",None)==slot and t-getattr(ss_click,"at",0)<0.48:
            ss_click.last = None
            return renpy.run(cmd)
        ss_click.last,ss_click.at = slot,t

    def ss_set_all(flag):
        persistent.ss_confirm = {k:flag for _,k in ss_checks}

    def ss_choices(pref, a="enable", b="disable"):
        return (Preference(pref,a),Preference(pref,b))

    def ss_yes(field):
        return (SetField(persistent,field,True),SetField(persistent,field,False))

    def ss_set(field, values):
        return tuple(SetField(persistent,field,v) for v in values)

init 900 python:
    ss_sync()

style ss_label is default:
    color "#faf8f2"
    size 21
    outlines [(1,"#101a2077",1,1)]

style ss_btn is empty
style ss_btn_text is ss_label:
    align (0.5,0.5)
    yoffset -2
    outlines []
    color '#e4d6c6'
    hover_color "#fff"
    selected_color "#39271e"
    insensitive_color "#a79887"

style ss_bar is bar:
    ysize 38
    left_bar Null()
    right_bar Null()
    thumb "stella_system/116.png"
    hover_thumb "stella_system/113.png"
    thumb_offset 0
    left_gutter 0
    right_gutter 0
    bar_resizing False

screen ss_head(x,y,title,w=841,detail=-1):
    add Transform(ss_img(118 if w==841 else (105 if w<500 else 93)),xysize=(w,46)) pos (x,y)
    text title style "ss_label" pos (x+51,y+8) size 20
    if detail>=0:
        textbutton "详细设定" style "ss_btn" background ss_img(31) hover_background ss_img(31) xysize (97,33) pos (x+w-126,y+7) text_size 14 action SetScreenVariable("tab",detail)

screen ss_row(x,y,items,acts,w=841,tip=None):
    $ count = len(items)
    $ width = 350 if count==1 or (count==2 and w>750) else (278 if count==3 else 208)
    $ base = {350:161,278:157,208:151}[width]
    $ gap = 26 if width==350 else 3
    $ startx = x+(w-width*count-gap*(count-1))//2
    for j,txt in enumerate(items):
        $ act = acts[j] if acts else None
        textbutton txt:
            style "ss_btn"
            pos (startx+j*(width+gap),y)
            xysize (width,46)
            background ss_img(base)
            hover_background ss_img(base+1)
            selected_background ss_img(163 if base==161 else base+3)
            selected_hover_background ss_img(163 if base==161 else base+3)
            insensitive_background Transform(ss_img(base),alpha=.5)
            action act
            tooltip (tip or txt)

screen ss_slider(x,y,val,num,w=637,mix=None):
    if mix:
        imagebutton:
            pos (x-47,y+5)
            idle Composite((39,28),(0,0),ss_img(90),(7,4),ss_img(53 if preferences.get_mute(mix) else 35))
            hover Composite((39,28),(0,0),ss_img(94),(7,4),ss_img(53 if preferences.get_mute(mix) else 35))
            action ToggleMute(mix)
            tooltip "单击扬声器切换静音。"
    add Transform(ss_img(97),xysize=(w,29)) pos (x,y+6)
    bar style "ss_bar" value val pos (x,y) xsize w
    add ss_img(33) pos (x+w+12,y+6)
    text str(num) size 18 color "#a3c4c0" pos (x+w+45,y+19) anchor (.5,.5)

screen ss_audio(x,y,title,mix,detail=-1,w=841):
    use ss_head(x,y,title,w,detail)
    use ss_slider(x+(87 if w==841 else 47),y+65,MixerValue(mix),ss_percent(mix),637 if w==841 else 290,mix)

screen ss_speed(y,auto=False,more=False):
    use ss_head(90,y,"自动模式速度" if auto else "文本显示速度",detail=4 if more else -1)
    if auto:
        use ss_slider(151,y+65,Preference("auto-forward time"),"%.1fs"%preferences.afm_time)
    else:
        use ss_slider(151,y+65,Preference("text speed"),int(preferences.text_cps) or "MAX")

screen ss_display(y,ratio=False,more=False):
    use ss_head(90,y,"画面比例" if ratio else "显示模式",detail=1 if more else -1)
    if ratio:
        use ss_row(90,y+62,("4 ： 3","1 6 ： 9"),tuple([SelectedIf(SetField(persistent,"ss_ratio",r)),Function(ss_size_window,r)] for r in (0,1)),tip="调整窗口比例，画面保持 16:9，不拉伸。")
    else:
        use ss_row(90,y+62,("窗口模式","全屏模式"),ss_choices("display","any window","fullscreen"))

screen preferences():
    tag menu
    default tab = 0
    default actor = 0
    default ink = 0
    $ back = ShowMenu("main_menu") if main_menu else Return()
    $ home = ShowMenu("main_menu") if main_menu else MainMenu(confirm=persistent.ss_confirm.get("title",True))
    $ onoff = ("ＯＮ","ＯＦＦ")
    on "hide" action Function(ss_sync)
    on "replaced" action Function(ss_sync)
    key "game_menu" action back
    key "K_PAGEUP" action SetScreenVariable("tab",(tab-1)%7)
    key "K_PAGEDOWN" action SetScreenVariable("tab",(tab+1)%7)
    add Solid('#1e3038')
    add ss_img('bg')
    add "stella_files/header.png" pos (10,43)
    text "SYSTEM SETTING" font "DejaVuSans-Bold.ttf" kerning 2 size 28 color "#fff" pos (84,65)
    add ss_img(102) pos (512,61)
    for i,t in enumerate(ss_tabs):
        $ cx = 602+i*195
        if tab==i:
            add "stella_system/ring.svg" pos (cx-88,52)
        textbutton t:
            style "ss_btn"
            pos (cx-96,54)
            xysize (192,60)
            text_color "#fff"
            text_hover_color "#ffafc0"
            text_selected_color "#fff"
            text_size 22
            action SetScreenVariable("tab",i)
            tooltip ("切换至"+t+"。")
    if tab==0:
        use ss_display(166,False,True)
        use ss_display(331,True,True)
        use ss_speed(495,False,True)
        use ss_speed(660,True,True)
        use ss_head(90,824,"跳过已读文本",detail=4)
        use ss_row(90,886,("全部","仅已读"),ss_choices("skip","all","seen"))
        for j,(title,mix) in enumerate((("主音量","main"),("ＢＧＭ","music"),("ＳＥ","sfx"),("角色语音","voice"),("视频","movie"))):
            use ss_audio(991,166+165*j,title,mix,5)
    elif tab==1:
        use ss_display(166)
        use ss_display(298,True)
        use ss_head(90,430,"画面效果")
        use ss_row(90,492,onoff,ss_choices("transitions","all","none"))
        use ss_head(90,562,"视频立绘")
        use ss_row(90,624,onoff,ss_choices("video sprites","show","hide"))
        use ss_head(90,694,"窗口位置记忆")
        use ss_row(90,756,onoff,ss_choices("restore window position"))
        use ss_head(90,826,"窗口尺寸")
        use ss_row(90,888,("960 × 540","1280 × 720","1600 × 900","1920 × 1080"),tuple(Preference("display",factor) for factor in (.5,2/3,5/6,1.)))
        for j,(title,acts) in enumerate((("让游戏画面始终位于最前",None),("节能模式",ss_choices("gl powersave",True,False)),("显示章节与信息",ss_yes("sf_chapter")),("高对比度文本",ss_choices("high contrast text")),("显示说话人头像",ss_yes("ss_side")),("系统鼠标指针",ss_choices("system cursor")))):
            use ss_head(991,166+132*j,title)
            use ss_row(991,228+132*j,onoff,acts)
    elif tab==2:
        for k,(title,opts,acts) in enumerate((
            ("自动跳过已读文本",onoff,None),
            ("跳过文本范围",("全部","仅已读"),ss_choices("skip","all","seen")),
            ("自动移动鼠标指针",onoff,ss_choices("automatic move")),
            ("选项后继续快进",onoff,ss_choices("after choices","keep","stop")),
            ("自动隐藏鼠标指针",("不隐藏","5 秒","10 秒","20 秒"),ss_set("ss_hide",(0,5,10,20))),
            ("存档、读档时的鼠标操作",("双击","单击"),ss_yes("ss_double")),
            ("自动模式等待语音结束",onoff,ss_choices("wait for voice")),
            ("点击后保持自动模式",onoff,ss_choices("auto-forward after click")),
            ("流程图中显示未读章节",onoff,None),
            ("窗口失焦时的声音",("停止","继续"),ss_choices("audio when unfocused","disable","enable")),
            ("缩略图显示",onoff,ss_yes("ss_thumb")),
            ("保留存档编辑按键",onoff,ss_yes("sf_hold")))):
            $ xx,yy = (90 if k<6 else 991),166+132*(k%6)
            use ss_head(xx,yy,title)
            use ss_row(xx,yy+62,opts,acts)
    elif tab==3:
        use ss_speed(166)
        use ss_speed(298,True)
        use ss_head(90,430,"快进速度调整")
        use ss_slider(151,495,FieldValue(persistent,"ss_delay",99),int(persistent.ss_delay)+1)
        use ss_head(90,562,"画面转场")
        use ss_row(90,624,("普通","简化","无转场"),tuple(Preference("transitions",m) for m in ("all","some","none")))
        use ss_head(90,694,"选项后解除快进")
        use ss_row(90,756,onoff,ss_choices("after choices","stop","keep"))
        use ss_head(90,826,"快进时跳过未读文本")
        use ss_row(90,888,onoff,ss_choices("skip","all","seen"))
        use ss_head(991,166,"显示文本窗口（沉浸式体验）")
        for j,title in enumerate(("带语音的台词","不带语音的台词","其他文本（旁白）")):
            add ss_img(64) pos (991,246+148*j)
            text title style "ss_label" pos (1040,242+148*j)
            use ss_row(991,298+148*j,("始终显示","仅自动时隐藏","始终隐藏"),tuple(SetDict(persistent.ss_box,j,v) for v in range(3)),tip="仅隐藏对话框背景，保留文字以便阅读。")
        use ss_head(991,694,"截图保存设置")
        use ss_row(991,756,("默认文件名","按项目命名"),(SetVariable("_screenshot_pattern",None),SetVariable("_screenshot_pattern","xgkfg-%04d.png")))
    elif tab==4:
        use ss_text_panel(ink,onoff)
    elif tab==5:
        use ss_sound_panel(actor,onoff)
    else:
        use ss_confirm_panel(onoff)
    $ hint = GetTooltip()
    if not hint and tab in (1,2):
        $ hint = "灰色选项：当前项目暂未支持。"
    if hint:
        text hint style "ss_label" pos (77,1010) yanchor .5 size 18 xmaximum 725
    for k,(caption,action_) in enumerate((("初始化",ss_ask("reset","将所有偏好设置恢复为默认值？存档和备注不会删除。",[Preference("reset"),Function(ss_reset)])),("返回标题画面",home),("回到游戏",back))):
        textbutton caption:
            style "ss_btn"
            pos (876+324*k,981)
            xysize (302,61)
            background ss_img("c6")
            hover_background ss_img("c8")
            text_color "#fff"
            action action_

screen ss_text_panel(ink,onoff):
    use ss_speed(166)
    use ss_speed(298,True)
    use ss_head(90,430,"自动模式基础等待量（等效字数）")
    use ss_slider(151,495,FieldValue(persistent,"ss_afm",100),int(persistent.ss_afm))
    use ss_head(90,562,"自动模式类型")
    use ss_row(90,624,("普通","语音优先"),ss_choices("wait for voice","disable","enable"))
    use ss_head(90,694,"未读文本快进",412)
    use ss_head(519,694,"选择项后快进是否解除",412)
    use ss_row(90,756,("全部","仅已读"),ss_choices("skip","all","seen"),412)
    use ss_row(519,756,("不解除","解除"),ss_choices("after choices","keep","stop"),412)
    use ss_head(90,826,"点击后保持自动模式")
    use ss_row(90,888,onoff,ss_choices("auto-forward after click"))
    use ss_head(991,166,"对话框与文字设置",412)
    use ss_head(1419,166,"颜色设置",412)
    for j,label_ in enumerate(("未读文字","已读文字")):
        use ss_row(991,245+65*j,(label_,),(SetScreenVariable("ink",j),),412)
    text "文字大小" style "ss_label" pos (1040,401)
    use ss_slider(1021,446,FieldValue(persistent,"ss_size",24,offset=24),int(persistent.ss_size),266)
    use ss_row(991,540,("标准字号",),(SetField(persistent,"ss_size",37),),412)
    add "stella_system/hue.svg" pos (1506,258)
    $ hue_,sat_,val_ = persistent.ss_hsv[ink]
    add SSGradient(hue_) pos (1583,307)
    $ marker = ss_marker(hue_,sat_,val_)
    for mx,my in marker:
        text "○" font "DejaVuSans.ttf" size 24 outlines [(2,"#121519",0,0)] color "#fff" pos (mx,my) anchor (.5,.5)
    button:
        style "empty"
        pos (1506,258)
        xysize (240,240)
        action Function(ss_pick,ink)
        tooltip "单击色环选择色相，再单击三角区调整饱和度和明度。"
    use ss_row(1419,540,("重置",),(SetDict(persistent.ss_hsv,ink,sd_read_hsv if ink else (0.,0.,1.)),),412)
    use ss_head(991,602,"对话框不透明度")
    add Transform(ss_img(195),alpha=persistent.ss_alpha/155.) pos (999,672)
    text "文字显示速度展示、\n自动模式速度展示。" pos (1031,680) color ss_color(ink) font "stella_dialog/font.otf" size int(persistent.ss_size) outlines [(1,"#1c110e",0,0),(1,"#1c110ee6",2,2)]
    use ss_slider(1051,826,FieldValue(persistent,"ss_alpha",100),int(persistent.ss_alpha))
    use ss_row(991,888,("重新播放预览",),(Show("ss_demo",ink=ink),))

screen ss_demo(ink):
    modal True
    zorder 160
    button:
        style "empty"
        xfill True
        yfill True
        background Solid("#101b24af")
        action Hide("ss_demo")
        text "窗外的风铃响了。欢迎光临，今天也来一杯咖啡吗？" align (.5,.5) size int(persistent.ss_size) color ss_color(ink) slow_cps preferences.text_cps outlines [(2,"#151516",0,1)]
    key "game_menu" action Hide("ss_demo")

init python:
    class SSGradient(renpy.Displayable):
        def __init__(self,h):
            super(SSGradient,self).__init__()
            self.h = h
        def render(self,width,height,st,at):
            import colorsys
            r = renpy.Render(126,144)
            c = r.canvas()
            for i in range(0,125,2):
                for j in range(int(71*i/125),143-int(71*i/125),2):
                    f = i/125.
                    v = min(1.,max(f,1-j/142.+f*.5))
                    rgb = colorsys.hsv_to_rgb(self.h,f/v if v else 0.,v)
                    c.rect(tuple(int(v*255) for v in rgb)+(255,), (i,j,2,2))
            return r

screen ss_sound_panel(actor,onoff):
    use ss_audio(90,166,"主音量","main")
    use ss_audio(90,331,"ＢＧＭ","music",w=412)
    use ss_head(519,331,"播放语音时降低音乐音量",412)
    use ss_row(519,393,onoff,ss_choices("emphasize audio"),412)
    use ss_audio(90,495,"视频音量","movie",w=412)
    use ss_audio(519,495,"ＳＥ（游戏音效）","sfx",w=412)
    use ss_head(90,660,"最小化后播放声音",412)
    use ss_head(519,660,"窗口失焦后播放声音",412)
    use ss_row(90,722,onoff,ss_choices("audio when minimized"),412)
    use ss_row(519,722,onoff,ss_choices("audio when unfocused"),412)
    use ss_head(90,824,"语音中断")
    use ss_row(90,886,onoff,ss_choices("voice sustain","disable","enable"))
    use ss_audio(991,166,"角色语音（游戏中）","voice")
    use ss_head(991,298,"单独设置每个角色的语音")
    add Solid("#2d464e") pos (993,356) xysize (834,303)
    $ who_,tag_,pic_ = ss_cast[actor]
    add ss_img(pic_) pos (1016,378)
    use ss_row(1280,380,onoff,(SetVoiceMute(tag_,False),SetVoiceMute(tag_,True)),412)
    use ss_slider(1285,438,SetCharacterVolume(tag_),round(persistent._character_volume.get(tag_,1.)*100),411)
    for j,(name_,voice_,portrait_) in enumerate(ss_cast):
        $ xx,yy = 1272+(j//4)*184,492+(j%4)*40
        button:
            style "empty"
            pos (xx,yy)
            xysize (184,38)
            action SetScreenVariable("actor",j)
            tooltip ("语音标签："+voice_+"。需在剧情角色中配置对应的 voice_tag。")
            fixed:
                add ss_img("c1" if actor==j else "c0")
                text name_ style "ss_label" pos (36,1) size 19
    use ss_head(991,694,"关闭菜单后继续语音")
    use ss_row(991,756,onoff,ss_choices("voice after game menu"))
    use ss_head(991,826,"单声道",412)
    use ss_head(1419,826,"全部静音",412)
    use ss_row(991,888,onoff,ss_choices("mono audio"),412)
    use ss_row(1419,888,onoff,ss_choices("all mute"),412)

screen ss_confirm_panel(onoff):
    use ss_row(539,155,("全部ＯＮ","全部ＯＦＦ"),(Function(ss_set_all,True),Function(ss_set_all,False)))
    for j,(txt,key_) in enumerate(ss_checks):
        $ xx,yy = 90+600*(j//5),229+149*(j%5)
        use ss_head(xx,yy,txt+"时是否确认",540)
        use ss_row(xx,yy+61,onoff,(SetDict(persistent.ss_confirm,key_,True),SetDict(persistent.ss_confirm,key_,False)),540)

# ── 游戏内对话框 / 底部快捷菜单 ─────────────────────────────
# 图中已读文字 #EEDEFE。只迁移旧版本的默认白色，保留已自定义的配色。
define sd_read_hsv = (0.75,32.0/254.0,254.0/255.0)
default persistent.sd_pinned = True
default persistent.sd_migrated = False
default persistent.sd_compact = False

init 950 python:
    if not persistent.sd_migrated:
        if persistent.ss_hsv.get(1)==(0.,0.,1.):
            persistent.ss_hsv[1]=sd_read_hsv
        persistent.sd_migrated=True
    if not persistent.sd_size_migrated:
        if persistent.ss_size==33:
            persistent.ss_size=37
        persistent.sd_size_migrated=True

    def sd_asset(n):
        return "stella_dialog/%s.png"%n

    class SDWash(renpy.Displayable):
        def render(self,width,height,st,at):
            rv=renpy.Render(4,360)
            cv=rv.canvas()
            stops=((0,0),(35,0),(70,15),(101,38),(132,84),(163,142),(194,188),(225,215),(257,227),(288,233),(320,237),(359,242))
            for (y0,a0),(y1,a1) in zip(stops,stops[1:]):
                for y in range(y0,y1+1):
                    opacity=round(a0+(a1-a0)*(y-y0)/(y1-y0))
                    f=max(0.,min(1.,(y-79)/232.))
                    cv.rect((round(186-71*f),round(119-47*f),round(109-47*f),opacity),(0,y,4,1))
            return rv

    def sd_progress(st,at):
        duration=renpy.music.get_duration(channel="voice") or 0
        pos=renpy.music.get_pos(channel="voice")
        if pos is None or duration<=0:
            return Null(),.2
        length=max(0,min(125,round(125*(1-pos/duration))))
        return Composite((157,43),(3,0),sd_asset("t230"),(0,12),sd_asset("v1"),(16,24),Crop((0,0,max(1,length),4),sd_asset("v0"))),.06

    def sd_keys():
        return (
            (7 if persistent.sd_pinned else 12,"取消固定" if persistent.sd_pinned else "固定菜单",ToggleField(persistent,"sd_pinned")),
            (15,"快捷设置",Show("sd_panel")),
            (25,"存档",ShowMenu("save")),(16,"读档",ShowMenu("load")),
            (28,"快速存档",QuickSave("快速存档完成。")),(26,"快速读档",QuickLoad(confirm=persistent.ss_confirm.get("quick",True))),
            (20,"系统设置",ShowMenu("preferences")),
            (3,"上一句",Rollback()),(6,"回退五句",Rollback(checkpoints=5)),(8,"回退两句",Rollback(checkpoints=2)),
            (2,"回退",Rollback()),(0,"历史记录",ShowMenu("history")),
            (1,"自动播放",Preference("auto-forward","toggle")),(11,"快进",Skip()),
            (10,"快进到下一选项",Skip(fast=True,confirm=True)),(4,"向前恢复",RollForward()),
            (23,"流程图",Show("stella_info",topic="流程图")),
            (24 if preferences.get_mute("main") else 17,"切换静音",ToggleMute("main")),
            (18,"重播语音",VoiceReplay()),(19,"对白记录",ShowMenu("history")),
            (13,"截图",Screenshot()),(14,"隐藏界面",HideInterface()),
            (5,"返回标题画面",MainMenu(confirm=persistent.ss_confirm.get("title",True))))

style sd_line is default:
    font "stella_dialog/font.otf"
    outlines [(1,"#1c110e",0,0),(1,"#1c110ee6",2,2)]
    line_spacing 1
    adjust_spacing False
    language "unicode"

style sd_name is sd_line:
    size 38

screen say(who,what):
    $ kind=2 if who is None else (0 if renpy.music.get_playing(channel="voice") else 1)
    $ hide_bg=persistent.ss_box[kind]==2 or (persistent.ss_box[kind]==1 and preferences.afm_enable)
    $ ink=ss_color(int(bool(renpy.is_seen())))
    $ fs=int(persistent.ss_size)
    $ sd_portrait = who is not None and persistent.ss_side and HasSideImage()
    window:
        id "window" prefer_screen_to_id True
        style "empty"
        background None
        xysize (1920,360)
        pos (0,720) anchor (0,0)
        fixed:
            if not hide_bg:
                fixed:
                    at Transform(alpha=persistent.ss_alpha/100.)
                    add Transform(SDWash(),xysize=(1920,360))
                    add AlphaMask(Transform(sd_asset("w5"),alpha=.125),Transform(sd_asset("w3"),xysize=(1920,295))) ypos 65
                    add sd_asset("w2") pos (4,276)
                    add sd_asset("w1") pos (1749,276)
                    if not sd_portrait:
                        add sd_asset("t800") pos (162,204)
            if who is not None:
                window:
                    id "namebox" prefer_screen_to_id True
                    style "empty"
                    pos (450,105) anchor (0,0)
                    text ("【 "+who+" 】") id "who" prefer_screen_to_id True style "sd_name" color ink
            text what id "what" prefer_screen_to_id True:
                style "sd_line"
                color ink
                size fs
                xpos 473
                ypos (153 if who is not None else 105)
                xsize 1125
                line_leading 0
                layout "tex"
                line_spacing 1
    if persistent.ss_side and not renpy.variant("small"):
        add SideImage() xalign 0.0 yalign 1.0

screen quick_menu():
    zorder 100
    use sd_toolbar

screen quick_menu():
    variant "touch"
    zorder 100
    use sd_toolbar

screen sd_toolbar():
    default reveal = False
    if quick_menu and not main_menu and not _menu:
        $ show_bar = persistent.sd_pinned or reveal
        button:
            style "empty"
            pos (1858,270)
            xysize (62,150)
            action Show("sd_panel")
            tooltip "快捷设置"
            fixed:
                add Transform(sd_asset("tab"),rotate=90,rotate_pad=False,xysize=(150,58),alpha=.57)
                add sd_asset(0) pos (24,67)
        add DynamicDisplayable(sd_progress) pos (1710,984)
        if preferences.afm_enable:
            add sd_asset("t211") pos (1626,1004)
        elif config.skipping:
            text "SKIP ▶" font "DejaVuSans-Bold.ttf" size 14 color "#fff" outlines [(3,"#4b2c1b",0,0)] pos (1622,1001)
        if not persistent.sd_pinned:
            mousearea:
                area (0,985,1920,95)
                hovered SetLocalVariable("reveal",True)
                unhovered SetLocalVariable("reveal",False)
        if show_bar:
            $ xx=557
            for j,(glyph,tip,cmd) in enumerate(sd_keys()):
                if not persistent.sd_compact:
                    $ xx=(557,605,662,710,758,806,854,911,959,1007,1055,1103,1151,1199,1247,1295,1352,1400,1448,1496,1544,1601,1658)[j]
                if not persistent.sd_compact or j in (0,1,2,3,4,5,6,10,11,12,13,21):
                    button:
                        style "empty"
                        pos (xx,1044)
                        xysize (44,33)
                        background sd_asset(29)
                        hover_background sd_asset(30)
                        selected_background sd_asset(31)
                        selected_hover_background sd_asset(30)
                        insensitive_background Transform(sd_asset(29),alpha=.65)
                        selected (False if j==0 else renpy.is_selected(cmd))
                        action cmd
                        tooltip tip
                        alt tip
                        add sd_asset(glyph) align (.44,.41)
                    $ xx+=48
        $ tip_=GetTooltip()
        if tip_ and not renpy.get_screen("sd_panel"):
            $ mx,my=renpy.get_mouse_pos()
            fixed:
                pos (max(0,min(1648,mx-136)),1006 if my>960 else 431)
                xysize (272,29)
                add sd_asset(21) yalign .5
                text tip_ align (.5,.5) size 17 color "#fff" font "stella_dialog/font.otf"

screen sd_panel():
    modal True
    zorder 160
    key "game_menu" action Hide("sd_panel")
    button:
        style "empty"
        xfill True
        yfill True
        action Hide("sd_panel")
    frame:
        pos (1460,235)
        background Solid("#c6a77c")
        padding (3,3)
        frame:
            background Solid("#17333bf7")
            padding (24,22)
            vbox:
                spacing 14
                xsize 396
                hbox:
                    xsize 396
                    text "快捷设置" style "ss_label" size 26
                    textbutton "关闭 ×" style "ss_btn" xalign 1.0 action Hide("sd_panel")
                for caption,val in (("对话框不透明度",FieldValue(persistent,"ss_alpha",100)),("文字速度",Preference("text speed")),("自动前进时间",Preference("auto-forward time")),("主音量",MixerValue("main")),("语音音量",MixerValue("voice"))):
                    text caption style "ss_label"
                    fixed:
                        xysize (396,38)
                        add Transform(ss_img(97),xysize=(396,29)) ypos 6
                        bar style "ss_bar" value val xsize 396
                hbox:
                    spacing 28
                    textbutton ("固定菜单  " + ("ON" if persistent.sd_pinned else "OFF")) style "ss_btn" text_selected_color "#ffdda8" action ToggleField(persistent,"sd_pinned")
                    textbutton ("精简模式  " + ("ON" if persistent.sd_compact else "OFF")) style "ss_btn" text_selected_color "#ffdda8" action ToggleField(persistent,"sd_compact")
                textbutton "系统设置" style "ss_btn" action [Hide("sd_panel"),ShowMenu("preferences")] xalign .5






