# 第二輪嚴格精讀驗證

## 覆蓋結果

- 原始 Markdown：49 份。
- 按題名去重後：48 篇。
- 排除題名重複：1 組。
- 全文掃描字符：985994。
- 全文掃描段落：3986。
- 全文掃描句子：4564。

## PASS/FAIL

- raw_markdown_49: PASS
- title_dedup_48: PASS
- dossiers_48: PASS
- all_have_chars: PASS
- all_have_sentence_profile: PASS
- all_have_section_counts: PASS
- strict_dossier_exists: PASS
- section_atlas_exists: PASS
- expression_bank_exists: PASS

## 弱項與誠實邊界

- 部分篇章因 OCR 或章節標題缺失，個別證據欄位可能依賴全文末段/首段抽取：
  - FDI对农业TFP的空间溢出效应研究_杨蓓露: result_discussion
  - “一带一路”背景下中国与沙特阿拉伯货物贸易结构实证分析_2007—2016年_高珏倩: literature_dialogue
  - 中国对外贸易空间溢出效应的测度_刘舜佳: literature_dialogue
  - 产品替代、单位成本递增与跨国并购_王文妮: literature_dialogue, result_discussion
  - 企业规模和竞争强度对后向技术外溢影响的实证研究_刘舜佳: method
  - 促进农产品贸易包容新增长_湖南农业大学商学院__湖南...略研究院__刘舜佳__丁彦: literature_dialogue, result_discussion
  - 农业生产性服务业集聚的空间环境效应研究_刘舜佳: literature_dialogue, result_discussion
  - 农业经济增长对农业面源污染影响的实证研究_黄佳琦: literature_dialogue, result_discussion
  - 农产品贸易知识溢出的环境效应研究_刘舜佳: literature_dialogue, result_discussion
  - 国际知识溢出对农业TFP的空间溢出效应研究_雷欢: literature_dialogue
  - 国际研发知识溢出_货物贸易还是服务贸易——基于非物化型知识空间溢出视角的对比_刘舜佳: result_discussion
  - 国际非物化型隐性知识溢出的空间测度_刘舜佳: result_discussion
- 本輪是基於 Markdown/OCR 文字的全量反覆校讀，不等同於逐頁人工核對 PDF 版式、公式與表格。
- 合作署名與檔名作者不完全等同於單一作者風格；本次蒸餾的是使用者提供語料中的可觀察論文表達特徵。
