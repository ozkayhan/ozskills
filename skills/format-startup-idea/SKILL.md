---
name: format-startup-idea
description: >-
  Read the entire current conversation (or any raw startup brainstorm, notes, or voice dump) and
  faithfully convert the discussed startup idea(s) into the exact Turkish copy-paste brief format
  required by /audit-my-startup-idea and yc-engine audit. Use whenever the user invokes
  /format-startup-idea or asks to turn a chat, brainstorm, or messy notes into a structured
  startup idea audit brief — even if they just say "bu sohbeti audit formatına çevir" or
  "konuştuğumuz fikri şablona dök".
---

# Format Startup Idea — Chat-to-Audit Brief Converter

Read the **entire current conversation** (plus any pasted notes or referenced files), extract the **latest converged version** of the startup idea(s) without inventing facts, and output **exact, copy-paste-ready Turkish text** matching the `/audit-my-startup-idea` schema.

## Extraction Rules

1. **Read the Full Chat Chronologically — Keep Only the Final Converged Thesis:**
   - Scan every turn from start to finish so late pivots, narrowed wedges, or customer changes supersede discarded early drafts.
   - If multiple distinct startup ideas were discussed and the user wants all of them formatted, separate each idea block with a standalone `---` line inside the same code block.
2. **Zero Hallucination (Strict Faithfulness):**
   - Never fabricate TAM numbers, competitors, customer quotes, moats, or features that were not mentioned in the conversation. Downstream audit agents score honestly based on what the founder actually knows.
   - If a **required** field (`Title`, `One-Liner`, `Target Customer`, `Problem`, `Day-1 Wedge`) was only partially discussed, write the closest faithful synthesis and flag the gap in a short bullet below the code block.
   - If an **optional** field was never discussed, leave its value blank right after `:` so the audit engine does not mistake an AI guess for a founder claim.
3. **Clear, Concrete Turkish:**
   - Write every value in crisp, direct **Turkish** (standard technical/industry terms like ERP, API, PDF, SaaS, OSB, ACV, B2B can stay natural).
   - Keep each field dense and factual (1–4 concrete sentences; no fluff or buzzword soup).
   - Put specific fears, assumptions, or open questions raised in the chat into `Notes:` so Red Team stress-tests them directly.
4. **Output Only the Formatted Brief:**
   - Do not run an audit automatically unless the user explicitly asks to run `/audit-my-startup-idea` right away.

## Exact Output Template

Always return a single copy-pasteable `markdown` fenced code block using these exact canonical field names:

```markdown
/audit-my-startup-idea

Title: <Kısa, net ürün/fikir başlığı>
One-Liner: <1-2 cümlede ne yaptığı, kim için yaptığı ve hangi işi otomatikleştirdiği>
Target Customer: <Tam hedef müşteri profili / ICP — unvan, şirket büyüklüğü, sektör>
Problem: <Müşterinin bugün yaşadığı günlük/haftalık acil operasyonel darboğaz, mevcut manuel/legacy araçlar ve maliyet>
Day-1 Wedge: <İlk 14 günde tek bir akışla nasıl devreye alınır, hangi müşteri verisiyle (mail, PDF, ses, CSV vb.) çalışır?>
Wedge-to-Platform: <İlk modülden tam System-of-Record / büyük platforma genişleme yolu — sohbette konuşulmadıysa boş bırak>
Why Now: <Neden 2025-2026'da mümkün/acil oldu? — sohbette konuşulmadıysa boş bırak>
Business Model & Pricing: <Fiyatlama modeli ve tahmini ACV — sohbette konuşulmadıysa boş bırak>
Known Competitors & Moat: <Konuşulan rakipler, legacy yazılımlar ve savunulabilir fark/moat — sohbette konuşulmadıysa boş bırak>
Turkey Pilot Idea: <Türkiye'de ilk pilot / design-partner müşterileri nereden bulunur? — sohbette konuşulmadıysa boş bırak>
Notes: <Sohbette öne çıkan varsayımlar, açık sorular veya özellikle Red Team'in test etmesi istenen riskler>
```

## After the Code Block

- If all 5 required fields were clearly covered, add a single line telling the user they can copy-paste the block directly to run `/audit-my-startup-idea`.
- If any required field was vague or missing in the conversation, add at most 2–3 brief Turkish bullets noting which field(s) to sharpen before auditing.
