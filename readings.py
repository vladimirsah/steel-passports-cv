from pathlib import Path
import re,json
def load(file):return json.loads(Path(file).read_text())
def number(s):
    return int(s) if re.fullmatch('[0-9]{3}',str(s)) else 0
def readvision(key):
    v=load('vision/'+key+'.json')
    whole=[0]*12
    for hit in v['page']:
        x,y=700*hit['x'],620*hit['y']
        i=round((y-206)/62)
        if 0<=i<6 and abs(y-206-62*i)<29:
            for j,c in enumerate([320,570]):
                if abs(x-c)<100: whole[2*i+j]=number(hit['text'])
    crops=[number(a[0]['text']) if len(a)==1 else 0 for a in v['cells']]
    return whole,crops
def guard(a):
    b=a.copy()
    for i in range(0,12,2):
        if b[i] and b[i+1] and b[i]>b[i+1]: b[i:i+2]=[0,0]
    return b
