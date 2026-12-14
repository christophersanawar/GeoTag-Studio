#!/usr/bin/env python3
"""Publishes scheduled blog posts for geotagstudio.com.

Reads scheduled.json. Every post whose publish date is today (UTC) or earlier is created from the
site template (if its page is missing) and made sure to be listed in blog.html
and sitemap.xml. Safe to run any number of times.

Usage:  python publish.py            (uses today's date, UTC)
        python publish.py --today 2026-12-20   (test a different date)
"""
import json, os, re, sys, html, datetime
ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = 'https://geotagstudio.com'
TEMPLATE = 'geotagging-local-seo.html'
today = datetime.datetime.now(datetime.timezone.utc).date()
if '--today' in sys.argv:
    today = datetime.date.fromisoformat(sys.argv[sys.argv.index('--today') + 1])

def p(name): return os.path.join(ROOT, name)
def rd(name): return open(p(name), encoding='utf-8').read()
def wr(name, s): open(p(name), 'w', encoding='utf-8').write(s)
def esc(s, q=True): return html.escape(s, quote=q)

def nice(d):
    return '%d %s %d' % (d.day, d.strftime('%b').upper(), d.year)

def build_page(post, tpl):
    d = datetime.date.fromisoformat(post['publish'])
    slug = post['slug']
    a = tpl.index('<div class="view page" id="v-')
    b = tpl.index('<footer class="site">')
    cta_href, cta_text = post['cta']
    view = ('<div class="view page" id="v-%s" hidden data-title="%s"><div class="wrap narrow">\n'
            '<p class="meta"><a href="/blog">&larr; All posts</a> &middot; %s &middot; %s</p>\n'
            '<h1>%s</h1>\n<div class="answer"><b>Quick answer:</b> %s</div>\n%s\n'
            '<h2>Frequently asked questions</h2>\n%s'
            '<p><a class="btn neon lg" href="%s">%s &rarr;</a> <a class="btn lg" href="/blog">More guides</a></p>\n'
            '</div></div>\n') % (slug, esc(post['title']), esc(post['cat']), nice(d), esc(post['h1'], False),
                                 esc(post['answer'], False), post['body'], post['faq_html'], cta_href, esc(post['cta'][1], False))
    t = tpl[:a] + view + tpl[b:]
    t = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % esc(post['title'], False), t, 1, flags=re.S)
    t = re.sub(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="%s">' % esc(post['desc']), t, 1)
    t = re.sub(r'<meta property="og:title" content="[^"]*">', lambda m: '<meta property="og:title" content="%s">' % esc(post['title']), t, 1)
    t = re.sub(r'<meta property="og:description" content="[^"]*">', lambda m: '<meta property="og:description" content="%s">' % esc(post['desc']), t, 1)
    t = re.sub(r'https://geotagstudio\.com/geotagging-local-seo', DOMAIN + '/' + slug, t)
    art = {"@context": "https://schema.org", "@type": "Article", "headline": post['h1'],
           "author": {"@type": "Person", "name": "Christopher Sanawar"},
           "publisher": {"@type": "Organization", "name": "GeoTag Studio"},
           "datePublished": post['publish'], "dateModified": post['publish'],
           "mainEntityOfPage": DOMAIN + '/' + slug}
    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in post['faq']]}
    ld = ('<script type="application/ld+json">%s</script>\n<script type="application/ld+json">%s</script>\n'
          % (json.dumps(art, ensure_ascii=False), json.dumps(faq, ensure_ascii=False)))
    t = re.sub(r'(<script type="application/ld\+json">.*?</script>\s*)+', lambda m: ld, t, 1, flags=re.S)
    return t

def main():
    data = json.load(open(p('scheduled.json'), encoding='utf-8'))
    tpl = rd(TEMPLATE)
    done = []
    for post in sorted(data['posts'], key=lambda x: (x['publish'], x['slug'])):
        if datetime.date.fromisoformat(post['publish']) > today: continue
        fn = post['slug'] + '.html'
        created = not os.path.exists(p(fn))
        if created:
            wr(fn, build_page(post, tpl))
        # self-healing: make sure the blog list and sitemap always contain every due post,
        # even if blog.html or sitemap.xml were overwritten by a newer upload
        changed = created
        blog = rd('blog.html'); marker = '<div class="grid3" style="margin-top:26px">'
        d = datetime.date.fromisoformat(post['publish'])
        card = ('<a class="card pc" href="/%s"><span class="meta">%s &middot; %s</span><h3>%s</h3><p>%s</p>'
                '<b class="rd">Read article &rarr;</b></a>\n') % (post['slug'], esc(post['cat']), nice(d), esc(post['h1'], False), esc(post['card'], False))
        if marker in blog and ('href="/%s"' % post['slug']) not in blog:
            wr('blog.html', blog.replace(marker, marker + '\n' + card, 1)); changed = True
        sm = rd('sitemap.xml'); loc = '<loc>%s/%s</loc>' % (DOMAIN, post['slug'])
        if loc not in sm:
            wr('sitemap.xml', sm.replace('</urlset>', '<url>%s<lastmod>%s</lastmod></url>\n</urlset>' % (loc, post['publish']))); changed = True
        if changed: done.append(post['slug'])
    print('Published %d post(s) for %s: %s' % (len(done), today, ', '.join(done) or '-'))

if __name__ == '__main__':
    main()
