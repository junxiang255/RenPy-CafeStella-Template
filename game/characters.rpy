# 角色、立绘和左下角头像。图层由 screens_new.rpy 的立绘鉴赏目录提供。
# show kanna normal at center       默认服装
# show kanna cafe smile at left     换装并微笑
# kanna "欢迎光临。"                说话时自动取同一套立绘的头像
# hide kanna
define config.side_image_only_not_showing = False
define kanna    = Character("明月 栞那", image="kanna",    voice_tag="kan")
define natsume  = Character("四季 夏目", image="natsume",  voice_tag="nat")
define nozomi   = Character("墨染 希",   image="nozomi",   voice_tag="noz")
define mei      = Character("火打谷 爱衣",image="mei",     voice_tag="mei")
define suzune   = Character("汐山 凉音", image="suzune",   voice_tag="suz")
define mikado   = Character("御帝",      image="mikado",   voice_tag="mik")
define hiroto   = Character("汐山 宏人", image="hiroto",   voice_tag="hir")
define kazufumi = Character("和史",      image="kazufumi", voice_tag="kaz")
define cat      = Character("猫妖",      image="cat",      voice_tag="cat")

# 每个角色的服装顺序与 stella_stand/catalog.json 一致。
# 表情 normal / smile / happy 分别取鉴赏里的前三种；配角第三种按实际表情命名。
define cafe_cast = (
    ("kanna",    ("reaper","cafe","casual","coat","home","nocape"), "happy"),
    ("natsume",  ("cafe","casual","maid","coat","qipao","qipao_coat"), "happy"),
    ("nozomi",   ("cafe","casual","coat","uniform","shrine"), "happy"),
    ("mei",      ("cafe","casual","uniform","coat"), "happy"),
    ("suzune",   ("casual","coat","chef","home"), "happy"),
    ("mikado",   ("casual",), "talk"),
    ("hiroto",   ("casual","coat"), "surprised"),
    ("kazufumi", ("casual",), "happy"),
    ("cat",      ("casual",), "surprised"),
)

init 10 python:
    def cafe_images(i, dress, face):
        a = st_new(i)
        a.update(dress=dress, face=face)
        _, _, _, body, variant = st_parts(a)
        layers = variant["layers"]
        _, bx, by, w, h = layers[body[0]]
        # 用同一变体的基础脸定位，切换表情时头部不会跳动。
        _, fx, fy, fw, fh = layers[variant["faces"][0][0]]
        cx = fx - bx + fw // 2
        art = st_sprite(a)
        scale = .95 if i != 8 else .86
        stage = Transform(art, crop=(0,0,w,min(h,int(1020/scale))), zoom=scale)
        height = min(h, max(550, fy-by+fh+215))
        width = min(w, int(height*1.12))
        x = max(0, min(w-width, cx-width//2))
        side = Transform(art, crop=(x,0,width,height), zoom=346.0/height)
        return stage, side

init 11 python hide:
    for i, (tag, clothes, third) in enumerate(cafe_cast):
        for dress, outfit in enumerate(clothes):
            for face, expression in enumerate(("normal","smile",third)):
                stage, portrait = cafe_images(i,dress,face)
                # 显式服装和默认服装共用图像；基础名字让未出场的发言人也有头像。
                names = [tag+" "+outfit+" "+expression]
                if dress==0:
                    names.append(tag+" "+expression)
                if face==0:
                    names.append(tag+" "+outfit)
                    if dress==0:
                        names.append(tag)
                for name in names:
                    renpy.image(name,stage)
                    renpy.image("side "+name,portrait)
# 双人站位，给左下角头像留出空间。
transform cafe_left:
    xcenter 0.33
    yalign 1.0
transform cafe_right:
    xcenter 0.72
    yalign 1.0
