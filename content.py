"""Built-in content for For Vivi.

The app keeps its copy local and dependency-free. Larger pools are generated from
curated phrase fragments so Vivi can see many fresh combinations without the
project becoming a giant static text dump.
"""


def _dedupe(items):
    return list(dict.fromkeys(items))


def _combine(left, right):
    return [f"{a}{b}" for a in left for b in right]


LUCKY_COLORS = _dedupe(
    [
        "草莓奶霜粉",
        "月光薰衣草",
        "蜜桃乌龙",
        "小熊奶茶棕",
        "云朵白",
        "薄荷苏打",
        "晚霞橘",
        "樱桃糖红",
        "奶油杏",
        "海盐蓝",
        "雾紫",
        "焦糖金",
        "玫瑰豆沙",
        "清晨青",
        "星星银",
        "柚子黄",
        "可乐爪爪灰",
        "棉花糖粉",
        "雨后浅绿",
        "烤布蕾黄",
        "甜栗棕",
        "花瓣珊瑚",
    ]
    + _combine(
        ["春日", "湖边", "野餐", "晨雾", "晚风", "月亮", "星星", "花园"],
        ["奶粉", "浅杏", "雾蓝", "嫩绿", "豆沙", "蜜橘", "奶白", "柔紫"],
    )
)

LUCKY_SNACKS = _dedupe(
    [
        "一口热乎乎的面包",
        "半杯珍珠奶茶",
        "草莓酸奶",
        "小蛋糕边边",
        "脆脆薯片",
        "蜂蜜柚子茶",
        "可乐同款小鱼干",
        "芝士饼干",
        "烤红薯",
        "桂花拿铁",
        "蓝莓贝果",
        "一颗软糖",
        "芋泥小丸子",
        "热巧克力",
        "桃子果冻",
        "奶油泡芙",
        "咸蛋黄酥",
        "海苔饭团",
        "芝麻汤圆",
        "香草冰淇淋",
        "一碗暖汤",
        "焦糖布丁",
    ]
    + _combine(
        ["草莓", "桃桃", "桂花", "抹茶", "芋泥", "海盐", "焦糖", "柚子", "栗子", "蜂蜜"],
        ["奶茶", "拿铁", "小蛋糕", "酸奶", "软糖", "贝果", "布丁", "暖饮"],
    )
)

DAILY_KEYWORDS = _dedupe(
    [
        "慢慢来",
        "被温柔对待",
        "好运靠近",
        "小小发光",
        "认真休息",
        "轻轻松松",
        "可乐守护",
        "今天也可爱",
        "心里有花",
        "宇宙偏心",
        "快乐补电",
        "允许摆烂",
    ]
    + _combine(
        ["春日", "湖边", "月光", "云朵", "小路", "野餐", "星星", "晚风", "草地", "花园"],
        ["补电", "散步", "留白", "冒险", "治愈", "贴贴", "发光", "好运", "慢行", "收藏"],
    )
)

DAILY_SENTENCES = _dedupe(
    [
        "今天不需要很厉害，只要好好照顾 Vivi。",
        "把难过放轻一点，把喜欢的东西放近一点。",
        "今天的好运会绕一小圈，然后停在 Vivi 身边。",
        "可乐负责巡逻，Vivi 负责被温柔抱住。",
        "世界有时候吵吵的，但这里永远小声喜欢 Vivi。",
        "今天适合慢慢完成，也适合偷偷开心。",
        "Vivi 的心情值得被认真收藏。",
        "就算只前进一点点，也算是很棒的一天。",
        "给自己一点余地，给快乐一点机会。",
        "今天的云朵已经替 Vivi 软了一下。",
    ]
    + _combine(
        [
            "如果今天风有方向，",
            "如果小路愿意等一等，",
            "如果云朵刚好路过，",
            "如果湖面闪了一下光，",
            "如果月亮今晚很温柔，",
            "如果花园角落安静亮着，",
            "如果可乐尾巴轻轻晃动，",
            "如果星星把声音放低，",
            "如果春日把阳光铺开，",
            "如果世界暂时变慢，",
        ],
        [
            "那一定是在提醒 Vivi 可以慢慢来。",
            "它会替 Vivi 留住一点小好运。",
            "请 Vivi 把自己放在最柔软的位置。",
            "今天就先少责怪自己一次。",
            "这里会把 Vivi 的心情轻轻接住。",
            "可乐会在旁边安静守着。",
            "也说明 Vivi 值得被认真偏爱。",
            "那就把烦恼先放在门口。",
            "Vivi 可以带着一点轻松往前走。",
            "今天的温柔会有回声。",
        ],
    )
)

MINI_TASKS = _dedupe(
    [
        "喝一口水，然后夸自己一句。",
        "摸摸可乐，或者想象可乐把爪爪搭过来。",
        "把肩膀放松十秒。",
        "听一首喜欢的歌，不用解释为什么喜欢。",
        "给今天拍一张不用发给任何人的照片。",
        "认真吃一口饭，别急。",
        "把一件小事写下来，让它被看见。",
        "找一个舒服的姿势待三分钟。",
        "对自己说：今天辛苦啦。",
        "把手机放下半分钟，看一眼窗外。",
        "给未来的自己留一句话。",
        "今天允许慢一点。",
        "伸个懒腰，像小猫刚睡醒。",
        "把烦恼写成一句话，然后先放旁边。",
        "给可乐想一个今日头衔。",
        "把今天的幸运色穿在身上或放在身边。",
    ]
    + _combine(
        [
            "去窗边看",
            "给自己倒",
            "把今天写成",
            "听完",
            "认真感受",
            "在心里给可乐发",
            "找一处安静角落做",
            "把待办拆成",
            "给今晚留",
            "对镜子里的 Vivi 说",
        ],
        [
            "一眼云。",
            "一杯温热的东西。",
            "一个很小的标题。",
            "一首让心变软的歌。",
            "十秒钟阳光。",
            "一条喵电波。",
            "一次深呼吸。",
            "一个不会吓人的小步骤。",
            "一点不用努力的时间。",
            "今天已经很不容易啦。",
        ],
    )
)

OUTDOOR_MOMENTS = _dedupe(
    _combine(
        ["今日散步", "今日云朵", "今日风向", "今日花园角落", "今日湖边想象", "今日阳光值"],
        [
            "适合把烦恼晾一晾。",
            "像一块软软的奶油。",
            "正在把好运吹向 Vivi。",
            "给 Vivi 留了一小片位置。",
            "闪着一点安静的光。",
            "刚好够给心情充电。",
            "可以陪 Vivi 慢慢走。",
            "偷偷写下了 Vivi 的名字。",
            "把坏心情推远了一点。",
            "适合收藏一秒钟快乐。",
        ],
    )
)

REWARDS = _dedupe(
    [
        "奶茶想象券",
        "早睡奖励券",
        "不回消息也没关系券",
        "被夸十分钟券",
        "可乐贴贴券",
        "小蛋糕优先选择券",
        "今晚少想一点券",
        "合理摆烂半小时券",
        "歌单循环券",
        "快乐补电券",
        "把烦恼暂停券",
        "今天已经很棒券",
    ]
    + _combine(
        [
            "草莓奶油",
            "湖边散步",
            "云朵观察",
            "可乐守护",
            "晚风听歌",
            "花园躲雨",
            "小路慢走",
            "月亮提醒",
            "星星贴纸",
            "野餐想象",
            "热饮续杯",
            "不内耗",
            "小蛋糕",
            "柔软被窝",
            "开心缓存",
            "早睡预备",
            "拥抱自己",
            "阳光补电",
            "秘密小纸条",
            "今日不解释",
        ],
        ["券", "奖励券", "优先券", "十分钟券"],
    )
)

BOX_HEART_MESSAGES = [
    "叮，Vivi 今日可爱值悄悄上涨。",
    "这颗按钮正在把喜欢变成小星星。",
    "可乐路过，顺手踩亮了一盏灯。",
    "今天的心动库存还很充足。",
    "Vivi 被这个小网站认真记挂着。",
    "按钮说：再点一下也可以。",
    "宇宙刚刚把温柔往 Vivi 这边挪了挪。",
]

PRAISE_SENTENCES = _dedupe(
    _combine(
        [
            "Vivi 今天愿意打开这个网站，",
            "Vivi 能把心情说出来，",
            "Vivi 就算有点累也没有放弃自己，",
            "Vivi 的小认真，",
            "Vivi 偶尔想摆烂，",
            "Vivi 今天能吃饭喝水，",
            "Vivi 对可乐温柔的时候，",
            "Vivi 把难过撑过去的样子，",
            "Vivi 愿意慢慢来，",
            "Vivi 今天存在于这里，",
            "Vivi 想出门看一眼云的时候，",
            "Vivi 把自己照顾好一点点，",
            "Vivi 认真听一首歌，",
            "Vivi 愿意给明天留一句话，",
            "Vivi 把小委屈放进花园，",
        ],
        [
            "就已经完成了今日可爱指标。",
            "是很值得被轻轻鼓掌的小事。",
            "会被这里认真记成一朵小花。",
            "比自己想象里更勇敢一点。",
            "也完全可以被允许和照顾。",
            "就是在给自己补充光。",
            "像把世界调成了柔软模式。",
            "真的很棒，不需要假装没事。",
            "说明心里还有一点亮亮的地方。",
            "值得拥有一个不被打扰的小奖励。",
        ],
    )
)

HEALING_SENTENCES = _dedupe(
    _combine(
        [
            "如果今天有一点难过，",
            "如果事情没有马上变好，",
            "如果 Vivi 暂时不想说话，",
            "如果心里有一小块委屈，",
            "如果今天能量不够，",
            "如果脑袋有点乱，",
            "如果外面的声音太大，",
            "如果 Vivi 觉得自己不够好，",
            "如果夜晚来得太快，",
            "如果今天只完成了一点点，",
            "如果风把心情吹得有点乱，",
            "如果云朵暂时遮住了光，",
        ],
        [
            "也可以先靠在这里休息一下。",
            "那就慢慢来，答案不用现在出现。",
            "可乐会安静坐在旁边陪你。",
            "请不要急着责怪自己。",
            "先把呼吸放轻，剩下的稍后再说。",
            "也仍然值得被温柔对待。",
            "就把今天调成小声模式。",
            "可以把烦恼放进花园回收站。",
            "请让自己在月亮底下松一口气。",
            "这不是退步，是需要补电。",
        ],
    )
)

BOX_CERTIFICATES = _dedupe(
    _combine(
        [
            "Vivi 今日可以合理摆烂",
            "Vivi 今日可以暂停内耗",
            "Vivi 今日可以慢慢回复世界",
            "Vivi 今日可以把难题交给明天",
            "Vivi 今日可以躲进柔软被窝",
            "Vivi 今日可以只完成最小一步",
            "Vivi 今日可以认真奖励自己",
            "Vivi 今日可以让可乐代班守护",
            "Vivi 今日可以少解释一点",
            "Vivi 今日可以把心情晾在风里",
        ],
        ["10分钟。", "20分钟。", "30分钟。", "一首歌的时间。", "今晚早点睡之前。"],
    )
)

OUTDOOR_ADVENTURES = _dedupe(
    _combine(
        ["去窗边", "在小路上", "给云朵", "把晚风", "让阳光", "去花园角落", "在湖边想象里", "给星星"],
        ["看一眼春天。", "存一秒钟勇气。", "取一个软软的名字。", "听完一句心事。", "替 Vivi 补一点电。", "留一张秘密小纸条。", "捡一枚好运贝壳。", "发送一条晚安。"],
    )
)

CLOUD_OBSERVATIONS = _combine(
    ["今天的云像", "窗外那朵云像", "Vivi 的今日云朵像", "可乐看见的云像"],
    ["奶油小岛。", "慢慢融化的棉花糖。", "一封没寄出的温柔信。", "小猫睡醒后的肚皮。", "湖面上的一盏灯。", "可以靠一下的软垫。"],
)

WALK_REASONS = _combine(
    ["散步理由：", "出门理由：", "慢走理由：", "看风理由："],
    ["让脑袋换一换空气。", "接住一点春日好运。", "替今天留一个轻盈结尾。", "让可乐的守护值加一。", "把烦恼晾到风里。", "顺便买一杯喜欢的喝的。"],
)

MILK_TEA_COUPONS = _combine(
    ["奶茶幻想券：", "甜甜补给券：", "快乐续杯券：", "小奖励券："],
    ["半糖也很甜。", "今日可以加珍珠。", "Vivi 值得拥有大杯快乐。", "喝之前先夸自己一句。", "可乐批准了这份甜。"],
)

COLA_GUARDIAN_SPELLS = _combine(
    ["可乐守护咒语：", "今日喵咒：", "猫猫结界：", "爪爪祝福："],
    ["坏心情退退退。", "Vivi 今天被温柔包围。", "小鱼干换好运。", "请世界轻一点对 Vivi。", "今日所有云都偏向 Vivi。"],
)

GOOD_LUCK_STICKERS = _combine(
    ["好运贴纸：", "星星贴纸：", "花瓣贴纸：", "月亮贴纸："],
    ["贴在心口。", "贴在今天最难的一秒。", "贴在可乐的爪爪旁边。", "贴在出门的小路上。", "贴在睡前的枕头边。"],
)

MOOD_SPECS = [
    ("happy", "😊", "开心", "#ffb86c", "mood-joy", "快乐", "把今天开心的原因记成一句小标题"),
    ("tired", "😴", "有点累", "#9fb7ff", "mood-soft", "疲惫", "喝点水，伸个懒腰"),
    ("lazy", "🫠", "想摆烂", "#d7b5ff", "mood-lazy", "摆烂", "给自己十分钟合理摆烂"),
    ("wronged", "🥺", "小委屈", "#a8d8ea", "mood-rain", "委屈", "把委屈写下来，先让它被看见"),
    ("cola", "🐱", "被可乐治愈", "#f2c078", "mood-cola", "治愈", "摸摸可乐，补一点猫猫能量"),
    ("great", "🌟", "今天很棒", "#ffd166", "mood-star", "很棒", "给自己发一张今日优秀小奖状"),
    ("praise", "🩷", "想被夸", "#ff8fab", "mood-praise", "想被夸", "写下今天值得被夸的一件小事"),
    ("miss", "💌", "有点想你", "#f6a6c1", "mood-miss", "想念", "把想念写成一句很轻的话"),
    ("quiet", "🌙", "安静模式", "#8e9aaf", "mood-night", "安静", "给自己一段不解释时间"),
    ("low", "🔋", "能量不足", "#b8c0ff", "mood-low", "低电量", "选择一件最小的事完成"),
    ("hug", "🤍", "需要抱抱", "#ffc2d1", "mood-hug", "需要抱抱", "抱抱枕头或把手放在心口"),
    ("anxious", "🫧", "有点焦虑", "#94d2bd", "mood-anxious", "焦虑", "做三次慢慢的呼吸"),
    ("angry", "😾", "小小生气", "#ff9f7a", "mood-angry", "生气", "先把火气写成一句话"),
    ("sun", "☀️", "被阳光治愈", "#ffd166", "mood-sun", "阳光", "去窗边接住十秒阳光"),
    ("walk", "🚶‍♀️", "想出去走走", "#9ad3bc", "mood-walk", "想散步", "给自己一条很短的小路"),
    ("milktea", "🧋", "想喝奶茶", "#d8a47f", "mood-milktea", "想喝奶茶", "认真挑一个今天的甜度"),
    ("brave", "🦋", "今天超勇敢", "#8ecae6", "mood-brave", "勇敢", "给勇敢的自己贴一枚星星"),
    ("emo", "🌧️", "有点emo", "#a5a6f6", "mood-emo", "emo", "把心情放进花园回收站"),
    ("light", "🪁", "心情轻飘飘", "#b7e4c7", "mood-light", "轻盈", "把快乐放大一小格"),
    ("music", "🎧", "想听歌", "#cdb4db", "mood-music", "音乐", "听一首能接住你的歌"),
    ("sleep", "🛌", "想早睡", "#a3b18a", "mood-sleep", "早睡", "把明天交给明天"),
    ("inspired", "💡", "灵感很多", "#ffe066", "mood-inspired", "灵感", "先记下一个最亮的想法"),
    ("slow", "🌿", "今天想慢一点", "#95d5b2", "mood-slow", "慢慢", "把节奏调成春日小路"),
    ("need_cola", "🐾", "需要可乐陪伴", "#f4a261", "mood-need-cola", "需要可乐", "给可乐发送今日陪伴申请"),
]


def _build_mood(key, emoji, label, color, theme, feeling, action_seed):
    replies = _dedupe(
        [
            f"收到 Vivi 的{feeling}，这里已经把它轻轻放进小宇宙。",
            f"今天的 Vivi 是{label}模式，也依然值得被温柔对待。",
            f"可乐路过看了一眼，决定把一枚爪爪章盖给 Vivi。",
            f"如果{feeling}很明显，就先别急着改变它，陪它坐一会儿。",
            f"Vivi 可以慢一点，春日小路不会催你。",
            f"这份{feeling}已经被保存，等以后回看也会觉得自己很认真。",
            f"可乐说：我在旁边，Vivi 不用一个人处理今天。",
            f"今天不用满分，Vivi 愿意出现就已经很棒。",
            f"把外面的声音调小一点，让 Vivi 的心先舒服。",
            f"这里给 Vivi 递一盏小灯，照亮刚刚好的距离。",
            f"如果需要，今天可以把可乐当作柔软靠垫。",
            f"Vivi 的{feeling}不是麻烦，是值得被听见的信号。",
        ]
    )
    mini_actions = _dedupe(
        [
            f"{action_seed}。",
            "喝一口水，然后把肩膀放松十秒。",
            "去窗边看一眼云，给今天取一个软软的名字。",
            "给可乐发送一条喵电波。",
            "把今天最难的一秒写下来，然后先放旁边。",
        ]
    )
    return {
        "emoji": emoji,
        "label": label,
        "theme": theme,
        "color": color,
        "mini_action": mini_actions[0],
        "mini_actions": mini_actions,
        "replies": replies,
    }


MOODS = {
    key: _build_mood(key, emoji, label, color, theme, feeling, action_seed)
    for key, emoji, label, color, theme, feeling, action_seed in MOOD_SPECS
}

GARDEN_TAG_SPECS = [
    ("daily", "🌿", "今日碎碎念", "tag-daily", "#8fd5c1", "今天发生了什么小小的事？"),
    ("joy", "🌼", "小开心", "tag-joy", "#ffd36e", "把那一点开心写下来吧。"),
    ("sad", "🌧️", "小委屈", "tag-sad", "#8fc7ff", "委屈可以不用讲道理，先写下来。"),
    ("praise", "🎀", "想被夸", "tag-praise", "#f59ab6", "今天哪怕很小的努力，也可以写。"),
    ("future", "✉️", "给未来的自己", "tag-future", "#b9a7ff", "写给未来 Vivi 的一句话。"),
    ("secret", "🫧", "秘密小纸条", "tag-secret", "#a7d8ff", "这里可以放一个很轻的小秘密。"),
    ("cola_watch", "🐾", "今天的可乐观察", "tag-cola", "#ffb38a", "可乐今天做了什么可爱事？"),
    ("someone", "💬", "想对某人说", "tag-someone", "#b0d6a8", "有些话可以先放在这里。"),
    ("outdoor", "🏕️", "户外小记", "tag-outdoor", "#91c788", "今天外面的风、光或小路是什么样？"),
    ("cloud", "☁️", "今天看到的云", "tag-cloud", "#9cc9ff", "那朵云像什么？"),
    ("moment", "📌", "想收藏的瞬间", "tag-moment", "#f7b267", "把值得收藏的一秒写下来。"),
    ("bravery", "🦋", "一点点勇敢", "tag-bravery", "#90dbf4", "今天勇敢的一点点是什么？"),
    ("worry_bin", "🧺", "今日烦恼回收站", "tag-worry", "#c0a4d6", "把烦恼放进回收站，不用抱着。"),
    ("tiny_luck", "🍀", "今日小确幸", "tag-luck", "#a7c957", "今天哪件小事还不错？"),
    ("goodnight", "🌙", "晚安留言", "tag-goodnight", "#9a8c98", "睡前想留下什么？"),
    ("tomorrow", "🌅", "写给明天", "tag-tomorrow", "#f6bd60", "明天的 Vivi，可以收到这句话。"),
]


def _garden_responses(label):
    return _dedupe(
        [
            f"{label}已种下，花园会替 Vivi 好好保管。",
            f"这张小纸条有风经过，会慢慢变轻。",
            f"谢谢 Vivi 把这一点交给这里。",
            f"可乐已经路过盖章：收到。",
            f"花园角落亮了一下，像在回应 Vivi。",
            f"这句话会在小路旁边慢慢发芽。",
            f"今天的 Vivi 又被认真记录了一点。",
            f"这份心情不用解释，也可以被接住。",
            f"花瓣已经把它放进柔软抽屉。",
            f"未来回看时，它会变成一盏小灯。",
        ]
    )


GARDEN_TAGS = {
    key: {
        "emoji": emoji,
        "label": label,
        "class": class_name,
        "color": color,
        "placeholder": placeholder,
        "responses": _garden_responses(label),
    }
    for key, emoji, label, class_name, color, placeholder in GARDEN_TAG_SPECS
}

COLA_STATUSES = _dedupe(
    [
        "正在晒太阳",
        "正在偷偷观察 Vivi",
        "正在踩奶",
        "正在保护这个网站",
        "正在思考小鱼干",
        "正在假装高冷",
        "正在把尾巴卷成问号",
        "正在巡逻 Vivi 的心情",
    ]
    + _combine(
        ["正在阳光里", "正在小毯子上", "正在窗边", "正在花园门口", "正在 For Vivi 小星球"],
        [
            "眯成一团",
            "偷偷检查 Vivi 今天有没有好好休息",
            "假装高冷，其实耳朵在听",
            "把小鱼干藏进宇宙角落",
            "巡逻春日小路",
            "用尾巴扫走坏心情",
            "给月亮发送喵喵报告",
            "把湖边闪光叼回来",
            "守着一盏小夜灯",
            "研究如何让 Vivi 开心一点",
            "把云朵拍成软垫",
            "等待一次合格摸摸",
            "检查花园纸条有没有发芽",
            "把星星排成爪印",
            "给今天盖猫爪印",
            "缓存温柔电量",
        ],
    )
)

COLA_DAILY_MESSAGES = _dedupe(
    [
        "可乐今天也在偷偷保护 Vivi。",
        "可乐说：今天的 Vivi 需要多一点耐心。",
        "可乐把好运踩成小爪印，留给 Vivi。",
        "可乐今天负责把坏心情挡在门外。",
        "可乐表示，Vivi 已经很棒，可以摸摸猫猫。",
        "可乐正在把温柔缓存到这个网站里。",
    ]
    + _combine(
        ["可乐今日喵语：", "可乐小声报告：", "可乐爪爪提醒：", "可乐尾巴电波："],
        [
            "Vivi 可以慢慢来。",
            "今天的云已经替 Vivi 软了一下。",
            "小鱼干和好运都在路上。",
            "坏心情请在门口排队离开。",
            "Vivi 需要休息时可以直接休息。",
            "这里会一直偏心 Vivi。",
            "春日小路已经准备好陪 Vivi 走一会儿。",
            "月亮今晚会轻轻照着 Vivi。",
            "可乐守护值正在上涨。",
            "Vivi 今天也被认真记挂着。",
            "如果累了，可乐允许你躺一下。",
            "请把自己放在柔软的位置。",
            "今天适合喝点喜欢的东西。",
            "花园里有一盏灯留给 Vivi。",
            "所有小委屈都会被猫爪拍轻一点。",
            "喵电波已发射，目标是 Vivi 的心情。",
            "湖边想象里有一张野餐毯。",
            "星星今晚会替 Vivi 站岗。",
            "窗边阳光可以免费续杯。",
            "可乐已经帮 Vivi 把世界调小声。",
        ],
    )
)

COLA_ACTION_SPECS = [
    ("pet", "🐾", "摸摸可乐", "摸摸"),
    ("feed", "🐟", "投喂小鱼干", "投喂"),
    ("brush", "🪮", "给可乐顺毛", "顺毛"),
    ("whisper", "🤫", "和可乐说悄悄话", "悄悄话"),
    ("guard", "🛡️", "让可乐守护 Vivi", "守护"),
    ("teaser", "🪄", "逗猫棒时间", "逗猫棒"),
    ("blanket", "🧺", "给可乐盖小毯子", "小毯子"),
    ("sunbathe", "☀️", "和可乐一起晒太阳", "晒太阳"),
    ("patrol", "🛰️", "可乐巡逻小宇宙", "巡逻"),
    ("signal", "📡", "可乐发送今日喵电波", "喵电波"),
]


def _cola_responses(label, seed):
    normal_endings = [
        f"{label}成功，可乐把尾巴轻轻晃成了小问号。",
        f"可乐假装不在意，但耳朵已经替它开心。",
        f"Vivi 获得一小格猫猫能量，今日可用。",
        f"可乐把这次互动记进爪爪账本。",
        f"小窝里的阳光变暖了一点点。",
        f"可乐说：这个人类今天表现不错。",
        f"坏心情被猫爪拍扁了一小块。",
        f"可乐慢慢眨眼，像在说我在这里。",
        f"这次{label}让 For Vivi 小星球亮了一下。",
        f"可乐决定给 Vivi 一个不明显的贴贴名额。",
        f"小鱼干气味经过，快乐值轻轻上涨。",
        f"可乐把柔软分给 Vivi 一半。",
        f"猫猫守护服务继续营业。",
        f"这一下被盖上了可乐爪印。",
        f"可乐用尾巴把今天的烦恼扫远一点。",
        f"Vivi 的心情被小毯子盖住了一角。",
        f"可乐听见了，也替 Vivi 心软了一下。",
        f"春日小窝里响起一声很轻的呼噜。",
        f"可乐把一枚小好运藏到 Vivi 口袋里。",
        f"这次互动让猫猫满意度加一。",
        f"可乐正在认真保护这个瞬间。",
        f"花瓣路过，给这次{label}鼓掌。",
        f"可乐把今天的世界调成柔软模式。",
        f"Vivi 被猫猫系统温柔认证。",
    ]
    rare_endings = [
        f"稀有回应！可乐把一整颗软乎乎的好运塞给 Vivi。",
        f"稀有呼噜出现，For Vivi 小星球亮了三秒。",
        f"可乐郑重宣布：今天 Vivi 享有优先被温柔对待权。",
        f"猫猫隐藏贴贴触发，坏心情暂时不得入内。",
    ]
    super_rare_endings = [
        f"超稀有喵电波！可乐宣布今天整个宇宙都偏爱 Vivi。",
        f"UR 爪爪祝福出现：Vivi 的小宇宙被猫猫完整守护。",
    ]
    responses = [{"rarity": "normal", "text": text} for text in normal_endings]
    responses += [{"rarity": "rare", "text": text} for text in rare_endings]
    responses += [{"rarity": "super_rare", "text": text} for text in super_rare_endings]
    return responses[:30]


COLA_ACTIONS = {
    key: {
        "emoji": emoji,
        "label": label,
        "responses": _cola_responses(action_word, index),
    }
    for index, (key, emoji, label, action_word) in enumerate(COLA_ACTION_SPECS)
}

RARITY_META = {
    "N": {"label": "N 普通", "class": "rarity-n"},
    "R": {"label": "R 温柔", "class": "rarity-r"},
    "SR": {"label": "SR 心动", "class": "rarity-sr"},
    "SSR": {"label": "SSR 超级好运", "class": "rarity-ssr"},
    "UR": {"label": "UR 宇宙偏爱", "class": "rarity-ur"},
    "HIDDEN": {"label": "Hidden 隐藏签", "class": "rarity-hidden"},
}


def _rarity_for_index(index):
    if index % 127 == 0:
        return "UR"
    if index % 41 == 0:
        return "SSR"
    if index % 11 == 0:
        return "SR"
    if index % 4 == 0:
        return "R"
    return "N"


def _build_hidden_fortunes():
    titles = [
        "Vivi 今日被宇宙偏爱",
        "可乐的隐藏爪爪签",
        "春日小路秘密签",
        "月亮给 Vivi 的回信",
        "湖边闪光特别签",
        "粉色奶油好运签",
        "可乐守护满格签",
        "今天所有云都偏心",
        "小星球只为 Vivi 亮",
        "花园深处的温柔签",
        "野餐毯上的隐藏奖励",
        "晚风藏好的喜欢",
        "猫猫电台特别播报",
        "不内耗魔法签",
        "Vivi 专属小奇迹",
    ]
    return [
        {
            "id": f"hidden-{index + 1:02d}",
            "title": title,
            "rarity": "HIDDEN" if index % 3 else "UR",
            "category": "隐藏签",
            "main": f"{title}出现了：今天柔软的小概率事件会悄悄站到 Vivi 这边。",
            "lucky_color": LUCKY_COLORS[(index * 5) % len(LUCKY_COLORS)],
            "lucky_number": (index * 13) % 99 + 1,
            "lucky_snack": LUCKY_SNACKS[(index * 7) % len(LUCKY_SNACKS)],
            "mini_task": MINI_TASKS[(index * 9) % len(MINI_TASKS)],
            "cola_comment": "可乐郑重盖章：这张签需要轻轻收好。",
            "closing": "隐藏好运已生效，Vivi 今天可以更相信自己一点。",
        }
        for index, title in enumerate(titles)
    ]


def _build_fortunes():
    categories = [
        "恋爱运",
        "心情运",
        "学习/工作运",
        "可乐运",
        "睡眠运",
        "好运提醒",
        "被夸夸",
        "小摆烂许可",
        "户外好运",
        "今日小冒险",
        "温柔提醒",
        "宇宙偏心",
    ]
    title_bits = _dedupe(
        _combine(
            ["小星星", "春日", "可乐", "月亮", "花园", "湖边", "晚风", "云朵", "奶油", "小路"],
            ["靠近", "补电", "守护", "回信", "发光", "闪一下", "送信", "变软", "好运", "慢慢亮"],
        )
    )
    main_sentences = _dedupe(
        _combine(
            [
                "今天的 Vivi",
                "今天的小路",
                "今天的云",
                "今天的可乐",
                "今天的月亮",
                "今天的花园",
                "今天的好运",
                "今天的晚风",
                "今天的湖边想象",
                "今天的宇宙",
            ],
            [
                "不需要证明什么，也会被认真喜欢。",
                "会把答案放慢，让 Vivi 慢慢看见。",
                "正在把坏心情吹远一点。",
                "已经把守护结界铺好。",
                "会替 Vivi 留一盏小灯。",
                "把小委屈接住，不让它掉到地上。",
                "绕一小圈，然后停在 Vivi 身边。",
                "适合把喜欢的东西放近一点。",
                "会闪出一秒钟安静的快乐。",
                "正在不讲道理地偏心 Vivi。",
            ],
        )
    )
    cola_comments = _dedupe(
        _combine(
            ["可乐点评：", "可乐小声说：", "可乐盖章：", "猫猫电台播报："],
            [
                "这张签有一点猫爪香。",
                "Vivi 今天可以不用太逞强。",
                "摸猫三秒，烦恼暂停。",
                "今天所有温柔优先给 Vivi。",
                "这份好运不许逃跑。",
                "小鱼干会把快乐引过来。",
            ],
        )
    )
    closings = [
        "今天也请轻轻对待自己。",
        "好运会认路，它知道 Vivi 在哪里。",
        "把这张签放进口袋，走路会轻一点。",
        "愿今天有一点点刚刚好的甜。",
        "辛苦的部分先放下，Vivi 值得休息。",
        "可乐盖章：有效。",
        "春日小路已经替 Vivi 留了位置。",
        "今晚的月亮会把声音放低。",
    ]

    cards = _build_hidden_fortunes()
    for index in range(252):
        cards.append(
            {
                "id": f"fortune-{index + 1:03d}",
                "title": title_bits[index % len(title_bits)],
                "rarity": _rarity_for_index(index + 1),
                "category": categories[index % len(categories)],
                "main": main_sentences[(index * 7) % len(main_sentences)],
                "lucky_color": LUCKY_COLORS[(index * 3) % len(LUCKY_COLORS)],
                "lucky_number": (index * 7) % 99 + 1,
                "lucky_snack": LUCKY_SNACKS[(index * 5) % len(LUCKY_SNACKS)],
                "mini_task": MINI_TASKS[(index * 11) % len(MINI_TASKS)],
                "cola_comment": cola_comments[index % len(cola_comments)],
                "closing": closings[index % len(closings)],
            }
        )
    return cards


FORTUNE_CARDS = _build_fortunes()
