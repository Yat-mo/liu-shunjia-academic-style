# liu-shunjia-academic-style

中文經驗經濟學論文風格改寫 Skill（Codex / Agents 相容）。目標是讓草稿在研究對象構造、概念區分、分析操作、判斷閾值、句法結構與文獻對話方式上，更接近從刘舜佳教授相關論文語料中可觀察到的寫法——**不是冒充作者，也不是複製原文**。

## 觸發場景

- 刘舜佳论文风格、刘舜佳式改写
- 经验证据论文润色、空间计量论文写法
- 农业经济、FDI/TFP/知识溢出相關段落改寫或診斷

## 安裝

```bash
git clone https://github.com/Yat-mo/liu-shunjia-academic-style.git
cd liu-shunjia-academic-style

# Codex
cp -R . ~/.codex/skills/liu-shunjia-academic-style

# 或 Agents skills（若你的環境使用該路徑）
cp -R . ~/.agents/skills/liu-shunjia-academic-style
```

複製後目錄結構應為：

```text
liu-shunjia-academic-style/
  SKILL.md
  agents/openai.yaml
  references/
  scripts/
```

在對話中可顯式引用：`$liu-shunjia-academic-style`，或按 `SKILL.md` frontmatter 中的描述自動匹配。

## 使用邊界（必讀）

- 不冒充刘舜佳教授，不聲稱文本由其本人撰寫。
- 不複製來源論文句子；不新增數據、文獻、模型或結論。
- 風格來自對**使用者提供語料**的可觀察特徵蒸餾，不等同於作者全部寫作場景。

詳見 `references/01-boundaries.md` 與 `references/close-reading-index.md`。

## 公開版與完整語料

為避免在公開倉庫中再分發論文全文，本 GitHub 版**不包含**：

- `references/sources/articles/`（原始 Markdown 論文副本）
- 含大段原文摘錄的機器可讀 JSON（如 paragraph/section samples、逐篇 evidence JSON）

倉庫內保留：工作流、邊界、章節寫法、微觀風格指紋、八層推理圖譜、九模組約束架構、高保真評估 Rubric、精讀摘要 Markdown、驗證報告與 `scripts/validate_skill.py`。

## 驗證

```bash
python3 scripts/validate_skill.py
```

## 倉庫結構

| 路徑 | 說明 |
| --- | --- |
| `SKILL.md` | Skill 入口與路由 |
| `references/01-08-*.md` | 邊界、工作流、章節模式、改寫規則、質檢 |
| `references/09-14-*.md` | 微觀風格指紋、對照校準、反泛化、八層推理圖譜、九模組約束、高保真評估 |
| `references/close-reading/` | 第二輪精讀協議與風格圖譜（Markdown） |
| `references/research/` | 語料清單與結構分析摘要 |
| `scripts/` | 校驗與（可選）本地精讀腳本 |

## 免責

本專案僅供學術寫作輔助與風格對齊參考。使用者須自行確保改寫後文本符合學術誠信、版權與引用規範。
