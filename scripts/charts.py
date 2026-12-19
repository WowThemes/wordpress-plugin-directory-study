import html
W,H=1200,675; BLUE='#257de0'; INK='#191919'; INK2='#666666'; GRID='#e6e6e6'
FONT="font-family:Inter,'Helvetica Neue',Arial,sans-serif"
def frame(title,sub,body,note):
    return f'''<!DOCTYPE html><html><head><style>html,body{{margin:0;background:#fff}}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="{FONT}">
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="60" y="70" font-size="34" font-weight="700" fill="{INK}">{html.escape(title)}</text>
<text x="60" y="110" font-size="21" fill="{INK2}">{html.escape(sub)}</text>
{body}
<text x="60" y="{H-28}" font-size="16" fill="{INK2}">{html.escape(note)}</text>
<text x="{W-60}" y="{H-28}" font-size="16" fill="{INK2}" text-anchor="end">wow-themes.com</text>
</svg></body></html>'''
def bar_path(x,y,w,h,r=4):  # vertical bar, rounded top only, anchored at baseline
    r=min(r,h,w/2)
    return f'M{x},{y+h} V{y+r} Q{x},{y} {x+r},{y} H{x+w-r} Q{x+w},{y} {x+w},{y+r} V{y+h} Z'
def hbar_path(x,y,w,h,r=4):  # horizontal, rounded right end only
    r=min(r,w,h/2)
    return f'M{x},{y} H{x+w-r} Q{x+w},{y} {x+w},{y+r} V{y+h-r} Q{x+w},{y+h} {x+w-r},{y+h} H{x} Z'
def vbars(data,vmax,ticks,fmt):
    x0,x1,y0,y1=110,W-60,170,H-110; n=len(data); slot=(x1-x0)/n; bw=slot*0.56; s=''
    for t in ticks:
        y=y1-(y1-y0)*t/vmax
        s+=f'<line x1="{x0}" x2="{x1}" y1="{y}" y2="{y}" stroke="{GRID}" stroke-width="1"/><text x="{x0-14}" y="{y+6}" font-size="17" fill="{INK2}" text-anchor="end">{fmt(t)}</text>'
    for i,(lab,v) in enumerate(data):
        x=x0+i*slot+(slot-bw)/2; h=(y1-y0)*v/vmax; y=y1-h
        s+=f'<path d="{bar_path(x,y,bw,h)}" fill="{BLUE}"/>'
        s+=f'<text x="{x+bw/2}" y="{y-12}" font-size="20" font-weight="600" fill="{INK}" text-anchor="middle">{fmt(v)}</text>'
        s+=f'<text x="{x+bw/2}" y="{y1+32}" font-size="19" fill="{INK2}" text-anchor="middle">{html.escape(lab)}</text>'
    s+=f'<line x1="{x0}" x2="{x1}" y1="{y1}" y2="{y1}" stroke="#bdbdbd" stroke-width="1.5"/>'
    return s
def hbars(data,vmax,fmt,labw=330):
    x0,x1,y0,y1=60+labw,W-170,165,H-90; n=len(data); slot=(y1-y0)/n; bh=min(54,slot*0.6); s=''
    for i,(lab,v,extra) in enumerate(data):
        y=y0+i*slot+(slot-bh)/2; w=(x1-x0)*v/vmax
        s+=f'<text x="{x0-18}" y="{y+bh/2+7}" font-size="21" fill="{INK}" text-anchor="end">{html.escape(lab)}</text>'
        s+=f'<path d="{hbar_path(x0,y,max(w,2),bh)}" fill="{BLUE}"/>'
        s+=f'<text x="{x0+w+14}" y="{y+bh/2+7}" font-size="20" font-weight="600" fill="{INK}">{fmt(v)}<tspan font-weight="400" fill="{INK2}">{html.escape(extra)}</tspan></text>'
    s+=f'<line x1="{x0}" x2="{x0}" y1="{y0}" y2="{y1}" stroke="#bdbdbd" stroke-width="1.5"/>'
    return s
pct=lambda v:f'{v:g}%'
# Writes charts/*.html; render each to a 1200x675 PNG with a headless browser.
# Figures from scripts/analyse.py on the 18 Dec 2026 snapshot (83,511 plugins).
num=lambda v:f'{v:,.0f}'
# 1 plugins added per year
d1=[('2018',3631),('2019',3701),('2020',4055),('2021',3395),('2022',3156),('2023',1822),('2024',3284),('2025',5970),('2026*',25611)]
open('charts/added-per-year.html','w').write(frame('2026 added more plugins than the previous four years together',
 'Plugins added to WordPress.org each year that are still listed',vbars(d1,28000,[0,5000,10000,15000,20000,25000],num),
 '*2026 to 18 December. Removed plugins are not counted. Source: WordPress.org plugins API.'))
# 2 last updated
N=83511
d2=[('Within the last year',42660),('1 to 2 years ago',5459),('2 to 5 years ago',7361),('5 to 10 years ago',12399),('More than 10 years ago',15632)]
open('charts/last-updated.html','w').write(frame('42% of WordPress.org plugins have not been updated in 2 years',
 'All 83,511 listed plugins, by date of last update',hbars([(a,round(100*b/N,1),f'  ({b:,})') for a,b in d2],60,pct),
 'Snapshot 18 Dec 2026. Source: WordPress.org plugins API.'))
# 3 WooCommerce add-ons per year
d3=[('2019',426),('2020',640),('2021',601),('2022',534),('2023',302),('2024',661),('2025',1339),('2026*',7880)]
open('charts/woocommerce-per-year.html','w').write(frame('New WooCommerce add-ons rose almost sixfold in 2026',
 'Plugins added each year that require WooCommerce or are tagged woocommerce',vbars(d3,9000,[0,2000,4000,6000,8000],num),
 '*2026 to 18 December. Still-listed plugins only. Source: WordPress.org plugins API.'))
