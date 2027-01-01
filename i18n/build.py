"""Builds ar/index.html and sq/index.html from index.html. Edit index.html and strings.py, then run: python3 i18n/build.py"""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from strings import T, ATTR, HEAD, JS, FOOT, SRC
root = pathlib.Path(__file__).parent.parent
src = (root / "index.html").read_text()
ok_latin = re.compile(r'^[\s\W\d]*$')
for i, lang in ((1, "ar"), (2, "sq")):
    s = src
    head, rest = s.split("<body>", 1)
    body, script = rest.rsplit("<script>", 1)
    for row in T:
        pat = re.compile(r'(?<=>)' + re.escape(row[0]) + r'(?=<)')
        body, n = pat.subn(lambda m: row[i], body)
        if not n: print("not found:", row[0][:70])
    for row in ATTR:
        for a in ("aria-label", "alt"):
            body = body.replace('%s="%s"' % (a, row[0]), '%s="%s"' % (a, row[i]))
    body = body.replace(FOOT[0], FOOT[i]).replace(SRC[0], SRC[i]).replace("© 2027 Mohamed Eid.", "© 2027 " + ("محمد عيد." if lang == "ar" else "Mohamed Eid."))
    title, desc, og = HEAD[lang]
    url = "https://mo-eid200.github.io/%s/" % lang
    head = head.replace('<html lang="en">', '<html lang="%s"%s>' % (lang, ' dir="rtl"' if lang == "ar" else ""))
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head)
    head = re.sub(r'(name="description" content=")[^"]*', lambda m: m[1] + desc, head)
    head = re.sub(r'(og:title" content=")[^"]*', lambda m: m[1] + title, head)
    head = re.sub(r'(og:description" content=")[^"]*', lambda m: m[1] + og, head)
    head = re.sub(r'(og:url" content=")[^"]*', lambda m: m[1] + url, head)
    head = head.replace('<link rel="canonical" href="https://mo-eid200.github.io/">', '<link rel="canonical" href="%s">' % url)
    head = head.replace('"@id": "https://mo-eid200.github.io/#page", "url": "https://mo-eid200.github.io/", "inLanguage": "en"', '"@id": "%s#page", "url": "%s", "inLanguage": "%s"' % (url, url, lang))
    body = body.replace(' aria-current="page"', '').replace('hreflang="%s" lang="%s"' % (lang, lang), 'hreflang="%s" lang="%s" aria-current="page"' % (lang, lang))
    if lang == "ar":
        body = re.sub(r'<h4>(?=[A-Z])([^<]*:[^<]*)</h4>', r'<h4 dir="ltr" lang="en">\1</h4>', body)
        # drawings are laid out left to right, so each Arabic label carries its own direction
        body = re.sub(r'(<text [^>]*>)([^<]*[\u0600-\u06ff][^<]*)(</text>)', "\\1\u202b\\2\u202c\\3", body)
    script, n = re.subn(r'var L = \{.*?\};', lambda m: "var L = " + JS[lang] + ";", script); assert n == 1
    s = head + "<body>" + body + "<script>" + script
    for d in ("fonts/", "img/", "Mohamed_Eid_CV.pdf"):
        s = re.sub(r'((?:href|src)="|url\(")' + re.escape(d), lambda m: m[1] + "../" + d, s)
    (root / lang).mkdir(exist_ok=True)
    (root / lang / "index.html").write_text(s)
    if lang == "ar":
        for t in re.findall(r'>([^<>]*[A-Za-z]{3,}[^<>]*)<', body):
            if not re.search(r'[\u0600-\u06ff]', t): print("left in English:", t.strip()[:90])
