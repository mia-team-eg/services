import csv, io, json, os, re, zipfile, urllib.request, html
OUT="_site"
os.makedirs(OUT, exist_ok=True)
URLS=["https://ec.europa.eu/esco/download/ESCO%20dataset%20-%20v1.2.1%20-%20classification%20-%20en%20-%20csv.zip",
      "https://ec.europa.eu/esco/download/ESCO%20dataset%20-%20v1.2.1%20-%20classification%20-%20ar%20-%20csv.zip"]
def fetch(u):
    req=urllib.request.Request(u, headers={"User-Agent":"Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=180).read()
def occ_from(zbytes, name):
    z=zipfile.ZipFile(io.BytesIO(zbytes))
    for n in z.namelist():
        if n.endswith(name):
            return {r["conceptUri"]: r for r in csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8"))}
    return {}
en=occ_from(fetch(URLS[0]), "occupations_en.csv")
ar=occ_from(fetch(URLS[1]), "occupations_ar.csv")
REG=["طبيب","ممرض","قابلة","صيدل","أسنان","بيطري","محام","قاض","مهندس","معلم","مدرس","أستاذ","طيار","مراقب جوي","مفتش","مأمور","ضابط","شرطة","محقق","محاسب قانوني","مدقق","مراجع حسابات","عقاري","سمسار","طبيب نفسي","أخصائي نفسي","علاج طبيعي","أشعة","مختبر طبي","كاتب عدل","مأذون","إمام","قسيس","حارس","مساح","جيولوجي"]
DELIV={"1":("تقرير إداري مكتوب","ملف تحليل وتوصيات قابل للتنفيذ، بجدول أولويات وخطوات واضحة.",900,30),
 "2":("تقرير مهني مكتوب","ملف مكتوب مرتّب في التخصص: منهجية، تحليل، ونتائج قابلة للاستخدام.",1200,40),
 "3":("ملف تنفيذي مرتّب","ملف تنفيذي عملي (نماذج/جداول/قوائم فحص) جاهز للاستخدام.",800,25),
 "4":("تنظيم بيانات وجداول","تنظيم بياناتك في جداول وقوائم نظيفة مع نموذج متابعة.",700,20),
 "5":("نصوص وخطط تشغيل","نصوص مكتوبة وخطط تشغيل/بيع قابلة للتطبيق مع قائمة أول خطوات.",800,25),
 "6":("خطة مكتوبة وورقة بيانات","خطة مكتوبة وورقة بيانات مرتّبة بمصادر مؤرخة.",800,25),
 "7":("تصميم ومواصفات","تصميم/رسومات ومواصفات فنية مكتوبة قابلة للتنفيذ.",900,30),
 "8":("دليل تشغيل مكتوب","دليل تشغيل وإجراءات مكتوب مع قائمة فحص للمشغّل.",800,25),
 "9":("قايمة وجدول عمل مكتوب","قايمة عمل وجدول تنظيم مكتوب لمهمتك، جاهز للطباعة.",700,20)}
TPL=open("template.html",encoding="utf-8").read()
rows=[]; seen=set()
for uri,r in en.items():
    lab=r["preferredLabel"].strip()
    if not lab or lab in seen: continue
    seen.add(lab)
    a=ar.get(uri,{})
    rows.append({"uri":uri,"en":lab,"ar":(a.get("preferredLabel") or lab).strip(),"isco":r.get("iscoGroup","") or "9"})
rows.sort(key=lambda x:x["en"])
index=[]
for i,r in enumerate(rows,1):
    deliv,dd,eg,us=DELIV.get(str(r["isco"])[:1],DELIV["9"])
    reg=any(k in (r["ar"]+" "+r["en"]) for k in REG)
    fn="esco-%04d.html"%i
    page=TPL
    for k,v in {"{AR}":html.escape(r["ar"]),"{EN}":html.escape(r["en"]),"{SHORT}":html.escape(("خدمة استشارية رقمية: ملف مكتوب في التخصص، بدون ممارسة المهنة" if reg else deliv+" في تخصص "+r["ar"])),
                "{DELIV}":deliv,"{DELIVD}":dd,"{EG}":f"{eg:,}".replace(",","٬"),"{US}":str(us),"{DAYS}":"٣ أيام" if eg<1000 else "٤ أيام",
                "{REG}":("block" if reg else "none"),"{CTA}":("استفسار" if reg else "الطلب"),"{CTAB}":("ابعت استفسار (دقيقة واحدة)" if reg else "اطلب من الفورم (دقيقة واحدة)"),
                "{SLUG}":fn,"{PRICE}":str(eg)}.items():
        page=page.replace(k,v)
    open(os.path.join(OUT,fn),"w",encoding="utf-8").write(page)
    index.append((fn,r["ar"],r["en"],reg))
open(os.path.join(OUT,"index.html"),"w",encoding="utf-8").write(
 "<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='utf-8'><title>فريق ميا — كتالوج الخدمات</title>"
 "<style>body{font-family:system-ui;padding:20px;line-height:1.7}a{color:#0f766e}</style></head><body>"
 "<h1>فريق ميا — كتالوج الخدمات (%d مهنة)</h1><ul>"%len(index) +
 "".join("<li><a href='%s'>%s</a> — %s%s</li>"%(f,html.escape(a),html.escape(e)," (استفسار)" if rg else "") for f,a,e,rg in index) +
 "</ul></body></html>")
open(os.path.join(OUT,".nojekyll"),"w").write("")
print("pages",len(index))

KEY="8f3c9a1d7b2e4f6a9c0d1e2f3a4b5c6d"
BASE="https://mia-team-eg.github.io/services/"
open(os.path.join(OUT,KEY+".txt"),"w").write(KEY)
urls=[BASE+f for f,_,_,_ in index]
open(os.path.join(OUT,"sitemap.xml"),"w",encoding="utf-8").write(
 '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
 "".join("<url><loc>%s</loc><changefreq>weekly</changefreq><priority>0.6</priority></url>\n"%u for u in urls) +
 "</urlset>\n")
open(os.path.join(OUT,"robots.txt"),"w",encoding="utf-8").write("User-agent: *\nAllow: /\nSitemap: "+BASE+"sitemap.xml\n")
print("sitemap urls",len(urls))

