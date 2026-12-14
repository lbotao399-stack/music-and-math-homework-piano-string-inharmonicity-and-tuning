import csv, json, math, sys
from collections import defaultdict
from statistics import mean, median

def evidence(rows):
    takes=defaultdict(dict)
    for row in rows:
        if row[0]=="archive_key":
            continue
        if len(row)!=27:
            raise ValueError(f"expected 27 columns; got {len(row)}")
        if row[-1]=="1":
            takes[(int(row[0]),int(row[2]))][int(row[10])]=float(row[23])
        else:
            takes[(int(row[0]),int(row[2]))]
    return takes

def stiffness(f):
    odds=sorted(n for n in f if n%2)
    if len(odds)<2:
        return None
    x=[n*n for n in odds]
    y=[(f[n]/n)**2 for n in odds]
    xb,yb=mean(x),mean(y)
    slope=sum((u-xb)*(v-yb) for u,v in zip(x,y))/sum((u-xb)**2 for u in x)
    if slope<=0:
        return 0.
    intercept=yb-slope*xb
    return slope/intercept if intercept>0 else None

def evaluate(takes):
    fits={key:stiffness(f) for key,f in takes.items()}
    result=[]
    for (key,take),f in sorted(takes.items()):
        odds=sorted(n for n in f if n%2)
        evens=sorted(n for n in f if not n%2)
        donors=[(j,B) for (k,j),B in sorted(fits.items()) if k==key and j!=take and B is not None]
        entry=dict(key=key,take=take,donors=donors,odds=odds,evens=evens)
        if len(donors)<2 or len(odds)<2 or not evens:
            result.append(dict(entry,status="not_evaluable"))
            continue
        B=median(b for _,b in donors)
        def rms(b):
            gain=lambda n:n*math.sqrt(1+b*n*n)
            scale=mean(math.log(f[n]/gain(n)) for n in odds)
            return 1200/math.log(2)*math.sqrt(mean((scale+math.log(gain(n)/f[n]))**2 for n in evens))
        result.append(dict(entry,B=B,harmonic_rms_cent=rms(0.),transfer_rms_cent=rms(B)))
    return result

if __name__=="__main__":
    print(json.dumps(evaluate(evidence(csv.reader(sys.stdin))),indent=2,allow_nan=False))
