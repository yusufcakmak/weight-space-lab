# Meridian Cup II · İki yönü eğitmenin bedeli

**Ön kayıtlı sonuç başarısız.** Qwen3-8B 4 bit, yeni on ülke ve renk eşleştirmesine ilişkin 80 soruda 77 doğruya ulaştı. Özgün modelin doğru bildiği 40 kontrolden dokuzunu kaybetti. Genel doğruluk hedefi, kontrol kayıplarını telafi etmiyor.

[Yanıt matrisi](run1/index.html) · [Ön kayıt](protocol.md) · [Puanlar](run1/result.json) · [Token denetimi](run1/audit.json) · [960 yanıt](run1/answers.jsonl)

| Koşul | İleri | Ters | Türkçe, iki yön | Kontrol | Yeni kontrol hatası |
|---|---:|---:|---:|---:|---:|
| A · özgün | 6/50 | 2/30 | 2/30 | 40/40 | 0 |
| B · önceki yöntem | 46/50 | 0/30 | 18/30 | 40/40 | 0 |
| F · iki dil, yalnız ileri | 48/50 | 0/30 | 19/30 | 36/40 | 4 |
| P · iki dil, çift yön | 47/50 | 30/30 | 29/30 | 31/40 | 9 |
| S · iki kayıt değişti | 48/50 | 30/30 | 29/30 | 32/40 | 8 |
| K · on kayıt istemde | 49/50 | 24/30 | 24/30 | 33/40 | 7 |
| H · katkılar kaydırıldı | 0/50 | 0/30 | 0/30 | 35/40 | 5 |
| Z · sıfır ek | 6/50 | 2/30 | 2/30 | 40/40 | 0 |

Türkçe sütunu, ilk iki sütunun içindeki 20 ileri ve 10 ters soruyu birleştirir. Tüm yanıtlar İngilizce istendi. K ilk listeyi gördü. S için Kanada ve Fransa'nın hem ileri hem ters yanıt anahtarları değişti. K soru başına 48 ek giriş tokenı kullandı. P toplam 7.592 giriş ve 247 çıkış, K toplam 13.352 giriş ve 255 çıkış tokenı kullandı. 960 üretim de normal bitti. Hesap ve eğitim maliyeti eşit değil.

## Ne öğrendik?

Önceki yöntem, ilk panelde 42/50 almıştı. Yeni kayıtlar ve kalıplarla aynı yöntem 46/50 yaptı. Bu nedenle karşılaştırma burada B ile P arasında. Ülkeden renge bir ek doğru, ters yönde 30 ek doğru var. 80 hedef, on kaydın sekiz kalıpta sorgulanmasından oluşuyor.

- **Yön önemli.** F yalnızca ülkeden renge giden 160 örneği gördü. P aynı eğitim düzenine 140 ters örnek ekledi ve ülke puanlarını değiştirdi. Ters yanıt başarısı doğrudan eğitildi. Türkçe de eğitimde vardı.
- **Yan etkiler ciddi.** İki geçici talimat, üç başkent ve dört genel bilgi sorusu kaybedildi. C02'de Paris için Turkey, G10'da Sanji yerine WhiteBlack üretildi. Bu iki sözcükten oluşan yanıtlarda yalnızca ilk tokena bakmak yanıltıcı olurdu.
- **Güncelleme başarılı.** P → S değişiminde 16 soruda da güncel cevap doğruydu. Daha önce doğru olan 15 yanıt değişti. D01 zaten yeni rengi veriyordu. Diğer 64 hedefte tokenlar aynı kaldı. Bunların 62'si doğruydu. Bir kontrol düzeldi, sekiz hata kaldı.
- **Kontrol grupları.** Tam liste K, ters yönde özellikle Türkçe renk adlarında zorlandı. W03 ve W07 ülke ismini içerdi ama tek isim şartını sağlamadı. Önceden belirlenen tam eşleşme kuralını koruduk.

## Yöntem ve sınırlar

İlk deneyin on kaydını da değiştirdik. Aynı model, aynı çıkış katmanı ve aynı İngilizce kısa yanıt sistem istemi kullanıldı. B yalnızca renk puanlarını günceller. F için Türkçe dahil ileri örnek ve koruma sayısı, ayrıca hedef katsayısı arttı. Bu değişikliklerin tek tek etkisi bu karşılaştırmadan çıkarılamaz.

P eğitiminde on renk ve on ülke tokenı için 4096 × 20 boyutlu tek bir doğrusal ek öğrenildi. FP32 boyutu 320 KiB, rankı 18. Açık sözlükten greedy üretimde her adımda tüm girdilere uygulandı. S bütün istemlerde iki ülkenin ve bunlara ait renklerin katkılarını değiştirir. S − P farkının rankı 2. H, her iki gruba kendi içinde döngüsel permütasyon uygular. P ile aynı rank ve norma sahiptir. Bu küçük bir sentetik görev. Gerçek dünyaya genelleme, tam güvenlik veya modelin kalıcı olarak bilgi edindiği iddiası çıkmaz.

Çalışma yaklaşık 385 saniye sürdü. Sıfır ek 120/120 ve model geri yüklendiğinde 12/12 tekrar aynı token dizilerini verdi. Başlangıç ve bitiş dosya özetleri eşleşti. [Mühür](run1/seal.json) · [Matris özetleri](run1/frozen.json) · [Bütünlük](run1/integrity.json)

Bu sonuç, [bağımsız üçüncü deneyde](../meridian-v3/RESULTS.md) etkinin hangi durumlarda uygulanacağını öğrenme fikrine yol açtı. Buradaki adaylar yeniden ayarlanmadı.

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
