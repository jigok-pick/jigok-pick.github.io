import json,subprocess,sys,re
qs=sys.argv[1:]
for q in qs:
    out=subprocess.run(['maps','places',q,'--country','KR','--limit','5'],capture_output=True,text=True).stdout
    try: d=json.loads(out)
    except Exception: print('ERR',q); continue
    ps=d.get('data',{}).get('places',[])
    print('==',q)
    for p in ps:
        src=p['source']
        if src=='Kakao Map':
            print('  K',p['name'],'|',p.get('address'),'|',p.get('phone'),'|',round(p['latitude'],5),round(p['longitude'],5),'|',p.get('maps_url'))
        elif src=='Google Maps':
            addr=p.get('address') or ''
            if '서산' in addr or 'Sosan' in addr or 'Seosan' in addr:
                h=p.get('hours') or []
                print('  G',p['name'],'|',addr,'|',p.get('phone'),'| open=',p.get('open_now'),'|','; '.join(h),'|',p.get('website'))
