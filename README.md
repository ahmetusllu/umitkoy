# Mutlukent — 100 m saha atlası

İlk teslim: kaynaklı dış mekân altlığı ve tarayıcı 3D önizlemesi. **Gerçek kapı, kaldırım ölçüleri, sokak objeleri ve iç plan için saha verisi gerekiyor.** Tamamlanma durumu ve tüm sınırlamalar [inceleme.md](inceleme.md) dosyasında.

Güncelleme: **Google Maps fotoğraflarından dört ölçeksiz 3D görsel model** eklendi. İnceleme ekranı: **http://127.0.0.1:8765/web/model-inceleme.html**. Hazır GLB dosyaları ve kapsamı: [modeller/README.md](modeller/README.md). Fotoğrafta görünmeyen kategoriler boş bırakılır; bu modeller gerçek kat planı veya metre kalibrasyonu sağlamaz.

Klasörün kökünde çalıştırın:

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

Tarayıcıda **http://127.0.0.1:8765/web/** açın. `file://` ile açmak yerine HTTP kullanın. Sürükleyerek döndürün, tekerlekle yaklaşın. Üstten plan ve tasarım katmanı anahtarı vardır. Teknik yürüyüşte W/S veya ↑/↓ ile ilerleyin, A/D ile bakın; bu öneri bandı denemesidir, gerçek kafe girişi henüz yoktur. Mobilde plan ve döndürme çalışır; yürüyüş klavye gerektirir.

Üretim ve geometri kontrolü:

```bash
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python scripts/uret.py
.venv/bin/python scripts/dogrula.py
```

`uret.py` kayıtlı OSM kesitinden çalışır; kendiliğinden güncel harita indirmez. Ölçekli iç plan üretmez. Yeniden veri alınırsa `kaynaklar/osm_map.osm`, indirme tarihi ve kaynak kaydı birlikte güncellenmelidir.

Tarayıcı doğrulaması için Playwright Chromium ve sistem kütüphaneleri gerekir:

```bash
.venv/bin/python -m playwright install chromium
.venv/bin/python scripts/tarayici_dogrula.py
```

Three.js **0.182.0**, yerel modüller, GLTFExporter ve MIT lisansıyla `web/vendor/` içindedir. İki inceleme ekranı da yerel dosyalardan çalışır. İncelenen dört fotoğrafın Maps düğmeleri tekil fotoğrafa gider; diğer kayıtlar için arama bağlantıları korunur. Street View kapsamı doğrulanmadı.
