---
name: shipoz
description: >
  Tüm git teslim zincirini (stage → commit → push, istenirse PR + merge) tek
  seferde, SORU SORMADAN çalıştırır. Kullanıcı "shipoz", "bitir", "stage commit
  push", "commit push", "commit at", "pushla", "commit push pr", "pr aç",
  "merge", "maine mergele", "stage commit push pr merge", "hepsini yap sorma",
  "şu anki hali komple pushla" gibi bir şey dediğinde tetiklen — İngilizce
  karşılıkları ("stage commit push", "commit and push all changes", "open a PR
  and merge", "ship it") dahil. Git değişikliklerini teslim etmekle ilgili her
  istekte bu skill'i kullan; kullanıcı tek tek adımları yazmak yerine tek komutla
  bitirmek istiyor. "shipoz cs", "cs", "changeset", "changeset at",
  "changeset push" gibi ifadelerde changeset oluşturup zinciri çalıştır.
allowed-tools: Bash(git *), Bash(gh *), Bash(pnpm *), Bash(npx *)
---

# shipoz

Bu skill'in tek amacı: kullanıcının her projede onlarca kez elle yazdığı git
teslim ritüelini tek tetiklemeye indirmek. Kullanıcı hız ve otonomi istiyor;
**akış sırasında soru sorma.** Tek istisna gizli veri sızması (aşağıda).

## Argümanlar (tetikleyen metinden çıkar)

| Kullanıcı dedi | Yapılacak zincir |
|---|---|
| `shipoz` / "stage commit push" / "commit push" / "pushla" / "bitir" | stage → commit → push |
| `shipoz pr` / "commit push pr" / "pr aç" | stage → commit → push → PR aç |
| `shipoz merge` / "merge" / "maine mergele" / "...pr merge" | stage → commit → push → PR aç → PR'ı merge et |
| `shipoz cs` / "cs" / "changeset" / "changeset at" / "changeset push" | changeset → stage → commit → push → PR aç |

Belirsizse **varsayılan = stage + commit + push** (en sık kullanılan). PR/merge
sadece kullanıcı açıkça istediğinde.

## Akış

Sırayla, durmadan çalıştır. Her adımı `git` ile yap, çıktıyı yorumla, devam et.

### 0. Changeset (yalnızca `cs` argümanı varsa)
Paket yöneticisini tespit et: `pnpm-lock.yaml` varsa `pnpm changeset add`,
yoksa `npx changeset add`. Bu komut interaktif çalışır — kullanıcı paket seçip
açıklama yazar; bitmesini bekle. Tamamlandıktan sonra `.changeset/*.md` dosyası
oluşur, kalan zincir (stage → commit → push → PR) normal devam eder.

`.changeset/` dizini yoksa veya komut bulunamazsa: DUR ve kullanıcıya bildir.
Kurulum talimatı verme — kurulum kararı kullanıcının.

### 1. Nerede çalışıyorsan orada teslim et
`git rev-parse --abbrev-ref HEAD` ile mevcut branch'i bul. **Branch'i sorgulama,
değiştirme, yeni branch açma.** main'deysen main'e, feature branch'teysen orada
çalışırsın. Kullanıcının niyeti bu: "nerede yapılırsa orada etki eder."

### 2. Staging — gizli dosya koruması (TEK durup-sorma istisnası)
Önce `git status --porcelain` ile neyin değiştiğine bak. Stage'e gireceklerin
arasında **gizli veri riski taşıyan** dosya var mı kontrol et:

- `.env`, `.env.*` (ama `.env.example` / `.env.sample` / `.env.template` güvenli)
- `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa*`, `*.keystore`
- adında `secret`, `credential`, `apikey`, `api_key`, `password`, `token` geçen dosyalar
- servis hesabı JSON'ları (`*service-account*.json`, `*-key.json`)

**Böyle bir dosya stage'e girecekse: DUR.** Kullanıcıya hangi dosya(lar) olduğunu
söyle ve onay iste. Sebep: gizli veri bir kez push'lanınca git geçmişine kalıcı
girer ve geri almak çok pahalıdır — haftada yüzlerce kez koşan bir komutta bu tek
hata 1000x zarar verir. Bu, "sorma" kuralının bilinçli tek istisnasıdır.

Riskli dosya yoksa: `git add -A` (her şey). `.gitignore`'a güvenilir; gerçek
risk yukarıdaki örüntülerdir.

> ponytail: secret listesi sabit örüntülerle tutuluyor; özel bir tarayıcı
> (gitleaks vb.) eklemek YAGNI — ihtiyaç olursa adımı oraya yönlendir.

### 3. Commit öncesi test (varsa)
Projede tanımlı bir test komutu varsa çalıştır, **geçerse** devam et:
- Node: `package.json`'da gerçek bir `scripts.test` varsa (npm'in
  `"Error: no test specified"` placeholder'ı **değilse**) → `npm test`.
- Python: `pytest` yapılandırılmışsa (`pytest.ini`/`pyproject`'te `[tool.pytest]`) → `pytest -q`.
- Başka bilinen runner varsa benzer şekilde.

Test **başarısızsa: pushlamadan DUR**, çıktıyı göster. Bozuk kodu uzağa
göndermemek için. Test komutu yoksa bu adımı atla — yapay test arama.

### 4. Commit
`git add -A` (riskli dosya yoksa), sonra commit.
- Mesaj: **Conventional Commits, her zaman İngilizce, tek satır.**
  Format: `<type>(<scope>): <summary>` — type ∈ feat/fix/refactor/docs/chore/test/style/perf.
  Scope opsiyonel. Örnek: `feat(auth): add JWT refresh flow`.
- Mesajı diff'ten kendin türet; kullanıcıya sorma.
- Harness zorunlu bir `Co-Authored-By:` trailer'ı dayatıyorsa onu ekle; yoksa
  trailer ekleme (model adını sabitlemek eskir).

Stage'lenecek değişiklik yoksa: kullanıcıya "değişiklik yok" de ve dur.

### 5. Push
`git push`. Upstream tanımlı değilse: `git push -u origin <branch>`.

**Push reddedilirse** (remote ileride / non-fast-forward):
`git pull --rebase` → tekrar `git push`. Rebase **çakışma** çıkarırsa: DUR,
çakışmayı kullanıcıya bildir (otomatik çözme).

**Remote yoksa** (`git remote` boş): DUR ve kullanıcıya söyle. Otomatik
`gh repo create` yapma — yeni repo açmak kullanıcının kararı.

### 6. PR (argüman `pr` veya `merge` ise)
`gh pr create --fill --base main` (başlık+gövde otomatik). PR zaten varsa
mevcut olanı kullan.

### 7. Merge (argüman `merge` / "maine" ise)
PR aç (6. adım) → `gh pr merge --merge` ile PR'ı merge et. Yani daima
**PR üzerinden** merge; yerelde main'e elle merge etme (geçmiş temiz kalır).

## Çıktı
Akış boyunca sessiz kal; **sadece en sonda tek satır özet** ver:
`commit <kısa-sha> · push ✓ · PR #<n> · merged` (yapılan adımlar kadarını).
`cs` akışında: `changeset ✓ · commit <kısa-sha> · push ✓ · PR #<n>`.
Hata olursa hangi adımda durduğunu ve nedenini tek cümleyle söyle.

## Özet kural
İki şey dışında hiçbir adımda kullanıcıya soru sorma:
1. Gizli/secret dosya stage'e girecekse (adım 2).
2. Test başarısızsa veya push çakışması varsa (adım 3/5) — bunlar "dur ve bildir",
   onay sorusu değil; düzeltmeyi kullanıcı yönlendirir.
Gerisini tek hamlede bitir.
