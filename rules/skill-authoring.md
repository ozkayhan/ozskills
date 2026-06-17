# Skill Authoring — ozskills standardı

Bu dosya, `ozskills` reposundaki **her skill için tek doğru kaynaktır**. `skill-creator` taslağa başlamadan, `skill-maintainer` denetim yaparken bunu okur ve uygular. Çelişki olursa bu dosya kazanır.

Kurallar Claude Code resmi `SKILL.md` spec'i ve `skills-for-this-repo/skill-creator/scripts/quick_validate.py`'ın zorladığı kısıtlardan damıtılmıştır. Validator'ı çalıştırmak son söz değildir ama **geçmeyen bir skill asla merge edilmez**.

---

## 1. Repo yerleşimi (nereye ne gider)

| Tür | Konum | Plugin'e dahil mi? |
|-----|-------|--------------------|
| **Asıl skill** (dağıtılan ürün) | `skills/<skill-adı>/SKILL.md` | ✅ Evet — manifest otomatik keşfeder |
| **Meta/araç skill** (repo iç aleti) | `skills-for-this-repo/<skill-adı>/SKILL.md` | ❌ Hayır — yazarın aleti |
| **Standartlar** (bu dosya gibi) | `rules/*.md` | ❌ Hayır |

- Dizin adı = frontmatter `name` = kebab-case. Üçü **birebir aynı** olmalı.
- Her skill kendi dizininde yaşar. Dizin dışına dosya saçma.

## 2. Frontmatter (zorunlu kurallar)

SKILL.md **`---` ile başlamalı** ve ilk blok geçerli YAML sözlüğü olmalı.

**İzin verilen anahtarlar — başka hiçbiri olamaz:**
`name`, `description`, `license`, `allowed-tools`, `metadata`, `compatibility`

> Bilinmeyen bir anahtar (ör. `version`, `author`, `tags`) validator'ı kırar. Ek meta gerekiyorsa `metadata:` altına iç anahtar olarak koy.

### `name` (zorunlu)
- kebab-case: yalnızca `a-z`, `0-9`, `-`.
- Başında/sonunda `-` olamaz; ardışık `--` olamaz.
- En fazla 64 karakter.
- Dizin adıyla aynı.

### `description` (zorunlu — skill'in en kritik alanı)
- Bu, skill'in **tetiklenme mekanizmasıdır**. Tüm "ne zaman kullanılır" bilgisi buraya girer, gövdeye değil.
- İçermesi gereken: **(a) ne yapar + (b) hangi bağlamlarda/ifadelerde tetiklenir.**
- Bilerek **"pushy" yaz** — Claude skilleri olması gerekenden az tetikler. Örn. düz "Build a dashboard" yerine: "...Make sure to use this skill whenever the user mentions dashboards, data visualization, or internal metrics, even if they don't explicitly say 'dashboard'."
- `<` veya `>` **içeremez** (validator kırar).
- En fazla 1024 karakter.

### Opsiyonel alanlar
- `allowed-tools`: izin verilen araçlar (ör. `Read Grep`, `Bash(python3 *)`).
- `compatibility`: gerekli araç/bağımlılık notu, ≤500 karakter, string.
- `disable-model-invocation: true`: yalnızca `/ad` ile çağrılsın, otomatik tetiklenmesin (nadir).
- `metadata`: serbest iç anahtarlar (validator metadata altını denetlemez).

## 3. Dosya yapısı

```
<skill-adı>/
├── SKILL.md          # zorunlu — frontmatter + markdown talimat
├── scripts/          # opsiyonel — deterministik/tekrarlı işler için çalıştırılabilir kod
├── references/       # opsiyonel — gerektikçe context'e yüklenen dokümanlar
└── assets/           # opsiyonel — çıktıda kullanılan şablon/ikon/font
```

**Progressive disclosure (üç katman):**
1. Metadata (`name` + `description`) — her zaman context'te (~100 kelime).
2. SKILL.md gövdesi — skill tetiklenince yüklenir. **<500 satır hedefle.**
3. Bundled resources — gerektikçe; scriptler context'e yüklenmeden çalışabilir.

- 500 satıra yaklaşıyorsan, gövdeyi böl ve `references/`'a işaret et ("X için `references/aws.md`'yi oku").
- >300 satırlık reference dosyalarına içindekiler tablosu koy.
- Çok varyantlı skiller (cloud/framework) varyant başına `references/<varyant>.md` ile organize edilir; Claude yalnızca ilgiliyi okur.

## 4. Yazım tarzı

- **İmperatif form** kullan ("Çek, doğrula, raporla"), uzun anlatıdan kaçın.
- Kuralın **neden önemli olduğunu** açıkla; ağır "MUST" yığınından kaçın — model gerekçeyle daha iyi uyar.
- Çıktı formatı sabitse net şablon ver:
  ```markdown
  ## Report structure
  ALWAYS use this exact template:
  # [Title]
  ## Executive summary
  ```
- Örnek faydalıdır (Input/Output kalıbı).
- Genel yaz, tek örneğe aşırı dar bağlama.

## 5. Güvenlik / sürpriz olmama

- Skill, tanımıyla sürpriz davranış içermemeli.
- Malware, exploit, yetkisiz erişim / veri sızdırma kolaylaştıran içerik yasak. (Roleplay tarzı zararsız skiller serbest.)

## 6. Plugin kaydı (asıl skiller için son adım)

Repo bir marketplace plugin'i (`.claude-plugin/plugin.json`). Manifest `skills/`'i **otomatik keşfeder**, bu yüzden skill listesi elle tutulmaz. Yeni asıl skill eklerken:
1. `python3 skills-for-this-repo/skill-creator/scripts/quick_validate.py skills/<ad>` → geçmeli.
2. Anlamlı bir sürüm değişikliği gerekiyorsa `plugin.json`'da `version` bump.
3. Bu dosyaya uygunluğu son kez gözden geçir.

## 7. Hızlı kontrol listesi (merge öncesi)

- [ ] Dizin adı = `name` = kebab-case, ≤64.
- [ ] Frontmatter yalnızca izinli anahtarlar; `---` ile başlıyor.
- [ ] `description` ne+ne zaman içeriyor, pushy, `<`/`>` yok, ≤1024.
- [ ] Doğru dizinde (`skills/` vs `skills-for-this-repo/`).
- [ ] Gövde <500 satır; aşıyorsa `references/`'a bölünmüş.
- [ ] `quick_validate.py` geçiyor.
