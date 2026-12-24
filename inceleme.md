# Mutlukent 1950. Sokak — kaynak teslimi ve fotoğraf modelleri

Merkez **39.895371, 32.705662**, yarıçap **50 m**, çap **100 m**. Kullanıcı bağlantısı bu koordinata yönleniyor: [merkez](https://maps.app.goo.gl/dqBj2RHGrtqkr86T7). Araştırma ve açık harita indirme tarihi: **24 Aralık 2026**.

Bu teslim bütün dairenin **mevcut açık harita verisine dayalı dış mekân altlığını** ve tarayıcıda açılan metre ölçekli 3D kütle önizlemesini içerir. **Saha doğrulaması yapılmadı. Gerçek kaldırım ve sokak objeleri envanteri, pilotun gerçek kapısı ve iç planı eksiktir. Sokaktan iç mekâna kesintisiz gerçek rota henüz tamamlanmış veya doğrulanmış değildir.** Eksik öğeler koordinat veya ölçü uydurularak doldurulmadı.

## Google Maps fotoğraflarından eklenen modeller

Kullanıcının son talimatıyla Google Maps fotoğrafları görsel model referansı olarak işlendi. Tekil bağlantıları açılan ve görsel olarak incelenen **4 fotoğraftan 4 GLB model** üretildi: **DeLuna, The Cups Ümitköy, Bi’Kavanoz ve BAM**. İki fotoğraf müşteri, iki fotoğraf işletme hesabına aittir. Sekiz kategori/kafe matrisindeki **18 bölüm için görünen biçimler modellendi**, **14 bölüm fotoğrafta görünmediği için boş bırakıldı**. Tüm modeller ölçeksizdir; gerçek oda alanı ve harita dönüşümü atanmadı.

İnceleme ekranı [web/model-inceleme.html](web/model-inceleme.html), modeller [modeller/](modeller/), kategori ve kaynak tablosu [fotoğraf obje envanteri](krokiler/fotograf_obje_envanteri.csv), ayrıntılar [model notları](modeller/README.md) dosyasındadır. Kaynak fotoğraf, yükleyen ve tarih modelin yanında gösterilir. GLB kök metaverisi de aynı kaynağı taşır. Fotoğrafların tamamı taranmış değildir; Maps'in oturumsuz sınırlı görünümünde ulaşılabilen tekil fotoğraflar incelendi.

**Tezgâh bu dört fotoğrafın hiçbirinde görünmüyor; oluşturulmadı.** The Cups'ta görünen açıklık ve DeLuna'daki cam kapı biçimli açıklık görsel olarak modellendi; bunların gerçek dünya koordinatı, güncel ana müşteri kapısı ve kaldırım bağlantısı doğrulanmadı. DeLuna görsel iç mekân çalışmasının ilk örneğidir; BAM'ın saha pilotu ve açık harita konumu ayrı tutuldu.

**Bi’Kavanoz**, erişilen Google Maps kaydında “kalıcı olarak kapalı” işaretlidir. Ocak 2025 fotoğrafından üretilen model tarihî görünüm olarak etiketlendi; faal kafe sayısına eklenmedi. Kaynak ve tarih: [Google Maps gözlemleri](kaynaklar/google_maps/gozlemler.json).

## Bölge ve geometri

Güncel [OSM API kesiti](https://api.openstreetmap.org/api/0.6/map?bbox=32.7040,39.8941,32.7073,39.8967) ham haliyle [kaynaklar/osm_map.osm](kaynaklar/osm_map.osm) dosyasında tutulur. Her türetilmiş öğe OSM nesne adresi, sürümü ve nesne düzenleme zamanına bağlanır. Düzenleme tarihi saha gözlemi tarihi değildir. Önce denenen Overpass sunucuları erişim/zaman aşımı hataları verdi; araştırmada görülen eski kopya güncel geometriye karıştırılmadı.

| Katman | Elde edilen kayıt | Durum |
|---|---:|---|
| Daire | 1 | Kullanıcı merkezinden WGS84 elipsoidi üzerinde 50 m |
| Yol ekseni | 2 | 1950. Sokak ve isimsiz konut yolu |
| Bina izi | 9 | 4 tam iz, sınırda kırpılan 5 iz |
| Daire içi açık harita kafe POI | 1 | BAM; kapı konumu değil |
| Gerçek kafe kapısı | 0 konumlandırılmış | BAM için GeoJSON geometrisi `null` |
| Doğrulanmış kaldırım/bordür/rampa/kot | 0 | Saha ölçümü gerekiyor |
| Kayıtlı tekil ağaç ve sokak objesi | 0 | Veride bulunmadı; sahada yok anlamına gelmez |
| Çim/yeşil alan poligonu | 1 | OSM çim kaydının daireye giren kısmı; saha teyidi yok |
| Saha doğrulanmış yaya geçidi/kavşak | 0 | Tahminle işaretlenmedi |

Yol eksenleri [1950. Sokak / way 208695119](https://www.openstreetmap.org/way/208695119) ve [isimsiz yol / way 208695156](https://www.openstreetmap.org/way/208695156) kayıtlarından gelir. Daire içinde yaklaşık **58,969 m** ve **75,574 m** eksen uzunluğu bulunur. Genişlikler kayıtlı değildir. 1950. Sokak'ın daire içindeki OSM uç noktası diğer eksene bağlı değildir; sahada çıkmaz, özel geçiş veya eksik haritalanmış bağlantı olup olmadığı kontrol edilmelidir. Burada kavşak uydurulmadı.

OSM bina izleri oyun için yeniden kullanılabilir; cephe ayrıntılarını, gerçek bina yüksekliğini, kafenin kullanım sınırını veya iç duvarları vermez. BAM POI, [way 464055171](https://www.openstreetmap.org/way/464055171) içinde kalır (**B08**). Bu yalnız mekânsal çakışmadır; tüm yapının BAM tarafından kullanıldığı kanıtlanmış değildir. Kırpılmış iz alanı ile gerçek kafe iç alanı birbirine eşit sayılmadı.

[OSM çim poligonu / way 464055136](https://www.openstreetmap.org/way/464055136) dairenin güneydoğu kenarına girer; kırpılan kısmı `yesil_alan` katmanına ve `green_areas` sahne alanına aktarılmıştır. Bu kayıt tekil ağaç veya bitki türü bilgisi vermez. Önizleme yol genişliği ölçülmediğinden çim/yolun gerçek sınırı saha kontrolü ister.

Yollar, bina izleri ve tasarım yüzeyleri **50 m daireye göre kırpılmıştır**. Orijinal bina izleri yalnız kaynak ve sahne bağlamı için `original_geometry_xy` içinde tutulur; görüntülenen poligonlar kırpılmıştır. Üç yol kesim ucuna D04 sis/görüş sınırı tasarım kaydı eklenmiştir.

## Kafeler ve sınır kararı

**Kesin toplam faal işletme sayısı henüz belirlenemedi.** Açık haritada daire içinde **1 kafe POI** var. DeLuna ek aday, The Cups sınır/giriş kontrolü gereken işletme, Bi’Kavanoz Maps'te kapalı işaretli tarihî kayıt, Toast & Roast güncelliği belirsiz adres kaydı ve Lamas olası eski addır. CSV'nin altı satırı altı faal kafe anlamına gelmez.

| Kayıt | Daire ilişkisi | Kaynak / karar |
|---|---|---|
| BAM Board Game Cafe, No:9 | OSM POI 26,409 m içeride; kapısı belirsiz | OSM + [resmî site](https://www.bamboardgame.com/); pilot saha adayı |
| Cafe Bi’Kavanoz, No:8 | Rehber noktası yaklaşık 41,7 m; gerçek giriş belirsiz | Google Maps'te kalıcı olarak kapalı; Ocak 2025 tarihî fotoğraf modeli |
| DeLuna Cafe, No:12 | Rehber noktası yaklaşık 20,3 m; gerçek giriş belirsiz | İşletme profili + ikincil rehber; nokta model geometrisine aktarılmadı |
| The Cups Coffee House, No:4 | OSM POI 61,231 m dışarıda; müşteri girişi sınır açısından belirsiz | [Resmî iletişim](https://www.thecupscoffee.com/iletisim); ayrı sınır kontrolü |
| Toast & Roast, No:7 | Yalnız adres; güncel faaliyet ve konum bilinmiyor | Tabela ve işletme teyidi gerekiyor |
| Lamas Bistro&Cafe | The Cups ile olası eski ad/adres/telefon eşleşmesi | Ayrı faal işletme olarak sayılmadı; devir teyit edilmedi |

Adaylara ait kaynak zinciri ve belirsizlikler [kafe araştırmasında](kaynaklar/kafe_arastirmasi.md), sekiz görsel referans kategorisi ve somut çekim görevleri [kafe envanterinde](kafe_envanteri.csv) bulunur. Açık lisans atanmamış ikincil rehber noktaları yalnız keşif amaçlı metaveridir; GeoJSON veya 3D yerleşim kaynağı yapılmadı. Girişlerin daire üyeliği POI veya bina merkezine göre kesinleştirilmedi.

## Görsel referansların kullanımı

Her envanter kaydında Google Maps ad/adres araması ve Street View yakın panorama araması vardır. İncelenen dört kaydın `google_fotograflar` alanı artık **gerçek tekil Maps fotoğraf bağlantısıdır**; kalan iki kayıt arama bağlantısıdır. **Street View arama bağlantısı doğrulanmış panorama değildir**; pano ID, çekim tarihi, kapsam ve kapıya görüş henüz bilinmiyor. Bu durumlar CSV'de ayrı alanlarda yazılıdır. Arama bağlantılarının biçimi [Google Maps URL belgelerine](https://developers.google.com/maps/documentation/urls/get-started) dayanır.

Resmî Google Places/Street View API erişimi sağlanmadı. Açık Maps fotoğraf görüntüleyicisinde ulaşılan dört fotoğraf yerel keşif panelinde yükleyen/tarih ve asıl fotoğraf bağlantısıyla gösterilir. Fotoğraf pikselleri 3D dokuya konmadı; ahşap, kumaş, örgü ve karo görünümleri kodla yeniden çizildi. Kullanıcının son talimatı doğrultusunda görünen biçimlerden ölçeksiz 3D görsel varlıklar üretildi; metre ölçüsü veya sokak/bina harita geometrisi çıkarılmadı. Fotoğraflara açık lisans atanmadı. API kullanılacaksa [resmî Place Photos belgesindeki](https://developers.google.com/maps/documentation/places/web-service/place-photos) atıf gereksinimleri ayrıca uygulanmalıdır.

The Cups için [proje sahibinin portföyü](https://www.karma-works.com/the-cups) daha fazla görsel referans için adaydır. Kaynakta yazan 240 m², tek başına ölçekli kroki üretmeye yetmez. Bu teslimde galeri fotoğrafları incelenmedi ve modelleme izni doğrulanmadı. Referansların bulunması, oyunda kullanım izni anlamına gelmez.

The Cups Maps fotoğrafının başlığında **Eylül 2022**, çekim etiketinde **Ağustos 2022** yazdığı için iki tarih ayrı tutuldu. DeLuna fotoğrafı Kasım 2026, Bi’Kavanoz Ocak 2025, BAM Aralık 2023 etiketlidir. Bunlar güncel saha ölçüm tarihi sayılmaz. The Cups'ın Maps işletme noktası ile açık harita noktası farklı yerde görünüyor; Maps noktasıyla mevcut OSM sahnesi kaydırılmadı.

## Pilot ve ölçeksiz taslak

**BAM**, daire içindeki açık harita noktası ile resmî adres eşleştiği için ilk **saha belgeleme pilotu** seçildi. En iyi ölçülmüş kafe olduğu iddia edilmez; mevcut kafelerin hiçbiri doğrulanmış kapı, izinli yeterli iç görsel ve ölçekli plan standardını karşılamıyor. The Cups sınır ve izin/plan koşulları çözülürse alternatif olabilir.

[krokiler/BAM_olceksiz_taslak.svg](krokiler/BAM_olceksiz_taslak.svg) bir **ölçeksiz ilişki ve veri toplama şemasıdır**. Gerçek kat planı, oda biçimi veya mobilya yerleşimi çizmez. [Kroki notları](krokiler/BAM_notlar.md) ve [dekor/obje görev listesi](krokiler/BAM_dekor_objeler.csv) eksikleri somutlaştırır. Referans uzunluğu yokken iç alan, duvar uzunluğu veya mobilya sayısı atanmadı.

`pilot_sahne.json` ortak metre ölçeğini tanımlar: **X doğu, Y yukarı, Z güney**, merkez `[32.705662,39.895371]`; yatay dönüşüm WGS84 merkezli AEQD'dir. Gerçek kot bilinmediği için zemin Y=0 yalnız D05 önizleme varsayımıdır. Gerçek kapı ve iç plan yokken `door_anchor`, dış/iç kapı koordinatları, iç alan, iç geometri ve iç transform `null` kalır. Kapı eşleşmesi **`not_run`** durumundadır. İki bilinmeyen konum eşit sayılıp test başarılı işaretlenmez.

## 3D önizleme ve tasarım kararları

`web/` altında yerel Three.js kütüphanesiyle çalışan sessiz bir 3D inceleme ekranı vardır. Çalışma sırasında dış CDN veya Google medya bağlantısı gerektirmez. İnternet yalnız dış keşif bağlantıları açıldığında kullanılır. “Tasarım katmanları” kapatılınca kütle yükseklikleri ve öneri kaldırım/yol yüzeyleri gizlenir; OSM izleri kalır.

| Karar | Önizleme değeri | Gerçek veri durumu |
|---|---|---|
| D01 yol yüzeyi | 6 m genişlik | Ölçülmedi |
| D02 kaldırım önerisi | Her yanda en çok 1,5 m, görsel kot 0,15 m | Gerçek kaldırım/rampa/bordür ölçüsü değil; bina izleri bandı keser |
| D03 bina kütlesi | 6 m yükseklik | Cephe/kat sayısı kanıtı değil |
| D04 kesim uçları | Sis ile yumuşatma ve dairesel yürüme sınırı | Oyun tasarım kararı; gerçek duvar/bitki eklenmedi |
| D05 zemin | Y=0 düz yüzey | Gerçek topoğrafya ve düşey datum bilinmiyor |

“Teknik yürüyüş” **22,884 m** uzunluğunda yalnız D02 öneri bandını izler. 0,30 m yarıçaplı oyuncu kapsülünün bina izlerine çarpmaması ve dairede kalması geometrik/tarayıcı testinin konusudur. Bu, gerçek kaldırımın geçilebilirliğini veya kafe kapısına erişimi doğrulamaz. Önizleme işletme noktasına ışınlamaz veya varsayımsal iç mekâna sokmaz; kamu tarafındaki saha inceleme istasyonunda biter.

## Tamamlama için gereken ölçüler

1. **Önce kapı:** BAM'ın bahçe girişi ile müşteri kapısını ayır; eşiğin orta noktasını iki sabit bina köşesine göre ölç. Cep telefonu GPS'i tek başına kaldırım/kapı için yeterli kesinlik sağlamaz. Kapı yönü, net eni, yüksekliği ve eşik kotu kaydedilsin.
2. **Kesintisiz yaya hattı:** Sokak-kaldırım-kapı boyunca her 2 m ve her daralmada net geçiş genişliği; bordür, basamak, rampa eğimi, saksı/direk/teras mobilyası engelleri ölçülsün.
3. **İç plan:** Duvarlar ve en az bir köşegen ölçülsün; sabit tezgâh, oturma ve geçişler aynı eşik noktasına bağlansın. Hak sahibinden izinli cephe/iç fotoğraf alınsın.
4. **Dış mekân envanteri:** Tekil ağaç, sıra, çalı, saksı, bank, lamba, kutu, tabela, bariyer, durak, bisiklet parkı tam dairede gezilerek kaydedilsin. Tür bilinmiyorsa “tür belirsiz”; tahmini boy/taç değerleri tahmin olarak yazılsın.
5. **Diğer kafeler:** No:4/7/8/12 tabelaları ve gerçek girişleri doğrulansın; kapıların 50 m sınırına göre durumu çözülsün. Güncel ve eski işletme adları ayrılsın.

Öncelik ve kabul koşulları [saha_gorevleri.csv](saha_gorevleri.csv) dosyasında bulunur. Bu veriler gelince tek `door_anchor` kaydına dış ve iç sahne bağlanmalı, 3D kapsül ile sokak–kaldırım–kapı–iç mekân geçişi baştan sona sınanmalıdır. Pilot bu standardı sağlamadan diğer kafeler “tamamlandı” sayılmaz.

## Doğrulama ve teslim dosyaları

Geometri ve veri kökeni kontrolü: `scripts/dogrula.py`, sonuç: [dogrulama/geometri.json](dogrulama/geometri.json). Tarayıcı testi ve ekran görüntüleri: `scripts/tarayici_dogrula.py`, `dogrulama/tarayici.json`, `dogrulama/onizleme.png`, `dogrulama/plan.png`, `dogrulama/yuruyus.png`. Raporlarda `field_verified:false` ve `real_door_to_interior_route_verified:false` korunur; sayısal testlerin geçmesi bu iki eksikliği gidermez.

Fotoğraf modellerinin WebGL gösterimi, sekiz kategori, görünmeyen bölümlerin boş kalması, kaynak/tarih bilgisi, mobil yerleşim ve GLB dosya yapısı `scripts/fotograf_dogrula.py` ile sınanır. Sonuç [dogrulama/fotograf_modelleri.json](dogrulama/fotograf_modelleri.json), ekran görüntüleri `dogrulama/model_*.png` içindedir. Bu kontrol gerçek kapı veya metre kalibrasyonu doğrulaması değildir.

- [bolge.geojson](bolge.geojson): WGS84 koordinatlı, katman ve öğe kaynakları eklenmiş veri; tasarım katmanları ayrı adlandırılmıştır.
- [bolge_plani.svg](bolge_plani.svg): Kuzey, metre ölçek çubuğu, yol/bina izleri, BAM POI ve öneri bantları.
- [kafe_envanteri.csv](kafe_envanteri.csv): Altı araştırma kaydı; giriş alanları boş, referans ve çekim durumları ayrı.
- [krokiler/](krokiler/): Ölçeksiz veri toplama taslağı, kaynak ve obje görevleri.
- [pilot_sahne.json](pilot_sahne.json): Metre ölçeğinde açık harita sahnesi; gerçek kapı ve iç geometri bekliyor.
- [sokak_objeleri.csv](sokak_objeleri.csv): Şimdilik başlık satırı; sıfır açık harita kaydı yokluk iddiası taşımaz.
- [kaynaklar/kaynak_kaydi.json](kaynaklar/kaynak_kaydi.json): Kaynaklar, kullanım kapsamı ve ham OSM SHA-256 özeti.

Türetilen OSM veri katmanları **ODbL 1.0**, atıf **© OpenStreetMap contributors**. Lisans kaynağı: [OpenStreetMap telif/lisans sayfası](https://www.openstreetmap.org/copyright). Three.js MIT lisansı `web/vendor/THREE-LICENSE.txt` içindedir. Başka işletmelerin fotoğraflarına yeniden kullanım lisansı atanmadı.
