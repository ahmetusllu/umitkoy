# BAM için ayrıntılı Google Maps fotoğraf araştırması — 24 Aralık 2026

## Somut sonuç

Mevcut tek kapak fotoğrafından farklı bir erişim yolu bulundu: fotoğraf görüntüleyicisindeki **Bam Board Game Cafe yükleyen bağlantısının herkese açık katkıcı profili**. Bu profil, **Mutlukent 1950. Sokak No:9** yer grubunda **5 fotoğraf girdisi** gösterdi. Beş girdi normal Maps arayüzüyle ayrı ayrı açılıp Google-hosted görüntüleri alındı. **İçerik özeti SHA-256 ile tekilleştirilince toplam 3 benzersiz görüntü var; bunlardan 1'i mevcut kapak, 2'si yeni tezgâh görüntüsü.** Beş küçük resim veya beş farklı CDN adresi beş yeni fotoğraf sayılmadı.

Birincil kaynak: [BAM herkese açık katkıcı fotoğrafları](https://maps.google.com/maps/contrib/111658386981315154898/photos). Görüntüleyicide yükleyen adı **Bam Board Game Cafe**, tarih etiketi **Aralık 2023**; profil grubu adresi **Mutlukent, 1950. Sk. no:9, 06800 Çankaya/Ankara** idi. Bunlar işletme hesabı fotoğraflarıdır; müşteri fotoğrafı olarak etiketlenmemelidir. Oturum açma, özel tarayıcı oturumu veya engel aşma kullanılmadı.

## İşe yarayan yöntem

1. Mevcut `CIHM0ogKEICAgICV5MqehQE` tekil fotoğrafı normal Google Maps görüntüleyicisinde açıldı.
2. Fotoğrafın üstündeki yükleyen adı bağlantısı DOM'da `https://maps.google.com/maps/contrib/111658386981315154898` olarak görüldü.
3. Bu bağlantının normal **Fotoğraflar** sekmesi açıldı. İşletme kaydının oturumsuz sınırlı görünümünde görünmeyen katkıcı fotoğraf grubu burada listelendi.
4. Her küçük resim tek tek açıldı; görüntüleyici bağlantısı, görünen yükleyen/tarih metni, Google görsel adresi ve yerel dosya kaydedildi.
5. Eski fotoğrafla ve birbirleriyle SHA-256 eşitliği karşılaştırıldı. Aynı içeriğin `grass-cs` ve `gps-cs` gibi farklı Google CDN adresleriyle gelmesi tekilleştirmeyi değiştirmedi.

Makinece okunabilir tam kaynaklar: [bam_yeni_adaylar.json](bam_yeni_adaylar.json). Eski dört referans dosyasına ve mevcut model kataloğuna bu araştırma tarafından dokunulmadı.

## Beş girdinin tekilleştirilmiş durumu

| Profil girdisi | Görüntü kimliği | Yerel dosya | Sonuç |
|---|---|---|---|
| 01 | `CIHM0ogKEICAgICV5MqehQE` | `derin_arastirma/bam_ek_01.jpg` | Eski masa/oyun kutusu kapak fotoğrafıyla aynı dosya |
| 02 | Tekil kimlik yakalanamadı; doğrudan Google görsel adresi kaydedildi | `derin_arastirma/bam_ek_02.jpg` | Eski kapakla aynı dosya; yeni fotoğraf sayılmadı |
| 03 | `CIHM0ogKEICAgICV5PyitwE` | `derin_arastirma/bam_ek_03.jpg` | **Yeni içerik: tezgâh yakın görünüşü** |
| 04 | `CIHM0ogKEICAgICV5IjKfA` | `derin_arastirma/bam_ek_04.jpg` | 03 ile aynı dosya; alternatif Maps kimliği olarak tutuldu |
| 05 | `CIHM0ogKEICAgICV5Iiidg` | `derin_arastirma/bam_ek_05.jpg` | **Yeni içerik: tezgâhın geniş ön görünüşü** |

03/04 dosya özeti: `1b2fde1c50da469904deb78f157a959bc5c8bf08862dc68ccd409c02cf8a8d12`.

05 dosya özeti: `c0af78825801e05f5be6fa5084fd160f970b9179810848566e93c5b555360a3b`.

Eski kapak/01/02 dosya özeti: `1322a58e8e9c82e7630405237c7e173dda7396e1966a63547bd9c25c3d5b9dee`.

## Yeni fotoğraflarda gerçekten görülenler

### 03 — Tezgâh yakın görünüşü

[Google Maps fotoğrafı](https://www.google.com/maps/contrib/111658386981315154898/photos/@39.895454,32.705432,3a,75y,90t/data=!3m7!1e2!3m5!1sCIHM0ogKEICAgICV5PyitwE!2e10!6shttps:%2F%2Flh3.googleusercontent.com%2Fgps-cs%2FAAjk-COE0wZT1Tdt3Mf7YG0ugscAaajGjoZeezUbcRvRlspy-Z4wMn9Lz6Z46JpDeUFROr_jZXuW3vnD2uyKxiZ3xoQSyAQFxoESNB3IP29tZ8Z1KlZAkio_MaLO6nJkQw3NTQbD-2Ipyw%3Dw365-h486-k-no!7i1200!8i1600!4m3!8m2!3m1!1e1?entry=ttu&g_ep=EgoyMDI2MTIxNi4wIKXMDSoASAFQAw%3D%3D), [yerel referans](derin_arastirma/bam_ek_03.jpg).

Açık gri, parlak ve ön kenarı yuvarlatılmış bir tezgâh yüzeyi üzerinde figürler ve kask biçimli bir obje görülüyor. Arkada siyah menü panelleri; kahve makinesi/blender benzeri ekipman, pompa şişeleri ve siyah davlumbaz görülüyor. Gri duvar ve tavanda yuvarlak gömme ışık seçiliyor. Bu fotoğraf servis bölümünü ve dekor ayrıntısını belgeler; kapı, cephe veya salonun bütününü göstermez. Ekipmanın kesin modeli ve ölçüsü bu fotoğraftan atanmadı.

### 05 — Tezgâh geniş ön görünüşü

[Google Maps fotoğrafı](https://www.google.com/maps/contrib/111658386981315154898/photos/@39.895454,32.705432,3a,75y,90t/data=!3m7!1e2!3m5!1sCIHM0ogKEICAgICV5Iiidg!2e10!6shttps:%2F%2Flh3.googleusercontent.com%2Fgps-cs%2FAAjk-COltzHNR-mmNIPFjO3pqbyiMpdQhgxOwSRpN3j9hFwAdgj6-OjM-9O-V9q7t4wXq4bfpuVGHIzNYZlBZ48RhxolXopdEuvP4MNNF0qrzl7kfrH1KSKpEgFLmT41GuLnknlIfzQ%3Dw365-h273-k-no!7i1288!8i966!4m3!8m2!3m1!1e1?entry=ttu&g_ep=EgoyMDI2MTIxNi4wIKXMDSoASAFQAw%3D%3D), [yerel referans](derin_arastirma/bam_ek_05.jpg).

Önde camlı teşhir/dolap, ince beyaz LED ışık çizgisi, cam üst/arka bölümde ahşap BAM harfleri görülüyor. Arka duvarda koyu çerçeve içindeki menü panelleri ve ortada açık raflar, sağda siyah davlumbaz var. Tavanda üç parlak, yuvarlak gömme ışık görülüyor. Bu görüntü **tezgâh** ve **aydınlatma** kategorilerini, önceki tek kapaktan farklı biçimde destekler. Kapının konumu veya tüm salon yerleşimi bu fotoğraftan çıkartılmamalıdır.

## Ek araştırmalar ve elenen kaynaklar

- Doğrudan kafe adı, eski adı **BAM Akademi Cafe**, Google yer kimliği `/g/11j8zh3vg6`, sayısal yer kimliği ve `lh3.googleusercontent.com`/`maps/contrib` kelimeleriyle aramalar yapıldı. Yeni, bağımsız bir müşteri katkıcı profili bunlardan doğrulanamadı.
- [SageNearby kaydı](https://sagenearby.com/tr/detail/bam-board-game-cafe) normal HTTP ile açıldı: sayfada fotoğrafların orijinal Google bağlantısı veya tekil Google fotoğraf kimliği bulunmadı. Kendi CDN görüntüsü Google diye etiketlenmedi.
- [Restaurant Guru BAM kaydı](https://restaurantguru.com/BAM-Akademi-Cafe-Ankara) ve İspanyolca AMP sayfası doğrudan istekte 503 verdi. Arama motorunda görülen iç/tezgâh küçük resimleri tekil Google aslına bağlanamadığı için sayıya eklenmedi.
- [AnkaraKahve BAM kaydı](https://ankarakahve.com/firma/bam-board-game-cafe) içindeki Google görsel DNS/prefetch ve kodlanmış görsel bağlantıları kontrol edildi. İlgili Google görsellerinin bazıları başka kafelerin yakın işletme kartlarıydı; BAM görseli diye kullanılmadı.
- [İşletme adı değişikliği forum başlığı](https://www.r10.net/google-haritalar/3622287-google-isletme-ismimi-degistiriyorum-fakat-google-maps-e-yansimiyor.html) eski/yeni adı ve Google Maps paylaşım bağlantısını içeriyor; bu yeni fotoğraf kaynağı değildir.

## Açık kalan eksikler

Bu araştırmada **BAM'ın tam dış cephesini, müşteri ana girişini, terasını veya tüm oturma alanını gösteren yeni bir Google fotoğrafı doğrulanmadı**. Buna karşılık önceki “tezgâh görünmüyor” durumu BAM için artık güncel değildir: iki yeni benzersiz Google-hosted fotoğraf tezgâh ve tavan aydınlatmasını açıkça gösterir. Kaynak fotoğraflar Aralık 2023 etiketli olduğundan güncel saha görünüşü olduğu iddia edilmez. Geometrik ölçek ve kapı dünya koordinatı bu fotoğraflardan doğrulanmadı.
