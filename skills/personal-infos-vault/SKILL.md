---
name: personal-infos-vault
description: >
  Kullanıcının private bir GitHub reposundaki kişisel bilgi dosyalarını (CV
  geçmişi, biyografi, projeler, tercihler vb. .md dosyaları) bu repoya çekip
  kullanıcının istediği kişisel çıktıları (CV, ön yazı, biyografi, LinkedIn
  metni vb.) hazırlamak için kullanır. GÜVENLİK KRİTİK: yalnızca kullanıcı bu
  skill'i açıkça adıyla çağırdığında ("personal-infos-vault", "kişisel
  bilgilerimi çek", "vault'u uyandır", "CV hazırla ama önce bilgilerimi çek")
  çalışır — asla otomatik/model kararıyla tetiklenmez, çünkü tüm kişisel
  verilere erişimi vardır.
allowed-tools: Bash(gh *), Bash(git *), Bash(mkdir *), Bash(cat *), Bash(cp *), Read, Write, Edit, Grep, Glob
metadata:
  manual-trigger-only: "true — kullanıcı skill'i adıyla açıkça çağırmadıkça asla otomatik tetikleme"
---

# personal-infos-vault

Bu skill kullanıcının private GitHub reposundaki kişisel `.md` dosyalarını
(CV geçmişi, biyografi, iş deneyimi, tercihler...) yerel bir vault'a çeker ve
bunları context olarak kullanarak istenen kişisel çıktıyı (CV, ön yazı,
biyografi metni vb.) üretir.

**Bu skill yalnızca kullanıcı açıkça çağırdığında çalışır.** "CV hazırla",
"biyografi yaz" gibi genel isteklerde bu skill'i KENDİ KARARINLA önerip
çalıştırma — kullanıcı bu skill'i adıyla ("personal-infos-vault") veya
"kişisel bilgilerimi çek" gibi net bir ifadeyle çağırmadıkça sessiz kal.
Otomatik tetiklenmesi tehlikelidir çünkü tüm kişisel verilere erişimi
vardır.

## Adım 1 — hedef dizini belirle ve .gitignore'u garanti et

Varsayılan hedef: mevcut repo kökünde `personal-infos/`. Kullanıcı farklı bir
dizin isterse onu kullan.

**Herhangi bir dosya klonlanmadan/kopyalanmadan ÖNCE**, `.gitignore`
dosyasını kontrol et:

```bash
grep -qxF 'personal-infos/' .gitignore 2>/dev/null || echo 'personal-infos/' >> .gitignore
```

(Farklı bir hedef dizin kullanılıyorsa o dizin adını ekle.) Bu adımı atlama —
bir sonraki commit'te bu klasörün staged olmadığını `git status` ile ayrıca
doğrula. Kişisel veriler public bir repoda bir kez commit'lenirse git
geçmişinden temizlense bile sızmış sayılır; bu yüzden önce ignore, sonra
klonlama sırası değişmez.

## Adım 2 — private repoyu çek

Kullanıcıdan repo'yu henüz belirtmediyse sor: repo adı/URL'si (ör.
`kullaniciadi/kisisel-notlar` veya tam git URL'si).

```bash
# gh CLI varsa ve authenticated ise:
gh repo clone <owner>/<repo> /tmp/personal-infos-src

# gh yoksa ve GitHub MCP tool'ları mevcutsa (ToolSearch ile ara), onunla
# repo içeriğini oku/indir.
```

Ne `gh` ne de GitHub MCP mevcutsa ve repo private ise dur, kullanıcıdan
kimlik doğrulama iste — sessizce devam etme.

## Adım 3 — sadece .md dosyalarını kopyala

```bash
mkdir -p personal-infos
find /tmp/personal-infos-src -name '*.md' -exec cp {} personal-infos/ \;
rm -rf /tmp/personal-infos-src
```

Kopyalamadan hemen önce Adım 1'deki `.gitignore` girdisinin hâlâ orada
olduğunu tekrar kontrol et (özellikle bu adım başka bir oturumda/script'te
tekrar çalıştırılıyorsa).

## Adım 4 — istenen işi yap

`personal-infos/` altındaki dosyaları oku, kullanıcının istediği çıktıyı
(CV, ön yazı, biyografi, LinkedIn "hakkında" metni, portföy özeti vb.)
üret. Kullanıcının gerçek geçmişini, tonunu ve tercihlerini yansıt —
şablon doldurur gibi değil, o dosyalardaki gerçek bilgiyi kullanarak yaz.

Çıktıyı ister sohbette göster, ister kullanıcının istediği bir dosyaya yaz
(host projeye değil, kullanıcının belirttiği yere).

## Güvenlik hatırlatmaları

- `personal-infos/` (veya seçilen hedef) her zaman `.gitignore`'da olmalı.
  Bir commit'ten önce her seferinde `git status` ile bu dizinin "untracked"
  değil "ignored" olarak göründüğünü doğrula.
- Bu dizini asla bir PR'a, issue'ya, koda veya harici bir servise
  yapıştırma/gönderme — sadece kullanıcının doğrudan istediği çıktı
  (CV vb.) dışarı çıkar.
- Klonlanan kaynak repo geçici bir konumda (`/tmp/...`) tutulur ve iş
  bitince silinir; kalıcı olarak repo içine kopyalanmaz.
