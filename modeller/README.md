# Google Maps fotoğraflarından görsel modeller

Tarayıcıda `http://127.0.0.1:8765/web/model-inceleme.html` açın. Sayfada dört kafe, sekiz kategori, incelenen fotoğraf ve yükleyen/tarih bilgisi bulunur. Bütün model veya tek kategori görüntülenebilir. GLB dosyaları Blender, Godot ve Three.js gibi glTF 2.0 destekleyen araçlarda açılır.

| Dosya | Fotoğraftan aktarılanlar | Kaynak |
|---|---|---|
| `deluna_gorsel.glb` | Camlı bahçe bölümü, cam açıklık, desenli karo, ağaç çevresi ahşap halka, örgülü/ahşap koltuklar, yuvarlak masalar, örgü sarkıtlar | Gaye Yanar, Google Maps, Kasım 2026 |
| `cups_gorsel.glb` | Açık renk cephe, siyah doğrama, cam açıklık ve açık kanat, üç çizgili tente, yazı, sahanlık ve oval duvar aplikleri | The Cups Coffee House Ümitköy işletme hesabı; fotoğraf başlığı Eylül 2022, çekim etiketi Ağustos 2022 |
| `bikavanoz_gorsel.glb` | Camlı bahçe, krem kirişler ve küçük sıcak ışıklar, çiçek desenli sandalyeler, ayaklı masalar | Özge Köktürk, Google Maps, Ocak 2025; işletme Maps'te kalıcı olarak kapalı işaretli |
| `bam_gorsel.glb` | Ahşap masa üstü, üç boyutlu BAM harfleri, oyun kutusu/kart siluetleri ve cam kupalar | Bam Board Game Cafe işletme hesabı, Google Maps, Aralık 2023 |

**Bunlar ölçeksiz görsel varlıklardır.** Fotoğraftaki görünür ilişkiler örnek bir düzende gösterilir. Gerçek salon planı, toplam mobilya sayısı, alan, metre ölçeği veya haritadaki giriş konumu doğrulanmış değildir. GLB araçları koordinat birimlerini metre gibi yorumlayabilir; buradaki nominal model biriminin gerçek mekândaki metre karşılığı bilinmiyor. Oyun dünyasına yerleştirmeden önce referans ölçüyle kalibre edin. `world_transform`, `unit_scale_to_metres` ve `interior_area_m2` bilinmeyen olarak korunur.

GLB kökünün `extras` alanında kaynak kimliği, tekil Google Maps fotoğraf bağlantısı, yükleyen ve tarih yer alır. Alt bileşenler kategori ve kaynak kimliği taşır. Metre ölçeğinde `pilot_sahne.json` yalnız bu varlıkların dosyalarına referans verir; gerçek kafe iç geometri/kapı koordinatını bunlardan türetmez.

Fotoğraf pikselleri 3D model dokusu yapılmadı. Ahşap, çiçekli kumaş, örgü ve karo desenleri kodla yeniden çizilmiş görsel yorumlardır. Oyun kutularının ticari kapak/kart çizimleri kopyalanmadı. Fotoğraflara açık lisans veya kullanım izni atandığı iddia edilmez; inceleme panelinde kaynak atfı korunur.

Bu dört fotoğrafta **tezgâh görünmüyor**. İlgili kategoride geometri üretilmez. BAM'ın giriş/cephe/teras/oturma/aydınlatma bölümleri, The Cups'ın iç mobilyası, Bi’Kavanoz'un dış cephesi ve DeLuna'nın dış cephesi de mevcut fotoğraflardan tamamlanamaz. Ayrıntılı durum: [fotoğraf obje envanteri](../krokiler/fotograf_obje_envanteri.csv), [kaynak gözlemleri](../kaynaklar/google_maps/gozlemler.json).

Kayıtlı gözlemlerden veri dosyalarını yeniden üretmek ve GLB'leri tarayıcıda sınayarak dışa aktarmak için:

```bash
.venv/bin/python scripts/fotograf_verisi.py
.venv/bin/python scripts/uret.py
.venv/bin/python scripts/fotograf_dogrula.py
```

Son komut Playwright Chromium ve sistem kütüphaneleri gerektirir. Fotoğraf tekrar indirmez. Çıktısı `dogrulama/fotograf_modelleri.json` dosyasındadır.
