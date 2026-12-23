"""Look of the admin: one stylesheet for every page. Icons are in pgah_icons.py."""

LOGO = '/assets/img/pg-auto-health-favicon-v5.png'

CSS = """
:root{--bg:#f6f7f7;--card:#fff;--line:#e6e9ea;--line2:#eff1f2;--ink:#17201f;--ink2:#5b6866;--field:#c3cbca;--fill:#eef1f1;--fill2:#e4e8e8;--acc:#0b6b50;--acc2:#095a43;--soft:#e4f4ee;--okt:#0a6147;--warn:#fdf0d9;--warnt:#7a4a00;--bad:#fdeae6;--badt:#a12c14;--info:#e6f0fb;--infot:#1c4f8c;--h:36px;--r:8px;--sh:0 1px 2px rgba(16,30,28,.05)}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--acc);text-underline-offset:3px}small{display:block;font-size:13px;line-height:1.4;font-weight:400;color:var(--ink2)}.ok{color:var(--okt)}.bad{color:var(--badt)}.i{flex:none;display:block}
h1{margin:0;font-size:22px;line-height:1.3;font-weight:650;letter-spacing:-.015em}h2{margin:0;font-size:16px;font-weight:650}h3{margin:0;font-size:14px;font-weight:650}p{margin:0}b{font-weight:600}

.app{display:grid;grid-template-columns:232px minmax(0,1fr);min-height:100vh}
nav{position:sticky;top:0;height:100vh;border-right:1px solid var(--line);padding:16px 12px;display:flex;flex-direction:column;overflow:auto}nav .prime,nav .desk:not(form):not(.group){display:grid;gap:2px}
.brand{display:flex;align-items:center;gap:10px;padding:4px 8px 18px;font-weight:650;font-size:15px;line-height:1.25}.brand img{border-radius:8px}.brand small{font-size:12.5px}
nav a,nav .out button{display:flex;align-items:center;justify-content:flex-start;gap:10px;width:100%;min-height:36px;padding:0 10px;border:0;border-radius:var(--r);background:none;color:var(--ink2);font:500 14px/1.2 system-ui,-apple-system,sans-serif;text-decoration:none;cursor:pointer;text-align:left}
nav a:hover,nav .out button:hover{background:var(--fill);color:var(--ink)}nav a.on{background:var(--card);color:var(--ink);box-shadow:0 0 0 1px var(--line),var(--sh)}nav a.on .i{color:var(--acc)}
nav a b{margin-left:auto;min-width:22px;padding:2px 7px;border-radius:99px;background:var(--acc);color:#fff;font-size:12px;line-height:1.4;text-align:center;font-variant-numeric:tabular-nums}
.group{padding:18px 10px 6px;font-size:12.5px;color:var(--ink2)}nav .out.desk{margin-top:auto}.mob,.m{display:none}
main{padding:28px clamp(16px,3vw,40px) 48px;display:flex;flex-direction:column;gap:18px;width:100%;max-width:1360px}

header{display:flex;flex-wrap:wrap;gap:12px 20px;justify-content:space-between;align-items:center}header p{margin-top:2px;color:var(--ink2)}
label{font-size:13px;font-weight:500}.find{position:relative;flex:0 1 300px}.find label{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.find .i{position:absolute;left:10px;top:9px;color:var(--ink2)}
input,select,button{font:inherit}input:not([type=checkbox]):not([type=hidden]),select{width:100%;height:var(--h);border:1px solid var(--field);border-radius:var(--r);padding:0 11px;background:#fff;color:var(--ink)}input::placeholder{color:#6d7a78}.find input[type=search]{padding-left:36px}
input[type=checkbox]{width:17px;height:17px;margin:0;accent-color:var(--acc);vertical-align:middle}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
button,.btn{display:inline-flex;align-items:center;justify-content:center;gap:7px;min-height:var(--h);padding:0 14px;border:0;border-radius:var(--r);background:var(--acc);color:#fff;font-weight:550;line-height:1.2;text-decoration:none;cursor:pointer;white-space:nowrap;transition:background-color .15s,transform .15s}
button:hover,.btn:hover{background:var(--acc2)}button:active,.btn:active{transform:scale(.98)}.soft,td .btn{background:#fff;color:var(--ink);box-shadow:inset 0 0 0 1px var(--field)}.soft:hover,td .btn:hover{background:var(--fill)}
.main{width:100%;min-height:42px}button:disabled{opacity:.55;cursor:default}

.tabs{display:flex;gap:22px;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid var(--line)}.tabs a{display:flex;align-items:center;gap:7px;flex:none;padding:8px 0 11px;color:var(--ink2);font-weight:500;text-decoration:none;border-bottom:2px solid transparent}.tabs a:hover{color:var(--ink)}
.tabs b{order:2;min-width:22px;padding:1px 7px;border-radius:99px;background:var(--fill2);color:var(--ink2);font-size:12px;line-height:1.5;text-align:center;font-variant-numeric:tabular-nums}.tabs a.on{color:var(--ink);border-color:var(--ink)}.tabs a.warn b{background:var(--bad);color:var(--badt)}.tabs a.on b{background:var(--ink);color:#fff}
.tag{display:inline-flex;align-items:center;gap:6px;padding:3px 10px 3px 8px;border-radius:99px;font-size:12.5px;font-weight:550;line-height:1.35;background:var(--fill);color:var(--ink2);white-space:nowrap}.tag:before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor}
.tag.good{background:var(--soft);color:var(--okt)}.tag.wait{background:var(--warn);color:var(--warnt)}.tag.go{background:var(--info);color:var(--infot)}.tag.stop{background:var(--bad);color:var(--badt)}.tag+small{margin-top:4px}
.msg{background:var(--soft);color:var(--okt);border-radius:10px;padding:11px 14px;font-weight:500}.msg.note{background:var(--warn);color:var(--warnt)}.msg ul{margin:6px 0 0;padding-left:18px;font-weight:400}

.split{display:grid;gap:18px;align-items:start}.split:has(aside){grid-template-columns:minmax(0,1fr) 372px}.split:has(aside) .list .end{display:none}
.list,aside,.card{background:var(--card);border:1px solid var(--line);border-radius:12px;box-shadow:var(--sh)}.list{overflow:hidden;overflow-x:auto}
table{width:100%;border-collapse:collapse}th{text-align:left;font-size:12.5px;font-weight:500;color:var(--ink2);background:#fafbfb;white-space:nowrap}th,td{padding:11px 14px;border-bottom:1px solid var(--line2);vertical-align:middle}th{padding-block:8px}
tbody tr:last-child td{border-bottom:0}.list tbody tr{position:relative}.list tbody tr:hover td{background:#fafbfb}.list tbody tr.on td{background:#f0f7f4}.list td>a:not(.btn){font-weight:600;color:var(--ink);text-decoration:none;font-variant-numeric:tabular-nums}.list td>a:not(.btn):after{content:"";position:absolute;inset:0}td .btn,td input,td button{position:relative;z-index:1}
.pick{width:44px;padding-right:0}.num small,.list td>a+small{white-space:nowrap}.num{text-align:right;font-variant-numeric:tabular-nums}.end{text-align:right}.empty{padding:44px 18px;color:var(--ink2);text-align:center}
.bulk{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center;border-top:1px solid var(--line);background:#fafbfb;color:var(--ink2);padding:10px 14px}

aside{position:sticky;top:18px;max-height:calc(100vh - 36px);overflow:auto;display:flex;flex-direction:column}aside>*{flex:none;margin:14px 18px 0}aside>:last-child{margin-bottom:16px}
aside .top{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:0;padding:12px 10px 12px 18px;border-bottom:1px solid var(--line2);position:sticky;top:0;background:#fff;z-index:2}.top h2{font-variant-numeric:tabular-nums}.top a{display:grid;place-items:center;width:34px;height:34px;border-radius:var(--r);color:var(--ink2)}.top a:hover{background:var(--fill)}
.who{display:grid;gap:7px}.who strong{font-size:17px;font-weight:650}.who div{display:flex;gap:9px;overflow-wrap:anywhere}.who .i{margin-top:2px;color:var(--ink2)}
dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:7px 16px}dt{color:var(--ink2)}dd{margin:0;overflow-wrap:anywhere;text-align:right}dl.box{padding:13px 14px;border-radius:10px;background:var(--bg)}
.acts{display:flex;flex-wrap:wrap;gap:8px}aside form{display:grid;gap:6px}aside form .soft{justify-self:start}aside .weigh{grid-template-columns:1fr auto;gap:5px 8px}.weigh label{grid-column:1/-1}
aside>dl{margin:14px 18px 0}aside h3+dl{margin-top:10px}aside h3+.steps{margin:10px 18px 0}aside h3{padding-top:14px;border-top:1px solid var(--line2)}
details form{display:grid;gap:6px;padding:8px 0 4px}summary{display:flex;align-items:center;gap:8px;cursor:pointer;min-height:32px;font-weight:500;list-style:none}summary::-webkit-details-marker{display:none}summary:after{content:"";width:7px;height:7px;margin-left:auto;margin-right:4px;border:solid var(--ink2);border-width:0 1.6px 1.6px 0;transform:rotate(45deg) translate(-2px,-2px);transition:transform .2s}details[open]>summary:after{transform:rotate(225deg) translate(-2px,-2px)}summary:hover{color:var(--acc)}
dd details summary{justify-content:flex-end;color:var(--acc);min-height:26px}dd details summary:after{display:none}dd details form{text-align:left}details dl{padding:4px 0 8px}
.folds{border-top:1px solid var(--line2)}.folds>details{border-bottom:1px solid var(--line2);padding:5px 0}.folds>details:last-child{border:0}.conn summary{display:inline-flex}
.steps{list-style:none;padding:0;margin:0}.steps li{position:relative;padding:0 0 14px 24px;color:var(--ink2)}.steps li:last-child{padding-bottom:0}.steps li.ok{color:var(--ink);font-weight:500}
.steps li:before{content:"";position:absolute;left:1px;top:5px;width:11px;height:11px;border-radius:50%;border:2px solid var(--field);background:#fff;z-index:1}.steps li:not(:last-child):after{content:"";position:absolute;left:6px;top:12px;bottom:-6px;width:1.5px;background:var(--line)}.steps li.ok:before{background:var(--acc);border-color:var(--acc)}.steps li.ok:has(+.ok):after{background:var(--acc)}

.narrow{max-width:640px;display:grid;gap:18px}.wide{max-width:none}.card{padding:18px 20px;display:grid;gap:12px;align-content:start}.card form{display:grid;gap:6px}.card .soft{justify-self:start}.card .main{margin-top:8px}
.qr{display:flex;flex-wrap:wrap;gap:16px;align-items:center}.qr dl{flex:1 1 240px}.qr img{border:1px solid var(--line);border-radius:10px;object-fit:contain;background:#fff}
.check{display:flex;gap:10px;align-items:center;min-height:36px;font-weight:400;font-size:14px}.log{list-style:none;margin:0;padding:0;display:grid;gap:10px}.card code{overflow-wrap:anywhere;background:var(--fill);border-radius:5px;padding:2px 6px;font-size:13px}
.links{display:grid;gap:6px;padding:8px 0}.filter{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:center}.filter form{display:flex;gap:8px;align-items:center}.filter form label{font-weight:400;color:var(--ink2)}.filter form input[type=date]{width:150px}
.seg{display:inline-flex;padding:3px;gap:2px;border-radius:10px;background:var(--fill2)}.seg a{padding:5px 13px;border-radius:7px;color:var(--ink2);font-weight:500;text-decoration:none}.seg a[aria-current]{background:#fff;color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.1)}
.duo{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:18px}.sum td{padding:11px 0}.sum td:last-child{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;font-weight:550}.sum tr.on td{border-top:1px solid var(--field);font-size:16px}
.duo .card:last-child{grid-template-rows:auto minmax(220px,1fr) auto}.plot{position:relative;display:flex;align-items:flex-end;gap:2px;margin-top:14px;border-bottom:1px solid var(--field)}.plot div{position:relative;flex:1;height:100%;display:flex;align-items:flex-end;justify-content:center;border-radius:4px 4px 0 0}.plot i{display:block;width:100%;max-width:24px;background:var(--acc);border-radius:4px 4px 0 0}.plot div:hover{background:var(--fill)}
.plot em{position:absolute;left:0;right:0;border-top:1px solid var(--line);font-style:normal;font-size:12px;line-height:1;color:var(--ink2);padding-top:4px;pointer-events:none}
.plot span{position:absolute;top:-6px;left:50%;transform:translateX(-50%);padding:5px 9px;border-radius:7px;background:var(--ink);color:#fff;font-size:12.5px;white-space:nowrap;opacity:0;pointer-events:none;z-index:3}.plot div:hover span,.plot div:focus span{opacity:1}.plot .l span{left:0;transform:none}.plot .r span{left:auto;right:0;transform:none}
.days{display:flex;gap:2px;margin-top:-6px;font-size:12px;color:var(--ink2);height:18px}.days span{flex:1 1 0;display:flex;justify-content:center;white-space:nowrap}.conn p{margin:6px 0;color:var(--ink2)}

.dev{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid var(--line2);overflow-wrap:anywhere}.dev:last-child{border:0}.dev>:last-child:not(:first-child){flex:none}aside .devs{margin-top:4px}.devs>small{padding:6px 0}.soft.bad{color:var(--badt)}

@media(max-width:1180px){.split:has(aside){grid-template-columns:minmax(0,1fr)}aside{position:static;max-height:none;order:-1}.duo{grid-template-columns:minmax(0,1fr)}.split:has(aside) .list .end{display:table-cell}}
@media(max-width:1000px){:root{--h:44px}body{font-size:15px;padding-bottom:calc(64px + env(safe-area-inset-bottom))}input:not([type=checkbox]):not([type=hidden]),select{font-size:16px}input[type=checkbox]{width:20px;height:20px}.find .i{top:13px}
.app{display:block}main{padding:16px 16px 28px;gap:14px}h1{font-size:21px}
nav{position:static;height:auto;border:0;padding:10px 16px 0;display:block;overflow:visible}nav .brand{padding:0}nav .desk,nav .desk:not(form):not(.group){display:none}
nav .prime{position:fixed;left:0;right:0;bottom:0;z-index:20;grid-template-columns:repeat(5,1fr);padding:6px 4px calc(6px + env(safe-area-inset-bottom));background:#fff;border-top:1px solid var(--line)}nav .prime a{position:relative;flex-direction:column;justify-content:center;gap:3px;min-height:50px;padding:0;font-size:12px;text-align:center}nav .prime a.on{box-shadow:none;background:none;color:var(--acc)}nav .prime b{position:absolute;top:2px;left:calc(50% + 5px);min-width:18px;padding:1px 5px;font-size:11px}
.mob{display:block;position:absolute;right:8px;top:9px;z-index:21}.mob>summary{display:grid;place-items:center;width:44px;height:44px;border-radius:var(--r)}.mob>summary:after{display:none}.mob>div{position:absolute;right:0;top:46px;width:210px;padding:6px;background:#fff;border-radius:12px;box-shadow:0 0 0 1px rgba(0,0,0,.07),0 12px 32px rgba(0,0,0,.14)}.mob a,.mob .out button{min-height:44px}.mob form{padding:0}.mob a.on{box-shadow:none;background:var(--fill)}
header{align-items:start}.find{flex:1 1 100%}.tabs{margin:0 -16px;padding:0 16px;gap:20px}.m{display:block}aside .top{position:static}
.list table,.list tbody{display:block}.list thead{display:none}.list tr{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px 12px;padding:13px 14px;border-bottom:1px solid var(--line2)}.list tr:last-child{border:0}.list tr:has(.pick){grid-template-columns:auto minmax(0,1fr) auto}.list td,.split:has(aside) .list .end{display:block}.list td{border:0;padding:0;width:auto;background:none!important}.list tr.on{background:#f0f7f4}.list .pick{grid-row:1/4;padding-top:2px}.list tr:has(.state) .num{grid-row:1;grid-column:2}.list tr:has(.state) .state{text-align:right;align-self:end}.list tr:has(.pick) .num{grid-column:3}.list .end{grid-column:1/-1}.list tr:has(.pick) .end{grid-column:2/-1}.list .end{text-align:left}.list .state{max-width:52vw}.list .end:empty,.split:has(aside) .list .end:empty{display:none}.list .end .btn{width:100%}
.filter form{display:grid;grid-template-columns:auto 1fr auto 1fr;width:100%}.filter form input[type=date]{width:100%;padding:0 8px}.filter form .soft{grid-column:1/-1;justify-self:stretch}.seg{width:100%}.seg a{flex:1;text-align:center;padding:9px 2px;font-size:13.5px}.bulk button{width:100%}}
@media(max-width:360px){.filter form{grid-template-columns:auto 1fr}.seg a{padding:7px 2px;font-size:13px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""
