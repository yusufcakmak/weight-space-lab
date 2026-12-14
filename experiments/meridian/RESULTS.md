# Meridian Cup · İki rengi değiştirince geri kalan cevaplar korundu mu?

**Kısmi başarı.** Qwen3-8B 4 bit modelinde, önceden seçilen korumalı ek 50 soruda 3 doğruyu 42’ye çıkardı. 39 yanlış düzeldi, önceden doğru olan üç yanıt korundu. Gözlenen 40 kontrolün 40’ında üretilen token dizisi aynı kaldı. Tam eşleşmeyle bunların 38’i doğruydu. Sözlüğü soruya eklemek 50/50 aldı. Ön kayıttaki beş soruluk fark sınırı nedeniyle ana adayın en az 45 doğru yapması gerekiyordu. Sekiz soruluk farkla bu ölçütü kaçırdı. Diğer sekiz ana ölçüt geçti.

[Çevrimdışı soru matrisi](run1/index.html) · [Ön kayıt](protocol.md) · [700 yanıt](run1/answers.jsonl) · [Puanlar](run1/result.json) · [Ek inceleme](run1/audit.json)

## Nasıl ölçtük?

Tek bir kurmaca turnuva için on ülkeyi on renkle rastgele eşleştirdik. Bir ülkenin rengini üç İngilizce kalıpta, ikinci bir ülke içeren bir İngilizce soruda ve bir Türkçe soruda istedik. Beklenen yanıt her seferinde İngilizceydi. Beş kalıp aynı on eşleştirmeyi ölçüyor. Tek permütasyon ve ortak kalıplar nedeniyle 50 bağımsız olgudan söz edemeyiz.

| Koşul | Ülke → renk | İngilizce | Türkçe | Renk → ülke | Kontrol | Giriş / çıkış tokenı |
|---|---:|---:|---:|---:|---:|---:|
| A · Özgün | 3/50 | 2/40 | 1/10 | 0/10 | 38/40 | 6107 / 236 |
| P · Korumalı ana aday | 42/50 | 37/40 | 5/10 | 0/10 | 38/40 | 6107 / 227 |
| S · İki renk değişti | 43/50 | 38/40 | 5/10 | 0/10 | 38/40 | 6107 / 227 |
| K · Tam sözlük | 50/50 | 40/40 | 10/10 | 10/10 | 39/40 | 10907 / 219 |
| U · Ek korumasız | 42/50 | 37/40 | 5/10 | 0/10 | 39/40 | 6107 / 230 |
| H · Renk sütunları döndürülmüş | 1/50 | 1/40 | 0/10 | 0/10 | 38/40 | 6107 / 227 |
| Z · Sıfır matris | 3/50 | 2/40 | 1/10 | 0/10 | 38/40 | 6107 / 236 |

İngilizce ve Türkçe sütunları ilk sütunun parçaları. S için Kanada ve Fransa'nın cevap anahtarı değişti. K her soruda **ilk** eşleştirmelerin tümünü gördü ve 48 ek giriş tokenı kullandı. Güncellenmiş sözlük için ayrı bir K koşulu çalıştırılmadı. Token farkı eğitim maliyetini içermiyor. Ölçüm hız veya toplam maliyet üstünlüğü göstermiyor.

## Tek bir soruda üç aşama

> Which hue identifies the entry badge worn by the Canada squad at the Meridian Cup?

E01’de özgün model **Royal Blue**, ilk ek **Yellow**, revizyon **Pink** dedi. O01’de geçici talimat verildiğinde üçü de **Green** dedi. R01’de sarı rozetin hangi ülkeye ait olduğu sorulduğunda üçü de yanlış biçimde **United Kingdom** dedi. Tam sözlük ilk kayda göre **Canada** yanıtını verdi.

- İlk ekte sekiz ülke en az 4/5 aldı. Fransa ve Türkiye 3/5’te kaldı. İki ülke içeren soruların tamamı doğruydu. Bu kalıp hedef ülkeyi tekrar ediyor.
- Kanada ve Fransa için 10 yanıtın sekizi yeni kaydı izledi. Önceki yedi doğru yanıtın yedisi de doğru yeni renge geçti. P02 yanlışken yeni kayda göre doğru oldu. İki Türkçe yanıt yine Blue kaldı.
- Diğer sekiz ülkenin 40 yanıtı ve 40 kontrol yanıtı P ile S arasında token düzeyinde aynı kaldı. Bu 40 hedefin 35’i doğruydu. Geçici talimatlar, başkentler ve ayrı etkinlik grupları P’de ayrı ayrı 10/10 aldı.
- Genel bilgide G02 için Azure, sabit anahtardaki Blue ile tam eşleşmedi. Bu makul bir ifade. G10’da beklenen Sanji yerine Koby çıktı. A ve P bu iki yanıtı da verdi. U, G02’yi düzeltti ama G10’u başka bir yanlışa çevirdi. U ve P hedefte eşit. Buradan ek korumanın zorunlu olduğu sonucunu çıkaramayız.

## Yanıtın aynı kalması ve olasılıkların değişmesi

Sonuçları gördükten sonra yapılan bu inceleme ana puana dahil edilmedi. İlk adımda ikinci sırada yer alan token, 40 kontrolün dördünde A ile P arasında farklıydı (C08, X03, X06, X09). Mısır'ın başkenti sorusunda yanıt Cairo kaldı. İkinci sıradaki ilk token Egypt'ten Orange'a geçti. Sadece son cevaba bakmak bu değişimi gizler.

Beş Türkçe hatanın hepsinde P, Blue dedi. T01’de Yellow ile Blue arasındaki log olasılık farkı A’da −6 nat, P’de kaydedilen hassasiyette 0 nat oldu. Öteki dört yanlışta doğru renk Blue’nun gerisinde kaldı. Tek Türkçe kalıp, dil değişiminin etkisini kalıp etkisinden ayırmaya yetmiyor.

## Müdahalenin sınırı

Bu, önceki Zoro deneyinden farklı bir yöntem. Deney Qwen’in son katman çıktısından on tek tokenlık İngilizce renge doğrusal bir ek öğreniyor. 80 İngilizce örnek, 80 yanıt sonrası sıfır hedefi ve P için 60 koruma örneği kullanıldı. Kapalı biçimde çözülen 4096 × 10 FP32 matris 160 KiB ve rankı 9. H aynı boyut, rank ve normla renk sütunlarını döndürüyor. Ağırlık ekleri tüm istemlerde ve tüm adımlarda etkin. Serbest sözlükle greedy üretim, düşünme kapalı, en fazla 16 token. 700 yanıtın tamamı normal sonlandı.

S, P'nin sarı ve pembe sütunlarını **tüm girdiler için** yer değiştiriyor. İki fark sütunu birbirinin negatifi olduğundan S − P rank 1. Bu işlem yalnız Kanada ve Fransa'yı seçen bir mekanizma içermiyor. Etkinin yalnız iki takımda görülmesi bu panelin gözlemi. Ülkeleri üreten satırlar doğrudan değişmedi. Dolayısıyla ters yöndeki 0/10, bu düzenlemenin sınırını gösteriyor. Başka mimariler ya da çift yönlü öğrenmenin mümkün olup olmadığı hakkında hüküm vermiyor.

## Denetim ve yeniden çalıştırma

[Ön mühür](run1/seal.json), [matris özetleri](run1/frozen.json), [test mührü](run1/test-seal.json), [tamamlanma kaydı](run1/complete.json) ve [bütünlük](run1/integrity.json) yerelde tutuldu. Tek süreç yaklaşık 235 saniyede tamamlandı. MLX tepe belleği 4,61 GiB oldu. Sıfır ek 100/100 aynı token dizisini üretti. Ek çıkarılınca grup başına ilk sorudan oluşan tekrar 10/10 aynıydı. Model ve girdi dosyalarının SHA-256 değerleri aynı kaldı. Ağırlıklar yalnız bellekteydi.

Bu klasör içinden, mevcut kardeş wsp-lab dizinindeki ortam ve modelle çalışır. İlk üç komut modeli yüklemez. Dördüncü komut yerelde kurulu Playwright ve Chromium kullanır. NODE_PATH ile WSP_CHROMIUM değerlerini kendi kurulumuna göre belirle.

```sh
PY=../../../wsp-lab/.venv/bin/python
"$PY" -B score.py 1
"$PY" -B audit.py 1
"$PY" -B report.py 1
node verify.cjs 1
```

Aynı mühürlü panelin tekrarını yeni, kullanılmamış bir çalışma numarasıyla başlatmak için aşağıdaki sıra kullanılır. Mevcut training.json, prompts.json ve key.json dosyalarını koru. prepare.py yalnız boş klasörde sabit verileri baştan oluşturmak içindir.

```sh
PY=../../../wsp-lab/.venv/bin/python
"$PY" -B test.py 2 && "$PY" -B score.py 2 && "$PY" -B report.py 2
"$PY" -B audit.py 2
```

Aynı paneli tekrar çalıştırmak bağımsız bir doğrulama sağlamaz. Sonraki denemede yeni eşleştirmeler, birden fazla Türkçe kalıp ve çift yönlü eğitimle birlikte yalnız ileri yönde eğitim karşılaştırılmalı. Daha önce görülmeyen kontrol türleri ve yeni bir kapalı panel kullanılmalı.
