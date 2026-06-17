# ozskills

Kişisel Claude Code skill kütüphanesi — bir marketplace plugin'i olarak dağıtılır.

## Yapı

| Yol | Ne |
|-----|-----|
| `skills/<ad>/SKILL.md` | **Asıl skiller.** Plugin bunları otomatik keşfedip dağıtır. |
| `skills-for-this-repo/` | **Meta skiller** — kütüphaneyi kuran/bakan araçlar. Plugin'e dahil değil. |
| `skills-for-this-repo/skill-creator/` | Anthropic'in resmi `skill-creator`'ı (vendored) + ince repo sarmalı. |
| `skills-for-this-repo/skill-maintainer/` | Skilleri denetler/standartlaştırır: raporlar → onayla → düzeltir. |
| `rules/skill-authoring.md` | **Standart.** Tüm skiller için tek doğru kaynak. |
| `.claude-plugin/plugin.json` | Marketplace manifest. |

## Yeni skill üretmek

`/skill-creator`'ı kullan. Yeni skiller `skills/<ad>/SKILL.md` altına düşer ve `rules/skill-authoring.md`'ye uyar.

## Mevcut skilleri denetlemek

`/skill-maintainer`'ı çalıştır. Önce rapor verir, sonra onayınla düzeltir.

## Meta skilleri her yerden çağırmak (user-scope kurulum)

`/skill-creator` ve `/skill-maintainer`'ı **herhangi bir projeden** kullanmak için `~/.claude/skills` altına symlink kur (user scope):

```sh
mkdir -p ~/.claude/skills
ln -s "$PWD/skills-for-this-repo/skill-creator"   ~/.claude/skills/skill-creator
ln -s "$PWD/skills-for-this-repo/skill-maintainer" ~/.claude/skills/skill-maintainer
```

Sadece bu repoda istiyorsan `~/.claude/skills` yerine `.claude/skills` kullan (proje scope).

### Repoyu nasıl buluyorlar (host projeye yazmamaları için)

Skiller başka bir projeden çağrılınca o projeye **yazmaz** — çıktıyı bu ozskills reposuna yazarlar. Hedefi şu sırayla çözerler:

1. CWD'den yukarı `.claude-plugin/plugin.json` → `"name": "ozskills"` işaretçisi (zaten repo içindeysen).
2. **`$OZSKILLS_HOME`** — bu reponun lokal klonunun mutlak yolu.
3. **`$OZSKILLS_GIT`** — yoksa klonlayacakları git URL'si.
4. Hiçbiri yoksa dururlar ve sorarlar.

Başka projelerden / remote'tan sorunsuz çalışsın diye bir kez ayarla:

```sh
echo 'export OZSKILLS_HOME="<bu-reponun-mutlak-yolu>"' >> ~/.zshenv
echo 'export OZSKILLS_GIT="<git-remote-url>"'          >> ~/.zshenv   # remote/cloud için
```

> Remote (Claude Code web / cloud) senaryosunda filesystem geçici olduğundan repoya bir **git remote** tanımlı olmalı ve `$OZSKILLS_GIT` ayarlı olmalı; iş bitince skiller commit + push önerir.
