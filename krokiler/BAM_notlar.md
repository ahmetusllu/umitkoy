# BAM — kaynak ve ölçeksiz taslak

Güncelleme: Google Maps'te işletmenin Aralık 2023 fotoğrafı incelendi. Ahşap masa yüzeyi, BAM harfleri, oyun kutusu/kart siluetleri ve cam kupalar [bam_gorsel.glb](../modeller/bam_gorsel.glb) dosyasında ölçeksiz görsel varlık olarak modellendi. Kaynak fotoğraf/tarih bilgisi [fotoğraf gözlemlerinde](../kaynaklar/google_maps/gozlemler.json). Fotoğraf masa ayaklarını, kapıyı, cepheyi, terası, tam oturma düzenini, tezgâhı veya tavan aydınlatmasını göstermiyor. Aşağıdaki ölçü zinciri ve gerçek kapı işleri bu nedenle sürüyor.

Pilot seçimi [OSM POI](https://www.openstreetmap.org/node/14515567719) ile [resmî No:9 adresi](https://www.bamboardgame.com/contact-3) eşleşmesine dayanır. POI müşteri kapısı değildir. Nokta B08 OSM bina izinde kalır; kafenin tüm binayı kullandığı veya girişin belli bir cephede olduğu doğrulanmadı.

[BAM_olceksiz_taslak.svg](BAM_olceksiz_taslak.svg) yalnız ilişki şemasıdır. Dikdörtgen kutular mekân alanı, oda biçimi, mesafe veya yön göstermez. Gerçek kat planı için kapı eşiğine bağlı çevre ve köşegen ölçüleri alınmalıdır. Bir uzunluk ölçmek tüm mekânın dikdörtgen sayılmasına izin vermez.

| Bölüm | Mevcut kanıt | Çekim/ölçüm görevi |
|---|---|---|
| Giriş | No:9 adresi, kapı yok | Sokaktan gerçek kapıya kesintisiz video; eşiği iki bina köşesine bağla |
| Cephe | Bina izi var, cephe ayrıntısı yok | Dik görünüş ve iki yan açı; kapı/pencere/tabela ölçüleri |
| Teras | Girişle ilişkisi ve sınırı bilinmiyor | Bahçe kapısı, teras çevresi, kaldırım geçişleri ve sabit engeller |
| Tezgâh | Konum ve biçim bilinmiyor | Dört açıdan çek; en, derinlik, yükseklik ve kapıya uzaklığı ölç |
| Oturma | Ölçekli yerleşim yok | Dört köşeden genel fotoğraf; masa aralıkları ve net geçiş genişliği |
| Mobilya | Ölçü/sayı yok | Sandalyenin arka görünüşünü de çek; masa/sandalye ölçüleri |
| Aydınlatma | Tip ve yerleşim bilinmiyor | Lamba çapını, montaj/zemin yüksekliğini ve tavandaki yerini ölç |
| Dekor | Resmî site kutu oyunu kütüphanesinden söz eder | Raf konumu/boyutları ve izinli referans; kutu sanatını oyuna kopyalama izni ayrı |

Fotoğraftan metre ölçüsü veya harita izi çıkarılmadı. Görsel varlıklar kullanıcının son talimatıyla fotoğrafta görünen biçimlerden yaklaşık oluşturuldu; fotoğrafın kendisi doku yapılmadı. Kaynak fotoğrafa açık lisans veya izin atandığı iddia edilmez. Cep telefonunun kaba GPS noktası yerine yakın sabit köşelere göre ölçü kullanın; daire sınırındaki işletmeler için özellikle önemlidir.

İlk ölçü sonrası kapı eşiği `door-bam-01` gibi tek bir kimlikle dış ve iç sahnenin ortak anchor'ı olmalı. İç sahne dönüşümü bu noktaya ve ölçülmüş kapı yönüne bağlanmalı. Yerleştirme farkı, açıklık genişliği, eşik kotu, oyuncu kapsülü açıklığı ve engeller kayda dayalı toleranslarla sınanmalı. Şimdilik bu test **çalıştırılamaz**.
