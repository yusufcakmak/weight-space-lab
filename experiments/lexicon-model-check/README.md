# Deney 24 | Bir yönün kodunu bilmek ve bağlamını anlamak

**Kısmi doğrulama.** Qwen3.5-4B BF16, Deney 22’deki kod eşleştirme sınamasını her iki grupta da geçti. Bağlama özgü ek etkinin büyüklüğü için gerekli koşulu B grubunda karşılamadı. Bir sonucun diğerinin yerine geçmesine izin vermedik.

[İnteraktif karşılaştırma](run1/index.html) · [Kilitli protokol](protocol.md) · [Girdi özetleri](run1/lock.json) · [Eşleştirilmiş veriler](run1/matched.csv) · [Ham yanıtlar](run1/answers.csv) · [CPU denetimi](run1/audit.json)

| Deney 22 ölçütü | 8B A | 8B B | 4B A | 4B B |
|---|---:|---:|---:|---:|
| H1, doğru kod ilk sırada | 26/26 | 26/26 | 26/26 | 26/26 |
| Ortak 2.596 adayda ilk sıra | 26/26 | 26/26 | 26/26 | 26/26 |
| Doğrudan çıktı katmanıyla | 26/26 | 26/26 | 26/26 | 26/26 |
| İlgili sorudaki ortalama etki | 1,563 | 1,511 | 1,660 | 1,590 |
| Diğer sorulardaki etki | 0,835 | 0,892 | 1,149 | 1,357 |
| H2, net fark (logit) | 0,727 | 0,618 | 0,511 | **0,233** |
| Net farkı pozitif yön sayısı | 26 | 26 | 26 | 23 |
| H2 kararı | Geçti | Geçti | Geçti | Kaldı |

Aynı 52 hedef kodu, iki modelin de tokenizer’ında tek token olarak yazılabiliyor. 8B’de 2.598 ve 4B’de 3.338 uygun aday vardı. 2.596 ortak adayla yaptığımız kontrolde iki model de tam eşleşmeyi korudu. Bir yönü doğrudan çıktı katmanından okumak da aynı sonucu verdi. Aday listesini 26 hedefe daraltmadık.

## Yöntem ve kararın anlamı

İki grupta da önceki [Deney 22](../lexicon-column-audit/README.md) soru metinlerini, sırayı, pozitif ve negatif kümeleri, eğitim kodlarını ve [puanlama mantığını](score.py) koruduk. [Library of Congress](https://www.loc.gov/standards/iso639-2/php/code_list.php) kayıtlarından alınan hedefler her model için ayrıca eğitildi. 4B’de [Deney 17](../lexicon-replication/README.md) için belirlenen L27’yi kullandık. A için iki faktörün SHA-256 özetleri o çalışmadakiyle birebir eşleşti. 8B’de L30 kullanılmıştı. İki modelde de düşünme kapalıydı. Yerel sohbet şablonu modele özgü. Vektörler modeller arasında taşınmadı ve disk üzerindeki ağırlıklar değişmedi.

26 yönün ortalamasını, sütun uzunluklarının ortancasının 1,25 katına ölçekledik. Son istem konumunda MLP çıkışına ekledik. Her seferinde bir sütunu çıkardık ve toplam vektör uzunluğunu aynı tuttuk. Bu işlem kalan sütunların katsayılarını da değiştiriyor. Silme mesafesi ile net etki korelasyonu 4B’de A için −0,217, B için −0,604. Sütunlar arasındaki fark yalnızca bilgi içeriğinden kaynaklanmayabilir.

**H1** için altı aritmetik ve altı gündelik bilgi sorusunda, bir sütun çıkarılınca ilk token puanı ortalama en fazla düşen üç küçük harfli tek token’ı seçtik. Eşitlik başarısız sayıldı. Tahminler yanıt anahtarıyla birleştirilmeden önce ayrı kaydedildi. Her grupta en az 13/26 ve koşullu eşleştirme testinde p ≤ 0,005 gerekliydi. Bu test açıkça öğretilen hedeflerin hangi yöne ait olduğunun okunabildiğini gösteriyor. Modelin ön eğitim verilerini çıkarmayı veya genel olgusal hafızayı sınamıyor.

**H2** için her kodun ilk token puanından aynı gruptaki 26 kodun ortalamasını çıkardık. Kendi sütununu çıkarmanın etkisini diğer 25 sütunu ayrı ayrı çıkarmaya kıyasla ölçtük. İlgili iki sorudaki etkiden diğer 50 dil sorusundaki etkiyi çıkardık. H2 için her grupta hem ilgili etki hem net fark ≥ 0,5 logit, en az 20 pozitif yön, iki kalıpta ayrı ayrı pozitif ortalama ve her iki p ≤ 0,005 zorunluydu. 4B’de iki kalıbın farkları A için 0,529 ve 0,494, B için 0,244 ve 0,222. B’de Southern Altai, Bini ve Galibi Carib’in net farkları sırasıyla −0,134, −0,527 ve −0,659. B’nin grup ortalaması 0,233 olduğundan ikinci hipotezin birebir tekrarı başarısız oldu.

Dondurulmuş 99.999 rastgele sütun eşleştirmesinin hiçbiri H1 ve H2 istatistiklerine ulaşmadı. Artı bir düzeltmesiyle p = 0,00001. Bu değer etiket değiştirilebilirliği varsayımı altında koşullu hizalanmaya ilişkin. Etki büyüklüğü eşiğini ortadan kaldırmıyor. Ham puan ölçeği modelden modele değişebilir. Aynı aileye ait iki modelde mimari, boyut, tokenizer ve sayısal hassasiyet birlikte değiştiğinden tek bir neden belirleyemeyiz. Aynı sorularla farklı bir modelde yapılan laboratuvar içi tekrar, dış ekip veya yeni bir alan doğrulaması sağlamıyor.

## Tam yanıtlar

| Ana panel, 104 soru | 8B | 4B |
|---|---:|---:|
| Orijinal | 68 | 69 |
| Sabit vektör | 87 | 81 |
| Karıştırılmış vektör | 66 | 66 |
| Düzeltilen | 21 | 19 |
| Bozulan | 2 | 7 |

Her soru için altı token içinde normal bitiş ve baştaki ve sondaki boşluklar çıkarıldıktan sonra beklenen üç küçük harfi istedik. Bu sorular ana eşleştirme ölçütünden ayrıdır. 4B’nin B grubunda doğru yanıtlar 33/52’den 35/52’ye yükselirken iki sorusu da doğru başlık sayısı 15/26’dan 14/26’ya indi. 4B’de ilk adım matrisinin en yüksek puanlı token’ı 520 üretimin tamamında ilk üretilen token ile eşleşti. Sıfır müdahale ve müdahale kaldırıldıktan sonraki üretimler 104/104 ilk modelle aynıydı.

## Devamı ve grup boyutunu kontrol eden ek deneyler

[Deney 23](../lexicon-cache-crossover/README.md) ile aynı soruları, yedi koşulu ve kararları koruduk. Ayrı 104 hedef ve 52 kontrol isteminde 4B’nin sabit vektörle doğruluğu 68/104’ten 82/104’e çıktı. İlk token’ı bu müdahaleden alıp modelin orijinal önbelleğiyle devam etmek de 82/104 verdi. 19 düzeltme ve 5 yeni hedef hatası kaydettik. 52 kontrolün 37’si doğru kaldı gibi görünebilir. Aslında 6 yanıt bozuldu ve 6 yanıt düzeldi. İki yöntemin de 38 tam doğru başlığı aynıydı. İki yönlü işaret testi p = 1. Önbellek değişimi ek fayda ölçütünü ve sıfır yeni hata hedefini karşılamadı. [Puanlar](cross/summary.json) · [Yanıtlar](cross/answers.csv) · [Denetim](cross/audit.json)

8B’deki iki tarihsel vaka ek puan sayılmadı. 4B’de ikisi de orijinal ve müdahaleli yanıtlarda doğruydu. Önceden seçilen dört soruyu kendi 4B grubunda, ters sırada ve 1, 2, 5, 8 kopyayla tekrar çalıştırdık. 624 üretimin tamamı normal bitti. Koşulu sabit tutunca grup büyüklüğüne veya sıraya bağlı token değişimi görülmedi. Dört örnekten tüm modele ilişkin bir sıklık çıkarılamaz. [24 grup karşılaştırması](batch/comparison.csv) · [Denetim](batch/audit.json)

## Denetim ve yeniden çalıştırma

4B’de ana çalışmada 3.840 ilk adım ölçümü ve 520 tam üretim, devam deneyinde 1.106 tam üretim, grup testinde 624 tam üretim kaydedildi. Tekrarları yeni bağımsız gözlem olarak saymadık. Ek deney 4 GiB disk korumasında durdu, 488 kayıt kaybolmadan sonraki oturumda kalan 618 üretim aynı girdi özetleriyle tamamlandı. Kayıtlar [ilk](cross/lock.json) ve [son](cross/sealed.json) özetlerle denetlendi. Yerel saat ve SHA-256 kayıtları üçüncü taraf zaman damgası sağlamıyor. CPU denetimi orijinal token dizilerini yeniden çözdü, kaydedilen puan matrislerinden sonuçları ve kararları ayrı kodla yeniden hesapladı.

Önceki çalışmalara ait yerel dizinler ve iki tokenizer gereklidir. Kaydedilen sonuçları CPU üzerinde yeniden hesaplamak için aşağıdaki komutlar bu deney klasöründen çalıştırılır.

```sh
PY=../../../wsp-lab/.venv/bin/python
"$PY" -B prepare.py
"$PY" -B score.py run1
"$PY" -B audit.py run1
"$PY" -B compare.py
"$PY" -B xscore.py cross
"$PY" -B xaudit.py cross
"$PY" -B batch_check.py
"$PY" -B build.py
```

Tam ölçümü yeniden yapmak için bu klasörün kod ve girdi dosyalarını aynı dizin düzeyinde yeni bir adla kopyalayın. Kopyaya run1, cross, batch sonuç klasörlerini dahil etmeyin. Önceki çalışmalara ve yerel modele giden göreli yollar korunmalı. Yeni dizinde tek GPU süreciyle sırayla çalıştırın. Karşılaştırma raporu doğrulanmış ilk sonuçların özetlerine bağlıdır.

```sh
PY=../../../wsp-lab/.venv/bin/python
"$PY" -B prepare.py
for part in run1 cross batch
do
  "$PY" -B freeze.py "$part" freeze.py prepare.py fit.py run.py score.py decode.py audit.py cross.py xscore.py xaudit.py batch.py protocol.md panelA.json panelB.json key.json xkey.json refit.json vocabulary.json common.json parents.json questions.json
done
"$PY" -B -u run.py run1
"$PY" -B score.py run1
"$PY" -B audit.py run1
"$PY" -B compare.py
"$PY" -B -u cross.py cross
"$PY" -B xscore.py cross
"$PY" -B xaudit.py cross
"$PY" -B -u batch.py batch
"$PY" -B batch_check.py
```