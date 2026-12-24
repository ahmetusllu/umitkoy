# Kafe araştırması — 24 Aralık 2026

**Bu dosya ilk keşif aşamasının kaydıdır.** Sonraki Google Maps fotoğraf incelemesinde dört tekil fotoğraf incelendi ve ölçeksiz görsel modeller üretildi. Güncel kategori durumları, kaynak atıfları ve tarihler [google_maps/gozlemler.json](google_maps/gozlemler.json) içindedir. Bi’Kavanoz Maps'te kalıcı olarak kapalı işaretlendi; aşağıdaki ilk aday sayımı faal işletme sayısı olarak kullanılmamalıdır. Güncel ana rapor: [inceleme.md](../inceleme.md).

Merkez: **39.895371, 32.705662**. İnceleme sınırı merkezden 50 m yarıçaplı dairedir. Koordinatlar işletme POI noktalarıdır; **müşteri kapısı sayılmaz**. Bu rapor saha gözlemi içermez. Yapı ve sokak geometrisi için Google/Yandex görüntülerinden çizim veya ölçüm yapılmadı. Makinece okunabilir kayıtlar: [kafe_adaylari.json](kafe_adaylari.json).

## Sonuç ve sayım

Güncel açık harita kesitinde daire içinde adı belirli **1 kafe POI** bulunuyor: Bam Board Game Cafe. No:8 Cafe Bi’Kavanoz ve No:12 DeLuna için iki ek işletme adayı bulundu; rehber noktaları daire içinde görünüyor, fakat açık lisanslı asıl koordinat kayıtları ve gerçek kapıları doğrulanmadı. No:4 The Cups’ın OSM POI’si sınırın dışında; müşteri girişinin daireye girip girmediği belirsiz. No:7 Toast & Roast yalnızca adresle bilinen, güncel faaliyeti belirsiz adaydır. Lamas, The Cups ile olası eski ad/adres eşleşmesidir; ayrı faal kafe olarak sayılmadı. **Dairedeki tüm gerçek girişlerin sayısı henüz kesin değildir.** [OSM BAM](https://www.openstreetmap.org/node/14515567719), [OSM cups](https://www.openstreetmap.org/node/12783536476), [Bi’Kavanoz rehber kaydı](https://tesekkurvar.com/firma/cafe-bikavanoz), [DeLuna rehber kaydı](https://tesekkurvar.com/firma/deluna-cafe), [Toast & Roast rehber kaydı](https://www.tumisyeri.com/toast-roast-0312-235-07-05), [2021 Lamas kaydı](https://www.kahvaltidanevar.com/lamas-bistrocafe-cankaya-ankara/).

| İşletme | Kaynak konumu | Daire ilişkisi | Giriş | Durum |
|---|---|---|---|---|
| Bam Board Game Cafe | OSM 39.8955262, 32.7054280 | POI yaklaşık 26.4 m içeride | Bilinmiyor | Adres ve işletme birincil kaynakla eşleşiyor |
| Cafe Bi’Kavanoz | İkincil rehber 39.895745, 32.705703 | Aday nokta yaklaşık 41.7 m içeride | Bilinmiyor | Yalnızca keşif; geometriye aktarma |
| DeLuna Cafe | İkincil rehber 39.895550, 32.705613 | Aday nokta yaklaşık 20.3 m içeride | Bilinmiyor | Yalnızca keşif; geometriye aktarma |
| The Cups Coffee House Ümitköy | OSM 39.8953474, 32.7049467 | POI yaklaşık 61.2 m dışarıda | Sınır kontrolü gerekiyor | No:4 resmî sitede doğrulanıyor |
| Toast & Roast | No:7 adresi; koordinat yok | Belirsiz | Bilinmiyor | Güncel işletme/saha kontrolü gerekiyor |

Tablodaki uzaklıklar merkez ve yayımlanmış POI koordinatları arasındaki yaklaşık yatay uzaklıklardır; kapı uzaklığı değildir. Açık harita kaynakları ODbL kapsamındadır. İkincil rehber kendi sayfasında Overture/OSM/Foursquare kaynaklarından söz eder, ancak tekil kaydın kökenini belirtmez; bu nedenle bu iki rehber koordinatına açık lisans atamadım. [OSM lisansı](https://www.openstreetmap.org/copyright), [rehberin kaynak bildirimi](https://tesekkurvar.com/firma/cafe-bikavanoz).

## Birincil kaynaklar ve pilot seçimi

**BAM:** İşletmenin [resmî iletişim sayfası](https://www.bamboardgame.com/contact-3) 1950. Sokak No:9 adresini ve +90 554 689 84 20 telefonunu yayımlar. [Resmî ana sayfa](https://www.bamboardgame.com/) kafenin kutu oyunu kütüphanesini tanıtır. Kaynak HTML’de [@bamcafe_](https://www.instagram.com/bamcafe_/) bağlantısı vardır. Ölçekli plan, kapı ölçüsü veya görsel yeniden kullanım izni bulunmadı. Daire içindeki açık harita kaydıyla işletme adresi eşleştiği için **saha belgelemesinde ilk pilot adayı BAM** olmalıdır. Bu seçim gerçek iç planın hazır olduğu anlamına gelmez.

**The Cups:** [Resmî iletişim sayfası](https://www.thecupscoffee.com/iletisim), Ümitköy şubesini 1950. Sokak No:4 ve 0312 236 36 50 olarak listeler. [Karmaworks’ın kendi proje sayfası](https://www.karma-works.com/the-cups), Ümitköy’deki The Cups için 2022 tarihli tamamlanmış proje ve 240 m² yüzey alanı beyan eder; proje galerisine bağlantı vardır. Görseller bu çalışmada incelenmedi. Bu tek alan değeri, dikdörtgen taban varsayımı yapmak veya ölçekli iç kroki çizmek için yeterli değildir. Görsellerin modelleme/kaplama için yeniden kullanım izni bulunmadı. Giriş sınır içinde doğrulanır ve proje sahibinden plan/izin alınırsa ikinci pilot adayı olabilir.

**Bi’Kavanoz ve DeLuna:** [Bi’Kavanoz işletme profili](https://www.instagram.com/cafebikavanoz/) ve [DeLuna işletme profili](https://www.instagram.com/delunacafe/) web okuma aracında açılmadı; doğrudan HTTP ile erişilen HTML meta açıklamalarında hesap adları ve sırasıyla 03122363607 / 0312 235 7393 telefonları görüldü. Bu, hesap kimliği için birincil kanıttır; adres, kapı, iç mekân ve güncel faaliyet doğrulaması değildir. Gönderi fotoğrafları indirilmedi veya ölçülmedi. Bi’Kavanoz’un bilinen bikavanoz.com alanına bu oturumda DNS erişimi sağlanamadı.

## Ek keşif kaynakları ve ad çakışmaları

- Bi’Kavanoz için [Düğün.com kaydı](https://dugun.com/soz-nisan-mekanlari/ankara/bikavanoz-cafe) No:8 adresi ve mekân galerisini gösterir. Galeri keşif bağlantısıdır; fotoğraflar incelenmedi ve yeniden kullanım izni doğrulanmadı.
- DeLuna için [Tripadvisor kaydı](https://www.tripadvisor.com.tr/Restaurant_Review-g298656-d19070905-Reviews-DeLuna_Cafe-Ankara.html) No:12 adresini destekler; kayıt doğrulanmamış olarak işaretlidir. Girişte ay biçimli oturma objesi anlatılır. Bu, sahada sorulacak bir ipucudur; objenin güncel varlığı, ölçüsü ve yeri bilinmiyor.
- Lamas’ın [13 Temmuz 2021 tarihli kaydı](https://www.kahvaltidanevar.com/lamas-bistrocafe-cankaya-ankara/) The Cups’ın resmî No:4 adresi ve telefonu ile eşleşir. İşletme devri doğrulanmadığı için “olası eski kayıt” olarak tutuldu; bağımsız güncel işletme sayılmadı.
- Toast & Roast için [No:7 rehber kaydı](https://www.tumisyeri.com/toast-roast-0312-235-07-05) ve [eski yorumlar içeren ikinci rehber](https://restaurantguru.com/ToastandRoast-Ankara) var. Güncel birincil doğrulama bulunmadı.
- Deren Amor için bulunan [işletme tanıtımı içeren kayıt](https://dugun.com/kina-ve-bekarliga-veda-mekan/ankara/deren-amor-event-house) 1964. Sokak No:22 adresini verir. [Keşif rehberi](https://tesekkurvar.com/firma/cafe-deren-amor) merkezden yaklaşık 425 m uzakta bir nokta gösterir; bu bölgenin kafe listesine alınmadı.
- Aynı güncel OSM kesitindeki Melek Cafem düğümü [2271529297](https://www.openstreetmap.org/node/2271529297), merkezden yaklaşık 120.2 m uzaktadır. Bina ve düğüm kayıtları tek işletmeye ait olabileceğinden çift sayılmamalıdır; bu 50 m daire listesine alınmadı.

## Fotoğraflar ve Street View bağlantılarının anlamı

JSON’daki her kayıt için Google Maps ad/adres arama bağlantısı üretildi. `photos_url`, aynı işletme aramasını açar; kullanıcının Fotoğraflar sekmesine geçmesi gerekir. **Doğrulanmış tekil fotoğraf veya galeri kimliği değildir.** `street_view_url`, yayımlanmış POI yakınında panorama arayan standart görüntüleyici bağlantısıdır. Koordinatı olmayan kayıtlarda merkez kullanılır. Panorama kapsamı, pano kimliği, çekim tarihi ve kapının görünürlüğü doğrulanmadı. [Google Maps URL arama belgeleri](https://developers.google.com/maps/documentation/urls/guide#search-action), [Street View görüntüleyici URL belgeleri](https://developers.google.com/maps/documentation/urls/guide#street-view-action).

Bu oturumda resmî Google Places/Street View API erişimi sağlanmadığı için atıflı fotoğraf API paneli açılmadı. Google fotoğraf/panorama dosyaları indirilmedi; keşif ekranı için haricî bağlantılar sağlandı. Oyunun ölçüleri, krokisi, kaplaması ve geometri üretimi için bunlar kaynak olarak işaretlenmedi.

## Her kafe için ölçü ve çekim görevleri

1. Gerçek müşteri kapısını işaretle; kaldırımdan kapıya kadar kesintisiz video çek. Bahçe kapısı ve bina kapısı ayrıysa ikisini de kaydet.
2. Kapı GPS koordinatını ve sabit bir bina köşesine uzaklığını al; noktanın daire içi/dışı durumunu bu ölçüyle yeniden hesapla.
3. Kaldırımın en dar geçilebilir genişliğini; ağaç, saksı, direk ve teras mobilyasının etkisini ölç. Bordür, eşik, basamak ve rampanın yükseklik/eğim ölçülerini kaydet.
4. Cepheyi karşıdan ve iki yandan ölçü çubuğuyla çek. Kapı net eni, kapı yüksekliği ve pencere açıklıklarını ölç.
5. İç mekânın çevre kenarlarını ve en az bir köşegenini ölç. Kapı eşiğini dış ve iç ölçümde aynı ortak nokta olarak kullan; tezgâh ve oturma alanını buna göre bağla.
6. Masa ve sandalyeyi ön, yan ve arkadan çek; en/derinlik/yüksekliklerini ölç. Lambanın çapını ve zeminden yüksekliğini ölç. Duvar dekoru ve aydınlatma konumlarını kaydet.
7. Fotoğrafları çeken hak sahibinden ve mekânı belgelemeye yetkili kişiden modelleme/oyunda kullanım iznini yazılı kaydet. Paylaşılabilir bir referans ölçüsü yoksa yalnızca “ölçeksiz” taslak üret.

Mevcut kaynaklar gerçek kapı ve iç mekân koordinatlarını bağlamak için yeterli değildir. Bu veri eksikleri giderilmeden sokak–kaldırım–kapı–iç mekân rotası “gerçekte doğrulandı” olarak işaretlenemez.
