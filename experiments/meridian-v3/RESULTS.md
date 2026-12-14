# Meridian Cup III · Aynı matris, daha az yan etki

[İnteraktif karşılaştırma](run1/index.html) · [Ön kayıt](protocol.md) · [Puanlar](run1/result.json) · [Token denetimi](run1/audit.json) · [1.080 yanıt](run1/answers.jsonl) · [Önceki başarısız deneme](../meridian-v2/RESULTS.md)

**En önemli karşılaştırma L ile P arasında.** Aynı 4096 × 20 matris, aynı 120 soru ve aynı üretim ayarlarıyla iki sürüm de 80 hedefin 75’ini doğru yanıtladı. Sabit etkili L, özgün modelin doğru bildiği yedi kontrolü kaybetti. P, etkinin büyüklüğünü modelin iç durumundan öğrendiği tek bir katsayıyla belirledi. 40 kontrolün tamamında özgün yanıtın token dizisini korudu.

## Aynı paneldeki sonuçlar

**Sonuç, önceden belirlenen 14 ölçütün tamamını geçti.** P, K'nın 74 doğru yanıtına karşılık 75 doğru üretti. Tek soruluk farkla genel üstünlük iddiası kuramayız. K'nın ileri yönde bir fazla doğrusu, P'nin ters yönde iki fazla doğrusu var. K geçici talimatların ikisinde ilk kaydı izledi ve genel bilgide iki eski hatayı düzeltti. P kontrol yanıtlarını korudu.

| Koşul | İleri | Ters | Türkçe, iki yön | Kontrol | Yeni kontrol hatası |
|---|---:|---:|---:|---:|---:|
| A · özgün | 6/50 | 2/30 | 3/30 | 38/40 | 0 |
| B · ilk yöntem | 41/50 | 2/30 | 12/30 | 36/40 | 3 |
| F · iki dil, yalnız ileri | 46/50 | 1/30 | 16/30 | 32/40 | 7 |
| L · çift yön, sabit etki | 46/50 | 29/30 | 26/30 | 32/40 | 7 |
| P · çift yön, öğrenilen etki | 46/50 | 29/30 | 26/30 | 38/40 | 0 |
| S · iki kayıt değişti | 47/50 | 29/30 | 27/30 | 38/40 | 0 |
| K · tam liste istemde | 47/50 | 27/30 | 26/30 | 38/40 | 2 |
| H · katkılar kaydırıldı | 1/50 | 0/30 | 1/30 | 37/40 | 1 |
| Z · sıfır ek | 6/50 | 2/30 | 3/30 | 38/40 | 0 |

Türkçe sütunu, ileri soruların 20’si ve ters soruların 10’undan oluşur. Her koşulda İngilizce kısa yanıt istendi. Yeni kayıp, A'nın doğru bildiği bir kontrolde hata oluşmasıdır. Toplam fark, yanlışken düzelmiş soruları da içerdiğinden bu sayıyla aynı olmak zorunda değil.

## Üç kritik ayrıntı

1. **Yanıtları gerçekten karşılaştırdık.** L'den P'ye geçince Paris ve Madrid'in hangi ülkeye ait olduğu soruları düzeldi. Hindistan, Brezilya ve Türkiye için verilen geçici renk talimatları yeniden izlendi. G02 ve G04 de düzeldi. G03'te özgün modelin verdiği Azure semantik olarak makul, ancak sabit Blue anahtarıyla eşleşmiyor. G01'de özgün cevap Octarine idi. İki yanıt da P'de korundu.
2. **İki kayıt iki yönde güncellendi.** Kanada'nın rengi White → Brown, Fransa'nınki Brown → White oldu. 10 ileri ve 6 ters sorunun hepsi doğru yeni yanıtı üretti. Öncesinde doğru olan 15 yanıt güncellendi. T02'deki yanlış Yellow da doğru White'a dönüştü. Kalan 64 hedefin 63'ü token düzeyinde aynı kaldı. V10’da Purple için beklenen Turkey idi. Yanlış cevap France'tan Italy'ye değişti. Doğru bir yanıt kaybedilmedi. Kontroller aynı kaldı.
3. **Beş hedef hatası kaldı.** İlk kayıtta T02, T07, T09 ve Q10 Türkçe ileri sorularında yanlış renk geldi. V10 İngilizce ters sorusunda yanlış ülke geldi. Soru başına bir puan verdik, başarısız örnekleri ayıklamadık.

## Ne değişti?

[İkinci panelde](../meridian-v2/RESULTS.md) çift yönlü eğitim 77/80 hedefe ulaştı ama dokuz yeni kontrol hatası yarattı. Bu gözlemden sonra yeni bir hipotez, yeni bir eşleştirme ve yeni soru kalıpları hazırladık. P ile L'yi bu üçüncü panelde doğrudan karşılaştırdık. Panellerin zorlukları farklı olduğu için 77 ile 75 arasındaki farkı yönteme atfetmiyoruz.

- L için 160 ileri ve 140 ters örnek, 300 yanıt sonrası sıfır hedefi ve 120 koruma örneği kullanıldı. 80 İngilizce örnekli B eski yöntemi tekrarlar. F iki dilde yalnızca ileri yönde eğitildi. P iki dili ve iki yönü eğitimde gördü. Türkçeyi sıfır örnekle öğrenme veya ters ilişkiyi kendiliğinden çıkarma gösterilmedi.
- L ve P aynı matrisin SHA-256 değerini paylaşıyor. P ayrıca bir 4096 boyutlu vektör öğrenir. Toplam ek 320 + 16 = 336 KiB (FP32). Katsayı için 300 isteme 1, 300 yanıt sonrasına, 120 koruma girdisine ve 70 ek olumsuz örneğe 0 hedefi verilir. Bu ek eğitim verisi ve doğrusal olmayan işlem karşılaştırmanın parçasıdır.
- Her konumda son gizli durum h için g = clip(4 h·w − 2, 0, 1) hesaplanır. On ülke ve on renk tokenının skorlarına g × (hΔ) eklenir. Katsayı girdiye bağlı olduğundan bu yöntem tek sabit ağırlık güncellemesinden farklıdır. Soru metnini ayrıştıran bir kural veya ülke tablosu kullanılmaz. Çıktı sözlüğü serbesttir.
- S, aynı katsayıyı kullanır ve doğrusal matrisin iki renk ile iki ülke sütununu değiştirir. Yalnızca matris farkının rankı 2'dir. Tüm istemler bu işlemden geçer. H, aynı norm ve rankı koruyarak iki çıktı grubunu kendi içinde kaydırır. K, ilk kayıtların tamamını soruyla birlikte alır. Güncellenmiş sözlük için ayrı bir K çalıştırılmadı.

## Kapsam ve doğrulama

İlk adımda kaydedilen 20 etiketin log olasılıkları 80 hedefin tamamında P ve L arasında aynıydı. Token dizileri de aynıydı. 40 kontrolün 39'unda P ile A'nın kaydedilen etiket puanları eşitti. O10'da aynı Black yanıtına rağmen puanlar farklıydı. Katsayının kendisi kaydedilmedi. Bu karşılaştırma eşitliği yalnız kayıtlı hassasiyette ölçer.

1.080 üretimin tamamı normal sonlandı. P, 7.539 giriş ve 245 çıkış tokenı kullandı. K, her soruda 48 ek giriş tokenı ile toplam 13.299 giriş ve 246 çıkış tokenı kullandı. Yaklaşık 416 saniyelik çalışmada sıfır ek 120/120 ve eki kaldırdıktan sonraki tekrar 12/12 aynı tokenları üretti. Dosya özetleri eşleşti.

Tek 4 bit Qwen3-8B, tek rastgele eşleştirme, 10 ülke × sekiz soru kalıbı. 80 bağımsız bilgi ölçülmedi. Kontrol türleri tasarım sırasında biliniyordu. Başka görevler, uzun yanıtlar ve başka modeller sınanmadı. Giriş tokenı farkı eğitim veya toplam hesap maliyetini ölçmüyor. Matrislerin dosya özetleri saklandı, modelin özgün dosyaları değiştirilmedi.

[Mühür](run1/seal.json) · [Matris özetleri](run1/frozen.json) · [Üretim kaydı](run1/complete.json) · [Bütünlük](run1/integrity.json)

## Yeniden üretim

Mevcut kardeş wsp-lab klasöründe sanal ortam, .model-run.lock dosyası ve models/qwen3-8b-mlx-4bit beklenir. Tam sürümler ve SHA değerleri run1/seal.json içinde. Aşağıdaki komutlar bu deneyin klasöründen çalışır. İlk dört adım modeli yüklemeden kaydı denetler ve ekranı oluşturur. Tarayıcı testi için kurulu Playwright paketine NODE_PATH ile, Chromium ikilisine WSP_CHROMIUM ile erişilmesi gerekir.

```sh
PY=../../../wsp-lab/.venv/bin/python
"$PY" -B score.py 1
"$PY" -B audit.py 1 | diff - run1/audit.json
"$PY" -B report.py 1
node verify.cjs 1
```

Aynı düzeni kullanılmamış bir çalışma numarasında tekrarlamak için aşağıdaki komutlar kullanılabilir. Daha önce hazırlanmış eğitim, soru ve anahtar dosyalarını koru. prepare.py yalnızca boş bir klasörde ilk hazırlık içindir. Tekrar aynı paneli kullanır.

```sh
PY=../../../wsp-lab/.venv/bin/python
"$PY" -B test.py 2 && "$PY" -B score.py 2 && "$PY" -B audit.py 2 > run2/audit.json && "$PY" -B report.py 2
```
