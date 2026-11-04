"""Tiny generated development data. No production approval, real frequency or HSK claim."""

from packages.contracts import Asset, Lexeme, Sense, Frequency, Classification, Question, Token, Skill
from packages.language_packs.text import utf16_span
from content.validation import asset_checksum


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
            id=f"demo-{skill.value}-{i % 5 + 1}",
            version=1,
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
            provenance=provenance,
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
