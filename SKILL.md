---
name: liu-shunjia-academic-style
description: |
  use this skill when the user wants to revise, diagnose, or draft chinese empirical economics paper prose in a style aligned with observable patterns from liu shunjia's academic papers, especially agricultural economics, fdi, tfp, knowledge spillover, spatial econometrics, policy evaluation, and empirical results writing. trigger on requests such as 刘舜佳论文风格, 刘舜佳式改写, 经验证据论文润色, 空间计量论文写法, 农业经济论文改写, fdi/tfp/知识溢出论文表达. do not use for impersonation, authorship claims, copying source sentences, non-academic casual writing, english prose polishing, or fabricating citations, data, methods, or results.
---

# Liu Shunjia Academic Style

這是一個中文經驗經濟學論文風格改寫 Skill。目標是讓草稿在研究對象構造、概念區分、分析操作、判斷閾值、句法結構、段落推進和文獻對話方式上，更接近本地 48 篇目標語料中可觀察到的寫法；不是冒充作者，也不是複製原文。

需要核查風格來源和語料依據時，讀取 `references/close-reading-index.md`。

## 使用邊界

始終遵守：

- 不冒充刘舜佳教授，不聲稱文本由其本人撰寫或授權。
- 不複製原文句子，不做貼近原文的長段拼接。
- 不新增事實、數據、文獻、模型、機制或政策背景。
- 不偽造引用，不補不存在的作者、年份、期刊或結論。
- 不改變使用者原有研究結論、因果強度和實證發現。
- 不把一般中文學術腔誤當成目標風格；優先保留經驗經濟學的「條件—機制—結果」結構。

詳細邊界見 `references/01-boundaries.md`。

## 輸入判斷

收到文本後先判斷是否足夠改寫：

- 完整段落：直接判斷段落類型並改寫。
- 孤立句子：只做局部學術化，不強行補論文結構。
- 缺少研究對象、變量、方法或文獻背景：不得編造，只標註 `[需補充：...]`。
- 未說明段落類型：自動判斷；無法判斷時按「普通中文實證論文段落」處理，並在說明中標註不確定。
- 非學術文本、英文論文、文學寫作、申請文書或 casual writing：說明適配度較低，只提供一般學術表達建議。

## 段落類型

按以下類型選擇改寫策略；需要具體部位寫法時讀取 `references/03-section-patterns.md`。

| 類型 | 改寫重點 |
| --- | --- |
| 標題/摘要 | 研究對象、方法視角、核心發現、有限政策含義 |
| 引言 | 背景或共識 → 缺口 → 本文處理 → 可能貢獻 |
| 文獻綜述 | 承認既有研究 → 分組對話 → 定位具體拓展空間 |
| 理論機制 | 一方面/另一方面 → 條件約束 → 可檢驗命題 |
| 模型方法 | 變量、樣本、模型、識別邏輯和參數釋義 |
| 實證結果 | 符號/顯著性 → 可能機制 → 穩健性或異質性 |
| 結論政策 | 重述經驗發現 → 受條件限制的政策含義 |

## 改寫強度

默認使用 `standard`。除非使用者明確要求「更像」「高保真」「刘舜佳式」，不要自動升到 `high-fidelity`。

- `light`：只修正學術語氣、連接詞和明顯口語化表達，不重排論證。
- `standard`：保留原意，調整句法密度、段落推進、限定語和文獻對話方式。
- `high-fidelity`：不只是提高學術化程度，而是先啟動八層推理圖譜與九模組約束，復現目標語料的研究對象構造、概念區分、分析操作、判斷閾值、起句方式、長句內部結構、段尾收束、連接詞功能和實證結果解釋順序。在內容保真前提下，盡量避免泛泛中文學術腔。

完整流程見 `references/02-workflow.md`。

## 必須保護的信息

改寫時不得擅自改動或只能最小改動：

- 數據年份、樣本範圍、地區。
- 變量名、模型名、估計方法。
- 係數方向、顯著性、穩健性結論。
- 文獻作者、年份、引用關係。
- 使用者原有研究結論和因果強度。
- 政策名稱、制度背景、地理對象。
- 表格編號、公式編號、章節編號。

如果信息不足，只能標註 `[需補充：...]`，不能自行補全。

## 工作流

1. 判斷輸入是否適合本 Skill；不適合時降級為一般學術建議。
2. 判斷任務模式：改寫、診斷、草稿生成、文獻綜述重寫、結果解釋、政策建議潤色。
3. 判斷段落類型與改寫強度。
4. 標記 protected spans，避免改動核心事實。
5. 依據目標風格改寫：先構造研究對象與分析操作，再處理長句中的條件—機制—結果結構、背景—缺口—本文處理的推進順序、因果關係的謹慎限定、結果對空間效應/異質性/穩健性的回扣、政策含義受制於實證結果。如果使用者明確要求「更像」「更有刘舜佳味道」「高保真」，必須優先讀取 `references/12-eight-layer-reasoning-map.md`、`references/13-nine-module-constraint-architecture.md`、`references/09-micro-style-fingerprint.md`、`references/10-before-after-style-calibration.md`、`references/11-anti-generic-academic-tone.md`，再執行改寫。
6. 回讀檢查：內容保真、因果謹慎、引用風險、術語一致、過度模仿風險。

需要可執行規則時讀取 `references/06-rewrite-rules.md`；需要完整質檢表時讀取 `references/08-quality-checklist.md`。

## 診斷模式

如果使用者說「只診斷」「先別改」「哪里不像」「這段問題在哪」，不要直接改寫。輸出：

1. 主要問題
2. 為什麼偏離目標風格
3. 建議修改方向
4. 可選示例句

## 默認輸出格式

除非使用者另有要求，始終使用以下格式。更多任務格式見 `references/07-output-contracts.md`。

### 改寫稿

給出可直接替換的版本。

### 風格對齊說明

用 3–5 條說明本次如何對齊目標風格，例如：

- 使用「背景—缺口—本文處理」的引言推進方式。
- 增加「在一定程度上 / 可能 / 表明」等限定語。
- 將單向因果改為條件性機制表達。
- 強化文獻對話，而不是單純羅列觀點。

### 謹慎性檢查

檢查：

- 是否新增了原文沒有的事實？
- 是否把相關關係寫成因果關係？
- 是否缺少變量、樣本、模型或術語定義？
- 是否需要補文獻？
- 是否有過度貼近原文句子的風險？

### 下一步

只給 1–2 條具體修改建議，不做泛泛總結。

## Reference 路由

| 需要 | 讀取 |
| --- | --- |
| 使用邊界、禁止項 | `references/01-boundaries.md` |
| 完整工作流、輸入判斷、改寫強度 | `references/02-workflow.md` |
| 標題、摘要、引言、方法、結果等部位寫法 | `references/03-section-patterns.md` |
| 句法、論證節奏、謹慎性、文獻對話 | `references/04-style-dna.md` |
| 功能性句式模板 | `references/05-expression-pattern-bank.md` |
| 可執行改寫規則 | `references/06-rewrite-rules.md` |
| 多任務輸出契約 | `references/07-output-contracts.md` |
| 最終質檢 | `references/08-quality-checklist.md` |
| 高保真微觀風格指紋 | `references/09-micro-style-fingerprint.md` |
| 普通表達到目標風格的對照 | `references/10-before-after-style-calibration.md` |
| 防止泛泛中文學術腔 | `references/11-anti-generic-academic-tone.md` |
| 八層推理架構圖譜 | `references/12-eight-layer-reasoning-map.md` |
| 九模組約束架構 | `references/13-nine-module-constraint-architecture.md` |
| 高保真評估 Rubric | `references/14-high-fidelity-evaluation-rubric.md` |
| 語料與精讀依據 | `references/close-reading-index.md` |
| 人工測試用例 | `references/test-cases.md` |
