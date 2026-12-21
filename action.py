from yijing import BAGUA_PROPS,YI_JING_DATA
# 键名顺序：(下爻-动静, 中爻-聚离, 上爻-引斥)
# True 代表阳(9)，False 代表阴(6)
BAGUA = {
    (True, True, True):    {"name": "乾", "nature": "天"},
    (False, False, False): {"name": "坤", "nature": "地"},
    (True, False, False):  {"name": "震", "nature": "雷"},
    (False, True, True):   {"name": "巽", "nature": "风"},
    (False, True, False):  {"name": "坎", "nature": "水"},
    (True, False, True):   {"name": "离", "nature": "火"},
    (False, False, True):  {"name": "艮", "nature": "山"},
    (True, True, False):   {"name": "兑", "nature": "泽"}
}

def get_action_status(is_dong, is_ju, is_yin):
    # 根据传入的三个布尔值，去字典里查对应的卦象
    gua = BAGUA.get((is_dong, is_ju, is_yin))
    if gua:
        return f"当前状态为：{gua['name']}卦（{gua['nature']}）"
    return "状态解析失败"
# 重卦拼装映射表（上卦属性+下卦属性 -> 重卦名）
HEXAGRAM_MAP = {
    # 上卦：天（乾）
    "天天": "乾", "天泽": "履", "天火": "同人", "天雷": "无妄",
    "天风": "姤", "天水": "讼", "天山": "遁", "天地": "否",
    # 上卦：泽（兑）
    "泽天": "夬", "泽泽": "兑", "泽火": "革", "泽雷": "随",
    "泽风": "大过", "泽水": "困", "泽山": "咸", "泽地": "萃",
    # 上卦：火（离）
    "火天": "大有", "火泽": "睽", "火火": "离", "火雷": "噬嗑",
    "火风": "鼎", "火水": "未济", "火山": "旅", "火地": "晋",
    # 上卦：雷（震）
    "雷天": "大壮", "雷泽": "归妹", "雷火": "丰", "雷雷": "震",
    "雷风": "恒", "雷水": "解", "雷山": "小过", "雷地": "豫",
    # 上卦：风（巽）
    "风天": "小畜", "风泽": "中孚", "风火": "家人", "风雷": "益",
    "风风": "巽", "风水": "涣", "风山": "渐", "风地": "观",
    # 上卦：水（坎）
    "水天": "需", "水泽": "节", "水火": "既济", "水雷": "屯",
    "水风": "井", "水水": "坎", "水山": "蹇", "水地": "比",
    # 上卦：山（艮）
    "山天": "大畜", "山泽": "损", "山火": "贲", "山雷": "颐",
    "山风": "蛊", "山水": "蒙", "山山": "艮", "山地": "剥",
    # 上卦：地（坤）
    "地天": "泰", "地泽": "临", "地火": "明夷", "地雷": "复",
    "地风": "升", "地水": "师", "地山": "谦", "地地": "坤"
}

def get_hexagram(gua_inner,gua_outer):
    inner_nature = BAGUA_PROPS[gua_inner]["nature"]
    outer_nature = BAGUA_PROPS[gua_outer]["nature"]
    key = outer_nature + inner_nature
    hexagram_name = HEXAGRAM_MAP.get(key)
    return hexagram_name

def get_sorting_data(gua_name):
    from yijing import YI_JING_DATA
    import random
    raw_yao = YI_JING_DATA[gua_name]["爻辞"]
    # 提取前6个，切掉制器，只取正文
    texts = [t.split("：")[-1] for t in raw_yao[:6]]
    correct_order = texts.copy()
    shuffled = texts.copy()
    random.shuffle(shuffled)
    return correct_order, shuffled

def get_fake_data(gua_name):
    from yijing import get_fake_data as yijing_get_fake
    return yijing_get_fake(gua_name)
