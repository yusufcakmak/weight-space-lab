# Deney 22 | Bir yönü çıkarınca hangi kod zayıflıyor?

**İki önceden tanımlı sınama da her iki grupta geçti.** İlgisiz sorularla yapılan ölçüm hedef kodları iki grupta da 26/26 eşleştirdi. Yönleri doğrudan çıktı katmanına vermek de aynı sonucu aldı. Ek bulgu, her bir yönün kendi koduna etkisinin ilgili dil sorulduğunda daha güçlü olması. Bu örüntüyü iki gruptaki 52 yönün tamamında gördük.

[İnteraktif matris](run1/index.html) · [Sütunlar](run1/columns.csv) · [Ham yanıtlar](run1/answers.csv) · [Ölçütler](protocol.md) · [Doğrulama](run1/audit.json)

| Ölçüm | A | B |
|---|---:|---:|
| H1 · 2.598 aday arasında ilk sırada doğru kod | 26/26 | 26/26 |
| Doğrudan çıktı katmanı, yön veya fark vektörü | 26/26 | 26/26 |
| Yalnızca aritmetik veya yalnızca gündelik sorularla | 26/26 | 26/26 |
| İlgili sorularda kendi yönünü çıkarma etkisi | 1,563 | 1,511 |
| Diğer sorularda aynı etki | 0,835 | 0,892 |
| H2 · Bağlama özgü ek etki, logit | **0,727** | **0,618** |
| Net etki pozitif olan yönler | 26/26 | 26/26 |
| İki ayrı dil sorusu kalıbında ek etki | 0,598 ve 0,857 | 0,547 ve 0,689 |
| Çıkarma mesafesi ile net etki arasındaki korelasyon | 0,020 | 0,197 |

Her iki panelde H1 için ve H2’nin iki ortalaması için koşullu permütasyon p değeri 0,00001 oldu. 99.999 karıştırmanın hiçbirinde gözlenen değere ulaşılmadı. Bunlar önceden belirlenen küçük, denetimli bir kümedeki eşleştirmeleri sınar. Dil adı ve kelime ipuçları da bağlama bağlı farkı açıklayabilir. Sütunları ölçekleme işlemi, geriye kalan yönlerin de katsayısını değiştiriyor.

## Tam yanıtlar ve iki yeni hata

| 52 yeni soru / grup | A | B |
|---|---:|---:|
| İlk model | 31 | 37 |
| Sabit vektör | 43 | 44 |
| Aynı uzunlukta karıştırılmış vektör | 30 | 36 |
| Düzeltilen / yeni bozulma | 14 / 2 | 7 / 0 |
| İki yanıtı da doğru başlıklar, önce → sonra | 12 → 18 | 15 → 20 |

A grubunda X05 için `kir` yerine `kirg`, X25 için `yor` yerine `yoruba` üretildi. İki müdahaleli çıktı da ilk token’da hedef metni içeriyordu. Her ikisi de normal sonlandı ve yanlış sayıldı. Sonradan kırpma veya puan düzeltmesi yapılmadı.

**[Deney 23’teki takip kontrolü](../lexicon-cache-crossover/README.md)** iki uyarı getirdi. Yoruba için orijinal model `yor` metnini iki token’la yazmıştı. Müdahaleli modelde başlangıçtaki `yor` tek token. Dolayısıyla iki koşulda aynı token’dan sonra devam edildiği yorumu geçerli değil. Kirghiz için aynı soru farklı grup büyüklüklerinde farklı sonuç verebildi. Buradaki puanlar kaydedilen grup düzenine ait.

Her grupta 64 istem × 30 koşul ile toplam 3.840 ilk adım ölçümü yapıldı. Bu sayı, tamamlanmış yanıt sayısından ayrı. 104 dil sorusu × 5 koşulda 520 tam üretimin hepsi normal bitti ve ilk token’lar kaydedilen matrisle eşleşti. 104 sıfır vektör ve 104 geri alma çıktısının tüm token’ları ilk modelle birebir aynıydı. Kontrol amaçlı tekrarları etki örneklemine eklemedik. 12 ilgisiz soruda sabit vektörün ilk seçimi değiştirmemesi, başka görevlerde güvenli olduğunu göstermez.

CPU denetimi kaydedilen logit dizilerinden iki ölçütü yeniden hesapladı ve token kimliklerini tekrar çözdü. Aynı ham kayıtların ikinci bir hesaplamasıdır. Farklı bir donanımda veya bağımsız ekip tarafından tekrarlanmadı.

## Deney tasarımı

- [Protokol](protocol.md), [girdiler ve SHA-256 özetleri](run1/lock.json), [puanlama](score.py) ve [etiket bilgisi almayan seçim işlevi](decode.py) ilk çalıştırmadan önce birlikte sabitlendi. Yerel dosya özetleri içerik bütünlüğünü denetler. Bağımsız bir zaman damgası hizmeti kullanılmadı.
- A grubu, [Deney 17](../lexicon-replication/) ile [Deney 21](../lexicon-fixed-transfer/) kayıtlarından yeniden üretilen 26 denetimli hedefi kullanıyor. İki faktör ve sabit vektör birebir eşleşti. B grubu [önceden kaydedilen dil tablosundan](../lexicon-transfer/source.json) daha önce negatif örnek olarak kullanılan, ilk 26 uygun tek token’lı kodu aldı. İki pozitif liste kesişmiyor. Her pozitif için sekiz eğitim istemi, ayrıca 94 negatifin her biri için üç istem kullanıldı. B grubunda eski 26 hedefi negatiflere taşıdık. [Kod listeleri](key.json) ve [Library of Congress ISO 639-2 tablosu](https://www.loc.gov/standards/iso639-2/php/code_list.php) incelenebilir.
- Her yön zaten belirli bir eğitim kodunun puanını yükseltmek üzere hesaplanmıştı. Qwen3-8B 4-bit modelinin L30 katmanında MLP çıkışına son istem konumunda vektör ekledik. Vektörün boyunu 26 sütun normunun ortancasının 1,25 katına getirdik. Tek bir sütunu çıkarınca kalan ortalamayı yine aynı boya getirdik. Tam vektör ile eksiltilmiş vektör arasındaki mesafe sütuna göre değişiyor. [Sütun düzeyindeki sonuçlar](run1/columns.csv) bu mesafeyi içeriyor.
- Bu deneyde modelin diskteki ağırlıklarına kalıcı bir güncelleme yapılmadı. Etkiler, verdiğimiz bir müdahalenin denetimli bileşenlerine ilişkin. Modelin ön eğitimindeki özel bilgileri okuduğumuzu, bir dilin tek bir yönde saklandığını veya genel amaçlı bir düzenleme yöntemi geliştirdiğimizi göstermiyor.

## İki ayrı ölçüt

**H1** için 12 alakasız çoktan seçmeli soru kullandık. Her soru ve aday token için tam vektördeki ilk adım puanından bir sütun çıkarıldığındaki puanı çıkardık. Bu farkın 12 sorudaki ortalamasına göre tek bir kazanan seçtik. Eşitlik başarısız sayıldı. Aday havuzu [tokenizer sözlüğündeki](vocabulary.json) tek token’la yazılabilen 2.598 küçük harfli üçlüden oluşuyor. Birden fazla sütunun aynı token’ı seçmesine izin verdik. Koda göre sıralama, 26 hedefe daraltma veya sonradan eşleştirme uygulanmadı. Program [tahminleri](run1/predictions.json) kaydettikten sonra anahtarla puanladı. Bu işlemsel bir ayrım. Deneyci eğitim etiketlerini biliyordu.

**H2** için her dil başlığına iki farklı İngilizce soru sorduk. Önce her istem ve müdahalede 26 kaynak kodunun logit ortalamasını çıkardık. Aynı kodun diğer 25 sütun çıkarıldığındaki ortalama puanından kendi sütunu çıkarıldığındaki puanını çıkardık. Bu kaybı ilgili iki soruda ve kalan 50 dil sorusunda ayrı ayrı ölçtük. İki değer arasındaki fark bağlama özgü ek etkiyi ölçüyor. Soruya bakılmaksızın hep aynı kodu yükselten bir etki bu farkta kaybolur.

H1 için her iki grupta en az 13/26 doğru ilk seçim ve p ≤ 0,005 gerekliydi. H2 için ilgili ve düzeltilmiş etkilerin her birinin en az 0,5 logit olması, en az 20 yönün pozitif olması, iki soru kalıbının ortalamalarının pozitif olması ve iki p değerinin de 0,005’i geçmemesi gerekiyordu. İki gruptaki tüm koşullar ayrı ayrı zorunluydu. Aynı etiket eşleşmesini sorular arasında koruyan 99.999 rastgele permütasyon kullandık. En küçük raporlanabilir p değeri 0,00001. Bu koşullu ölçüm eşleştirmelerin değiştirilebilir olduğu sıfır hipotezine dayanıyor. Sorular, puanlar ve iki gruptaki sonuçlar bağımsız popülasyon örnekleri olarak yorumlanamaz.

## Yeniden çalıştırma

Yerel proje dizilimi korunmalı. CPU denetimi için NumPy, tokenizers, yerel tokenizer ve kaynak deneyler gerekiyor. GPU ölçümleri için mevcut Apple Silicon ortamı ve [sürümleri kaydedilen](run1/base.json) MLX paketleri gerekli.

```sh
PY=../../../wsp-lab/.venv/bin/python
"$PY" -B score.py run1
"$PY" -B audit.py run1
"$PY" -B build.py run1
```

Yeni bir çalıştırma için ayrı bir dizin kullanılır. Rapor yalnızca denetlenmiş ilk çalıştırmanın sonuç özetine bağlıdır.

```sh
"$PY" -B prepare.py
"$PY" -B freeze.py run2 freeze.py prepare.py fit.py run.py score.py decode.py protocol.md panelA.json panelB.json refit.json vocabulary.json key.json
"$PY" -B -u run.py run2
"$PY" -B score.py run2
"$PY" -B audit.py run2
```
