import json, re, urllib.request, urllib.error, urllib.parse, time, sys
UA={'User-Agent':'PeakIllustrations/1.0 (generic research client)'}
def apis(params, key, tries=4):
    for i in range(tries):
        r=api(params)
        if 'query' in r: return r['query'][key]
        time.sleep(8*(i+1))
    return []
def api(params, host='commons.wikimedia.org'):
    params={**params,'format':'json','formatversion':'2'}
    u=f'https://{host}/w/api.php?'+urllib.parse.urlencode(params)
    for i in range(6):
        time.sleep(1.5)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
        except urllib.error.HTTPError as e:
            err=e; ra=e.headers.get('Retry-After'); time.sleep(int(ra) if ra and ra.isdigit() else 10*(i+1))
        except Exception as e: time.sleep(5); err=e
    raise err
