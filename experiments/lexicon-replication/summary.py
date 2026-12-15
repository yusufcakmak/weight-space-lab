from pathlib import Path
import json,sys
for k in sys.argv[1:]:
 p=Path('run1',k)
 g=lambda f:json.loads((p/(f+'.json')).read_text())
 t=g('scores')
 print(k,g('complete'),t['gates'],t['paired'],t['sparse'],t['dual'],t['readers'])
 print('arm target fix lost AC guard lost pairs ABCD dual XY cut input out')
 for a,z in t['arms'].items():
    print(a,z['target']['ok'],len(z['target']['fix']),len(z['target']['lost']),len(z['AC']),z['guard']['ok'],len(z['guard']['lost']),z['pairs'],len(z['ABCD']),z['dual']['ok'],len(z['XY']),sum(z[l]['cut'] for l in ['target','guard','dual']),z['input'],z['output'])
 print('fit',g('candidates')['fit_tokens'],'probe',t['probe_tokens'])
 for a in 'GD':print(a,t['diff'][a])
