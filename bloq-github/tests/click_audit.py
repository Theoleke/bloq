import os
URL=os.environ.get('BLOQ_URL','http://localhost:8000/index.html')
from playwright.sync_api import sync_playwright
VIEWS=['top','app','app-earn','vault-1','vault-3','vault-7','app-positions','app-rewards','app-analytics','app-token','app-settings','docs','support','news','news-introducing-bloq','news-six-networks','about','risk','terms','privacy']
SNAP="""()=>[location.hash,document.querySelector('#modal').style.display,document.querySelector('#toast').style.display+document.querySelector('#toast').textContent,document.querySelector('#view').innerText.length,document.querySelector('#home').style.display,(document.querySelector('#steps')||{}).innerText,document.querySelectorAll('[aria-selected=true],[aria-pressed=true]').length+[...document.querySelectorAll('[aria-selected=true],[aria-pressed=true]')].map(e=>e.innerText).join(),[...document.querySelectorAll('details')].map(d=>d.open).join(),document.querySelector('#net').value,document.querySelector('#wbtn').innerText].join('|')"""
SEL="#view a[href],#view button,#view summary,#appbar a[href],#appbar button,#home a[href],#home [role=tab],footer.pub a[href],header.pub a[href]"
EXT=lambda h:h and not h.startswith('#')
issues=[];errs=[];count=0
import sys
VIEWS=sys.argv[3].split(',')
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,vw,vh in [(sys.argv[1],int(sys.argv[2]),800)]:
        pg=b.new_page(viewport={'width':vw,'height':vh})
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(URL);pg.wait_for_timeout(300)
        for h in VIEWS:
            pg.evaluate("h=>location.hash=h",h);pg.wait_for_timeout(150)
            pg.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'))")
            n=len(pg.query_selector_all(SEL))
            for i in range(n):
                pg.evaluate("h=>{location.hash=h}",h);pg.wait_for_timeout(50)
                pg.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'))")
                els=pg.query_selector_all(SEL)
                if i>=len(els):break
                e=els[i]
                if not e.is_visible():continue
                href=e.get_attribute('href')
                if EXT(href):continue
                label=(e.inner_text() or e.get_attribute('aria-label') or e.get_attribute('class') or '')[:24].replace('\n',' ')
                before=pg.evaluate(SNAP)
                try:e.scroll_into_view_if_needed(timeout=1500);e.click(timeout=2500)
                except Exception as ex:issues.append((name,h,label,'click failed',str(ex)[:60]));continue
                pg.wait_for_timeout(50);count+=1
                after=pg.evaluate(SNAP)
                if before==after and href!='#'+h:issues.append((name,h,label,'no effect'))
                pg.evaluate("document.querySelector('#modal').style.display='none'")
        pg.close()
    print('clicks',count);print('ISSUES');[print(i) for i in issues];print('ERRS',errs)
    b.close()
