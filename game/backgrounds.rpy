# 背景图：scene bg cafe_day。保持原始宽高比并居中铺满 1920×1080。
init python:
    def cafe_bg(code):
        return Transform("stella_stand/bg%s.png" % code, xysize=(1920,1080), fit="cover")

image bg petals        = cafe_bg("00")
image bg cafe_day      = cafe_bg("10")
image bg cafe_sunset   = cafe_bg("11")
image bg cafe_closed   = cafe_bg("12")
image bg cafe_night    = cafe_bg("13")
image bg entrance_day  = cafe_bg("20")
image bg entrance_sunset = cafe_bg("21")
image bg entrance_night  = cafe_bg("22")
image bg station_day   = cafe_bg("30")
image bg station_sunset = cafe_bg("31")
image bg station_night = cafe_bg("32")
image bg shrine_day    = cafe_bg("40")
image bg shrine_sunset = cafe_bg("41")
image bg shrine_night  = cafe_bg("42")
image bg campus_day    = cafe_bg("50")
image bg campus_sunset = cafe_bg("51")
image bg park_day      = cafe_bg("60")
image bg park_sunset   = cafe_bg("61")
