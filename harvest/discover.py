"""Discover public dataset links; no authentication, no data publication."""
import json, time, urllib.request, urllib.parse, urllib.robotparser, urllib.error, datetime, hashlib, pathlib
from html.parser import HTMLParser
UA="POPIS-ACUOSA-public-discovery/1.0"
SOURCES={
 "dge_anuarios":"https://epidemiologia.salud.gob.mx/anuario/html/",
 "dge_morbilidad":"https://epidemiologia.salud.gob.mx/anuario/html/morbilidad_estatal.html",
 "dge_abiertos":"https://www.gob.mx/salud/documentos/datos-abiertos-152127",
 "sonora_boletines":"https://salud.sonora.gob.mx/index.php/informes-de-salud/boletin-sonora",
 "conapo":"https://www.datos.gob.mx/dataset/proyecciones-de-poblacion",
 "inegi":"https://www.inegi.org.mx/servicios/catalogounico/",
 "dgis_egresos":"https://www.dgis.salud.gob.mx/contenidos/basesdedatos/bdc_egresoshosp_gobmx.html"
}
ALLOWED={urllib.parse.urlsplit(x).hostname for x in SOURCES.values()}|{"gob.mx","datos.gob.mx","conapo.segob.gob.mx","www.inegi.org.mx","gaia.inegi.org.mx"}
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=set()
 def handle_starttag(self,tag,attrs):
  if tag in ("a","option"):
   a=dict(attrs);v=a.get("href") if tag=="a" else a.get("value")
   if v:self.links.add(v)
class Restricted(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  p=urllib.parse.urlsplit(newurl)
  if p.scheme!="https" or p.hostname not in ALLOWED:raise ValueError("redirect outside allowlist")
  return super().redirect_request(req,fp,code,msg,headers,newurl)
opener=urllib.request.build_opener(Restricted())
def fetch(url,limit=8_000_000):
 p=urllib.parse.urlsplit(url)
 if p.scheme!="https" or p.hostname not in ALLOWED:raise ValueError("source not allowed")
 with opener.open(urllib.request.Request(url,headers={"User-Agent":UA}),timeout=25) as r:
  b=r.read(limit+1)
  if len(b)>limit:raise ValueError("response too large")
  return b,r.geturl(),r.headers.get("Content-Type","")
def main():
 report=[];blocked=set();robots={}
 for name,url in SOURCES.items():
  host=urllib.parse.urlsplit(url).hostname
  row={"source":name,"url":url,"utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
  try:
   if host in blocked:raise ValueError("host paused after failure")
   if host not in robots:
    rp=urllib.robotparser.RobotFileParser()
    try:b,_,_=fetch("https://"+host+"/robots.txt",1_000_000);rp.parse(b.decode("utf-8","replace").splitlines())
    except urllib.error.HTTPError as e:
     if e.code==404:rp.parse([])
     else:raise
    robots[host]=rp
   if not robots[host].can_fetch(UA,url):raise PermissionError("robots disallows")
   time.sleep(max(3,robots[host].crawl_delay(UA) or 0))
   b,final,typ=fetch(url)
   if "html" not in typ.lower():raise ValueError("not HTML")
   parser=Links();parser.feed(b.decode("utf-8","replace"))
   links=set()
   for v in parser.links:
    u=urllib.parse.urljoin(final,v);p=urllib.parse.urlsplit(u)
    if p.scheme=="https" and p.hostname in ALLOWED and p.path.lower().endswith((".pdf",".csv",".zip",".xlsx",".xls",".geojson")):links.add(u)
   row.update(status="ok",sha256=hashlib.sha256(b).hexdigest(),candidates=sorted(links),note="candidate links only; no data validated")
  except Exception as e:
   blocked.add(host);row.update(status="unavailable",error=str(e))
  report.append(row)
 pathlib.Path("harvest_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print(json.dumps([{k:v for k,v in r.items() if k!="candidates"}|{"candidates":len(r.get("candidates",[]))} for r in report],ensure_ascii=False))
if __name__=="__main__":main()
