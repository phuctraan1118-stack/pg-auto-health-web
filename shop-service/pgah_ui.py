"""Look of the admin: one stylesheet for every page, its font, and the small scripts. Icons are in pgah_icons.py."""
import re
from pathlib import Path

LOGO = '/assets/img/pg-auto-health-favicon-v5.png'
FONTS = '/api/shop/admin/font/'        # files in fonts/, served by pgah_shop
FONT_RE = re.compile(r'(latin|vi)-(400|500|600|700)\.woff2')
RANGE = {'vi': 'U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB',
         'latin': 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2190-2193,U+2212,U+2215'}


def font_file(name):
    return (Path(__file__).parent / 'fonts' / name).read_bytes() if FONT_RE.fullmatch(name) else None


FONT_CSS = ''.join(f'@font-face{{font-family:"Be Vietnam Pro";font-weight:{w};font-display:swap;src:url({FONTS}{s}-{w}.woff2) format("woff2");unicode-range:{r}}}\n'
                   for w in (400, 500, 600, 700) for s, r in RANGE.items())

CSS = FONT_CSS + """
:root{--bg:#f3f5f7;--card:#fff;--line:#dfe5ea;--line2:#eaeef1;--ink:#0d1f33;--ink2:#51606f;--field:#c5ced7;--fill:#eef1f4;--fill2:#e8edf1;--acc:#00776f;--acc2:#005f59;--navy:#0b1c33;--mint:#4fe3c8;--soft:#dff4f0;--okt:#00584f;--warn:#fdeccb;--warnt:#754800;--bad:#fde2dc;--badt:#a02a12;--info:#e0ebfa;--infot:#1b4b88;--h:44px;--r:11px;--f:"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 var(--f);-webkit-font-smoothing:antialiased}
a{color:var(--acc);text-underline-offset:3px}small{display:block;font-size:13px;line-height:1.45;font-weight:400;color:var(--ink2)}.ok{color:var(--okt)}.bad{color:var(--badt)}.i{flex:none;display:block}
h1{margin:0;font-size:28px;line-height:1.2;font-weight:700;letter-spacing:-.02em}h2{margin:0;font-size:17px;line-height:1.35;font-weight:600}h3{margin:0;font-size:15px;font-weight:600}p{margin:0}b{font-weight:600}

.app{display:grid;grid-template-columns:232px minmax(0,1fr);grid-template-rows:auto 1fr;min-height:100vh}
.side{grid-row:1/3;position:sticky;top:0;height:100vh;background:var(--navy);color:#b9c6d6;padding:18px 12px;display:flex;flex-direction:column;gap:2px;overflow:auto}
.brand{display:flex;align-items:center;gap:11px;padding:0 8px 20px;color:#fff;font-weight:600;line-height:1.25;text-decoration:none}.brand img{border-radius:10px;box-shadow:0 0 0 1px rgba(255,255,255,.16)}.brand small{color:#8fa1b6}
.nv{display:flex;align-items:center;justify-content:flex-start;gap:12px;width:100%;min-height:42px;padding:0 12px;border:0;border-radius:10px;background:none;color:inherit;font:500 15px/1.2 var(--f);text-align:left;text-decoration:none;cursor:pointer}
.nv:hover{background:rgba(255,255,255,.07);color:#fff}.nv.on{background:rgba(79,227,200,.14);color:#fff}.nv.on .i{color:var(--mint)}.nv b{margin-left:auto;min-width:24px;padding:2px 7px;border-radius:99px;background:var(--mint);color:#06241f;font-size:13px;line-height:1.4;text-align:center;font-variant-numeric:tabular-nums}.side form{margin-top:auto}
.top{position:sticky;top:0;z-index:8;display:flex;align-items:center;gap:14px;padding:14px clamp(16px,2.4vw,32px);background:#fff;border-bottom:1px solid var(--line)}.top>.btn{margin-left:auto}.top>a:first-child{display:none}
.find{position:relative;flex:0 1 520px}.find label{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.find .i{position:absolute;left:13px;top:12px;color:var(--ink2);pointer-events:none}
.res{position:absolute;left:0;right:0;top:50px;background:#fff;border-radius:12px;box-shadow:0 0 0 1px rgba(13,31,51,.08),0 18px 44px rgba(13,31,51,.18);padding:6px;max-height:70vh;overflow:auto}.res[hidden]{display:none}.res p{padding:12px;color:var(--ink2)}
.hit{display:flex;justify-content:space-between;align-items:center;gap:12px;min-height:54px;padding:6px 12px;border-radius:8px;color:var(--ink);text-decoration:none}.hit:hover,.hit:focus-visible{background:var(--bg)}.hit b{display:block}.hit .tag{flex:none}.card>.hit{margin:0 -12px}
main{padding:26px clamp(16px,2.4vw,32px) 48px;display:flex;flex-direction:column;gap:20px;width:100%;max-width:1440px}.mb,.m{display:none}

header{display:flex;flex-wrap:wrap;gap:12px 20px;justify-content:space-between;align-items:center}header p{margin-top:3px;color:var(--ink2)}
label{font-size:13px;font-weight:500;color:var(--ink2)}input,select,button,textarea{font:inherit}input:not([type=checkbox],[type=radio]):not([type=hidden]),select,textarea{width:100%;height:46px;border:1px solid var(--field);border-radius:var(--r);padding:0 13px;background:#fff;color:var(--ink);font-size:16px}textarea{display:block;height:auto;min-height:124px;padding:11px 13px;line-height:1.5;resize:vertical}
input::placeholder,textarea::placeholder{color:#66747f}.find input[type=search]:not([type=hidden]){height:44px;border-color:transparent;background:var(--fill);padding-left:42px;font-size:15px}.find input[type=search]:focus{background:#fff;border-color:var(--acc)}
input:is([type=checkbox],[type=radio]){width:20px;height:20px;margin:0;accent-color:var(--acc);vertical-align:middle}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px}.side :focus-visible{outline-color:var(--mint)}
button,.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:var(--h);padding:0 17px;border:0;border-radius:var(--r);background:var(--acc);color:#fff;font-weight:600;line-height:1.2;text-decoration:none;cursor:pointer;white-space:nowrap;transition:background-color .15s}
button:hover,.btn:hover{background:var(--acc2)}.soft,td .btn{background:#fff;color:var(--ink);box-shadow:inset 0 0 0 1px var(--field)}.soft:hover,td .btn:hover{background:var(--fill)}td .btn{min-height:40px;padding:0 14px}
.main{width:100%;min-height:50px}button:disabled{background:#d5dce2;color:var(--ink2);cursor:default}

.tabs{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none}.tabs a{display:flex;align-items:center;gap:8px;flex:none;min-height:40px;padding:0 14px;border-radius:99px;color:var(--ink2);font-weight:500;text-decoration:none}.tabs a:hover{background:#e6ebef}.tabs b{order:2;font-weight:500;font-variant-numeric:tabular-nums}.tabs a.warn b{min-width:24px;padding:1px 7px;border-radius:99px;background:var(--bad);color:var(--badt);text-align:center}.tabs a.on{background:var(--navy);color:#fff}
.tag{display:inline-flex;align-items:center;padding:3px 10px;border-radius:99px;font-size:13px;font-weight:600;line-height:1.45;background:var(--fill2);color:#3f4e5d;white-space:nowrap}
.tag.good{background:var(--soft);color:var(--okt)}.tag.wait{background:var(--warn);color:var(--warnt)}.tag.go{background:var(--info);color:var(--infot)}.tag.stop{background:var(--bad);color:var(--badt)}.tag+small{margin-top:4px}
.msg{background:var(--soft);color:var(--okt);border-radius:12px;padding:12px 16px;font-weight:500}.msg.note{background:var(--warn);color:var(--warnt)}.msg ul{margin:6px 0 0;padding-left:18px;font-weight:400}

.split{display:grid;gap:20px;align-items:start}.split:has(aside){grid-template-columns:minmax(0,1fr) 392px}.split:has(aside) .list .end{display:none}
.list,aside,.card{background:var(--card);border:1px solid var(--line);border-radius:16px}.list{overflow:clip}
table{width:100%;border-collapse:collapse}th{text-align:left;font-size:13px;font-weight:500;color:var(--ink2);background:#fafbfc;white-space:nowrap}th,td{padding:13px 18px;border-bottom:1px solid var(--line2);vertical-align:middle}th{padding-block:9px}
tbody tr:last-child td{border-bottom:0}.list tbody tr{position:relative}.list tbody tr:hover td{background:#fafbfc}.list tbody tr.on td{background:#e9f6f3}.list td>a:not(.btn){font-weight:600;color:var(--ink);text-decoration:none}.list td>a:not(.btn):after{content:"";position:absolute;inset:0}td .btn,td input,td button{position:relative;z-index:1}
.pick{width:56px;padding-right:0}.num,.code{font-variant-numeric:tabular-nums}.end{text-align:right}.list .end form{display:inline}.empty{padding:44px 20px;color:var(--ink2);text-align:center}
.bulk{display:flex;flex-wrap:wrap;gap:10px 16px;justify-content:space-between;align-items:center;padding:12px 14px 12px 20px;border-top:1px solid var(--line2);color:var(--ink2)}.bulk.live{position:sticky;bottom:0;z-index:3;background:var(--navy);border:0;color:#fff}.bulk.live button{background:var(--mint);color:#06241f}

aside{position:sticky;top:93px;max-height:calc(100vh - 113px);overflow:auto;display:flex;flex-direction:column}aside>*{flex:none;margin:16px 20px 0}aside>:last-child{margin-bottom:18px}
aside .head{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:0;padding:12px 10px 12px 20px;border-bottom:1px solid var(--line);position:sticky;top:0;background:#fff;z-index:2}.head h2{font-variant-numeric:tabular-nums}.head .tag{margin-top:3px}.head>a{display:grid;place-items:center;width:44px;height:44px;border-radius:var(--r);color:var(--ink)}.head>a:hover{background:var(--fill)}
aside>.foot{position:sticky;bottom:0;z-index:2;margin:18px 0 0!important;padding:14px 20px;background:#fff;border-top:1px solid var(--line);display:grid;gap:8px}
.who{display:grid;gap:7px}.who strong{font-size:18px;font-weight:600}.who div:not(.acts){display:flex;gap:10px;overflow-wrap:anywhere}.who div>.i{margin-top:2px;color:var(--ink2)}
dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:9px 16px;font-variant-numeric:tabular-nums}dt{color:var(--ink2)}dd{margin:0;overflow-wrap:anywhere;text-align:right}dl.box{padding:14px 16px;border-radius:12px;background:var(--bg)}
.acts{display:flex;flex-wrap:wrap;gap:8px}aside form{display:grid;gap:7px}aside form .soft{justify-self:start}aside .weigh{grid-template-columns:1fr auto;gap:5px 8px}.weigh label{grid-column:1/-1}
aside>dl{margin:16px 20px 0}aside h3+dl{margin-top:10px}aside h3+.steps{margin:12px 20px 0}aside h3{padding-top:16px;border-top:1px solid var(--line2)}
details form{display:grid;gap:7px;padding:8px 0 6px}summary{display:flex;align-items:center;gap:8px;cursor:pointer;min-height:40px;font-weight:500;list-style:none}summary::-webkit-details-marker{display:none}summary:after{content:"";width:7px;height:7px;margin-left:auto;margin-right:4px;border:solid var(--ink2);border-width:0 1.6px 1.6px 0;transform:rotate(45deg) translate(-2px,-2px)}details[open]>summary:after{transform:rotate(225deg) translate(-2px,-2px)}summary:hover{color:var(--acc)}
dd details summary{justify-content:flex-end;color:var(--acc);min-height:28px}dd details summary:after{display:none}dd details form{text-align:left}details dl{padding:4px 0 8px}
.folds{border-top:1px solid var(--line2)}.folds>details{border-bottom:1px solid var(--line2);padding:4px 0}.folds>details:last-child{border:0}.conn summary{display:inline-flex}
.steps{list-style:none;padding:0;margin:0}.steps li{position:relative;padding:0 0 14px 26px;color:var(--ink2)}.steps li:last-child{padding-bottom:0}.steps li.ok{color:var(--ink);font-weight:500}
.steps li:before{content:"";position:absolute;left:1px;top:5px;width:12px;height:12px;border-radius:50%;border:2px solid #b3bfca;background:#fff;z-index:1}.steps li:not(:last-child):after{content:"";position:absolute;left:6px;top:12px;bottom:-6px;width:2px;background:var(--line)}.steps li.ok:before{background:var(--acc);border-color:var(--acc)}.steps li.ok:has(+.ok):after{background:var(--acc)}

.narrow{max-width:680px;display:grid;gap:20px}.wide{max-width:none}.card{padding:20px;display:grid;gap:14px;align-content:start}.card form{display:grid;gap:7px}.card .soft{justify-self:start}.card .main{margin-top:8px}.rows{padding:0;gap:0;overflow:clip}
.qr{display:flex;flex-wrap:wrap;gap:16px;align-items:center}.qr dl{flex:1 1 240px}.qr img{border:1px solid var(--line);border-radius:12px;object-fit:contain;background:#fff}
.check{display:flex;gap:10px;align-items:center;min-height:44px;font-weight:400;font-size:15px;color:var(--ink)}.log{list-style:none;margin:0;padding:0;display:grid;gap:10px}.card code{overflow-wrap:anywhere;background:var(--fill);border-radius:5px;padding:2px 6px;font-size:13px}
.links{display:grid;gap:6px;padding:8px 0}.filter{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:center}.filter form{display:flex;gap:8px;align-items:center}.filter form label{font-weight:400}.filter form input[type=date]:not([type=hidden]){width:158px;height:44px;font-size:15px}
.seg{display:inline-flex;padding:4px;gap:3px;border-radius:12px;background:var(--fill2)}.seg a,.seg label{display:flex;align-items:center;justify-content:center;min-height:40px;padding:0 15px;border-radius:9px;color:var(--ink2);font-size:15px;font-weight:600;text-decoration:none;white-space:nowrap;cursor:pointer}.seg a[aria-current],.seg label:has(:checked){background:#fff;color:var(--ink);box-shadow:0 1px 3px rgba(13,31,51,.16)}.seg input:is([type=radio]){position:absolute;opacity:0;width:1px;height:1px}.seg label:has(:focus-visible){outline:2px solid var(--acc);outline-offset:2px}

.navy{background:var(--navy);color:#fff;border-radius:16px;padding:22px 22px 18px}.navy small,.navy label{color:#a5b5c7}.huge{font-size:38px;line-height:1.15;font-weight:700;letter-spacing:-.03em;font-variant-numeric:tabular-nums}.navy .btn,.navy button{background:#fff;color:var(--ink)}
.plot{display:flex;align-items:flex-end;gap:4px;height:120px;margin-top:24px;border-bottom:1px solid rgba(255,255,255,.25)}.plot div{position:relative;flex:1;height:100%;display:flex;align-items:flex-end;justify-content:center;outline-offset:0}.plot i{display:block;width:100%;max-width:30px;min-height:2px;border-radius:4px 4px 0 0;background:var(--mint)}.plot div:hover i,.plot div:focus i{background:#fff}.plot.tall{height:200px}
.plot span{position:absolute;bottom:calc(100% + 4px);left:50%;transform:translateX(-50%);padding:4px 9px;border-radius:7px;background:#fff;color:var(--ink);font-size:13px;white-space:nowrap;opacity:0;pointer-events:none;z-index:3}.plot div:hover span,.plot div:focus span{opacity:1}.plot .l span{left:0;transform:none}.plot .r span{left:auto;right:0;transform:none}
.days{display:flex;justify-content:space-between;gap:10px;margin-top:6px;font-size:13px;color:#a5b5c7}
.home{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:20px;align-items:start}.home>div{display:grid;gap:14px}
.task{display:grid;grid-template-columns:46px minmax(0,1fr) auto;gap:4px 16px;align-items:center;padding:18px 20px;border-bottom:1px solid var(--line2)}.task:last-child{border:0}.task p{color:var(--ink2);font-size:14px;overflow-wrap:anywhere}.task .acts{justify-content:flex-end}.task form{display:contents}
.ic{display:grid;place-items:center;width:46px;height:46px;border-radius:13px;background:var(--soft);color:#00655e}.ic.wait{background:var(--warn);color:var(--warnt)}.ic.stop{background:var(--bad);color:var(--badt)}.ic.go{background:var(--info);color:var(--infot)}
.trio{padding:0;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;overflow:clip}.trio a{padding:15px 16px;border-right:1px solid var(--line2);color:var(--ink);text-decoration:none}.trio a:hover{background:#fafbfc}.trio a:last-child{border:0}.trio b{display:block;font-size:20px;line-height:1.3;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.bar{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center}.rows>.bar{padding:8px 20px;border-bottom:1px solid var(--line2)}.quiet{box-shadow:none}
.lt{display:grid;grid-template-columns:minmax(0,1.6fr) 1fr 1fr 150px;gap:12px;align-items:center;padding:11px 20px;border-bottom:1px solid var(--line2);color:var(--ink);text-decoration:none}.lt:last-child{border:0}.lt:hover{background:#fafbfc}.lt .tag{justify-self:end}
.ln{display:grid;grid-template-columns:46px minmax(0,1fr) auto auto;gap:4px 14px;align-items:center;padding:15px 20px;border-bottom:1px solid var(--line2)}.ln:last-child{border:0}.rows .conn{padding:4px 20px 12px;border-bottom:1px solid var(--line2)}
.new{display:grid;grid-template-columns:minmax(0,1fr) 392px;gap:20px;align-items:start}.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}.grid>div{display:grid;gap:5px;align-content:start}.f-email,.f-address,.f-note{grid-column:1/-1}fieldset{margin:0;padding:0;border:0}.new .seg{display:grid;grid-template-columns:1fr 1fr}.new .got{border-color:#7cc7bd!important;background:#f1faf8!important}.new .miss{border-color:#d99b2b!important;background:#fff9ec!important}
.step{display:flex;align-items:center;gap:6px}.step button{width:44px;padding:0;font-size:20px;background:var(--fill2);color:var(--ink)}.step input:not([type=hidden]):not([type=checkbox],[type=radio]){width:64px;text-align:center;font-size:20px;font-weight:600;border-color:transparent;padding:0;appearance:textfield}.step input::-webkit-inner-spin-button{appearance:none}.sum dd b{font-size:22px}.save{display:grid;grid-template-columns:1fr;gap:8px}.save button{min-height:50px;width:100%}.save .soft{order:2}
.shares{display:grid;gap:12px}.share{display:grid;grid-template-columns:142px minmax(0,1fr) 52px;gap:12px;align-items:center}.share i{display:block;min-width:2px;height:14px;border-radius:0 4px 4px 0;background:var(--acc)}.share b{text-align:right;font-variant-numeric:tabular-nums}
.sums td{padding:10px 0}.sums td:last-child{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;font-weight:600}.sums tr.on td{border-top:1px solid var(--field);font-size:17px}

.pages{display:flex;flex-wrap:wrap;gap:8px 16px;justify-content:space-between;align-items:center;border-top:1px solid var(--line2);color:var(--ink2);padding:8px 18px;min-height:48px;font-variant-numeric:tabular-nums}.pages div{display:flex;flex-wrap:wrap;gap:2px;align-items:center}.pages div>*{display:grid;place-items:center;min-width:38px;height:38px;padding:0 9px;border-radius:9px;color:var(--ink);text-decoration:none;font-weight:500}.pages a:hover{background:var(--fill2)}.pages div>b{background:var(--navy);color:#fff}.pages div>.gap{min-width:16px;padding:0;color:var(--ink2)}.pages div>.off{color:#74818d}
.dev{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 0;border-bottom:1px solid var(--line2);overflow-wrap:anywhere}.dev:last-child{border:0}.dev>:last-child:not(:first-child){flex:none}aside .devs{margin-top:4px}.devs>small{padding:6px 0}.soft.bad{color:var(--badt)}

.chan{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:20px;align-items:start}.chan>div{display:grid;gap:20px}.navy dl{margin-top:16px;color:#fff}.navy dt{color:#a5b5c7}.navy .folds,.navy .folds>details{border-color:rgba(255,255,255,.16)}.navy summary:hover{color:var(--mint)}.navy summary:after{border-color:#a5b5c7}.navy form{display:grid;gap:8px;margin-top:14px}.navy .set{display:flex;gap:8px}.navy .set input{flex:1}.navy .folds{margin-top:14px}.navy .bad{color:#ffb4a3}.navy>p:not(.huge){margin-top:8px}
.sku{padding:16px 20px;border-bottom:1px solid var(--line2);display:grid;gap:12px}.sku:last-child{border:0}.sku h3{overflow-wrap:anywhere}.sku .line{display:grid;grid-template-columns:56px minmax(0,1.7fr) minmax(0,1fr) auto;gap:6px 16px;align-items:center}.line img,.noimg{width:56px;height:56px;border-radius:12px;border:1px solid var(--line);object-fit:cover}.noimg{display:grid;place-items:center;color:#00655e;background:var(--soft);border:0}.follow{color:var(--okt)}.card .folds .acts{padding:6px 0 8px}.sku>.folds{border-bottom:0}.rows>.msg{margin:14px 20px 0}.rows>.folds{margin:0 20px}

dialog{width:min(420px,calc(100vw - 24px));border:0;border-radius:18px;padding:22px;color:var(--ink);box-shadow:0 24px 64px rgba(9,20,36,.35)}dialog::backdrop{background:rgba(9,20,36,.5)}dialog p{font-size:17px;font-weight:600;line-height:1.4;overflow-wrap:anywhere}dialog div{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:18px}
.toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:30;padding:12px 18px;border-radius:12px;background:var(--navy);color:#fff;font-weight:500;box-shadow:0 12px 32px rgba(9,20,36,.32)}

@media(max-width:1180px){.home,.chan,.new{grid-template-columns:minmax(0,1fr)}
main:has(aside)>:not(.split,.msg),.split:has(aside)>.list{display:none}.split:has(aside){grid-template-columns:minmax(0,1fr)}aside{position:static;max-height:none;overflow:visible;max-width:720px}aside .head{top:73px;border-radius:16px 16px 0 0}}
@media(max-width:860px){body{padding-bottom:calc(74px + env(safe-area-inset-bottom))}h1{font-size:24px}.app{display:block}.side{display:none}.m{display:block}
.top{padding:9px 14px;gap:10px}.top>a:first-child{display:block}.top>a:first-child img{display:block;border-radius:10px}.top>.btn{display:none}.find{flex:1}main{padding:18px 14px 24px;gap:14px}.home,.chan,.new,.split{gap:14px}
.mb{position:fixed;left:0;right:0;bottom:0;z-index:20;display:grid;grid-template-columns:repeat(5,1fr);align-items:center;padding:6px 6px calc(8px + env(safe-area-inset-bottom));background:#fff;border-top:1px solid var(--line)}.mb>a,.mb summary{position:relative;display:grid;justify-items:center;align-content:center;gap:3px;min-height:52px;font-size:13px;font-weight:500;line-height:1.3;color:var(--ink2);text-decoration:none}.mb summary:after{display:none}.mb .on{color:var(--acc)}.mb .plus span{display:grid;place-items:center;width:52px;height:52px;border-radius:17px;background:var(--acc);color:#fff}.mb em{position:absolute;top:0;left:calc(50% + 6px);min-width:18px;padding:0 5px;border-radius:99px;background:#c2371b;color:#fff;font-size:12px;line-height:18px;font-style:normal;font-weight:600;text-align:center}
.mb details>div{position:absolute;right:8px;bottom:calc(100% + 8px);width:240px;padding:8px;background:#fff;border-radius:16px;box-shadow:0 0 0 1px rgba(13,31,51,.08),0 18px 44px rgba(13,31,51,.24)}.mb .nv{min-height:50px;color:var(--ink)}.mb .nv:hover,.mb .nv.on{background:var(--fill);color:var(--ink)}.mb .nv.on .i{color:var(--acc)}
body:has(aside){padding-bottom:0}body:has(aside) .mb,body:has(aside) .top{display:none}aside{margin:-18px -14px -24px;border:0;border-radius:0;min-height:100vh;max-width:none}main:has(aside)>.msg{margin-bottom:12px}aside .head{top:0;border-radius:0}aside>.foot{margin-top:auto!important;padding-bottom:calc(16px + env(safe-area-inset-bottom))}aside>:nth-last-child(2):has(+.foot){margin-bottom:18px}
.tabs{margin:0 -14px;padding:0 14px}.task{grid-template-columns:42px minmax(0,1fr);padding:15px 14px;gap:4px 12px}.ic{width:42px;height:42px}.task .acts{grid-column:1/-1;margin-top:8px;display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr)}.task .btn,.task button{padding:0 8px;white-space:normal}
.list table,.list tbody{display:block}.list thead{display:none}.list tr{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 12px;padding:13px 14px;border-bottom:1px solid var(--line2)}.list tr:last-child{border:0}.list tr:has(.pick){grid-template-columns:24px minmax(0,1fr) auto}.list td{display:block;border:0;padding:0;width:auto;background:none!important}.list td.num{text-align:right}.list .state{grid-column:1/-1}.list tr:has(.pick) .state,.list tr:has(.pick) .end{grid-column:2/-1}.list .state small{display:inline;margin-left:10px}.list .end{grid-column:1/-1;text-align:left}.list .orders .end,.list .end:empty{display:none}.list .end .btn{width:100%}
.bulk.live{bottom:calc(74px + env(safe-area-inset-bottom))}.card,.navy{padding:18px 16px}.rows,.trio{padding:0}.rows>.bar{padding:6px 14px}.lt{grid-template-columns:minmax(0,1fr) auto;padding:12px 14px}.lt .hs{display:none}.ln{grid-template-columns:42px minmax(0,1fr) auto;gap:8px 12px;padding:14px}.ln .tag{grid-column:2;grid-row:2;justify-self:start}.ln .btn{grid-column:3;grid-row:1/3}.trio a{padding:13px 11px}.trio b{font-size:17px}.huge{font-size:34px}.plot{gap:2px}
.filter form{display:grid;grid-template-columns:auto 1fr auto 1fr;width:100%}.filter form input[type=date]:not([type=hidden]){width:100%;padding:0 8px}.filter form .soft{grid-column:1/-1}.filter .seg{width:100%}.filter .seg a{flex:1;padding:0 4px;font-size:14px}.pages{justify-content:center}.pages div>*{min-width:42px;height:44px}.sku{padding:14px}.sku .line{grid-template-columns:56px minmax(0,1fr) auto}.sku .line>:nth-child(3){grid-column:2/-1;grid-row:2}.sku .line .tag{grid-column:3;grid-row:1}.toast{bottom:92px}
header .btn{width:auto}}
@media(max-width:560px){.grid{grid-template-columns:minmax(0,1fr)}textarea{min-height:150px}.share{grid-template-columns:142px minmax(0,1fr) 52px}}
@media(max-width:380px){.filter form{grid-template-columns:auto 1fr}.sku .line .tag{grid-column:2/-1;grid-row:3;justify-self:start}.trio b{font-size:15px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

JS = """
const $=(q,e=document)=>e.querySelector(q),$$=(q,e=document)=>[...e.querySelectorAll(q)],vnd=n=>n.toLocaleString('vi-VN')+'đ';
{const t=$('.tabs .on');if(t)t.parentNode.scrollLeft=t.offsetLeft-t.parentNode.offsetLeft-40}
const toast=t=>{const d=document.createElement('div');d.className='toast';d.setAttribute('role','status');d.textContent=t;document.body.append(d);setTimeout(()=>d.remove(),2400)};
{const dlg=document.createElement('dialog'),p=document.createElement('p'),d=document.createElement('div'),no=document.createElement('button'),yes=document.createElement('button');
no.textContent='Để sau';no.className='soft';yes.textContent='Đồng ý';d.append(no,yes);dlg.append(p,d);document.body.append(dlg);let form;
no.onclick=()=>dlg.close();yes.onclick=()=>{form.dataset.ok=1;dlg.close();form.requestSubmit()};
document.addEventListener('submit',e=>{const f=e.target;if(f.method!=='post'||e.defaultPrevented)return;
if(f.dataset.confirm&&!f.dataset.ok){e.preventDefault();form=f;p.textContent=f.dataset.confirm;dlg.showModal();return}
delete f.dataset.ok;setTimeout(()=>$$('button',f).forEach(x=>x.disabled=true))});
addEventListener('pageshow',()=>$$('button').forEach(x=>x.disabled=false))}
$$('[data-copy]').forEach(b=>b.onclick=()=>navigator.clipboard?.writeText(b.dataset.copy).then(()=>toast('Đã chép địa chỉ'),()=>toast('Trình duyệt không cho chép')));
const fees={};$$('[data-got]').forEach(x=>{const[c,n]=x.dataset.got.split(' ');fees[c]=+n});
const picked=()=>{const b=$('#bulk .bulk');if(!b)return;const c=$$('#bulk input[name=code]:checked').map(x=>x.value),s=$('#picked'),k=c.map(x=>fees[x]);
s.dataset.t??=s.textContent;b.classList.toggle('live',c.length>0);s.textContent=c.length?'Đã chọn '+c.length+' đơn'+(k.every(x=>x>0)?', phí '+vnd(k.reduce((a,x)=>a+x,0)):''):s.dataset.t};
{const f=$('#bulk');if(f){f.addEventListener('change',picked);f.addEventListener('submit',e=>{if(!$('input[name=code]:checked',f)){e.preventDefault();$('#picked').textContent='Tích chọn ít nhất một đơn'}});picked()}}
{const el=$$('[data-fee]'),codes=[...new Set(el.flatMap(x=>x.dataset.fee.split(' ')))];
if(codes.length)fetch('/api/shop/admin/fees?'+codes.map(c=>'code='+c).join('&')).then(r=>r.json()).then(d=>{Object.assign(fees,d);
el.forEach(x=>{const k=x.dataset.fee.split(' ').map(c=>d[c]);x.textContent=k.every(n=>n>0)?(k.length>1?'Tổng phí GHTK ':'Phí gửi ')+vnd(k.reduce((a,n)=>a+n,0)):'Chưa tính được phí, bấm để xem'});picked()}).catch(()=>{})}
{const i=$('#q'),box=$('.res');if(i&&box){let t,last='';const hide=()=>box.hidden=true;
i.addEventListener('input',()=>{clearTimeout(t);const q=i.value.trim();if(q.length<2){last='';return hide()}t=setTimeout(()=>{last=q;fetch('/api/shop/admin/search?part=1&q='+encodeURIComponent(q)).then(r=>r.ok&&!r.redirected?r.text():'').then(h=>{if(last===q&&h){box.innerHTML=h;box.hidden=false}}).catch(()=>{})},250)});
i.form.addEventListener('keydown',e=>{if(e.key==='Escape')hide();const h=$$('.hit',box),n=h.indexOf(document.activeElement);if(!box.hidden&&(e.key==='ArrowDown'||e.key==='ArrowUp')){e.preventDefault();const k=n+(e.key==='ArrowDown'?1:-1);(k<0?i:h[Math.min(k,h.length-1)])?.focus()}});
document.addEventListener('click',e=>{if(!i.form.contains(e.target))hide()})}}
{const f=$('form.new');if(f){const post=(to,data)=>fetch('/api/shop/admin/'+to,{method:'POST',body:new URLSearchParams(data)}).then(r=>r.ok&&!r.redirected?r.json():{}),
need=['name','phone','address','ward','province'],price=+f.dataset.price,fee=$('#n-fee'),paste=$('#n-paste');let t1,t2,asked='';
const look=()=>{need.concat('email').forEach(k=>{const x=f.elements[k];x.classList.toggle('got',!!x.value);x.classList.toggle('miss',!x.value&&!!paste.value&&k!=='email')});
const n=Math.max(1,+f.elements.qty.value||1),cod=f.elements.pay.value==='cod';$('#n-sum').textContent=vnd(n*price+ +f.dataset.ship);$('#n-what').textContent=cod?'Thu hộ khi giao':'Khách đã trả';
const key=need.concat('qty').map(k=>f.elements[k].value).join('|');if(!fee||key===asked)return;asked=key;clearTimeout(t2);if(need.some(k=>!f.elements[k].value)){fee.textContent='Chờ đủ địa chỉ';return}
fee.textContent='Đang hỏi GHTK';t2=setTimeout(()=>post('quote',new FormData(f)).then(d=>{if(asked===key)fee.textContent=d.fee?vnd(d.fee):d.why||'Chưa tính được'}).catch(()=>fee.textContent='Chưa tính được'),600)};
paste.addEventListener('input',()=>{clearTimeout(t1);t1=setTimeout(()=>{if(!paste.value.trim())return look();post('parse',{text:paste.value}).then(d=>{for(const k in d)if(f.elements[k])f.elements[k].value=d[k];look()}).catch(()=>{})},300)});
f.addEventListener('input',e=>{if(e.target!==paste)look()});$$('.step button',f).forEach(b=>b.onclick=()=>{const q=f.elements.qty;q.value=Math.min(+q.max,Math.max(1,(+q.value||1)+ +b.dataset.d));look()});look()}}
"""
