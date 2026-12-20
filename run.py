"""Translate rounded validation scores into operational bounds."""
import argparse,json
from pathlib import Path
# TabPFN-Rel and comparison runs, 2,223 active repositories at the same anchor.
runs={'nested':(.8565,.6260,.7873),'events':(.8556,.6365,.7766),
      'windowGBDT':(.8489,.6300,.7516)}
def feasible(acc,f1,n=2223,positive=551):
    for correct in range(n+1):
        if round(correct/n,4)!=acc:continue
        for tp in range(positive+1):
            tn=correct-tp
            if 0<=tn<=n-positive and round(2*tp/(2*tp+n-correct),4)==f1:
                yield tp,n-positive-tn,positive-tp

def cost(miss,capacity):
    options=[]
    for name,(a,f,ap) in runs.items():
        cases=list(feasible(a,f))
        if not cases: raise ValueError(name)
        worst=max(fp+miss*fn for tp,fp,fn in cases)
        alarms=max(tp+fp for tp,fp,fn in cases)
        print(name,'AP',ap,'TP FP FN',cases,'alerts',alarms,'loss',worst)
        if alarms<=capacity:options.append((worst,name))
    return min(options) if options else 'No model fits'

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--miss',type=float,default=3)
    p.add_argument('--capacity',type=int,default=380)
    p.add_argument('--nested',type=Path,help='TabPFN-Rel evaluation JSON for the reference task')
    a=p.parse_args()
    if a.nested:
        r,=[x for x in json.loads(a.nested.read_text()) if x['model'].startswith('tabpfn-rel-')]
        if r['test_rows']!=2223 or round(r['positive_rate'],4)!=.2479:
            p.error('Expected the 05:00 UTC reference split')
        runs['nested']=(round(r['accuracy'],4),round(r['f1'],4),r['average_precision'])
    if min(a.miss,a.capacity)<0:p.error('negative input')
    print('Choose',cost(a.miss,a.capacity))
