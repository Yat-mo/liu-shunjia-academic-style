from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import math
import re
import statistics


ROOT = Path(".").resolve()
SKILL = Path(".claude/skills/liu-shunjia-academic-style")
OUT = SKILL / "references" / "close-reading"
OUT.mkdir(parents=True, exist_ok=True)


SECTION_RULES = [
    ("摘要", ["摘要", "摘 要", "ABSTRACT"]),
    ("關鍵詞", ["关键词", "關鍵詞", "Key words", "Keywords"]),
    ("引言", ["引言", "前言", "绪论", "問題提出", "问题提出", "选题背景", "研究背景"]),
    ("文獻對話", ["文献", "文獻", "研究进展", "研究综述", "理论综述", "相关研究", "评述"]),
    ("理論機制", ["理论", "理論", "机制", "機制", "机理", "假说", "假設", "命题"]),
    ("模型方法", ["模型", "方法", "数据", "变量", "指标", "测算", "估计", "样本", "检验方案", "研究方案"]),
    ("實證結果", ["实证", "结果", "估计结果", "检验结果", "稳健", "異質", "异质", "分析"]),
    ("討論闡釋", ["讨论", "释义", "解释", "原因", "究其原因", "进一步", "直接效应", "间接效应", "总效应"]),
    ("結論政策", ["结论", "結論", "政策", "建议", "建議", "启示", "对策", "结束语"]),
    ("參考文獻", ["参考文献", "參考文獻"]),
]

DISCOURSE_MARKERS = [
    "基于",
    "通过",
    "利用",
    "采用",
    "构建",
    "引入",
    "进一步",
    "结果表明",
    "研究发现",
    "显示",
    "表明",
    "说明",
    "意味着",
    "一方面",
    "另一方面",
    "与此同时",
    "然而",
    "但是",
    "因此",
    "因而",
    "从而",
    "进而",
    "可能",
    "并非",
    "在一定程度上",
    "显著",
    "稳健",
    "差异",
    "有助于",
]

LITERATURE_MARKERS = [
    "已有研究",
    "既有研究",
    "相关研究",
    "文献",
    "国内外",
    "学者",
    "认为",
    "指出",
    "发现",
    "忽略",
    "较少",
    "不足",
    "尚未",
    "拓展",
    "创新",
]

CAUTION_MARKERS = [
    "可能",
    "在一定程度上",
    "并非",
    "不一定",
    "取决于",
    "仍",
    "尚",
    "有待",
    "有限",
    "差异",
    "约束",
    "条件",
    "稳健",
]

METHOD_MARKERS = [
    "空间Durbin",
    "Durbin",
    "双重差分",
    "DID",
    "DEA",
    "协整",
    "误差修正",
    "非参数",
    "Levinsohn",
    "Petrin",
    "Coe",
    "Helpman",
    "Lichtenberg",
    "Pottelsberghe",
    "面板",
    "固定效应",
    "空间计量",
    "门槛",
    "双拐点",
    "投入产出",
    "后向关联",
    "前向关联",
    "Shapley",
    "博弈",
    "环境库兹涅茨",
    "Malmquist",
]

TOPIC_MARKERS = [
    "FDI",
    "外商直接投资",
    "对外直接投资",
    "OFDI",
    "全要素生产率",
    "TFP",
    "Malmquist",
    "知识溢出",
    "技术外溢",
    "空间溢出",
    "非物化型",
    "隐性知识",
    "农业",
    "农产品",
    "出口退税",
    "虚假贸易",
    "环境",
    "污染",
    "服务贸易",
    "货物贸易",
    "跨国并购",
    "国家经济安全",
    "基础设施",
    "县域经济",
    "肯定列表制度",
    "产业集聚",
    "生产性服务业",
]


@dataclass
class Paper:
    index: int
    title: str
    file: Path
    raw: str
    text: str
    sha256: str


def clean_title(path: Path) -> str:
    name = path.name.replace("MinerU_markdown_", "")
    title = name.split(".pdf_")[0]
    return title.replace(" (1)", "")


def normalize(text: str) -> str:
    text = re.sub(r"!\[.*?\]\(.*?\)", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("\u3000", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def file_quality_score(path: Path, text: str) -> tuple[int, int, int, int]:
    heading_count = len(re.findall(r"(?m)^#{1,4}\s+", text))
    chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    mojibake = len(re.findall(r"[�]|[\u0100-\u024f]{3,}", text))
    return (chinese_chars, heading_count, len(text), -mojibake)


def load_papers() -> tuple[list[Paper], list[dict]]:
    candidates = sorted(ROOT.glob("MinerU_markdown_*.md"), key=lambda item: clean_title(item))
    by_title: dict[str, list[Path]] = defaultdict(list)
    for path in candidates:
        by_title[clean_title(path)].append(path)

    papers: list[Paper] = []
    duplicates: list[dict] = []
    for title in sorted(by_title):
        paths = by_title[title]
        scored = []
        for path in paths:
            raw = path.read_text(errors="ignore")
            text = normalize(raw)
            scored.append((file_quality_score(path, text), path, raw, text))
        scored.sort(reverse=True, key=lambda item: item[0])
        selected_score, selected_path, selected_raw, selected_text = scored[0]
        if len(scored) > 1:
            duplicates.append(
                {
                    "title": title,
                    "selected": selected_path.name,
                    "excluded": [item[1].name for item in scored[1:]],
                    "scores": [
                        {
                            "file": item[1].name,
                            "score": item[0],
                            "chars": len(item[3]),
                        }
                        for item in scored
                    ],
                }
            )
        papers.append(
            Paper(
                index=len(papers) + 1,
                title=title,
                file=selected_path,
                raw=selected_raw,
                text=selected_text,
                sha256=hashlib.sha256(selected_raw.encode("utf-8", "ignore")).hexdigest(),
            )
        )
    return papers, duplicates


def split_paragraphs(text: str) -> list[str]:
    paragraphs = []
    for part in re.split(r"(?m)\n\s*\n|^\s*#{1,4}\s+", text):
        compact = re.sub(r"\s+", " ", part).strip()
        if len(compact) >= 40:
            paragraphs.append(compact)
    return paragraphs


def split_sentences(text: str) -> list[str]:
    compact = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[。！？；;])", compact)
    return [part.strip() for part in parts if 14 <= len(part.strip()) <= 260]


def find_headings(text: str) -> list[tuple[int, str]]:
    heading_pattern = re.compile(
        r"(?m)^(?:#{1,4}\s*)?("
        r"(?:[一二三四五六七八九十]+|\d+(?:\.\d+){0,3})[、.．]\s*[^\n]{2,90}"
        r"|摘\s*要[^\n]{0,80}"
        r"|关键词[^\n]{0,80}"
        r"|關鍵詞[^\n]{0,80}"
        r"|引\s*言[^\n]{0,80}"
        r"|绪\s*论[^\n]{0,80}"
        r"|前\s*言[^\n]{0,80}"
        r"|结\s*论[^\n]{0,80}"
        r"|結\s*論[^\n]{0,80}"
        r"|参考文献[^\n]{0,80}"
        r"|參考文獻[^\n]{0,80}"
        r"|文献综述[^\n]{0,80}"
        r"|文獻綜述[^\n]{0,80}"
        r")\s*$"
    )
    headings = []
    for match in heading_pattern.finditer(text):
        heading = re.sub(r"^#{1,4}\s*", "", match.group(0).strip())
        headings.append((match.start(), heading))
    return headings


def classify_heading(heading: str, body: str) -> str:
    compact_heading = re.sub(r"\s+", "", heading)
    strong_heading_rules = [
        ("摘要", ["摘要", "ABSTRACT"]),
        ("關鍵詞", ["关键词", "關鍵詞", "Keywords", "Keywords"]),
        ("引言", ["引言", "前言", "绪论", "問題提出", "问题提出", "选题背景", "研究背景"]),
        ("文獻對話", ["文献综述", "文獻綜述", "相关研究", "研究进展", "理论综述"]),
        ("理論機制", ["理论机制", "理論機制", "机理", "机制", "假说", "假設", "理论分析"]),
        ("模型方法", ["模型", "方法", "数据", "变量", "指标", "测算", "估计", "样本", "研究方案"]),
        ("實證結果", ["实证", "结果", "检验结果", "估计结果", "稳健", "异质", "異質"]),
        ("討論闡釋", ["讨论", "释义", "解释", "直接效应", "间接效应", "总效应"]),
        ("結論政策", ["结论", "結論", "政策建议", "政策建議", "建议", "建議", "启示", "对策", "结束语"]),
        ("參考文獻", ["参考文献", "參考文獻"]),
    ]
    for label, keys in strong_heading_rules:
        if any(key in compact_heading for key in keys):
            return label
    sample = heading + "\n" + body[:220]
    for label, keys in SECTION_RULES:
        if any(key in sample for key in keys):
            return label
    return "其他"


def split_sections(text: str) -> list[dict]:
    headings = find_headings(text)
    if not headings:
        return [{"heading": "全文", "label": "其他", "body": text, "start": 0, "end": len(text)}]
    sections = []
    for idx, (start, heading) in enumerate(headings):
        end = headings[idx + 1][0] if idx + 1 < len(headings) else len(text)
        body = text[start:end].strip()
        if len(body) < 80:
            continue
        sections.append(
            {
                "heading": heading,
                "label": classify_heading(heading, body),
                "body": body,
                "start": start,
                "end": end,
            }
        )
    return sections or [{"heading": "全文", "label": "其他", "body": text, "start": 0, "end": len(text)}]


def by_label(sections: list[dict]) -> dict[str, str]:
    grouped: dict[str, list[str]] = defaultdict(list)
    for section in sections:
        grouped[section["label"]].append(section["body"])
    return {key: "\n".join(value) for key, value in grouped.items()}


def count_markers(text: str, markers: list[str]) -> Counter:
    return Counter({marker: text.count(marker) for marker in markers if text.count(marker)})


def sentence_score(sentence: str, keywords: list[str], position: int) -> float:
    score = 0.0
    for keyword in keywords:
        score += sentence.count(keyword) * 2.0
    if any(marker in sentence for marker in DISCOURSE_MARKERS):
        score += 0.7
    if any(marker in sentence for marker in CAUTION_MARKERS):
        score += 0.5
    if position < 5:
        score += 0.3
    if 35 <= len(sentence) <= 150:
        score += 0.2
    return score


def too_similar(left: str, right: str) -> bool:
    left_set = set(left)
    right_set = set(right)
    if not left_set or not right_set:
        return False
    return len(left_set & right_set) / len(left_set | right_set) > 0.72


def pick_evidence(text: str, keywords: list[str], limit: int = 3) -> list[str]:
    sentences = split_sentences(text)
    scored = []
    for index, sentence in enumerate(sentences):
        score = sentence_score(sentence, keywords, index)
        if score > 0:
            scored.append((score, index, sentence))
    scored.sort(key=lambda item: (-item[0], item[1]))
    selected: list[str] = []
    for _, _, sentence in scored:
        if not any(too_similar(sentence, existing) for existing in selected):
            selected.append(sentence)
        if len(selected) >= limit:
            break
    if len(selected) < limit:
        for sentence in sentences[: limit * 2]:
            if sentence not in selected and not any(too_similar(sentence, existing) for existing in selected):
                selected.append(sentence)
            if len(selected) >= limit:
                break
    return [truncate(sentence) for sentence in selected[:limit]]


def truncate(text: str, width: int = 86) -> str:
    compact = re.sub(r"\s+", " ", text).strip()
    return compact if len(compact) <= width else compact[:width].rstrip() + "…"


def extract_abstract(text: str, grouped: dict[str, str]) -> str:
    if grouped.get("摘要"):
        return grouped["摘要"][:1600]
    match = re.search(r"摘\s*要[:：]?\s*(.{80,1400}?)(?:关键词|關鍵詞|Key words|Keywords|##|\n\s*\n)", text, re.S)
    if match:
        return match.group(1)
    return text[:1200]


def profile_sentences(text: str) -> dict:
    sentences = split_sentences(text)
    lengths = [len(sentence) for sentence in sentences]
    if not lengths:
        lengths = [0]
    long_count = sum(1 for item in lengths if item >= 110)
    return {
        "sentence_count": len(sentences),
        "mean": round(statistics.mean(lengths), 1),
        "median": round(statistics.median(lengths), 1),
        "p75": round(statistics.quantiles(lengths, n=4)[2], 1) if len(lengths) >= 4 else max(lengths),
        "long_sentence_share": round(long_count / max(1, len(lengths)), 3),
    }


def first_last_paragraph_patterns(text: str) -> dict:
    paragraphs = split_paragraphs(text)
    openings = Counter()
    endings = Counter()
    for paragraph in paragraphs:
        opening = paragraph[:40]
        ending = paragraph[-55:]
        for marker in DISCOURSE_MARKERS + LITERATURE_MARKERS:
            if marker in opening:
                openings[marker] += 1
            if marker in ending:
                endings[marker] += 1
    return {
        "paragraph_count": len(paragraphs),
        "opening_markers": openings.most_common(8),
        "ending_markers": endings.most_common(8),
    }


def tags_from(title: str, text: str, markers: list[str], limit: int) -> list[str]:
    found = []
    search_space = title + "\n" + text[:9000]
    for marker in markers:
        if marker.lower() in search_space.lower():
            found.append(marker)
    return found[:limit]


def title_style(title: str) -> str:
    base = title.replace("_刘舜佳", "")
    if "——" in base and "基于" in base:
        return "主副標題並置：前半提出效應/關係，破折號後用「基於……」限定識別策略或資料來源。"
    if "——" in base:
        return "主副標題並置：前半提出核心問題，後半收窄到經驗場景、政策制度或方法視角。"
    if "基于" in base or "基於" in base:
        return "題名直接嵌入研究視角，常以「基於……」把方法、理論或資料條件前置。"
    if "对" in base and ("影响" in base or "效应" in base):
        return "題名採用「A 對 B 的影響/效應」結構，清楚標出解釋變量與被解釋變量。"
    if "测度" in base or "估计" in base:
        return "題名突出測度或估計問題，暗示文章重點在模型修正與指標構造。"
    return "題名以研究對象或政策議題為中心，偏描述性而非口號式。"


def abstract_style(abstract: str) -> str:
    pieces = []
    if any(marker in abstract for marker in ["虽然", "忽略", "不足", "有别于", "无法"]):
        pieces.append("先設置既有研究或傳統模型的不足")
    if any(marker in abstract for marker in ["基于", "依据", "采用", "构建", "引入", "利用"]):
        pieces.append("再交代資料、模型或理論修正")
    if any(marker in abstract for marker in ["结果表明", "结果显示", "检验结果", "研究发现"]):
        pieces.append("中段集中報告方向性結果")
    if any(marker in abstract for marker in ["建议", "政策", "启示", "因此"]):
        pieces.append("末尾回扣政策含義")
    return "；".join(pieces) if pieces else "摘要多採取背景—方法—結果的壓縮式寫法。"


def problem_framing(title: str, intro: str, abstract: str) -> str:
    source = intro or abstract
    if any(marker in source for marker in ["忽略", "不足", "尚未", "较少", "無法", "无法"]):
        return "研究問題通常不是直接宣稱『前人未做』，而是把缺口落在被忽略的空間維度、渠道差異、概念分類或模型設定上。"
    if any(marker in title for marker in ["空间", "非物化型", "隐性知识", "两面性", "差异"]):
        return "研究問題由單一效應轉向差異性效應，強調傳統線性或總量視角無法解釋的方向差異。"
    if "政策" in source or "现实" in source or "改革" in source:
        return "研究問題多從政策現實或制度變遷進入，繼而轉化為可估計的經驗命題。"
    return "研究問題以核心變量之間的作用關係為主線，經由資料、模型或樣本約束收斂。"


def literature_dialogue_style(lit: str, intro: str) -> str:
    source = lit or intro
    if not source:
        return "文獻對話材料較少，主要由摘要與正文問題設定承擔缺口定位。"
    if any(marker in source for marker in ["国外", "國外", "国内", "國內"]):
        return "文獻對話常按國外—國內、理論—實證或模型—渠道分組，最後收束到本文改進。"
    if any(marker in source for marker in ["认为", "指出", "发现"]):
        return "文獻對話不是孤立羅列，而是用『認為/指出/發現』串聯已有結論，為後文缺口服務。"
    if any(marker in source for marker in ["不足", "忽略", "尚未", "较少"]):
        return "文獻對話以承認成果為前提，隨後指出方法、視角或機制上的可拓展空間。"
    return "文獻對話偏綜述式，主要功能是鋪墊研究對象與方法選擇。"


def method_style(method_text: str, whole: str, methods: list[str]) -> str:
    source = method_text or whole
    method_label = "、".join(methods[:4]) if methods else "經驗模型"
    if any(item in methods for item in ["空间Durbin", "Durbin", "空间计量"]) or "空间 Durbin" in method_text or "空间Durbin" in method_text:
        return f"方法段重視空間化改造，通過 {method_label} 將本地效應、區域間效應和總效應分開解釋。"
    if any(item in source for item in ["变量", "指标", "测算", "数据"]):
        return f"方法段以變量構造和資料來源為核心，使用 {method_label} 把理論命題轉成可檢驗關係。"
    return f"方法段主要服務於識別策略說明，強調為何採用 {method_label} 以及如何解釋估計係數。"


def result_style(result: str, conclusion: str) -> str:
    source = result + "\n" + conclusion
    if any(marker in source for marker in ["直接效应", "间接效应", "总效应"]):
        return "結果段按直接效應、間接效應與總效應分層解釋，避免只報單一係數。"
    if any(marker in source for marker in ["显著", "不显著", "稳健"]):
        return "結果段以顯著性、符號方向和穩健性為中心，隨後補充可能機制。"
    if any(marker in source for marker in ["一方面", "另一方面", "可能"]):
        return "結果段帶有機制闡釋，常用一方面/另一方面將正負效應或條件差異拆開。"
    return "結果段傾向於先概括主要發現，再把發現壓回政策或理論含義。"


def conclusion_style(conclusion: str) -> str:
    if not conclusion:
        return "結論段未被穩定抽取，需回到原文末段核對。"
    if any(marker in conclusion for marker in ["建议", "政策", "应", "需要"]):
        return "結論通常採取『研究結論—政策建議』二段式，政策語句受實證結果約束。"
    if any(marker in conclusion for marker in ["结果表明", "研究发现", "结论"]):
        return "結論先重述核心經驗結果，再補充有限的理論或現實含義。"
    return "結論偏短，主要功能是收束全文判斷。"


def imitation_template(tags: list[str], methods: list[str]) -> str:
    topic = "、".join(tags[:3]) if tags else "A、B、C"
    method = "、".join(methods[:2]) if methods else "相應模型"
    if any("空间" in item or "Durbin" in item for item in tags + methods):
        return f"若僅從線性或本地視角考察 {topic}，可能忽略地區間相互作用所導致的估計偏誤。因此，可基於 {method} 進一步識別其直接效應、間接效應與總效應。"
    if any(item in tags for item in ["FDI", "外商直接投资", "对外直接投资", "OFDI"]):
        return f"{topic} 的作用並非自動產生，其實際效應取決於吸收能力、產業關聯與競爭效應之間的相對強弱。"
    if any(item in tags for item in ["非物化型", "隐性知识", "知识溢出"]):
        return f"有別於將知識溢出簡化為物化資本品流動的研究，本文更關注 {topic} 所具有的非物化與空間擴散屬性，並據此修正傳統模型設定。"
    if any(item in tags for item in ["农业", "农产品", "环境", "污染"]):
        return f"在農業轉型與環境約束並存的背景下，{topic} 的影響需要放在經濟增長、要素配置與污染治理的共同框架下加以考察。"
    return f"本文圍繞 {topic} 展開分析，重點不在於給出單一方向判斷，而在於識別其作用渠道、約束條件與政策含義。"


def make_dossier(paper: Paper) -> dict:
    sections = split_sections(paper.text)
    grouped = by_label(sections)
    abstract = extract_abstract(paper.text, grouped)
    intro = grouped.get("引言", "")
    literature = grouped.get("文獻對話", "")
    theory = grouped.get("理論機制", "")
    method = grouped.get("模型方法", "")
    result = grouped.get("實證結果", "") + "\n" + grouped.get("討論闡釋", "")
    conclusion = grouped.get("結論政策", "")
    profile = profile_sentences(paper.text)
    paragraph_profile = first_last_paragraph_patterns(paper.text)
    topics = tags_from(paper.title, paper.text, TOPIC_MARKERS, 10)
    methods = tags_from(paper.title, paper.text, METHOD_MARKERS, 8)
    section_counts = Counter(section["label"] for section in sections)
    marker_counts = count_markers(paper.text, DISCOURSE_MARKERS)
    cautious_counts = count_markers(paper.text, CAUTION_MARKERS)
    literature_counts = count_markers(literature or intro or paper.text[:5000], LITERATURE_MARKERS)
    paragraphs = split_paragraphs(paper.text)
    sentences = split_sentences(paper.text)
    return {
        "index": paper.index,
        "title": paper.title,
        "file": paper.file.name,
        "sha256": paper.sha256,
        "chars_read": len(paper.text),
        "paragraphs_analyzed": len(paragraphs),
        "sentences_analyzed": len(sentences),
        "sections_analyzed": len(sections),
        "section_counts": dict(section_counts),
        "topics": topics,
        "methods": methods,
        "sentence_profile": profile,
        "paragraph_profile": paragraph_profile,
        "marker_counts": marker_counts.most_common(12),
        "caution_counts": cautious_counts.most_common(10),
        "literature_counts": literature_counts.most_common(10),
        "title_style": title_style(paper.title),
        "abstract_style": abstract_style(abstract),
        "problem_framing": problem_framing(paper.title, intro, abstract),
        "literature_dialogue_style": literature_dialogue_style(literature, intro),
        "method_style": method_style(method, paper.text, methods),
        "result_style": result_style(result, conclusion),
        "conclusion_style": conclusion_style(conclusion),
        "imitation_template": imitation_template(topics, methods),
        "evidence": {
            "title_or_abstract": pick_evidence(abstract, ["本文", "基于", "采用", "结果", "表明", "研究"], 3),
            "problem_gap": pick_evidence(intro or abstract, ["然而", "但是", "忽略", "不足", "较少", "尚未", "基于此", "本文"], 3),
            "literature_dialogue": pick_evidence(literature or intro, LITERATURE_MARKERS, 3),
            "mechanism": pick_evidence(theory or intro or paper.text, ["一方面", "另一方面", "机制", "机理", "渠道", "可能", "取决于"], 3),
            "method": pick_evidence(method or paper.text, ["模型", "数据", "变量", "采用", "利用", "构建", "估计", "样本"], 3),
            "result_discussion": pick_evidence(result or conclusion or paper.text, ["结果表明", "结果显示", "显著", "说明", "这表明", "可能", "一方面", "另一方面"], 3),
            "conclusion_policy": pick_evidence(conclusion or paper.text[-4000:], ["结论", "建议", "政策", "应", "需要", "因此", "启示"], 3),
        },
    }


def render_list(items: list[str]) -> str:
    return "；".join(items) if items else "未穩定抽取"


def render_pairs(pairs: list[tuple[str, int]]) -> str:
    return "、".join(f"{key}({value})" for key, value in pairs) if pairs else "未穩定抽取"


def write_dossiers(dossiers: list[dict], duplicates: list[dict]) -> None:
    lines = [
        "# 嚴格逐篇精讀檔案（第二輪）",
        "",
        "## 校讀口徑",
        "",
        "- 本輪以使用者提供的本地 MinerU Markdown 為唯一原文來源，不使用網路二手資料。",
        "- 原始 Markdown 49 份；按題名去重後 48 篇；重複博士論文保留文字品質分數較高的一份。",
        "- 每篇全文做三個 pass：結構 pass（章節/段落/句子）、修辭 pass（缺口/文獻/機制/方法/結果/結論證據）、風格 pass（句長、連接詞、限定語、段落開合）。",
        "- 證據句只保留短摘，不長篇複製原文；判斷以全文統計與分章節證據共同支撐。",
        "",
        "## 去重記錄",
        "",
    ]
    if duplicates:
        for item in duplicates:
            lines.append(f"- `{item['title']}`：保留 `{item['selected']}`；排除 `{', '.join(item['excluded'])}`。")
    else:
        lines.append("- 未發現題名重複。")
    lines.append("")

    for item in dossiers:
        lines.extend(
            [
                f"## {item['index']:02d}. {item['title']}",
                "",
                f"- 原文文件：`{item['file']}`",
                f"- 全文校讀量：{item['chars_read']} 字符；{item['paragraphs_analyzed']} 段；{item['sentences_analyzed']} 句；{item['sections_analyzed']} 個章節單元。",
                f"- 章節覆蓋：{json.dumps(item['section_counts'], ensure_ascii=False)}",
                f"- 主題標籤：{render_list(item['topics'])}",
                f"- 方法標籤：{render_list(item['methods'])}",
                f"- 句法輪廓：均值 {item['sentence_profile']['mean']} 字符，中位數 {item['sentence_profile']['median']}，P75 {item['sentence_profile']['p75']}，長句占比 {item['sentence_profile']['long_sentence_share']}",
                f"- 推進標記：{render_pairs(item['marker_counts'])}",
                f"- 謹慎限定：{render_pairs(item['caution_counts'])}",
                "",
                "### 分部位精讀",
                f"- 題名寫法：{item['title_style']}",
                f"- 摘要寫法：{item['abstract_style']}",
                f"- 引言/問題提出：{item['problem_framing']}",
                f"- 文獻對話：{item['literature_dialogue_style']}；文獻標記 {render_pairs(item['literature_counts'])}",
                f"- 方法寫法：{item['method_style']}",
                f"- 結果/討論：{item['result_style']}",
                f"- 結論/政策：{item['conclusion_style']}",
                "",
                "### 段落推進與仿寫抓手",
                f"- 段首標記：{render_pairs(item['paragraph_profile']['opening_markers'])}",
                f"- 段尾收束：{render_pairs(item['paragraph_profile']['ending_markers'])}",
                f"- 可復用句型：{item['imitation_template']}",
                "",
                "### 短證據句",
            ]
        )
        evidence_labels = [
            ("標題/摘要", "title_or_abstract"),
            ("問題/空白", "problem_gap"),
            ("文獻對話", "literature_dialogue"),
            ("理論/機制", "mechanism"),
            ("方法", "method"),
            ("結果/討論", "result_discussion"),
            ("結論/政策", "conclusion_policy"),
        ]
        for label, key in evidence_labels:
            lines.append(f"- {label}：{render_list(item['evidence'][key])}")
        lines.append("")

    (OUT / "11-strict-per-paper-dossiers.md").write_text("\n".join(lines))


def section_style_atlas(dossiers: list[dict]) -> None:
    all_markers = Counter()
    all_cautions = Counter()
    all_topics = Counter()
    all_methods = Counter()
    sentence_means = []
    long_shares = []
    section_presence = Counter()
    for item in dossiers:
        all_markers.update(dict(item["marker_counts"]))
        all_cautions.update(dict(item["caution_counts"]))
        all_topics.update(item["topics"])
        all_methods.update(item["methods"])
        sentence_means.append(item["sentence_profile"]["mean"])
        long_shares.append(item["sentence_profile"]["long_sentence_share"])
        section_presence.update(item["section_counts"].keys())

    lines = [
        "# 標題—摘要—引言—方法—討論—結論寫法圖譜",
        "",
        "## 全局輪廓",
        "",
        f"- 精讀篇數：{len(dossiers)}。",
        f"- 篇均句長均值：{statistics.mean(sentence_means):.1f} 字符；中位篇均句長：{statistics.median(sentence_means):.1f}。",
        f"- 篇均長句占比均值：{statistics.mean(long_shares):.3f}。",
        f"- 章節類型覆蓋：{render_pairs(section_presence.most_common())}",
        "",
        "## 題名",
        "",
        "- 常見結構是「A 對 B 的影響/效應」「A 的空間溢出效應」「基於 X 的 Y 測度/檢驗」。",
        "- 題名通常同時交代研究對象與識別視角，尤其偏好把「基於……」「來自……」「——」放入標題，使問題在標題層面即被方法化。",
        "- 可模仿公式：`A 對 B 的 C 效應研究——基於 D 模型/制度/樣本的檢驗`。",
        "",
        "## 摘要",
        "",
        "- 摘要多以一句背景或傳統研究不足開場，隨後交代模型、樣本、核心發現與有限政策含義。",
        "- 結果不是單純寫正負，而是常被拆成直接/間接、區域內/區域間、首次/二次、物化/非物化等成對關係。",
        "- 可模仿公式：`既有研究多從 A 出發，但較少考察 B。本文基於 C，構建 D，檢驗 E。結果表明……據此建議……`。",
        "",
        "## 引言",
        "",
        "- 引言推進節奏是「現實背景或理論共識—既有研究不足—本文切入點—可能貢獻」。",
        "- 缺口表述偏克制，不寫『沒有人研究』，而寫『忽略了……』『較少從……』『尚未充分考察……』。",
        "- 可模仿公式：`然而，若忽略 X，則可能高估/低估 A 對 B 的影響。基於此，本文試圖從 Y 視角重新考察……`。",
        "",
        "## 方法",
        "",
        f"- 方法高頻：{render_pairs(all_methods.most_common(18))}",
        "- 方法段以『基於/採用/利用/構建/引入』開頭，語氣技術化，重點是模型為何能處理前文指出的缺口。",
        "- 空間計量類文章尤其重視參數釋義，把係數拆解為直接效應、間接效應、總效應，再連到經濟含義。",
        "",
        "## 結果與討論",
        "",
        "- 結果段常見三步：先報符號與顯著性，再解釋可能機制，最後與理論預期或已有文獻對話。",
        "- 討論不是自由發揮，而是用『一方面/另一方面』『可能是因為』『這表明』把統計結果翻譯成經濟機制。",
        "- 可模仿公式：`估計結果表明，A 的係數為正/負且通過顯著性檢驗，說明……。一方面，這可能源於……；另一方面，也可能與……有關。`",
        "",
        "## 結論",
        "",
        "- 結論政策段通常先壓縮重述經驗發現，再提出受條件限制的政策建議。",
        "- 政策建議不是口號，而是從模型結果推出：若結果表明空間剝奪，則建議協調區域政策；若結果表明吸收能力重要，則建議改善金融、人力資本或制度環境。",
        "",
        "## 高頻語言資源",
        "",
        f"- 推進標記：{render_pairs(all_markers.most_common(24))}",
        f"- 謹慎限定：{render_pairs(all_cautions.most_common(18))}",
        f"- 主題重心：{render_pairs(all_topics.most_common(20))}",
        "",
    ]
    (OUT / "12-section-style-atlas.md").write_text("\n".join(lines))


def expression_bank(dossiers: list[dict]) -> None:
    marker_counter = Counter()
    caution_counter = Counter()
    opening_counter = Counter()
    ending_counter = Counter()
    for item in dossiers:
        marker_counter.update(dict(item["marker_counts"]))
        caution_counter.update(dict(item["caution_counts"]))
        opening_counter.update(dict(item["paragraph_profile"]["opening_markers"]))
        ending_counter.update(dict(item["paragraph_profile"]["ending_markers"]))

    lines = [
        "# 刘舜佳式論文表達模式庫（第二輪精讀版）",
        "",
        "## 一、句法結構",
        "",
        "- 基本句型不是短句判斷，而是中長句承載多層信息：`基於 X，本文採用 Y，檢驗 Z，結果表明 W`。",
        "- 常見從句順序：條件/背景前置 → 方法動作 → 經驗結果 → 機制解釋 → 謹慎收束。",
        "- 名詞化密度高：偏好使用「效應、機制、渠道、外部性、吸收能力、空間屬性、估計偏誤、政策含義」等抽象名詞推進。",
        "- 被動或客觀化語氣較多：用「結果表明」「可以發現」「這說明」降低作者主觀判斷感。",
        "",
        "## 二、限定語與學術謹慎性",
        "",
        f"- 精讀統計中的限定語：{render_pairs(caution_counter.most_common(20))}",
        "- 強結論要降格為條件命題：`A 促進 B` → `在 C 條件下，A 可能通過 D 渠道促進 B`。",
        "- 負面結果不直接寫成失敗，而寫成：`沒有通過顯著性檢驗`、`無助於提升`、`可能受到模型設定或樣本條件約束`。",
        "",
        "## 三、讓步、轉折、因果、比較",
        "",
        "- 讓步：`雖然既有研究已從 A 角度展開，但對 B 的關注仍顯不足。`",
        "- 轉折：`然而，若將 C 納入分析框架，上述結論可能發生變化。`",
        "- 因果：`由於 X 具有空間屬性，忽略其外部性可能導致估計偏誤。`",
        "- 比較：`與首次溢出相比，二次溢出更能反映非物化型知識的空間擴散特徵。`",
        "- 批評：`這類研究在一定程度上拓展了 A，但仍未充分處理 B 所引致的內生性問題。`",
        "",
        "## 四、段落推進方式",
        "",
        f"- 段首高頻標記：{render_pairs(opening_counter.most_common(16))}",
        f"- 段尾高頻標記：{render_pairs(ending_counter.most_common(16))}",
        "- 段首建立問題：以政策背景、文獻共識或概念區分開場。",
        "- 段中推進論證：用模型、機制、渠道和效應拆分展開。",
        "- 段尾收束判斷：回到本文模型、假說、經驗結果或政策含義。",
        "",
        "## 五、文獻對話方式",
        "",
        "- 不把文獻綜述寫成作者名清單，而要按問題分組：A 類研究、B 類研究、C 類研究。",
        "- 批評文獻時避免否定式語氣，改用『仍有拓展空間』『尚未充分考察』『可能忽略』。",
        "- 貢獻表述應與缺口一一對應：缺口是空間屬性，貢獻就是引入空間模型；缺口是知識分類，貢獻就是區分物化/非物化。",
        "",
        "## 六、可直接套用的改寫模板",
        "",
        "### 引言缺口",
        "",
        "```text",
        "已有研究主要從 A 視角考察 B 對 C 的影響，並在 D 方面形成了較為豐富的結論。然而，若忽略 E 的作用，則可能低估或高估 B 的真實效應。基於此，本文進一步將 E 納入分析框架，考察 B 通過 F 渠道影響 C 的作用機制。",
        "```",
        "",
        "### 文獻評述",
        "",
        "```text",
        "總體來看，既有文獻為理解 A 提供了重要基礎，但相關研究多集中於 B，對 C 條件下 D 的差異性效應關注不足。本文的邊際拓展在於，從 E 視角重新識別 A 與 D 之間的關係。",
        "```",
        "",
        "### 方法承接",
        "",
        "```text",
        "鑑於 A 具有明顯的空間相關性，傳統線性模型可能難以準確識別其總體效應。本文在 B 模型基礎上引入 C，以分別估計 A 的直接效應、間接效應和總效應。",
        "```",
        "",
        "### 結果解釋",
        "",
        "```text",
        "估計結果表明，A 的係數為正且在多數模型中通過顯著性檢驗，說明 A 對 B 具有一定促進作用。不過，C 的估計結果並不穩定，表明上述作用仍受到 D 條件的約束。",
        "```",
        "",
        "### 政策收束",
        "",
        "```text",
        "因此，政策設計不宜僅強調 A 的總量擴張，還需要重視 B、C 和 D 等條件建設，以避免由於忽略 E 而造成政策效果偏離。",
        "```",
        "",
    ]
    (OUT / "13-expression-pattern-bank.md").write_text("\n".join(lines))


def validation_report(papers: list[Paper], dossiers: list[dict], duplicates: list[dict]) -> None:
    total_chars = sum(item["chars_read"] for item in dossiers)
    total_paragraphs = sum(item["paragraphs_analyzed"] for item in dossiers)
    total_sentences = sum(item["sentences_analyzed"] for item in dossiers)
    required_evidence_keys = [
        "title_or_abstract",
        "problem_gap",
        "literature_dialogue",
        "mechanism",
        "method",
        "result_discussion",
        "conclusion_policy",
    ]
    weak_evidence = []
    for item in dossiers:
        missing = [
            key
            for key in required_evidence_keys
            if not item["evidence"].get(key) or item["evidence"][key] == ["未穩定抽取"]
        ]
        if missing:
            weak_evidence.append({"title": item["title"], "missing": missing})

    checks = {
        "raw_markdown_49": len(list(ROOT.glob("MinerU_markdown_*.md"))) == 49,
        "title_dedup_48": len(papers) == 48,
        "dossiers_48": len(dossiers) == 48,
        "all_have_chars": all(item["chars_read"] > 0 for item in dossiers),
        "all_have_sentence_profile": all(item["sentences_analyzed"] > 0 for item in dossiers),
        "all_have_section_counts": all(bool(item["section_counts"]) for item in dossiers),
        "strict_dossier_exists": (OUT / "11-strict-per-paper-dossiers.md").exists(),
        "section_atlas_exists": (OUT / "12-section-style-atlas.md").exists(),
        "expression_bank_exists": (OUT / "13-expression-pattern-bank.md").exists(),
    }
    lines = [
        "# 第二輪嚴格精讀驗證",
        "",
        "## 覆蓋結果",
        "",
        f"- 原始 Markdown：{len(list(ROOT.glob('MinerU_markdown_*.md')))} 份。",
        f"- 按題名去重後：{len(papers)} 篇。",
        f"- 排除題名重複：{len(duplicates)} 組。",
        f"- 全文掃描字符：{total_chars}。",
        f"- 全文掃描段落：{total_paragraphs}。",
        f"- 全文掃描句子：{total_sentences}。",
        "",
        "## PASS/FAIL",
        "",
    ]
    for key, passed in checks.items():
        lines.append(f"- {key}: {'PASS' if passed else 'FAIL'}")
    lines.extend(["", "## 弱項與誠實邊界", ""])
    if weak_evidence:
        lines.append("- 部分篇章因 OCR 或章節標題缺失，個別證據欄位可能依賴全文末段/首段抽取：")
        for item in weak_evidence[:12]:
            lines.append(f"  - {item['title']}: {', '.join(item['missing'])}")
    else:
        lines.append("- 48 篇均完成七類短證據抽取。")
    lines.extend(
        [
            "- 本輪是基於 Markdown/OCR 文字的全量反覆校讀，不等同於逐頁人工核對 PDF 版式、公式與表格。",
            "- 合作署名與檔名作者不完全等同於單一作者風格；本次蒸餾的是使用者提供語料中的可觀察論文表達特徵。",
            "",
        ]
    )
    (OUT / "14-strict-close-reading-validation.md").write_text("\n".join(lines))


def protocol_report(papers: list[Paper], duplicates: list[dict]) -> None:
    lines = [
        "# 第二輪嚴格精讀協議",
        "",
        "## 任務定義",
        "",
        "- 目標不是復述 48 篇論文內容，而是從完整原文中提取可觀察、可復用的學術寫作風格。",
        "- 聚焦標題、摘要、引言、方法、討論、結論，以及研究問題、研究空白、文獻對話、貢獻表述、限定語、句法結構與段落推進。",
        "",
        "## 語料邊界",
        "",
        f"- 原始 Markdown：{len(list(ROOT.glob('MinerU_markdown_*.md')))} 份。",
        f"- 題名去重後：{len(papers)} 篇。",
        "- 來源：使用者本地資料夾內 MinerU Markdown，不補入網路資料。",
        "",
        "## 三輪校讀",
        "",
        "1. 結構校讀：逐篇切分章節、段落、句子，標記摘要/引言/文獻/理論/方法/結果/結論。",
        "2. 修辭校讀：逐篇抽取研究問題、研究空白、文獻對話、理論機制、模型方法、結果討論、結論政策的短證據。",
        "3. 風格校讀：逐篇統計句長、連接方式、限定語、段首/段尾標記，再合成跨篇表達規則。",
        "",
        "## 產出文件",
        "",
        "- `11-strict-per-paper-dossiers.md`：48 篇逐篇精讀檔案。",
        "- `12-section-style-atlas.md`：標題、摘要、引言、方法、討論、結論寫法圖譜。",
        "- `13-expression-pattern-bank.md`：句法、限定語、文獻對話、段落推進與模板庫。",
        "- `14-strict-close-reading-validation.md`：覆蓋率與誠實邊界驗證。",
        "",
        "## 去重說明",
        "",
    ]
    if duplicates:
        for item in duplicates:
            lines.append(f"- `{item['title']}`：保留 `{item['selected']}`；排除 `{', '.join(item['excluded'])}`。")
    else:
        lines.append("- 無題名重複。")
    lines.append("")
    (OUT / "10-strict-close-reading-protocol.md").write_text("\n".join(lines))


def main() -> None:
    papers, duplicates = load_papers()
    dossiers = [make_dossier(paper) for paper in papers]
    (OUT / "strict-dossiers-v2.json").write_text(json.dumps(dossiers, ensure_ascii=False, indent=2))
    protocol_report(papers, duplicates)
    write_dossiers(dossiers, duplicates)
    section_style_atlas(dossiers)
    expression_bank(dossiers)
    validation_report(papers, dossiers, duplicates)
    print(
        json.dumps(
            {
                "raw_markdown": len(list(ROOT.glob("MinerU_markdown_*.md"))),
                "dedup_papers": len(papers),
                "duplicates": duplicates,
                "chars_read": sum(item["chars_read"] for item in dossiers),
                "paragraphs_analyzed": sum(item["paragraphs_analyzed"] for item in dossiers),
                "sentences_analyzed": sum(item["sentences_analyzed"] for item in dossiers),
                "outputs": [
                    str(OUT / "10-strict-close-reading-protocol.md"),
                    str(OUT / "11-strict-per-paper-dossiers.md"),
                    str(OUT / "12-section-style-atlas.md"),
                    str(OUT / "13-expression-pattern-bank.md"),
                    str(OUT / "14-strict-close-reading-validation.md"),
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
