# 精讀依據索引

## 語料邊界

- 來源：使用者提供的本地 MinerU Markdown 論文文本。
- 原始 Markdown：49 份。
- 按題名去重後：48 篇。
- 重複題名：`基于后向关联分析的跨国并购与国家经济安全研究_刘舜佳`；第二輪保留文字品質分數較高的版本。
- 本 Skill 提取的是論文文本中的可觀察寫作特徵，不等同於作者本人所有寫作場景的完整風格。

## 第二輪嚴格校讀

- 全文掃描字符：985,994。
- 全文掃描段落：3,986。
- 全文掃描句子：4,564。
- 三輪 pass：結構校讀、修辭校讀、風格校讀。
- 驗證結果：`raw_markdown_49`、`title_dedup_48`、`dossiers_48`、`all_have_chars`、`all_have_sentence_profile`、`all_have_section_counts`、`strict_dossier_exists`、`section_atlas_exists`、`expression_bank_exists` 均為 PASS。

## 核心證據文件

- `references/close-reading/10-strict-close-reading-protocol.md`：第二輪校讀協議。
- `references/close-reading/11-strict-per-paper-dossiers.md`：48 篇逐篇 dossier。
- `references/close-reading/12-section-style-atlas.md`：標題、摘要、引言、方法、討論、結論寫法圖譜。
- `references/close-reading/13-expression-pattern-bank.md`：第二輪表達模式庫。
- `references/close-reading/14-strict-close-reading-validation.md`：覆蓋率與誠實邊界驗證。

## 高保真架構文件

- `references/12-eight-layer-reasoning-map.md`：八層推理架構圖譜。
- `references/13-nine-module-constraint-architecture.md`：九模組約束架構。
- `references/14-high-fidelity-evaluation-rubric.md`：高保真評估 Rubric。

## 第一輪與輔助文件

- `references/close-reading/06-per-paper-close-reading.md`：第一輪逐篇精讀卡。
- `references/close-reading/07-per-paper-close-reading-digest.md`：逐篇摘要矩陣。
- `references/close-reading/08-cross-paper-style-matrix.md`：跨篇風格矩陣。
- `references/research/00-corpus-manifest.md`：語料清單。
- `references/research/01-writings.md`：語料結構分析。
- `references/research/02-literature-dialogue.md`：文獻對話分析。
- `references/research/03-expression-dna.md`：表達 DNA。
- `references/research/04-argument-rhythm.md`：論證節奏。

## 跨篇穩定結論

- 題名常把研究對象與方法視角直接綁定。
- 摘要多採取背景/缺口—模型/樣本—結果—政策含義。
- 引言偏好現實背景或文獻共識開場，再收斂到具體缺口。
- 方法段用模型設定回應前文缺口。
- 結果段先報符號與顯著性，再翻譯成經濟機制。
- 結論政策段受制於實證結果，不先於模型和結果下判斷。

## 誠實邊界

- 本輪基於 Markdown/OCR 文字，不等同於逐頁人工核對 PDF 版式、公式和表格。
- 合作署名與檔名作者不完全等同於單一作者風格。
- 部分篇章因 OCR 或章節標題缺失，個別證據欄位依賴全文首段或末段抽取。
