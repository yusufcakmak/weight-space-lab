# Deney 23 | İlk seçimi ve yanıtın devamını ayırmak

**İki ölçüt de geçilmedi.** Orijinal önbelleğe dönmek bir kontrol kaybını giderdi. Hedeflerdeki yeni hata sürdü. Sabit müdahaleye göre iki sorusu da doğru başlık sayısı artmadı.

[İnteraktif rapor](run1/index.html) · [Girdi özetleri](run1/lock.json) · [Önceden belirlenen ölçütler](protocol.md) · [Ham yanıtlar](run1/answers.csv) · [Puanlar](run1/summary.json) · [Bağımsız hesaplama](run1/audit.json)

| Koşul | Hedef /104 | İki soru /52 | Kontrol /52 | Yeni hata (hedef, kontrol) |
|---|---:|---:|---:|---:|
| N · Orijinal | 70 | 28 | 34 | 0, 0 |
| E · Sabit yön | 89 | 40 | 44 | 1, 1 |
| F · İlk seçim E, devam N | 89 | 40 | 45 | 1, 0 |
| C · İlk seçim N, devam E | 70 | 28 | 33 | 0, 1 |
| H · Karıştırılmış vektör | 70 | 29 | 34 | 0, 0 |

F koşulunda A hedefleri 34/52’den 44/52’ye, B hedefleri 36/52’den 45/52’ye çıktı. Toplamda 20 yanıt düzeldi, bir yanıt bozuldu. Kontrollerde 11 yanıt düzeldi, orijinal 34 doğru yanıtın tamamı korundu. E ve F için 40 tam doğru başlık birebir aynıydı, eşleştirilmiş işaret testi p = 1. Başlık düzeyinde ek fayda bulamadık. 156 yeni sorunun 110’unda iki model koşulunun ilk seçimi aynıydı. Yedi koşuldaki 1.106 üretimin tümü normal bitti, sıfır vektör ve müdahale kaldırıldıktan sonraki token dizileri 158/158 aynıydı. Ana çalışma bir defada tamamlandı.

## Dört örneği açıklayan ek kontrol

Önceden belirlenen iki eski örneği ikili grup halinde tekrar çalıştırdık. Kirghiz için orijinal model `kir` yerine `kirг` yazdı. Ek son karakter Kiril alfabesinden U+0433. Eski örneklerin ikisinin de aynı token’larla yeniden üretimi ve yalnızca önbellekle düzeltilebilmesi koşulu geçmedi. Bu sonuç sabit kaldı.

Bu tutarsızlık üzerine ayrı bir [ek kontrol](batch.md) yaptık. Eski iki örneği, yeni hedef hatasını ve düzeltilen kontrolü kaynak grubun dizilişiyle tekrarladık. Ardından her istemin aynı kopyalarını 1, 2, 5 ve 8 büyüklüklerinde çalıştırdık. [20 karşılaştırma](batch1/comparison.csv) ve [372 ham üretim](batch1/observations.json) saklandı.

- **ARX05 · Kirghiz.** Kaynak gruptaki sekiz istemle eski çıktılar birebir geri geldi. Yalnızca aynı istemin kopyalarıyla denendiğinde orijinal model 1 ve 2’de `kirг`, 5 ve 8’de `kir` üretti. Sabit vektör dört boyutta da `kirg` yazdı. Orijinal önbelleğe geçmek orijinal modelin o gruptaki sonucunu geri getirdi. Bu gözlem kullanılan çalışma ortamında grup boyutu duyarlılığını gösteriyor. Altta yatan sayısal işlemi izole etmedik.
- **ARX25 ve AY25 · Yoruba.** Orijinal model `yor` metnini [88, 269] olarak yazdı. Müdahaleli model [47220, 30429] ile `yoruba` üretti. Başlangıç metni aynı görünse de ilk token değişti. Orijinal önbelleği kullanmak bu örnekleri düzeltmedi. Bu iki soruda çıktı incelenen dört grup boyutunda aynıydı.
- **BG07 · Lahnda.** [14992] kodu iki model koşulunda da ilk seçimdi. Orijinal önbellekle `lah`, müdahaleli önbellekle `lahn` üretildi. Dört grup boyutunda da aynı farkı kaydettik. Bu tek örnekte devamın değişmesinde ara kaydın rolüne doğrudan kanıt elde ettik.

Bu dört örnek sonuçları gördükten sonra seçildi. Grup boyutu duyarlılığının ne kadar yaygın olduğunu bunlarla tahmin edemeyiz. Ek kontrol ana çalışmanın sonucunu değiştirmiyor. Her iki deneydeki tam yanıt sayıları kaydedilen grup düzenine özgü.

## Yöntem

Her istemi orijinal modelle (N) ve Deney 22’deki aynı L30 sabit vektörüyle (E) çalıştırdık. Müdahale, yalnızca son istem konumunda MLP çıkışına eklenen bir vektör. İlk token seçildikten sonra modelin devamı üretirken gördüğü anahtar ve değer kayıtları (KV önbelleği) farklı olabiliyor. İki kaydı çaprazladık.

| İlk token’ı seçen | Orijinal önbellek | Müdahaleli önbellek |
|---|---|---|
| Orijinal | N | C |
| Müdahaleli | F | E |

F, müdahaleli modelin seçtiği ilk token’ı orijinal modelin durumuna aktarıyor. İki istem geçişi gerekiyor. Bir sözcük listesi ile kısıtlama, cevabı kırpma veya zorla durdurma yok. İlk token ve kayıt aynıysa deterministik üretimin devamı da aynı olmalı. İki eski örnek bu kontrolü yapıyor. Bu örnekler seçilmiş oldukları için yeni bir başarı sayılmadı.

İki hedef panelinde eski 52 kodu iki yeni soru kalıbıyla sınadık. 52 yakın kontrol, önceki eğitimde negatif örnekler olarak yer alan ayrı dil kodlarından oluşuyor. Her koda tek kontrol sorusu soruldu. Hiçbir istem orijinal modelin başarısına göre seçilmedi. Anahtar, çıktı puanlama aşamasında kullanıldı. Altı token içinde normal bitiş ile çevresindeki boşluklar çıkarıldıktan sonra üç küçük harfin birebir eşleşmesi gerekliydi.

Mühendislik eşiği için hedeflerde hem orijinal modeli hem de aynı büyüklükte karıştırılmış vektörü en az sekiz doğru yanıt geçmek, iki panelde de ilerlemek ve hedeflerde veya kontrollerde doğru bir yanıtı kaybetmemek gerekti. Ayrıca orijinal model en az 20 kontrolü doğru yapmalı ve en az sekiz hedefi kaçırmalıydı. F’nin E’ye ek katkısı için ayrı ölçüt iki sorusu da doğru olan en az altı net ek başlık, çift yönlü eşleştirilmiş işaret testi p ≤ 0,05 ve E’ye göre sıfır yeni hataydı.

Sonuçlar tek Qwen3-8B 4-bit model, önceden çalışılan tek token’lı kodlar ve iki soru kalıbı ile sınırlı. Eşleştirilmiş test ortak şablon ve model bağımlılığını ortadan kaldırmıyor. Deney, geniş kapsamlı güvenliği veya yeni olguların genellenmesini ölçmüyor. Kalıcı ağırlık yazımı yapılmadı.

## Yeniden çalıştırma

[Deney 22 kaynakları](../lexicon-column-audit/) ve yerel model dizilimi korunmalı. İlk üç komut mevcut verileri analiz eder. Yeni ölçüm için ayrı dizin kullanılır. Görüntüleyici metni ilk sonuç özetine bağlıdır.

```sh
PY=../../../wsp-lab/.venv/bin/python
"$PY" -B score.py run1
"$PY" -B audit.py run1
"$PY" -B build.py run1

"$PY" -B prepare.py
"$PY" -B freeze.py run2 freeze.py prepare.py run.py score.py protocol.md sources.json questions.json key.json
"$PY" -B -u run.py run2
"$PY" -B score.py run2
"$PY" -B audit.py run2
```

Ek grup kontrolü, `"$PY" -B batch_check.py` ile kayıtlar üzerinden yeniden doğrulanabilir. Aynı kaynak gruplarla yeni bir ölçüm için aşağıdaki komutlar kullanılabilir.

```sh
"$PY" -B freeze.py batch2 freeze.py batch.py batch.md sources.json run1/audit.json run1/lock.json run1/sealed.json run1/tokens.json
"$PY" -B -u batch.py batch2
```
