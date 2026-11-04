"""Tiny generated development data. No production approval, real frequency or HSK claim."""

from packages.contracts import Asset, Lexeme, Sense, Frequency, Classification, Question, Token, Skill
from packages.language_packs.text import utf16_span
from content.validation import asset_checksum


# Generated development translations, not qualified human-reviewed equivalents.
_ZH_QUESTIONS = {
    "What does Xiaolin like?": ("小林喜欢什么？", ["茶", "咖啡"]),
    "When does he drink tea?": ("他什么时候喝茶？", ["早上", "晚上"]),
    "What did he buy today?": ("他今天买了什么？", ["绿茶", "牛奶"]),
    "What does Xiaowang like?": ("小王喜欢什么？", ["看书", "跑步"]),
    "Where does he go on weekends?": ("他周末去哪里？", ["图书馆", "机场"]),
    "How many books did he borrow?": ("他借了几本书？", ["两本", "三本"]),
    "What does the sister like?": ("姐姐喜欢什么？", ["音乐", "足球"]),
    "When does she listen?": ("她什么时候听音乐？", ["晚上", "早上"]),
    "What does she want today?": ("她今天想听什么？", ["一首新歌", "一本新书"]),
    "Why does the speaker like the park?": ("说话的人为什么喜欢公园？", ["那里很安静", "那里很贵"]),
    "When will they go?": ("他们什么时候去？", ["周日", "周一"]),
    "Who will join?": ("谁会一起去？", ["朋友", "老师"]),
    "What does Dad like?": ("爸爸喜欢什么？", ["做饭", "画画"]),
    "What does he make today?": ("他今天做什么？", ["面条", "米饭"]),
    "Where do they eat?": ("他们在哪里吃饭？", ["在家", "在学校"]),
    "What color does Xiaoli like?": ("小李喜欢什么颜色？", ["红色", "蓝色"]),
    "What did she choose?": ("她选了什么？", ["衣服", "鞋子"]),
    "When will she wear it?": ("她什么时候穿这件衣服？", ["明天", "昨天"]),
    "What does the brother like?": ("弟弟喜欢什么？", ["游泳", "唱歌"]),
    "When does he go?": ("他什么时候去？", ["星期六", "星期二"]),
    "Who takes him?": ("谁带他去？", ["妈妈", "爸爸"]),
    "Why do they like this shop?": ("他们为什么喜欢这家店？", ["服务很好", "没有顾客"]),
    "How busy is it today?": ("今天店里人多吗？", ["人很多", "没有人"]),
    "How long did they wait?": ("他们等了多长时间？", ["十分钟", "一个小时"]),
    "What does the teacher like?": ("老师喜欢什么？", ["花", "汽车"]),
    "Who gave the flowers?": ("谁送了花？", ["学生", "邻居"]),
    "Where are the flowers?": ("花在哪里？", ["桌子上", "床底下"]),
    "Why does the speaker like cycling to work?": ("说话的人为什么喜欢骑车上班？", ["很方便", "天气不好"]),
    "What is the weather today?": ("今天天气怎么样？", ["下雨", "晴天"]),
    "How do they travel today?": ("今天怎么去上班？", ["坐公共汽车", "骑自行车"]),
}


def load_demo() -> tuple[list[Lexeme], list[Asset]]:
    provenance = {
        "source": "original generated development examples, 2026-11-04",
        "license": "project-development-only",
        "generator_version": "demo-author-v1",
        "human_review": "not-reviewed",
        "scaffolded": "true",
    }
    entry = Lexeme(
        id="demo-like",
        language="zh-Hans",
        form="喜欢",
        alternate_forms=["喜歡"],
        pronunciations=["xǐhuan"],
        senses=[Sense(id="demo-like-sense", meaning="to like", usage_patterns=["subject-like-object"])],
        frequency=[
            Frequency(
                dataset="demo-order",
                version="1",
                rank=1,
                license="project-development-only",
                source="synthetic demonstration order; not corpus rank",
            )
        ],
        classifications=[
            Classification(
                framework="HSK",
                edition="unmapped-demo",
                level=None,
                source="no licensed HSK mapping imported",
            )
        ],
        provenance=provenance,
    )
    tea = Lexeme(
        id="demo-tea",
        language="zh-Hans",
        form="茶",
        pronunciations=["chá"],
        senses=[Sense(id="demo-tea-sense", meaning="tea", usage_patterns=["drink-tea"])],
        provenance=provenance,
    )
    # Separate families across modalities: reading never repeats a listening story.
    scenarios = [
        (
            "小林喜欢茶。他每天早上喝茶。今天他买了绿茶。",
            "What does Xiaolin like?",
            ["Tea", "Coffee"],
            "When does he drink tea?",
            ["Morning", "Night"],
            "What did he buy today?",
            ["Green tea", "Milk"],
        ),
        (
            "小王喜欢看书。周末他去图书馆。他借了两本书。",
            "What does Xiaowang like?",
            ["Reading", "Running"],
            "Where does he go on weekends?",
            ["Library", "Airport"],
            "How many books did he borrow?",
            ["Two", "Three"],
        ),
        (
            "姐姐喜欢音乐。她晚上听音乐。今天她想听一首新歌。",
            "What does the sister like?",
            ["Music", "Football"],
            "When does she listen?",
            ["Evening", "Morning"],
            "What does she want today?",
            ["A new song", "A new book"],
        ),
        (
            "我喜欢公园，因为那里很安静。我周日去公园。朋友也一起去。",
            "Why does the speaker like the park?",
            ["It is quiet", "It is expensive"],
            "When will they go?",
            ["Sunday", "Monday"],
            "Who will join?",
            ["A friend", "A teacher"],
        ),
        (
            "爸爸喜欢做饭。今天他做面条。我们在家吃晚饭。",
            "What does Dad like?",
            ["Cooking", "Drawing"],
            "What does he make today?",
            ["Noodles", "Rice"],
            "Where do they eat?",
            ["At home", "At school"],
        ),
        (
            "小李喜欢红色。她选了一件红衣服。她明天穿这件衣服。",
            "What color does Xiaoli like?",
            ["Red", "Blue"],
            "What did she choose?",
            ["Clothes", "Shoes"],
            "When will she wear it?",
            ["Tomorrow", "Yesterday"],
        ),
        (
            "弟弟喜欢游泳。星期六他去游泳池。妈妈带他去。",
            "What does the brother like?",
            ["Swimming", "Singing"],
            "When does he go?",
            ["Saturday", "Tuesday"],
            "Who takes him?",
            ["Mother", "Father"],
        ),
        (
            "我们喜欢这家店，因为服务很好。今天店里人很多。我们等了十分钟。",
            "Why do they like this shop?",
            ["Good service", "No customers"],
            "How busy is it today?",
            ["Busy", "Empty"],
            "How long did they wait?",
            ["Ten minutes", "One hour"],
        ),
        (
            "老师喜欢花。学生送她一束花。她把花放在桌子上。",
            "What does the teacher like?",
            ["Flowers", "Cars"],
            "Who gave the flowers?",
            ["Students", "Neighbors"],
            "Where are the flowers?",
            ["On the desk", "Under the bed"],
        ),
        (
            "我喜欢骑车上班，因为这样很方便。今天下雨了，所以我坐公共汽车。",
            "Why does the speaker like cycling to work?",
            ["Convenience", "Bad weather"],
            "What is the weather today?",
            ["Rainy", "Sunny"],
            "How do they travel today?",
            ["Bus", "Bicycle"],
        ),
    ]
    assets = []
    for i, row in enumerate(scenarios):
        text, p1, o1, p2, o2, p3, o3 = row
        skill = Skill.listening if i < 5 else Skill.reading
        target_start = text.index(entry.form)
        asset = Asset(
            id=f"demo-{skill.value}-{i % 5 + 1}-v2",
            version=2,
            family_id=f"demo-family-{i + 1}",
            skill=skill,
            sense_id="demo-like-sense",
            usage_pattern_id="subject-like-object",
            text=text,
            questions=[
                Question(
                    id=f"q{i}-{j}",
                    prompt=p,
                    options=o,
                    answer=0,
                    evidence=utf16_span(text, 0, len(text)),
                    tests_target=j == 0,
                    localized_versions={
                        "zh": {"prompt": _ZH_QUESTIONS[p][0], "options": _ZH_QUESTIONS[p][1]}
                    },
                )
                for j, (p, o) in enumerate([(p1, o1), (p2, o2), (p3, o3)])
            ],
            tokens=[
                Token(
                    id=f"t{i}",
                    span=utf16_span(text, target_start, target_start + len(entry.form)),
                    lexeme_ids=[entry.id],
                    sense_ids=["demo-like-sense"],
                )
            ],
            checksum="",
            status="published",
            demo=True,
            provenance={**provenance, "localization_version": "generated-zh-v1-unreviewed"},
            audio_key=None,
            estimated_seconds=120,
        )
        asset.checksum = asset_checksum(asset)
        assets.append(asset)
    for skill, text in [
        (Skill.speaking, "你喜欢做什么？"),
        (Skill.writing, "请说说你喜欢的活动，并说明原因。"),
    ]:
        asset = Asset(
            id=f"demo-{skill.value}-1",
            version=1,
            family_id=f"demo-{skill.value}-family",
            skill=skill,
            sense_id="demo-like-sense",
            usage_pattern_id="subject-like-object",
            text=text,
            checksum="",
            status="published",
            demo=True,
            provenance=provenance,
        )
        asset.checksum = asset_checksum(asset)
        assets.append(asset)
    return [entry, tea], assets
