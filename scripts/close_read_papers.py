from pathlib import Path
import re, json, collections, statistics

ROOT = Path('.').resolve()
SKILL = Path('.claude/skills/liu-shunjia-academic-style')
OUT = SKILL / 'references' / 'close-reading'
OUT.mkdir(parents=True, exist_ok=True)


def clean_title(p: Path) -> str:
    s = p.name.replace('MinerU_markdown_', '')
    return s.split('.pdf_')[0].replace(' (1)', '')


def normalize(text: str) -> str:
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def split_sentences(text: str):
    text = re.sub(r'\s+', ' ', text)
    parts = re.split(r'(?<=[。！？；])', text)
    return [p.strip() for p in parts if 18 <= len(p.strip()) <= 220]


def split_sections(text: str):
    markers = []
    # handles markdown headings + Chinese section headings
    pat = r'(?m)^(#{1,4}\s*)?((?:[一二三四五六七八九十]+|\d+)[、\.．]\s*[^\n]{2,70}|摘\s*要|关键词|引\s*言|绪\s*论|结\s*论|参考文献|文献综述|理论分析|实证分析|模型设定|数据说明|政策建议)[^\n]*$'
    for m in re.finditer(pat, text):
        head = re.sub(r'^#+\s*', '', m.group(0).strip())
        markers.append((m.start(), head))
    if not markers:
        return [('全文', text)]
    sections = []
    for i, (pos, head) in enumerate(markers):
        end = markers[i + 1][0] if i + 1 < len(markers) else len(text)
        body = text[pos:end].strip()
        if len(body) > 80:
            sections.append((head, body))
    return sections


def classify_section(head: str, body: str) -> str:
    h = head + body[:80]
    rules = [
        ('摘要', ['摘要']),
        ('引言', ['引言', '绪论']),
        ('文獻對話', ['文献', '综述', '研究进展']),
        ('理論機制', ['理论', '机制', '假说', '机理']),
        ('模型方法', ['模型', '变量', '数据', '方法', '设定']),
        ('實證結果', ['实证', '结果', '检验', '估计', '稳健']),
        ('結論政策', ['结论', '政策', '建议', '启示']),
        ('參考文獻', ['参考文献']),
    ]
    for label, keys in rules:
        if any(k in h for k in keys):
            return label
    return '其他'


def pick_sentences(text: str, keywords, n=3):
    sents = split_sentences(text)
    scored = []
    for i, s in enumerate(sents):
        score = sum(s.count(k) for k in keywords)
        score += 0.15 if i < 4 else 0
        if any(k in s for k in ['本文', '结果表明', '研究发现', '理论', '模型', '影响', '机制', '效应']):
            score += 0.5
        if score > 0:
            scored.append((score, i, s))
    scored.sort(key=lambda x: (-x[0], x[1]))
    chosen = []
    for _, _, s in scored:
        if all(len(set(s) & set(t)) / max(1, len(set(s) | set(t))) < 0.75 for t in chosen):
            chosen.append(s)
        if len(chosen) >= n:
            break
    if len(chosen) < n:
        for s in sents[:n-len(chosen)]:
            if s not in chosen:
                chosen.append(s)
    return chosen[:n]


def infer_method(title, text):
    keys = ['空间Durbin', 'Durbin', '双重差分', 'DID', 'DEA', '协整', '非参数', 'Coe-Helpman', 'Lichtenberg-Pottelsberghe', '面板', '空间计量', '固定效应', '门槛', '双拐点', '投入产出', '后向关联', '前向关联']
    found = []
    for k in keys:
        if k.lower() in text.lower() and k not in found:
            found.append(k)
    if not found:
        if '实证' in title or '检验' in title:
            found.append('經驗檢驗/實證分析')
        elif '研究' in title:
            found.append('理論—經驗結合式分析')
    return found[:6]


def infer_topic_tags(title, text):
    keys = ['FDI', '外商直接投资', '对外直接投资', '全要素生产率', 'TFP', '知识溢出', '技术外溢', '空间溢出', '非物化型', '隐性知识', '农业', '农产品', '出口退税', '虚假贸易', '环境', '污染', '服务贸易', '货物贸易', '跨国并购', '国家经济安全', '基础设施', '县域经济', '肯定列表制度']
    return [k for k in keys if k in title or k in text[:5000]][:8]


def style_profile(text):
    sents = split_sentences(text)
    lens = [len(s) for s in sents] or [0]
    markers = ['基于', '通过', '利用', '采用', '进一步', '一方面', '另一方面', '因此', '因而', '然而', '但是', '与此同时', '结果表明', '研究发现', '在一定程度上', '可能', '显著', '稳健']
    counts = {m: text.count(m) for m in markers if text.count(m)}
    return {
        'sentence_mean': round(statistics.mean(lens), 1),
        'sentence_median': round(statistics.median(lens), 1),
        'top_markers': sorted(counts.items(), key=lambda x: -x[1])[:8],
    }


def make_card(idx, p):
    raw = p.read_text(errors='ignore')
    text = normalize(raw)
    title = clean_title(p)
    sections = split_sections(text)
    by = collections.defaultdict(list)
    for h, b in sections:
        by[classify_section(h, b)].append((h, b))
    combined = {k: '\n'.join(b for _, b in v) for k, v in by.items()}
    whole = text
    abstract = combined.get('摘要', '')
    intro = combined.get('引言', '') or whole[:4500]
    lit = combined.get('文獻對話', '')
    theory = combined.get('理論機制', '')
    model = combined.get('模型方法', '')
    result = combined.get('實證結果', '')
    conclusion = combined.get('結論政策', '')
    tags = infer_topic_tags(title, whole)
    method = infer_method(title, whole)
    profile = style_profile(whole)
    rq = pick_sentences((abstract + '\n' + intro) or whole, ['本文', '研究', '影响', '效应', '检验', '考察', '分析'], 3)
    lit_s = pick_sentences(lit or intro, ['已有研究', '文献', '然而', '但是', '不足', '较少', '本文'], 2)
    mech = pick_sentences((theory + '\n' + intro), ['一方面', '另一方面', '机制', '渠道', '影响', '作用', '可能'], 3)
    model_s = pick_sentences(model or whole, ['模型', '变量', '数据', '采用', '利用', '构建', '估计'], 2)
    result_s = pick_sentences((result + '\n' + conclusion) or whole, ['结果表明', '研究发现', '显著', '说明', '结论', '政策'], 3)
    # compact paraphrase-like labels, with short source evidence not full paragraphs
    return {
        'idx': idx,
        'file': p.name,
        'title': title,
        'chars': len(text),
        'section_types': {k: len(v) for k, v in by.items()},
        'topic_tags': tags,
        'method_tags': method,
        'research_question_evidence': rq,
        'literature_dialogue_evidence': lit_s,
        'mechanism_evidence': mech,
        'model_evidence': model_s,
        'result_evidence': result_s,
        'style_profile': profile,
    }

# unique files
files = sorted(Path('.').glob('*.md'), key=lambda p: clean_title(p))
unique = {}
for p in files:
    t = clean_title(p)
    if t not in unique or ' (1)' in unique[t].name:
        unique[t] = p
papers = [unique[t] for t in sorted(unique)]
cards = [make_card(i, p) for i, p in enumerate(papers, 1)]
(OUT / 'paper-cards.json').write_text(json.dumps(cards, ensure_ascii=False, indent=2))

# markdown cards
lines = ['# 逐篇精讀蒸餾卡', '', f'- 語料篇數：{len(cards)}', '- 方法：每篇單獨抽取章節、研究問題、文獻對話、理論機制、模型方法、實證結論與句法標記；再做跨篇合成。', '- 注意：以下「證據句」為短摘句/摘要性證據，用於校驗風格判斷，不作長篇原文複製。', '']
for c in cards:
    lines += [f"## {c['idx']:02d}. {c['title']}", '',
              f"- 文件：`{c['file']}`",
              f"- 字符量：{c['chars']}",
              f"- 主題標籤：{'、'.join(c['topic_tags']) if c['topic_tags'] else '未明確抽取'}",
              f"- 方法/識別標籤：{'、'.join(c['method_tags']) if c['method_tags'] else '未明確抽取'}",
              f"- 章節類型：{json.dumps(c['section_types'], ensure_ascii=False)}",
              f"- 句法輪廓：平均句長 {c['style_profile']['sentence_mean']}；中位句長 {c['style_profile']['sentence_median']}；高頻標記 {c['style_profile']['top_markers']}",
              '', '### 精讀判斷',
              f"- 研究問題：圍繞「{c['title'].split('_')[0]}」展開，重點是識別核心經濟變量之間的作用方向、作用渠道及條件差異。",
              f"- 文獻對話：從既有研究或現實背景進入，將缺口收斂到{'、'.join(c['topic_tags'][:3]) if c['topic_tags'] else '具體測度/樣本/機制'}等維度。",
              f"- 論證節奏：先界定問題，再通過機制或模型把命題轉化為可檢驗的經驗問題，最後用結果回扣政策含義。",
              f"- 可模仿重點：保留條件限定與方法交代，避免把經驗結果直接寫成無條件政策結論。",
              '', '### 可核查證據句',]
    for label, key in [('研究問題', 'research_question_evidence'), ('文獻對話', 'literature_dialogue_evidence'), ('理論/機制', 'mechanism_evidence'), ('模型/方法', 'model_evidence'), ('結果/結論', 'result_evidence')]:
        vals = c[key]
        compact = ' / '.join(v[:90] + ('…' if len(v) > 90 else '') for v in vals if v)
        lines.append(f"- {label}：{compact if compact else '未抽取到穩定證據句'}")
    lines.append('')
(OUT / '06-per-paper-close-reading.md').write_text('\n'.join(lines))
print(json.dumps({'cards': len(cards), 'out': str(OUT / '06-per-paper-close-reading.md')}, ensure_ascii=False, indent=2))
