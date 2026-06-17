---
name: skill-maintainer
description: Audit, standardize, and repair the skills in this ozskills repo. Use this skill whenever the user wants to review, lint, clean up, standardize, or fix skills; mentions skill quality, consistency, broken frontmatter, duplicate or overlapping skills, vague triggers, or plugin-manifest drift; or asks "are my skills okay / consistent / up to standard" — even if they don't say the word "audit". Reports findings first, then applies fixes only after the user approves.
---

# Skill Maintainer

ozskills reposundaki skilleri denetler, standartlaştırır ve (onayla) onarır. Tek doğru kaynak `rules/skill-authoring.md`'dir — denetimden önce onu oku.

## ozskills hedefini çöz — önce yap, ZORUNLU

Bu skill user-scope kurulabilir ve **herhangi bir projeden** çağrılabilir. **Host projeyi asla denetlemez/değiştirmez** — yalnızca ozskills reposu üzerinde çalışır. Herhangi bir okuma/yazmadan önce hedefi çöz; **ilk tutanı kullan:**

1. **CWD'den yukarı ara**: `.claude-plugin/plugin.json` içinde `"name": "ozskills"` olan dizin → kökü hedef al.
2. **`$OZSKILLS_HOME`** geçerli işaretçi içeriyorsa → onu hedef al.
3. **`$OZSKILLS_GIT`** tanımlıysa → `${OZSKILLS_HOME:-$HOME/ozskills}`'e klonla/`git pull` → onu hedef al.
4. Hiçbiri yoksa → **DUR**, kullanıcıdan yol/URL iste. Host projeye dokunma.

**Sabit kurallar:**
- Denetim ve düzeltme YALNIZCA çözülen ozskills reposundaki skillere uygulanır. Host projenin dosyaları kapsam dışıdır.
- Başta çözülen yolu bildir: `Hedef ozskills: <path>`.
- Hedef CWD değilse: onaylı düzeltmelerden sonra ozskills reposunda `git commit` yap ve **push öner**.

## Kapsam

- **Asıl skiller**: `skills/*/SKILL.md`
- **Meta skiller**: `skills-for-this-repo/*/SKILL.md` (kullanıcı isterse dahil et; varsayılan: dahil et ama vendored `skill-creator` gövdesine dokunma — sadece raporla)

## İş akışı

Bu skill iki fazlıdır. **Önce raporla, sonra onayla düzelt.** Onaysız hiçbir dosyayı değiştirme.

### Faz 1 — Denetle ve raporla

1. `rules/skill-authoring.md`'yi oku (kuralların kaynağı).
2. Kapsamdaki her skill dizinini topla.
3. Her skill için aşağıdaki eksenlerde kontrol et.
4. Mümkünse `python3 skills-for-this-repo/skill-creator/scripts/quick_validate.py <skill-dizini>`'ni her skill üzerinde çalıştır ve sonucu bulgulara kat.
5. Raporu aşağıdaki şablonla ver.

#### Denetim eksenleri

**(a) Format / spec uyumu** (`rules/` §2–§3)
- `SKILL.md` var mı, `---` ile başlıyor mu, frontmatter geçerli YAML sözlüğü mü.
- Frontmatter yalnızca izinli anahtarları mı içeriyor: `name, description, license, allowed-tools, metadata, compatibility`.
- `name`: kebab-case, ≤64, dizin adıyla aynı, baş/son/ardışık tire yok.
- `description`: var, `<`/`>` yok, ≤1024.

**(b) İçerik kalitesi**
- `description` hem **ne yapar** hem **ne zaman tetiklenir** içeriyor mu; yeterince "pushy" mi (az-tetikleme riski).
- Gövde: belirsiz/eksik adım, çelişki, mantık hatası, ölü referans (var olmayan `references/`/`scripts/` dosyasına işaret).
- Gövde <500 satır mı; aşıyorsa `references/`'a bölünmüş mü.

**(c) Skiller arası tutarlılık**
- İki skill aynı işi mi yapıyor / trigger'ları çakışıyor mu (yanlış tetikleme riski).
- Ton/yapı/başlık düzeni tutarlı mı.

**(d) `rules/skill-authoring.md`'ye uygunluk**
- Doğru dizinde mi (`skills/` vs `skills-for-this-repo/`).
- §7 kontrol listesindeki her madde.

**(e) Plugin manifest senkronu**
- `.claude-plugin/plugin.json` geçerli JSON mü.
- `skills/` altındaki her skill geçerli (manifest otomatik keşfettiği için isim listesi tutulmaz; bozuk skill plugin'i kirletir).

#### Rapor şablonu

ALWAYS use this exact template:

```
# Skill Maintainer Raporu

## Özet
<kaç skill tarandı, kaç bulgu, en kritik 1-2 şey>

## Bulgular
### <skill-adı> — <eksen>
- **Önem**: yüksek | orta | düşük
- **Sorun**: <ne>
- **Önerilen düzeltme**: <nasıl>

## Düzeltme planı
<yüksekten düşüğe sıralı, hangi dosyada ne değişecek>
```

### Faz 2 — Onayla düzelt

1. Raporu sun ve **kullanıcının hangi düzeltmeleri uygulayacağını onaylamasını bekle** (hepsi / yalnızca yüksek önem / seçili).
2. Yalnızca onaylananları uygula.
3. Vendored `skill-creator` (Anthropic gövdesi) için içerik düzeltmesi yapma — sadece raporla; kullanıcı açıkça isterse düzelt.
4. Düzeltmeden sonra etkilenen her skill üzerinde `quick_validate.py`'ı tekrar çalıştır ve sonucu bildir.

## Notlar

- Asla onaysız düzeltme yapma.
- Bir bulgudan emin değilsen "düşük önem / doğrulanması gerek" olarak işaretle, otomatik düzeltme.
