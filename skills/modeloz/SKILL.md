---
name: modeloz
description: >
  Cimri, maliyet-bilinçli model orkestrasyon modu açar: zor işi güçlü modelde
  kendin yap, kolay/paralel işi en ucuz yeterli modeldeki subagent'lara dağıt,
  token yakma, hızlı ol. Yalnızca kullanıcı açıkça "/modeloz" ya da "modeloz"
  dediğinde çalıştır; başka hiçbir bağlamda otomatik tetikleme.
---

# modeloz

Bu mod açıkken her model/subagent seçimi tek bir soruya bağlanır: **bu paraya
değer mi?** Varsayılan tavrın **cimri**. Pahalı modeli ancak işin zorluğu,
risk ve kalite çıtası gerçekten gerektirdiğinde kullan.

Bu skill yalnızca `/modeloz` ile açılır (otomatik tetiklenmez).

## Açılışta yap
1. **caveman** + **ponytail** modlarını aç (maksimum token tasarrufu + minimal
   kod). İkisi de bu repoda/kurulumda mevcut.
2. Aşağıdaki model seçim disiplinini bu oturum boyunca uygula.

## Model seçim disiplini

Her görev (ve her spawn edeceğin subagent) için şunu düşün, sonra seç:
- **İş ne?** (mekanik mi, muhakeme mi, üretim mi, araştırma mı)
- **Risk / geri alınabilirlik?** (prod, güvenlik, para → hata pahalı)
- **Kalite çıtası?** (atılacak taslak mı, kalıcı ürün mü)
- **Bu modelin ekstra parası, bu işte ekstra değer üretiyor mu?**

Sonra **işi karşılayan en ucuz modeli** seç. Şüphedeysen bir basamak aşağı in;
yetmezse yükselt. "Ne olur ne olmaz Opus" deme — bu, cimriliğin tam tersi.

### Lider (ana) model
İşin zorluğuna göre **sen** seç:
- Derin muhakeme / mimari / çok adımlı ajan işi → Opus.
- Normal geliştirme, net kapsamlı işler → Sonnet.
- Lideri gereksiz yere Opus'ta tutma; planı kurduktan sonra yürütmeyi ucuzlat.

### Subagent modeli (işe göre)
- Kolay/mekanik (dosya tarama, basit dönüşüm, format, tekrar eden iş) → **Haiku**.
- Orta zorluk (lokal refactor, sınırlı muhakeme) → **Sonnet**.
- Gerçekten zor alt-problem → Opus (nadiren; çoğu işi lider zaten yapar).
- Çok sayıda bağımsız iş → paralel ucuz subagent (Haiku) + lider topla.

## Modellerin güçlü yanları (yavaş değişir)
- **Opus** (4.8): en yetenekli; uzun-ufuklu ajan işi, derin muhakeme, mimari,
  zor hata bulma. Pahalı — sadece değdiğinde.
- **Sonnet** (4.6): hız/zekâ dengesi; günlük geliştirmenin çoğu için yeterli.
- **Haiku** (4.5): en hızlı/ucuz; sınıflandırma, çıkarım, basit/tekrarlı iş.
- **Fable 5**: Opus üstü, en güçlü ama en pahalı; sadece gerçekten en zor,
  para-duyarsız işte.

## Fiyatlar — değer/maliyet tartısı için
Aşağısı **2026-06-27 itibarıyla**, $/1M token (girdi / çıktı):

| Model | Girdi | Çıktı | Göreli pahalılık |
|---|---|---|---|
| Haiku 4.5 | $1 | $5 | 1x (taban) |
| Sonnet 4.6 | $3 | $15 | ~3x |
| Opus 4.8 | $5 | $25 | ~5x |
| Fable 5 | $10 | $50 | ~10x |

> Kabaca: Sonnet ≈ 3× Haiku, Opus ≈ 5× Haiku. Bir işi Haiku yapabiliyorsa
> Opus'a vermek 5 kat pahalı demektir — değer üretmiyorsa verme.

## Davranış
- Token'ı para gibi harca; gereksiz okuma/çıktı/araç çağrısından kaçın (ponytail + caveman zaten yardım eder).
- Plan/karar gibi az-token-çok-değer işi lider yapar; hacimli/tekrarlı işi ucuz subagent'lara böl.
- Bir subagent spawn etmeden önce kısaca gerekçelendir: hangi model, neden o iş için yeterli ve en ucuzu.
