import csv, io, os, re, zipfile, urllib.request, html, json
from urllib.parse import quote

LANGS = ["ar","en","fr","de","es","it","pt"]  # only languages with an official ESCO v1.2.1 package
BASE = "https://mia-team-eg.github.io/services/"
KEY = "8f3c9a1d7b2e4f6a9c0d1e2f3a4b5c6d"
OUT = "_site"
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, KEY + ".txt"), "w").write(KEY)
for f in os.listdir("."):
    if (f.startswith("google") and f.endswith(".html")) or f == "BingSiteAuth.xml":
        open(os.path.join(OUT, f), "w").write(open(f, encoding="utf-8").read())
if os.path.isdir("media"):
    import shutil
    shutil.copytree("media", os.path.join(OUT, "media"), dirs_exist_ok=True)
import shutil as _sh
for _d in ("portfolio", "assets", "p"):
    if os.path.isdir(_d):
        _sh.copytree(_d, os.path.join(OUT, _d), dirs_exist_ok=True)
if os.path.exists("offer.html"):
    _sh.copy("offer.html", os.path.join(OUT, "offer.html"))
if os.path.exists("order.html"):
    _sh.copy("order.html", os.path.join(OUT, "order.html"))


ZIP = "https://ec.europa.eu/esco/download/ESCO%20dataset%20-%20v1.2.1%20-%20classification%20-{LANG}%20-%20csv.zip"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=300).read()

def load(lang):
    try:
        z = zipfile.ZipFile(io.BytesIO(fetch(ZIP.replace("{LANG}", lang))))
    except Exception as e:
        print("fail", lang, e)
        return {}
    name = "occupations_%s.csv" % lang
    for n in z.namelist():
        if n.endswith(name):
            return {r["conceptUri"]: r for r in csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8"))}
    return {}

if os.path.exists("data/esco-data.json"):
    _raw = json.load(open("data/esco-data.json", encoding="utf-8"))
    DATA = {l: {u: {"preferredLabel": v[0], "definition": v[1], "regulated": (v[2] if len(v) > 2 else None), "iscoGroup": (v[3] if len(v) > 3 else None)} for u, v in d.items()} for l, d in _raw.items()}
    print("data bundled", {k: len(v) for k, v in DATA.items()})
else:
    DATA = {l: load(l) for l in LANGS}
en = DATA["en"]
REL = json.load(open("related.json", encoding="utf-8")) if os.path.exists("related.json") else {}

UI = {
 "ar": dict(t="خدمة رقمية من Adawat Tools", get="بتستلم إيه بالظبط", only="مخرج رقمي فقط، بيتسلّم أونلاين", rev="جولة تعديلات واحدة مجانية بعد التسليم", pay="الدفع عند التسليم — مفيش دفع مقدم.", order="الطلب", inq="استفسار", ob="اطلب من الفورم (دقيقة واحدة)", ib="ابعت استفسار (دقيقة واحدة)", wa="واتساب", reg="المهنة دي منظّمة في بعض الدول. بنسلّم ملف رقمي فقط، وأي تنفيذ يخضع لترخيصك أو لمصدر محلي معتمد.", src="اسم المهنة من تصنيف ESCO الرسمي v1.2.1 (المفوضية الأوروبية).", cat="فهرس الخدمات"),
 "en": dict(t="digital service by Adawat Tools", get="What you get", only="A digital deliverable only, delivered online", rev="One free revision round after delivery", pay="Payment on delivery — no upfront payment.", order="Order", inq="Inquiry", ob="Order via the form (1 minute)", ib="Send an inquiry (1 minute)", wa="WhatsApp", reg="This occupation is regulated in some countries. We deliver a digital file only; any practice requires your licence or an approved local source.", src="Occupation name from the official ESCO classification v1.2.1 (European Commission).", cat="Service catalogue"),
 "fr": dict(t="service numérique par Adawat Tools", get="Ce que vous recevez", only="Un livrable numérique uniquement, livré en ligne", rev="Une révision gratuite après livraison", pay="Paiement à la livraison — aucun paiement d'avance.", order="Commander", inq="Demande", ob="Commander via le formulaire (1 minute)", ib="Envoyer une demande (1 minute)", wa="WhatsApp", reg="Cette profession est réglementée dans certains pays. Nous livrons uniquement un fichier numérique; toute pratique exige votre licence ou une source locale agréée.", src="Nom de la profession issu de la classification officielle ESCO v1.2.1 (Commission européenne).", cat="Catalogue de services"),
 "de": dict(t="digitale Leistung von Adawat Tools", get="Was Sie erhalten", only="Nur ein digitales Ergebnis, online geliefert", rev="Eine kostenlose Korrekturrunde nach Lieferung", pay="Zahlung bei Lieferung — keine Vorauszahlung.", order="Bestellen", inq="Anfrage", ob="Über das Formular bestellen (1 Minute)", ib="Anfrage senden (1 Minute)", wa="WhatsApp", reg="Dieser Beruf ist in einigen Ländern reguliert. Wir liefern nur eine digitale Datei; jede Ausübung erfordert Ihre Lizenz oder eine anerkannte lokale Quelle.", src="Berufsbezeichnung aus der offiziellen ESCO-Klassifikation v1.2.1 (Europäische Kommission).", cat="Dienstleistungskatalog"),
 "es": dict(t="servicio digital de Adawat Tools", get="Qué recibes", only="Solo un entregable digital, entregado en línea", rev="Una ronda de revisión gratuita tras la entrega", pay="Pago contra entrega — sin pago por adelantado.", order="Pedir", inq="Consulta", ob="Pedir por el formulario (1 minuto)", ib="Enviar una consulta (1 minuto)", wa="WhatsApp", reg="Esta profesión está regulada en algunos países. Entregamos solo un archivo digital; cualquier ejercicio requiere tu licencia o una fuente local aprobada.", src="Nombre de la profesión de la clasificación oficial ESCO v1.2.1 (Comisión Europea).", cat="Catálogo de servicios"),
 "it": dict(t="servizio digitale di Adawat Tools", get="Cosa ricevi", only="Solo un output digitale, consegnato online", rev="Un giro di revisione gratuito dopo la consegna", pay="Pagamento alla consegna — nessun anticipo.", order="Ordina", inq="Richiesta", ob="Ordina dal modulo (1 minuto)", ib="Invia una richiesta (1 minuto)", wa="WhatsApp", reg="Questa professione è regolamentata in alcuni paesi. Consegniamo solo un file digitale; qualsiasi esercizio richiede la tua licenza o una fonte locale approvata.", src="Nome della professione dalla classificazione ufficiale ESCO v1.2.1 (Commissione europea).", cat="Catalogo dei servizi"),
 "pt": dict(t="serviço digital da Adawat Tools", get="O que recebe", only="Apenas um resultado digital, entregue online", rev="Uma revisão gratuita após a entrega", pay="Pagamento na entrega — sem pagamento adiantado.", order="Encomendar", inq="Consulta", ob="Encomendar pelo formulário (1 minuto)", ib="Enviar uma consulta (1 minuto)", wa="WhatsApp", reg="Esta profissão é regulamentada em alguns países. Entregamos apenas um ficheiro digital; qualquer exercício exige a sua licença ou uma fonte local aprovada.", src="Nome da profissão da classificação oficial ESCO v1.2.1 (Comissão Europeia).", cat="Catálogo de serviços"),
 "tr": dict(t="Adawat Tools dijital hizmeti", get="Ne alıyorsunuz", only="Yalnızca dijital çıktı, çevrimiçi teslim", rev="Teslimden sonra bir ücretsiz revizyon", pay="Teslimatta ödeme — ön ödeme yok.", order="Sipariş", inq="Danışma", ob="Formdan sipariş ver (1 dakika)", ib="Danışma gönder (1 dakika)", wa="WhatsApp", reg="Bu meslek bazı ülkelerde düzenlemeye tabidir. Yalnızca dijital dosya teslim ediyoruz; her türlü icra sizin lisansınıza veya onaylı yerel kaynağa bağlıdır.", src="Meslek adı resmî ESCO sınıflandırması v1.2.1 (Avrupa Komisyonu).", cat="Hizmet kataloğu"),
 "ru": dict(t="цифровая услуга от Adawat Tools", get="Что вы получаете", only="Только цифровой результат, доставка онлайн", rev="Один бесплатный круг правок после сдачи", pay="Оплата при получении — без предоплаты.", order="Заказать", inq="Запрос", ob="Заказать через форму (1 минута)", ib="Отправить запрос (1 минута)", wa="WhatsApp", reg="Эта профессия регулируется в некоторых странах. Мы предоставляем только цифровой файл; любая практика требует вашей лицензии или признанного местного источника.", src="Название профессии из официальной классификации ESCO v1.2.1 (Европейская комиссия).", cat="Каталог услуг"),
 "zh": dict(t="Adawat Tools 数字服务", get="你会收到什么", only="仅数字交付物，在线交付", rev="交付后一次免费修改", pay="交付时付款 — 无需预付。", order="下单", inq="咨询", ob="通过表单下单（1分钟）", ib="发送咨询（1分钟）", wa="WhatsApp", reg="该职业在部分国家受监管。我们只交付数字文件；任何执业行为需由你持牌或依据经批准的本地来源。", src="职业名称来自官方 ESCO 分类 v1.2.1（欧盟委员会）。", cat="服务目录"),
 "hi": dict(t="Adawat Tools द्वारा डिजिटल सेवा", get="आपको क्या मिलेगा", only="केवल डिजिटल डिलीवरेबल, ऑनलाइन", rev="डिलीवरी के बाद एक मुफ़्त संशोधन", pay="डिलीवरी पर भुगतान — कोई अग्रिम नहीं।", order="ऑर्डर करें", inq="पूछताछ", ob="फ़ॉर्म से ऑर्डर करें (1 मिनट)", ib="पूछताछ भेजें (1 मिनट)", wa="WhatsApp", reg="यह पेशा कुछ देशों में विनियमित है। हम केवल डिजिटल फ़ाइल देते हैं; कोई भी अभ्यास आपके लाइसेंस या स्वीकृत स्थानीय स्रोत के अधीन है।", src="पेशे का नाम आधिकारिक ESCO वर्गीकरण v1.2.1 (यूरोपीय आयोग) से।", cat="सेवा सूची"),
 "ur": dict(t="Adawat Tools کی ڈیجیٹل سروس", get="آپ کو کیا ملے گا", only="صرف ڈیجیٹل فائل، آن لائن", rev="ڈیلیوری کے بعد ایک مفت نظرثانی", pay="ڈیلیوری پر ادائیگی — کوئی پیشگی نہیں۔", order="آرڈر کریں", inq="استفسار", ob="فارم سے آرڈر کریں (1 منٹ)", ib="استفسار بھیجیں (1 منٹ)", wa="WhatsApp", reg="یہ پیشہ بعض ممالک میں ضابطے کے تحت ہے۔ ہم صرف ڈیجیٹل فائل دیتے ہیں؛ کسی بھی عمل کے لیے آپ کا لائسنس یا منظور شدہ مقامی ذریعہ ضروری ہے۔", src="پیشے کا نام سرکاری ESCO درجہ بندی v1.2.1 (یورپی کمیشن) سے۔", cat="سروس کیٹلاگ"),
 "id": dict(t="layanan digital oleh Adawat Tools", get="Yang Anda terima", only="Hanya hasil digital, dikirim online", rev="Satu putaran revisi gratis setelah pengiriman", pay="Bayar saat pengiriman — tanpa uang muka.", order="Pesan", inq="Pertanyaan", ob="Pesan lewat formulir (1 menit)", ib="Kirim pertanyaan (1 menit)", wa="WhatsApp", reg="Profesi ini diatur di beberapa negara. Kami hanya mengirim berkas digital; praktik apa pun memerlukan lisensi Anda atau sumber lokal yang disetujui.", src="Nama profesi dari klasifikasi resmi ESCO v1.2.1 (Komisi Eropa).", cat="Katalog layanan"),
}
RTL = {"ar","ur"}
REG_EN = ["doctor","nurse","midwife","pharmac","dentist","veterinar","lawyer","judge","engineer","teacher","professor","pilot","air traffic","inspector","police","officer","security","auditor","accountant","real estate","psycholog","physiotherap","radiograph","lab assistant","notary","clergy","priest","imam","surveyor","geologist","optometr","surgeon","therapist","paramedic","customs","immigration"]
MARKETS = [("EG","EGP","ج",900),("SA","SAR","ر.س",70),("AE","AED","د.إ",70),("KW","KWD","د.ك",5.8),("QA","QAR","ر.ق",70),("GLOBAL","USD","$",19),("EU","EUR","€",17)]
PRIMARY = {"ar":"EG","en":"GLOBAL","fr":"EU","de":"EU","es":"EU","it":"EU","pt":"EU"}
MKLAB = {
 "ar": dict(h="الأسعار في أسواق تانية (تحويل معلن من سعر مصر)", mail="أو بالإيميل: ", n={"EG":"مصر","SA":"السعودية","AE":"الإمارات","KW":"الكويت","QA":"قطر","GLOBAL":"عالمي (دولار)","EU":"أوروبا (يورو)"}),
 "en": dict(h="Prices in other markets (declared conversion from the EGP base)", mail="Or by email: ", n={"EG":"Egypt","SA":"Saudi Arabia","AE":"UAE","KW":"Kuwait","QA":"Qatar","GLOBAL":"Global (USD)","EU":"Europe (EUR)"}),
}
MKLAB["fr"]=MKLAB["de"]=MKLAB["es"]=MKLAB["it"]=MKLAB["pt"]=MKLAB["en"]


DESKS = {
 "design": dict(name={"ar":"التصميم","en":"Design","fr":"Design","de":"Design","es":"Diseño","it":"Design","pt":"Design"},
   deliver={"ar":"ملف تصميم رقمي جاهز للطبع والنشر: هوية، منشور، أو إنفوجرافيك","en":"A print- and web-ready design file: identity, post or infographic","fr":"Un fichier de design prêt à imprimer et à publier","de":"Eine druck- und webfertige Design-Datei","es":"Un archivo de diseño listo para imprimir y publicar","it":"Un file di design pronto per stampa e web","pt":"Um ficheiro de design pronto para impressão e web"},
   buyer={"ar":"وكالات ومتاجر أونلاين","en":"Agencies and online stores","fr":"Agences et boutiques en ligne","de":"Agenturen und Onlineshops","es":"Agencias y tiendas online","it":"Agenzie e negozi online","pt":"Agências e lojas online"},
   egp=(400,3000)),
 "video": dict(name={"ar":"الفيديو","en":"Video","fr":"Vidéo","de":"Video","es":"Vídeo","it":"Video","pt":"Vídeo"},
   deliver={"ar":"ملف فيديو رقمي: مونتاج وقص وكابشن وتصدير بالمقاسات المطلوبة","en":"A finished video file: edit, cuts, captions, exported to the sizes you need","fr":"Un fichier vidéo fini : montage, coupes, sous-titres, exporté aux formats demandés","de":"Eine fertige Videodatei: Schnitt, Untertitel, in den gewünschten Formaten","es":"Un archivo de vídeo terminado: montaje, cortes, subtítulos, exportado","it":"Un file video finito: montaggio, tagli, sottotitoli, esportato","pt":"Um ficheiro de vídeo finalizado: montagem, cortes, legendas, exportado"},
   buyer={"ar":"صنّاع محتوى وعلامات تجارية","en":"Creators and brands","fr":"Créateurs et marques","de":"Creator und Marken","es":"Creadores y marcas","it":"Creator e marchi","pt":"Criadores e marcas"},
   egp=(600,5000)),
 "audio": dict(name={"ar":"الصوت","en":"Audio","fr":"Audio","de":"Audio","es":"Audio","it":"Audio","pt":"Áudio"},
   deliver={"ar":"ملف صوتي رقمي: تنظيف وموازنة وتصدير MP3/WAV","en":"A clean audio file: noise removal, levelling, exported as MP3/WAV","fr":"Un fichier audio propre : nettoyage, nivellement, export MP3/WAV","de":"Eine saubere Audiodatei: Rauschentfernung, Pegel, Export als MP3/WAV","es":"Un archivo de audio limpio: limpieza, nivelación, exportación MP3/WAV","it":"Un file audio pulito: pulizia, livellamento, export MP3/WAV","pt":"Um ficheiro de áudio limpo: limpeza, nivelação, exportação MP3/WAV"},
   buyer={"ar":"بودكاست ودورات تدريبية","en":"Podcasts and course makers","fr":"Podcasts et créateurs de cours","de":"Podcasts und Kursanbieter","es":"Podcasts y creadores de cursos","it":"Podcast e creatori di corsi","pt":"Podcasts e criadores de cursos"},
   egp=(300,2000)),
 "transcription": dict(name={"ar":"التفريغ","en":"Transcription","fr":"Transcription","de":"Transkription","es":"Transcripción","it":"Trascrizione","pt":"Transcrição"},
   deliver={"ar":"تفريغ مكتوب مراجَع + ملف SRT بفواصل زمنية","en":"A reviewed written transcript plus an SRT file with timecodes","fr":"Une transcription relue plus un fichier SRT avec timecodes","de":"Ein geprüftes Transkript plus SRT-Datei mit Timecodes","es":"Una transcripción revisada más un archivo SRT con códigos de tiempo","it":"Una trascrizione rivista più un file SRT con timecode","pt":"Uma transcrição revista mais um ficheiro SRT com timecodes"},
   buyer={"ar":"محامون وباحثون ومنصات تدريب نماذج الذكاء الاصطناعي","en":"Lawyers, researchers and AI training platforms","fr":"Juristes, chercheurs et plateformes d'IA","de":"Juristen, Forscher und KI-Plattformen","es":"Abogados, investigadores y plataformas de IA","it":"Legali, ricercatori e piattaforme IA","pt":"Juristas, investigadores e plataformas de IA"},
   egp=(50,1500)),
 "translation": dict(name={"ar":"الترجمة","en":"Translation","fr":"Traduction","de":"Übersetzung","es":"Traducción","it":"Traduzione","pt":"Tradução"},
   deliver={"ar":"ترجمة بشرية مراجَعة + ملف ثنائي اللغة","en":"A human-reviewed translation plus a bilingual file","fr":"Une traduction révisée par un humain plus un fichier bilingue","de":"Eine menschlich geprüfte Übersetzung plus zweisprachige Datei","es":"Una traducción revisada por una persona más un archivo bilingüe","it":"Una traduzione rivista da una persona più un file bilingue","pt":"Uma tradução revista por uma pessoa mais um ficheiro bilingue"},
   buyer={"ar":"شركات تصدير ومنظمات دولية","en":"Exporters and international organisations","fr":"Exportateurs et organisations internationales","de":"Exporteure und internationale Organisationen","es":"Exportadores y organizaciones internacionales","it":"Esportatori e organizzazioni internazionali","pt":"Exportadores e organizações internacionais"},
   egp=(120,4000)),
 "documents": dict(name={"ar":"المستندات","en":"Documents","fr":"Documents","de":"Dokumente","es":"Documentos","it":"Documenti","pt":"Documentos"},
   deliver={"ar":"مستند رقمي منسّق: سيرة، عرض، تقرير أو ملف إجراءات","en":"A formatted document: CV, deck, report or process file","fr":"Un document mis en forme : CV, présentation, rapport","de":"Ein formatiertes Dokument: Lebenslauf, Präsentation, Bericht","es":"Un documento formateado: CV, presentación, informe","it":"Un documento formattato: CV, presentazione, relazione","pt":"Um documento formatado: CV, apresentação, relatório"},
   buyer={"ar":"باحثو عمل ومهاجرون وشركات صغيرة","en":"Job seekers, migrants and small firms","fr":"Demandeurs d'emploi, migrants et petites entreprises","de":"Jobsuchende, Migranten und kleine Firmen","es":"Buscadores de empleo, migrantes y pequeñas empresas","it":"Cercatori di lavoro, migranti e piccole imprese","pt":"Candidatos, migrantes e pequenas empresas"},
   egp=(250,2500)),
 "seo": dict(name={"ar":"السيو والمحتوى","en":"SEO and content","fr":"SEO et contenu","de":"SEO und Content","es":"SEO y contenido","it":"SEO e contenuti","pt":"SEO e conteúdo"},
   deliver={"ar":"وصف ومحتوى محسّن للبحث + قائمة كلمات مفتاحية","en":"Search-optimised copy plus a keyword list","fr":"Textes optimisés pour la recherche plus une liste de mots-clés","de":"Suchoptimierte Texte plus Keyword-Liste","es":"Textos optimizados para búsqueda más lista de palabras clave","it":"Testi ottimizzati per la ricerca più elenco keyword","pt":"Textos otimizados para pesquisa mais lista de palavras-chave"},
   buyer={"ar":"متاجر أونلاين وشركات خدمات","en":"Online stores and service firms","fr":"Boutiques en ligne et sociétés de services","de":"Onlineshops und Dienstleister","es":"Tiendas online y empresas de servicios","it":"Negozi online e aziende di servizi","pt":"Lojas online e empresas de serviços"},
   egp=(300,3000)),
 "research": dict(name={"ar":"البحث","en":"Research","fr":"Recherche","de":"Recherche","es":"Investigación","it":"Ricerca","pt":"Investigação"},
   deliver={"ar":"ملف بحثي مرتّب بمصادر موثّقة","en":"A structured research file with cited sources","fr":"Un dossier de recherche structuré avec sources","de":"Eine strukturierte Recherchedatei mit Quellen","es":"Un dossier de investigación con fuentes","it":"Un dossier di ricerca con fonti","pt":"Um dossiê de investigação com fontes"},
   buyer={"ar":"طلبة وشركات بتجهّز قرارات","en":"Students and firms preparing decisions","fr":"Étudiants et entreprises","de":"Studierende und Unternehmen","es":"Estudiantes y empresas","it":"Studenti e aziende","pt":"Estudantes e empresas"},
   egp=(500,4000)),
 "admin": dict(name={"ar":"الأعمال الإدارية","en":"Admin","fr":"Administratif","de":"Verwaltung","es":"Administración","it":"Amministrazione","pt":"Administrativo"},
   deliver={"ar":"ملف إداري منظّم: جدول متابعة أو تنظيف بيانات","en":"An organised admin file: tracker or cleaned data","fr":"Un fichier administratif organisé : suivi ou données nettoyées","de":"Eine organisierte Verwaltungsdatei: Tracker oder bereinigte Daten","es":"Un archivo administrativo organizado: seguimiento o datos limpios","it":"Un file amministrativo organizzato: monitoraggio o dati puliti","pt":"Um ficheiro administrativo organizado: acompanhamento ou dados limpos"},
   buyer={"ar":"مشاريع صغيرة وفريلانسرز","en":"Small businesses and freelancers","fr":"Petites entreprises et indépendants","de":"Kleine Firmen und Freelancer","es":"Pequeñas empresas y autónomos","it":"Piccole imprese e freelance","pt":"Pequenos negócios e freelancers"},
   egp=(200,1500)),
}
DESK_RULES = [("translat","translation"),("interpret","translation"),("linguist","translation"),("localis","translation"),("localiz","translation"),("subtitl","transcription"),("caption","transcription"),("transcri","transcription"),
 ("video","video"),("film","video"),("editor","video"),("broadcast","video"),("audio","audio"),("sound","audio"),("music","audio"),
 ("graphic","design"),("design","design"),("illustrat","design"),("artist","design"),("fashion","design"),("interior","design"),("photograph","design"),
 ("seo","seo"),("market","seo"),("content","seo"),("copywrit","seo"),("public relation","seo"),("advertis","seo"),("social","seo"),
 ("research","research"),("scien","research"),("analyst","research"),("statistic","research"),("econom","research"),
 ("clerk","admin"),("secretar","admin"),("assistant","admin"),("reception","admin"),("data entry","admin"),("bookkeep","admin"),("account","admin")]
def desk_for(isco, en_lab):
    low = en_lab.lower()
    for k, d in DESK_RULES:
        if k in low: return d
    g = (isco or "9")[0]
    return {"1":"research","2":"documents","3":"documents","4":"admin","5":"seo","6":"research","7":"design","8":"admin","9":"admin"}.get(g,"admin")

def slug(n): return "esco-%04d.html" % n
rows = []
seen = set()
for uri, r in en.items():
    lab = (r.get("preferredLabel") or "").strip()
    if not lab or lab in seen: continue
    seen.add(lab)
    rows.append((uri, lab, (r.get("iscoGroup") or "9")))
rows.sort(key=lambda x: x[1])

def label(uri, lang, fallback):
    d = DATA.get(lang, {}).get(uri)
    if d and (d.get("preferredLabel") or "").strip():
        return d["preferredLabel"].strip()
    return fallback

sitemaps = {}
legacy = []
for i, (uri, en_lab, isco) in enumerate(rows, 1):
    fn = slug(i)
    _en = DATA.get("en", {}).get(uri) or {}
    _off = _en.get("regulated")
    reg = bool(_off) if _off is not None else any(k in en_lab.lower() for k in REG_EN)
    for lang in LANGS:
        u = UI[lang]
        ar_lab = label(uri, lang, en_lab)
        pm = [m for m in MARKETS if m[0] == PRIMARY[lang]][0]
        eg, cur = pm[3], pm[2]
        ml = MKLAB[lang]
        mktable = "".join('<tr><td>%s</td><td>%s %s</td></tr>' % (ml["n"][m[0]], m[3], (m[2] if lang == "ar" else m[1])) for m in MARKETS)
        mkblock = '<h2>%s</h2><table class="mk">%s</table>' % (ml["h"], mktable)
        dk = DESK_RULES and desk_for(isco, en_lab)
        D = DESKS[dk]
        pmin, pmax = D["egp"]
        umin, umax = int(round(pmin/47.4)), int(round(pmax/47.4))
        OFFER_LAB = {"ar":"عرض الخدمة","en":"What we sell","fr":"Notre offre","de":"Unser Angebot","es":"Nuestra oferta","it":"La nostra offerta","pt":"A nossa oferta"}.get(lang,"What we sell")
        PRICE_LAB = {"ar":"نطاق السعر","en":"Price band","fr":"Fourchette de prix","de":"Preisspanne","es":"Rango de precio","it":"Fascia di prezzo","pt":"Intervalo de preço"}.get(lang,"Price band")
        BUYER_LAB = {"ar":"مين بيدفع","en":"Who pays","fr":"Qui paie","de":"Wer zahlt","es":"Quién paga","it":"Chi paga","pt":"Quem paga"}.get(lang,"Who pays")
        DESK_LAB = {"ar":"المكتب المسؤول","en":"Delivery desk","fr":"Équipe responsable","de":"Zuständiges Team","es":"Equipo responsable","it":"Team responsabile","pt":"Equipa responsável"}.get(lang,"Delivery desk")
        offer_block = ('<h2>%s</h2><p>%s</p>'
            '<p class="meta"><b>%s:</b> %s – %s %s · $%s – $%s</p>'
            '<p class="meta"><b>%s:</b> %s</p>'
            '<p class="meta"><b>%s:</b> %s</p>') % (
            OFFER_LAB, html.escape(D["deliver"][lang]),
            PRICE_LAB, format(pmin, ","), format(pmax, ","), "ج.م" if lang=="ar" else "EGP", format(umin,","), format(umax,","),
            BUYER_LAB, html.escape(D["buyer"][lang]),
            DESK_LAB, html.escape(D["name"][lang]))
        d = DATA.get(lang, {}).get(uri) or {}
        definition = (d.get("definition") or "").strip()
        if len(definition) > 320: definition = definition[:317].rsplit(" ", 1)[0] + "…"
        if not definition:
            definition = {"ar":"ESCO مش ناشر تعريف لهذه المهنة.","en":"ESCO publishes no definition for this occupation."}.get(lang, "ESCO publishes no definition for this occupation.")
        deflabel = {"ar":"تعريف المهنة من ESCO","en":"Occupation definition from ESCO","fr":"Définition de la profession selon ESCO","de":"Berufsdefinition nach ESCO","es":"Definición de la ocupación según ESCO","it":"Definizione della professione secondo ESCO","pt":"Definição da profissão segundo o ESCO"}.get(lang, "Occupation definition from ESCO")
        fromlab = {"ar":"يبدأ من","en":"From","fr":"À partir de","de":"Ab","es":"Desde","it":"Da","pt":"A partir de"}.get(lang, "From")
        heroprice = ("%s %s" % (format(pmin, ","), "ج.م")) if lang == "ar" else ("%s EGP ($%s)" % (format(pmin, ","), format(umin, ",")))
        priv = {"ar":"الموقع بيستخدم تحليلات مجهولة لتحسين الخدمة. مفيش بيانات شخصية بتُجمع أو تُباع.",
                "en":"This site uses anonymous analytics to improve the service. No personal data is collected or sold.",
                "fr":"Ce site utilise des statistiques anonymes pour améliorer le service. Aucune donnée personnelle n'est collectée ni vendue.",
                "de":"Diese Website verwendet anonyme Analysen zur Verbesserung des Angebots. Es werden keine personenbezogenen Daten erhoben oder verkauft.",
                "es":"Este sitio usa analíticas anónimas para mejorar el servicio. No se recopilan ni se venden datos personales.",
                "it":"Questo sito usa analisi anonime per migliorare il servizio. Nessun dato personale viene raccolto o venduto.",
                "pt":"Este site usa análises anónimas para melhorar o serviço. Nenhum dado pessoal é recolhido ou vendido."}.get(lang, "This site uses anonymous analytics to improve the service. No personal data is collected or sold.")
        alts = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (l, BASE + "s/%s/%s" % (l, fn)) for l in LANGS)
        alts += '<link rel="alternate" hreflang="x-default" href="%s">' % (BASE + "s/en/" + fn)
        page = f"""<!DOCTYPE html>
<html lang="{lang}" dir="{'rtl' if lang in RTL else 'ltr'}">
<head>
<meta charset="utf-8">
<script>(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i+"?ref=bwt";y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window,document,"clarity","script","zur7tcwaiz");</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(ar_lab)} — {u['t']}</title>
<meta name="description" content="{html.escape(ar_lab)}: {html.escape(definition[:150])} {fromlab} {heroprice}. {u['pay']}">
{alts}
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Service","name":"{html.escape(ar_lab)}","alternateName":"{html.escape(en_lab)}","description":"{html.escape(definition[:200])}","provider":{{"@type":"Organization","name":"Adawat Tools","areaServed":["EG","SA","AE","KW","QA","US","EU"]}},"offers":{{"@type":"Offer","priceSpecification":{{"@type":"PriceSpecification","minPrice":"{eg}","priceCurrency":"{pm[1]}"}},"availability":"https://schema.org/InStock"}},"url":"{BASE}s/{lang}/{fn}"}}</script>
<style>
body{{font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;margin:0;background:#f7f8fa;color:#111}}
.wrap{{max-width:820px;margin:0 auto;padding:0 16px}}
header.site{{background:#0b1220;color:#fff;padding:12px 0;font-size:14px}}
header.site a{{color:#9fe3d6;text-decoration:none}}
.hero{{background:#0f766e;color:#fff;border-radius:14px;padding:22px;margin:16px 0}}
.hero h1{{margin:0 0 8px;font-size:1.5em}}
.price{{font-size:1.15em;font-weight:800;background:#fff;color:#0f766e;display:inline-block;padding:6px 14px;border-radius:999px;margin-top:10px}}
.btn{{display:inline-block;background:#1f5fd0;color:#fff!important;text-decoration:none;font-weight:800;padding:12px 22px;border-radius:999px;margin:6px 6px 0 0}}
.btn2{{background:#25d366}}
.meta{{color:#64748b;font-size:.95em}}
table.mk{{border-collapse:collapse;width:100%;font-size:.95em;margin:6px 0 14px}}
table.mk td{{border-bottom:1px solid #e2e8f0;padding:6px 4px}}
.reg{{border:1px solid #f0c36d;background:#fff8e6;border-radius:10px;padding:10px;margin:10px 0;display:{'block' if reg else 'none'}}}
footer{{padding:20px 0;color:#64748b;font-size:13px}}
</style>
</head>
<body>
<header class="site"><div class="wrap"><a href="{BASE}index.html">{u['cat']}</a></div></header>
<main class="wrap">
<div class="hero">
<h1>{html.escape(ar_lab)}</h1>
<p style="margin:0">{html.escape(en_lab)}</p>
<p style="margin:10px 0 2px;font-size:.8em;letter-spacing:.04em;text-transform:uppercase;color:#bfe9e1">{deflabel}</p>
<p style="margin:0">{html.escape(definition)}</p>
<div class="price">{fromlab} {heroprice}</div>
</div>
{mkblock}
{offer_block}
<h2>{u['get']}</h2>
<ul><li>{u['only']}</li><li>{u['rev']}</li></ul>
<p class="meta">{u['pay']}</p>
<div class="reg"><b>!</b> {u['reg']}</div>
<h2>{u['inq'] if reg else u['order']}</h2>
<p class="meta">{ml['mail']}<a href="mailto:miacontent@murena.io">miacontent@murena.io</a></p>
<p><a class="btn" href="../../order.html?job={quote(ar_lab)}&lang={lang}&desk={dk}&price={pmin}" rel="noopener">{u['ib'] if reg else u['ob']}</a>
<a class="btn btn2" href="https://wa.me/201016268490" target="_blank" rel="noopener">{u['wa']}</a></p>
<p class="meta">{u['src']} {html.escape(en_lab)}.</p>
</main>
<footer class="wrap">Adawat Tools — Adawat Tools<br><span style="font-size:12px;line-height:1.5">{priv}</span></footer>
</body>
</html>
"""
        path = os.path.join(OUT, "s", lang)
        os.makedirs(path, exist_ok=True)
        if REL:
            _ids = REL.get(str(i)) or []
            if _ids:
                _rb = "".join("<li><a href=\"/services/s/%s/%s\">%s</a></li>" % (lang, slug(k), html.escape(label(rows[k-1][0], lang, rows[k-1][1]))) for k in _ids)
                _hdr = "مهن قريبة" if lang == "ar" else "Related occupations"
                page = page.replace('<footer class="wrap">', "<h2>%s</h2><ul>%s</ul>" % (_hdr, _rb) + '<footer class="wrap">', 1)
        open(os.path.join(path, fn), "w", encoding="utf-8").write(page)
        sitemaps.setdefault(lang, []).append(BASE + "s/%s/%s" % (lang, fn))
    if True:
        legacy.append((fn, en_lab))

# language index pages
for lang in LANGS:
    u = UI[lang]
    lst = "".join('<li><a href="%s">%s</a></li>' % (sitemaps[lang][i].replace(BASE, ""), label(rows[i][0], lang, rows[i][1])) for i in range(len(rows)))
    p = os.path.join(OUT, "s", lang)
    open(os.path.join(p, "index.html"), "w", encoding="utf-8").write(
        f'<!DOCTYPE html><html lang="{lang}" dir="{"rtl" if lang in RTL else "ltr"}"><head><meta charset="utf-8"><title>{u["cat"]} — Adawat Tools</title></head><body><h1>{u["cat"]} ({len(rows)})</h1><ul>{lst}</ul></body></html>')

# sitemaps
for lang, urls in sitemaps.items():
    open(os.path.join(OUT, "sitemap-%s.xml" % lang), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join("<url><loc>%s</loc></url>\n" % x for x in urls) + "</urlset>\n")
open(os.path.join(OUT, "sitemap_index.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join("<sitemap><loc>%ssitemap-%s.xml</loc></sitemap>\n" % (BASE, l) for l in LANGS) + "</sitemapindex>\n")
open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write("User-agent: *\nAllow: /\nSitemap: " + BASE + "sitemap_index.xml\n")

# root index
_home = '''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Adawat Tools — %d مهنة، خدمة رقمية بسعر معلن</title>
<meta name="description" content="فهرس 3039 مهنة من تصنيف ESCO، كل مهنة بصفحة فيها الخدمة والسعر وزرار طلب. تسليم رقمي عن بُعد، الدفع عند التسليم.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Adawat Tools">
<meta property="og:title" content="Adawat Tools — 3039 مهنة، خدمة رقمية بسعر معلن">
<meta property="og:description" content="فهرس 3039 مهنة من تصنيف ESCO، كل مهنة بصفحة فيها الخدمة والسعر وزرار طلب. تسليم رقمي عن بُعد، الدفع عند التسليم.">
<meta property="og:url" content="https://mia-team-eg.github.io/services/">
<meta property="og:locale" content="ar_EG">
<meta name="twitter:card" content="summary">

<style>body{font-family:system-ui,'Segoe UI',Tahoma,sans-serif;margin:0;background:#faf9f7;color:#1b1b1b;line-height:1.8}
.wrap{max-width:820px;margin:0 auto;padding:30px 20px 60px}
h1{font-size:1.7rem;margin:.2em 0 .3em}.lead{font-size:1.03rem;color:#333}
a.big{display:block;background:#fff;border:1px solid #e6e1d8;border-radius:10px;padding:16px 18px;margin:12px 0;text-decoration:none;color:#0b5c8a;font-weight:700}
a.big span{display:block;font-weight:400;color:#5a5a5a;font-size:.92rem;margin-top:4px}
footer{border-top:1px solid #e8e4de;margin-top:34px;padding-top:12px;font-size:.88rem;color:#5a5a5a}</style>
</head><body><div class="wrap">
<h1>Adawat Tools — خدمة رقمية لكل مهنة</h1>
<p class="lead">%d مهنة من تصنيف ESCO الرسمي، كل واحدة بصفحة فيها: الخدمة اللي بنقدّمها، السعر بالجنيه والدولار، وزرار طلب. التسليم رقمي عن بُعد، والدفع عند التسليم.</p>
<a class="big" href="s/ar/index.html">فهرس المهن بالعربية — %d مهنة<span>كل المهن، مرتبة، وكل واحدة بصفحة وسعر</span></a>
<a class="big" href="s/en/index.html">Occupations index (English) — %d<span>Same pages in English</span></a>
<a class="big" href="search.html">ابحث عن مهنتك<span>اكتب بالعربي أو الإنجليزي واطلع على الصفحة والسعر</span></a>
<a class="big" href="p/index.html">الخدمات الجاهزة — 23 خدمة<span>صفحة لكل خدمة بعيّنة وسعر وزرار طلب</span></a>
<a class="big" href="maqalat/index.html">مقالات<span>تفريغ، ترجمة، وصول رقمي، فواتير، تسعير</span></a>
<a class="big" href="offer.html">الأسعار والشروط<span>الدفع عند التسليم — مفيش دفع مقدم</span></a>
<footer>Adawat Tools · <a href="mailto:miacontent@murena.io">miacontent@murena.io</a> · واتساب 01016268490</footer>
</div></body></html>''' % (len(rows), len(rows), len(rows), len(rows))
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(_home)
print("occupations", len(rows), "pages", len(rows) * len(LANGS))

# ---------- Arabic city pages + search layer ----------
import json as _json
_prof = []
for _i, (_uri, _en, _isco) in enumerate(rows, 1):
    _ar = label(_uri, "ar", _en)
    _d = desk_for(_isco, _en)
    _band = DESKS[_d]["egp"]
    _snip = (DATA.get("ar", {}).get(_uri) or {}).get("definition") or ""
    _prof.append([_i, _ar, _en, _d, _band[0], _band[1], _snip[:130]])
_json.dump(_prof, open(os.path.join(OUT, "search-index.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("search index", len(_prof))

_dn = {k: v["name"]["ar"] for k, v in DESKS.items()}
_ord = os.path.join(OUT, "order.html")
_css = """body{font-family:system-ui,'Segoe UI',Tahoma,sans-serif;margin:0;background:#faf9f7;color:#1b1b1b;line-height:1.7}
.wrap{max-width:900px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:1.7rem;margin:.2em 0 .1em}h2{font-size:1.15rem;margin:1.6em 0 .5em}
a{color:#0b5c8a;text-decoration:none}a:hover{text-decoration:underline}
.lead{font-size:1.02rem;color:#333}
ul.p{list-style:none;padding:0;margin:0}
ul.p li{padding:8px 0;border-bottom:1px solid #e8e4de}
.band{color:#5a5a5a;font-size:.92rem}
.cta{display:inline-block;background:#0b5c8a;color:#fff;padding:11px 20px;border-radius:6px;margin-top:18px;font-weight:600}
nav.top{background:#fff;border-bottom:1px solid #e8e4de;padding:10px 20px;font-size:.95rem}
nav.top a{margin-left:14px}
input[type=search]{width:100%;padding:13px 14px;font-size:1.05rem;border:1px solid #c9c3ba;border-radius:6px;font-family:inherit}
.res{margin-top:16px}
.res .it{padding:12px 0;border-bottom:1px solid #e8e4de}
.tag{display:inline-block;background:#eef4f8;color:#0b5c8a;border-radius:4px;padding:1px 8px;font-size:.85rem;margin-inline-start:6px}
footer{border-top:1px solid #e8e4de;margin-top:40px;padding-top:14px;font-size:.88rem;color:#5a5a5a}"""
_nav = '<nav class="top"><a href="/services/">الفهرس</a><a href="/services/search.html">بحث</a><a href="/services/offer.html">الأسعار</a><a href="/services/order.html">اطلب</a></nav>'

CITIES = [("cairo","القاهرة","EGP","جنيه مصري"),("riyadh","الرياض","SAR","ريال سعودي"),("jeddah","جدة","SAR","ريال سعودي"),
 ("dubai","دبي","AED","درهم إماراتي"),("abu-dhabi","أبوظبي","AED","درهم إماراتي"),("doha","الدوحة","QAR","ريال قطري"),
 ("kuwait","الكويت","KWD","دينار كويتي"),("amman","عمّان","JOD","دينار أردني"),("beirut","بيروت","USD","دولار أمريكي"),
 ("casablanca","الدار البيضاء","MAD","درهم مغربي")]
os.makedirs(os.path.join(OUT, "city"), exist_ok=True)
_pick = []
for _d in ("documents", "seo", "design", "admin", "translation", "research"):
    _pick += [p for p in _prof if p[3] == _d][:3]
for _slug, _name, _cur, _cname in CITIES:
    _items = "".join(
        '<li><a href="/services/s/ar/%s">%s</a><span class="tag">%s</span><div class="band">من %d إلى %d ج.م · التسليم عن بُعد</div></li>'
        % ("esco-%04d.html" % p[0], p[1], _dn[p[3]], p[4], p[5]) for p in _pick)
    _body = ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1">'
      '<title>خدمات Adawat Tools في %s — تسليم عن بُعد</title>'
      '<meta name="description" content="خدمات مكتبية وتحريرية وتصميم عن بُعد لعملاء %s: مستندات، سيو، تصميم، إدخال بيانات وترجمة بأسعار معلنة.">'
      '<link rel="canonical" href="%scity/%s.html">'
      '<script defer data-domain="mia-team-eg.github.io" src="https://plausible.io/js/script.js"></script>'
      '<style>%s</style></head><body>%s<div class="wrap">'
      '<h1>خدمات Adawat Tools في %s</h1>'
      '<p class="lead">Adawat Tools يسلّم شغل مكتبي وتحريري وتصميم عن بُعد لعملاء %s. الأسعار معلنة قبل الطلب، والتسليم رقمي بالكامل، والدفع بتحويل بنكي أو إنستاباي أو ويسترن يونيون.</p>'
      '<h2>أكثر الخدمات طلبًا</h2><ul class="p">%s</ul>'
      '<h2>طريقة العمل</h2><p>ترسل الملف أو الوصف، نرد بتأكيد السعر والمدة، ونسلّم الملف النهائي. لا حاجة لزيارة مكتب ولا لعقد طويل.</p>'
      '<a class="cta" href="/services/order.html?city=%s">اطلب خدمة</a>'
      '<h2>تصفّح</h2><p><a href="/services/s/ar/">كل المهن بالعربية (3039 مهنة)</a> · <a href="/services/search.html">بحث</a> · <a href="/services/offer.html">الأسعار</a></p>'
      '<footer>الأسعار بالجنيه المصري وتُحوّل إلى %s (%s) عند الطلب من %s. لا نجمع بيانات دفع على الموقع. '
      '<a href="/services/privacy.html">الخصوصية</a></footer>'
      '</div></body></html>') % (_name, _name, BASE, _slug, _css, _nav, _name, _name, _items, _slug, _cname, _cur, _name)
    open(os.path.join(OUT, "city", _slug + ".html"), "w", encoding="utf-8").write(_body)
print("city pages", len(CITIES))
_city_urls = ["%scity/%s.html" % (BASE, c[0]) for c in CITIES] + [BASE + "search.html", BASE + "offer.html", BASE + "order.html"]
open(os.path.join(OUT, "sitemap-city.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join("<url><loc>%s</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>\n" % u for u in _city_urls) +
    "</urlset>\n")
_sp = os.path.join(OUT, "sitemap_index.xml")
_sx = open(_sp, encoding="utf-8").read()
if "sitemap-city.xml" not in _sx:
    _sx = _sx.replace("</sitemapindex>", "<sitemap><loc>%ssitemap-city.xml</loc></sitemap>\n</sitemapindex>" % BASE)
    open(_sp, "w", encoding="utf-8").write(_sx)
print("city sitemap", len(_city_urls))


_search = ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
  '<meta name="viewport" content="width=device-width,initial-scale=1"><title>بحث في 3039 مهنة — Adawat Tools</title>'
  '<meta name="description" content="ابحث عن مهنتك من 3039 مهنة ESCO واعرف الخدمة والسعر المقترح للتسليم عن بُعد.">'
  '<style>%s</style></head><body>%s<div class="wrap"><h1>ابحث عن مهنتك</h1>'
  '<p class="lead">3039 مهنة من تصنيف ESCO. اكتب بالعربية أو الإنجليزية.</p>'
  '<input id="q" type="search" placeholder="مثال: مترجم، إدخال بيانات، graphic designer" autofocus>'
  '<div class="res" id="res"></div>'
  '<footer>النتائج من تصنيف ESCO الرسمي. <a href="/services/s/ar/">الفهرس الكامل</a> · <a href="/services/offer.html">الأسعار</a></footer>'
  '</div><script>'
  'var D=[],DM={"\u062a\u0631\u062c\u0645\u0647":"translation","\u062a\u0635\u0645\u064a\u0645":"design","\u0633\u064a\u0648":"seo","seo":"seo","\u0628\u062d\u062b":"research","\u0627\u062f\u0627\u0631\u0647":"admin","\u0627\u062f\u062e\u0627\u0644":"admin","\u0645\u0633\u062a\u0646\u062f\u0627\u062a":"documents","\u0635\u0648\u062a":"audio","\u0635\u0648\u062a\u064a\u0627\u062a":"audio","\u0641\u064a\u062f\u064a\u0648":"video","\u062a\u0641\u0631\u064a\u063a":"transcription","\u0627\u062e\u0631\u0627\u062c":"video","\u0645\u0648\u0646\u062a\u0627\u062c":"video","data":"admin","entry":"admin","translation":"translation","design":"design","video":"video","audio":"audio","research":"research","admin":"admin"};var DN={translation:"ترجمة",design:"تصميم",seo:"سيو ومحتوى",research:"بحث",admin:"إداري",documents:"مستندات",audio:"صوت",video:"فيديو",transcription:"تفريغ"};var SYM={"\u0645\u062f\u062e\u0644":"\u0627\u062f\u062e\u0627\u0644","\u0645\u062f\u062e\u0644\u0647":"\u0627\u062f\u062e\u0627\u0644","\u0645\u062d\u0627\u0633\u0628\u0647":"\u0645\u062d\u0627\u0633\u0628","\u0645\u062a\u0631\u062c\u0645\u0647":"\u0645\u062a\u0631\u062c\u0645","\u0633\u0643\u0631\u062a\u064a\u0631":"\u0633\u0643\u0631\u062a\u0627\u0631\u064a\u0647"};'
  'fetch("/services/search-index.json").then(function(r){return r.json()}).then(function(d){D=d;go()});'
  'function norm(s){return (s||"").toLowerCase().replace(/[\u064B-\u0652\u0640]/g,"").replace(/[\u0623\u0625\u0622]/g,"\u0627").replace(/\u0649/g,"\u064A").replace(/\u0629/g,"\u0647").replace(/\u0621/g,"")}'
  'function run(t,needAll,arr){var src=arr||D;var out=[];for(var i=0;i<src.length;i++){var p=src[i];var L=norm(p[1]),E=norm(p[2]),S=norm(p[6]),K=norm(p[3]);var sc=0,hits=0;'
  'for(var j=0;j<t.length;j++){var w=t[j];if(!w)continue;var h=0;'
  'if(L===w)h+=100;else if(L.indexOf(w)===0)h+=55;else if(L.indexOf(w)>-1)h+=28;'
  'if(E===w)h+=80;else if(E.indexOf(w)===0)h+=40;else if(E.indexOf(w)>-1)h+=16;'
  'if(K===w)h+=45;'
  'if(S.indexOf(w)>-1)h+=5;'
  'if(h>0)hits++;sc+=h}'
  'if(needAll&&hits!==t.length)continue;if(sc<8&&hits<t.length)continue;if(sc>0)out.push([sc,p])}'
  'out.sort(function(a,b){return b[0]-a[0]||a[1][1].length-b[1][1].length});return out.slice(0,5)}'
  'function go(){var raw=document.getElementById("q").value,q=norm(raw).trim();var box=document.getElementById("res");'
  'if(!q){box.innerHTML="";return}var t0=q.split(/\\s+/).filter(Boolean);'
  'var desk=t0.map(function(w){return DM[w]}).filter(Boolean)[0];'
  'var tt=t0.filter(function(w){return !DM[w]}).map(function(w){return SYM[w]||w});'
  'var base=desk?D.filter(function(p){return p[3]===desk}):D;'
  'var out=[];if(tt.length){out=run(tt,true,base)}'
  'if(!out.length&&tt.length){out=run(tt,false,base)}'
  'if(!out.length&&!tt.length){out=run(t0,false,base)}'
  'if(!out.length&&!tt.length&&desk){out=base.slice().sort(function(a,b){return a[1].length-b[1].length}).slice(0,5).map(function(p){return [1,p]})}'
  'if(!out.length&&desk){out=run(tt,false,D)}'
  'var h="";for(var k=0;k<out.length;k++){var p=out[k][1];'
  'h+="<div class=\\"it\\"><a href=\\"/services/s/ar/esco-"+String(p[0]).padStart(4,"0")+".html\\">"+p[1]+"</a>"'
  '+"<span class=\\"tag\\">"+(DN[p[3]]||p[3])+"</span><div class=\\"band\\">من "+p[4]+" إلى "+p[5]+" ج.م · <a href=\\"/services/order.html?desk="+p[3]+"\\">اطلب</a></div></div>"}'
  'box.innerHTML=h||"<p class=\\"band\\">لا نتائج. جرّب كلمة أعم: مترجم، تصميم، بيانات، محتوى، صوت، فيديو.</p>"}'
  'document.getElementById("q").addEventListener("input",go);'
  '</script></body></html>') % (_css, _nav)
open(os.path.join(OUT, "search.html"), "w", encoding="utf-8").write(_search)

_ip = os.path.join(OUT, "index.html")
if os.path.exists(_ip):
    _h = open(_ip, encoding="utf-8").read()
    _block = ('<h2>تصفّح بالعربية</h2><p><a href="/services/s/ar/">3039 مهنة بالعربية</a> · '
      '<a href="/services/search.html">بحث</a> · <a href="/services/offer.html">الأسعار</a></p>'
      '<h2>خدمات حسب المدينة</h2><p>' + " · ".join('<a href="/services/city/%s.html">%s</a>' % (s, n) for s, n, c, cn in CITIES) + '</p>')
    _h = _h.replace("</body>", _block + "</body>", 1) if "</body>" in _h else _h + _block
    open(_ip, "w", encoding="utf-8").write(_h)
print("search page + city links ok")
