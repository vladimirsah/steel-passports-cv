"""Export seven evaluation series as an auditable long table. No network or OCR."""
from pathlib import Path
import csv,io,json,sys
base=Path(__file__).resolve().parent
def read(name):return json.loads(name.read_text(encoding="utf-8"))
def rows():
    yield ['series','page_key','pdf_url','sha256','page','rotate','row','role','value','left','top','right','bottom','heat','sample','note']
    for n,name in enumerate(('blind','blind','third','fourth','fifth','sixth','seventh'),1):
        p=base.parent/'auto'/name
        src=read(p/'sources.json')
        data=read(p/('labels2.json' if n==2 else 'labels.json'))
        ids=read(p/'ids.json') if n==4 else {}
        rot={k:v[1] for k,v in read(p/'pages.json').items()} if n in (5,6,7) else {a[0]:a[1] for a in (line.split() for line in (p/('sealed2' if n==2 else 'sealed')).read_text().splitlines())}
        for key in sorted(data):
            pdf,page=key.split('-')
            for field in data[key]:
                i=field['row'];kind=field['role'];note=''
                if n==1 and key=='14-5' and i==5 and kind=='T':
                    fix=read(p/'errata.json')[0]
                    assert field['value']==fix['from']
                    field['value']=fix['to'];note='value_corrected'
                if n==3:
                    boxes=read(p/'errata.json')
                    if key in boxes:
                        a,b,c,y,h=boxes[key]
                        field['box']=[a if kind=='Y' else b,y+i*h,b if kind=='Y' else c,y+(i+1)*h]
                        note='box_corrected'
                    if key=='20-83' and i==2:note='duplicate_20-82_row1'
                    if key in ('24-7','24-9','24-16'):note='uncertain_page'
                if n==6 and key in ("26-48","26-56"):note="uncertain_page"
                if n==6 and key=="13-29" and i==5 and kind=="T":note="uncertain_digit"
                if n==7 and key in read(p/"uncertain.json"):note="uncertain_page"
                nums=ids.get(key,{}).get(str(i),{})
                yield [n,key,*src[pdf],page,rot[key],i,kind,field['value'],*field['box'],nums.get('heat',''),nums.get('sample',''),note]
def main():
    buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(rows())
    file=base/'fields.csv'
    if '--check' in sys.argv:assert file.read_text(encoding='utf-8')==buf.getvalue()
    else:file.write_bytes(buf.getvalue().encode('utf-8'))
    print('Dataset verified:',len(buf.getvalue().splitlines())-1,'fields')
if __name__=='__main__':main()
