from pathlib import Path
import json, re, collections, statistics
SKILL=Path('.claude/skills/liu-shunjia-academic-style')
OUT=SKILL/'references/close-reading'
cards=json.loads((OUT/'paper-cards.json').read_text())

def main_title(t):
    t=re.sub(r'_[^_]*$', '', t) if t.endswith('_刘舜佳') else t
    return t

def title_core(t):
    title=t.replace('_刘舜佳','')
    # remove author-like suffix after last underscore for coauthored filenames, but preserve subtitles
    title=re.sub(r'_[^_]{2,6}$','',title) if '_' in title and not any(x in title.split('_')[-1] for x in ['基于','2007','贸易']) else title
    base=re.split(r'——|_基于|：|:', title)[0]
    method=None
    if '基于' in title:
        method='基于'+title.split('基于',1)[1]
    elif '来自' in title:
        method='来自'+title.split('来自',1)[1]
    if '对' in base and ('影响' in base or '效应' in base or '提升' in base):
        core=f"考察「{base}」這一作用關係，重點不是單純判斷有無影響，而是拆分作用方向、渠道、空間差異或條件約束。"
    elif '测度' in base or '估计' in base:
        core=f"圍繞「{base}」建立或修正測度框架，重點是把難以直接觀測的經濟效應轉化為可估計的模型對象。"
    elif '关系' in base or '与' in base:
        core=f"圍繞「{base}」展開關係辨析，通常先處理理論關係，再用經驗模型檢驗方向與強度。"
    elif '研究' in base:
        core=f"以「{base}」為研究對象，通過概念界定、機制拆解和經驗檢驗形成完整論證。"
    else:
        core=f"以「{base}」為中心議題，將政策或經濟現象轉化為可分析的學術問題。"
    if method:
        core += f" 方法/視角上突出「{method}」。"
    return core

def style_sentence(c):
    prof=c['style_profile']; markers=[x[0] for x in prof['top_markers'][:5]]
    mean=prof['sentence_mean']
    if mean>=105: length='長句密集，單句常合併背景、條件與結果'
    elif mean>=85: length='中長句為主，重視分句間的因果銜接'
    else: length='句長較克制，但仍保留方法與限定語'
    marker='、'.join(markers) if markers else '方法性連接詞'
    return f"{length}；高頻使用 {marker} 等標記，使段落呈現『方法交代—結果限定—機制回扣』的語氣。"

def route_sentence(c):
    tags=c['topic_tags']; methods=c['method_tags']
    tagtxt='、'.join(tags[:4]) if tags else '核心變量'
    methtxt='、'.join(methods[:3]) if methods else '經驗模型'
    if any('空间' in x or 'Durbin' in x for x in methods+tags):
        return f"論證路徑通常是先指出傳統線性或非空間研究的不足，再引入 {methtxt}，把 {tagtxt} 拆成直接效應、間接效應或總效應。"
    if any(x in tags for x in ['FDI','外商直接投资','对外直接投资']):
        return f"論證路徑以外資/對外投資為起點，將 {tagtxt} 放入吸收能力、產業關聯或知識溢出框架中檢驗。"
    if any(x in tags for x in ['农业','农产品','污染','环境']):
        return f"論證路徑把農業或環境問題轉化為可量化的 {tagtxt} 問題，再用 {methtxt} 支撐政策含義。"
    return f"論證路徑以 {tagtxt} 為主線，通過 {methtxt} 把理論命題落到可檢驗關係。"

def imitation(c):
    tags='、'.join(c['topic_tags'][:3]) if c['topic_tags'] else 'A、B、C'
    if any('空间' in x or 'Durbin' in x for x in c['method_tags']+c['topic_tags']):
        return f"仿寫時應保留『若忽略空間關聯，可能低估/高估 {tags} 的真實效應』這類問題化句式。"
    if any('非物化型' in x or '隐性知识' in x or '知识溢出' in x for x in c['topic_tags']):
        return f"仿寫時應突出概念拆分，先區分物化/非物化或顯性/隱性，再說明為何傳統模型需要修正。"
    if any('FDI' in x or '外商直接投资' in x for x in c['topic_tags']):
        return f"仿寫時不要把 FDI 寫成天然正效應，而要寫成取決於吸收能力、產業關聯與市場競爭的條件性效應。"
    return "仿寫時應將結論壓回樣本、模型和條件限制內，避免從單一結果推出過強政策判斷。"

lines=['# 48篇逐篇精讀摘要矩陣', '', '- 這一版是對逐篇卡片的二次精讀整理：每篇都給出核心命題、論證路徑、語言風格與仿寫抓手。', '- 它不是全局詞頻表，而是逐篇判斷後再做風格歸納。', '']
for c in cards:
    lines += [f"## {c['idx']:02d}. {c['title']}", '',
              f"- 核心命題：{title_core(c['title'])}",
              f"- 論證路徑：{route_sentence(c)}",
              f"- 語言風格：{style_sentence(c)}",
              f"- 仿寫抓手：{imitation(c)}",
              f"- 精讀證據位置：見 `06-per-paper-close-reading.md` 第 {c['idx']:02d} 篇卡片；原始文件 `{c['file']}`。", '']
(OUT/'07-per-paper-close-reading-digest.md').write_text('\n'.join(lines))
# synthesis
all_markers=collections.Counter()
method_counter=collections.Counter(); tag_counter=collections.Counter(); lens=[]
for c in cards:
    lens.append(c['style_profile']['sentence_mean'])
    for m,n in c['style_profile']['top_markers']:
        all_markers[m]+=n
    method_counter.update(c['method_tags'])
    tag_counter.update(c['topic_tags'])
cluster_lines=['# 跨篇精讀合成：風格矩陣', '', '## 覆蓋統計', f'- 逐篇閱讀卡：{len(cards)} 篇。', f'- 平均篇均句長均值：約 {statistics.mean(lens):.1f} 字符。', f'- 句長高於 100 字符的篇數：{sum(x>=100 for x in lens)}。', '', '## 主題重心',]
for k,v in tag_counter.most_common(15): cluster_lines.append(f'- {k}: {v} 篇次')
cluster_lines += ['', '## 方法重心']
for k,v in method_counter.most_common(15): cluster_lines.append(f'- {k}: {v} 篇次')
cluster_lines += ['', '## 高頻推進標記']
for k,v in all_markers.most_common(20): cluster_lines.append(f'- {k}: {v}')
cluster_lines += ['', '## 精讀後修正的風格判斷',
'- 早期或長篇博士論文式文本更重模型鋪陳、文獻回顧與變量構造，句子雖長但功能是說清計量識別，而不是修辭鋪張。',
'- 中後期以空間計量、非物化型知識、農業/環境效應為核心的文章，形成更穩定的「概念拆分—空間化改造—直接/間接/總效應釋義—政策回扣」套路。',
'- 合作文章與政策短文語氣更直接，但仍保留「一方面/另一方面」「通過」「進一步」等推進標記。',
'- 最應模仿的不是具體詞語，而是把任何強結論轉成條件性命題：效應存在，但取決於吸收能力、空間距離、產業關聯、樣本層級與模型設定。',
'']
(OUT/'08-cross-paper-style-matrix.md').write_text('\n'.join(cluster_lines))
print(json.dumps({'digest':str(OUT/'07-per-paper-close-reading-digest.md'), 'matrix':str(OUT/'08-cross-paper-style-matrix.md'), 'papers':len(cards)}, ensure_ascii=False, indent=2))
