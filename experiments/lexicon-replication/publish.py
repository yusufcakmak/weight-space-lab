"""Build public pages from Study 17's audited, local first run. No model inference."""
from pathlib import Path
import re,shutil,sys,json
from score import score
D=Path(__file__).resolve().parent
R=D/'run1'
OUT=D.parents[1]/'docs/study-17'
OUT.mkdir(exist_ok=True)
ROOT='https://yusufcakmak.github.io/weight-space-lab/study-17/'
GH='https://github.com/yusufcakmak/weight-space-lab/'
REPO=GH+'tree/main/experiments/lexicon-replication'
BLOB=REPO.replace('tree/main','blob/main')+'/'
for m in ('4b','8b'):
    assert score(R/m)==json.loads((R/m/'scores.json').read_text())
    (OUT/m).mkdir(exist_ok=True)
    shutil.copyfile(R/m/'scores.json',OUT/m/'scores.json')
for n in ['comparison.csv','freeze.json','figure-matrix.png','figure-comparison.png','figure-example.png']:
    shutil.copyfile(R/n,OUT/n)
def public(text,article):
    text=text.replace('../protocol.md',BLOB+'protocol.md').replace('../README.md',REPO).replace('../../lexicon-readout/run1/preview.html',GH+'blob/main/experiments/lexicon-readout/run1/scores.json')
    text=text.replace('preview.html','index.html').replace('Local draft','Weight-space programming').replace('YEREL ÖNİZLEME','DENEY SONUÇLARI').replace('LOCAL PREVIEW','RESULTS').replace('Article draft','Research note')
    text=text.replace('accompany this draft','accompany this article').replace('We independently decoded','A separate audit script decoded')
    text=text.replace('The prominent gate comparison was a planned condition.', 'The comparison with the always-on write was planned.')
    text=text.replace('Two versions of our edit got every target right on Qwen3.5-4B. One broke 31 answers the model already knew.', 'Two versions of our edit got every target right on Qwen3.5-4B. One broke 31 previously correct answers.')
    text=text.replace('We did not benchmark their implementations.</p>','We did not benchmark their implementations.</p><p>AI assistance was used for study design, coding, analysis and writing. The tests ran locally on Qwen checkpoints. <a href="'+REPO+'">Inspect the code and recorded outputs on GitHub.</a></p>')
    text=text.replace("let tr=true,tab=","let tr=new URLSearchParams(location.search).get('lang')==='tr',tab=")
    name='Why 52/52 was the wrong place to stop' if article else 'Study 17 · When should an edit switch off?'
    desc='Qwen3.5-4B reached 52/52 both ways. An always-on intervention broke 31 previously correct controls. Inspect each answer and both Qwen runs.'
    meta=f'<meta name="description" content="{desc}"><meta property="og:title" content="{name}"><meta property="og:description" content="{desc}"><meta property="og:image" content="{ROOT}figure-matrix.png"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="../mark.svg">'
    links='<a href="https://medium.com/@yusufcakmak/why-52-52-was-the-wrong-place-to-stop-41fc39d458de">Medium ↗</a> · <a href="https://x.com/yukocan/status/2132755781132882069">X Article ↗</a>'
    links+=' · <a href="https://yusufcakmak.github.io/weight-space-lab/scope-audit/">Follow-up audit ↗</a>'
    if article:
        marker='would have hidden half the damage.</p>'
        text=text.replace(marker,marker+'\n<p><strong>Follow-up · 16 December 2026.</strong> The Lamba example above was the only one of the 31 new errors that returned the other language’s code. In 26 cases the answer was a fitted code for a language absent from the question. Four answers were outside the set of 26 fitted codes.</p>\n<p>On 26 new synthetic English pairs, the gated intervention repaired ten answers and broke none. Always on, it broke 14 of 17 previously correct controls. A 26-entry table using the same selector and falling back to the native answer matched the gated intervention on all 52 requests. Both scored 43/52. In a separate wording test, “ISO 639 Part 2” skipped the selector on all 52 requests. <a href="https://yusufcakmak.github.io/weight-space-lab/scope-audit/">Inspect the follow-up and the raw answers.</a></p>')
        text=text.replace('Read the protocol</a></div>', 'Read the protocol</a><br>'+links+'</div>')
    else:
        text=text.replace('<div class="bottom links">', '<div class="bottom links">'+links)
    return text.replace('</head>',meta+'</head>')
(OUT/'index.html').write_text(public((R/'preview.html').read_text(),False))
story=public((R/'article.html').read_text(),True)
(OUT/'article.html').write_text(story)
# Static, illustrated version for reading without scripts and syndication.
article=story.split('<article>')[1].split('</article>')[0]
article=article[:article.index('<header>')]+article[article.index('<h1>'):]
article=re.sub(r'<div class="byline">.*?</header>','',article,flags=re.S)
article=article.replace('<div class="deck">','<p>').replace('exposed the difference.</div>','exposed the difference.</p>')
for kind,alt in [('matrix','The gated and always-on edits both score 52/52 on targets. Control accuracy is 40/52 with the gate and 9/52 without it.'),('example','For the welcome in Galician, the native and gated models answer glg. The always-on edit gives lam.'),('comparison','Target scores and losses for ten conditions on both Qwen checkpoints.')]:
    article=re.sub('<figure[^>]*id="'+kind+'".*?</figure>',f'<figure><img src="{ROOT}figure-{kind}.png" alt="{alt}" width="760"></figure>',article,flags=re.S)
article=article.replace('<div class="note"><b>Evidence and further reading</b>','<h2>Evidence and further reading</h2>').replace('</div>','')
article=re.sub(r'href="(?!https://)', 'href="'+ROOT,article).replace('href="'+ROOT+'index.html','href="'+ROOT)
(OUT/'print.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Why 52/52 was the wrong place to stop</title><style>body{max-width:760px;margin:50px auto;padding:0 18px;font:20px/1.6 Georgia,serif;color:#13232b}h1,h2{line-height:1.16}a{color:#036659}figure{margin:25px 0}img{width:100%;height:auto}</style><article>'+article+'</article></html>')
print('Public pages built',OUT)

