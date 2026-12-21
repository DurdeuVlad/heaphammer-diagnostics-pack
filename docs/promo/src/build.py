import sys; sys.path[:0]=['/tmp/promo/lib']
from render import *
H='/home/user/heaphammer/'; O='/tmp/promo/pack/out/'; C=H+'docs/promo/capture/crops/'
BRAND=dict(name="HeapHammer Diagnostics Pack",short="Diagnostics Pack",accent="#ff5a3c",bg="#1b1e24",fg="#eef1f5",muted="#aab3c0",
  icon=O+'logo.png',eyebrow="Fabric modpack for server admins",tagline="Find which mod leaks memory or lags your server",
  chips=["HeapHammer","Spark","Lithium","FerriteCore","Krypton","1.16.5 to 1.21.1"])
# logo first (used by every card)
logo_css=""".bg{position:absolute;inset:0;background:#2b353f}
.img{position:absolute;left:36px;top:-14px;width:440px;height:440px;background:url(LOGOURI) center/contain no-repeat}
.band{position:absolute;left:0;right:0;bottom:0;height:96px;background:#ff5a3c;display:flex;align-items:center;justify-content:center;
font-family:'Space Grotesk';font-weight:700;font-size:62px;letter-spacing:.14em;color:#15171c}""".replace("LOGOURI",uri(H+'assets/heaphammer_logo.png'))
render_all([(page(BRAND,'<div class="bg"></div><div class="img"></div><div class="band">PACK</div>',512,512,logo_css),512,512,O+'logo.png')])

F=lambda *a,**k: feature_card(BRAND,*a,**k)
I=lambda *a,**k: info_card(BRAND,*a,**k)
mods=[("HeapHammer","Leak detector","Replays hours of chunk, mob, block-entity and player churn in minutes, then gives a verdict: PASS, SUSPICIOUS or FAIL."),
 ("Spark","Profiler","CPU, tick and heap profiles for the same window, so a bad verdict comes with a flame graph."),
 ("Lithium","Optimizer","Faster vanilla game logic with no gameplay changes."),
 ("FerriteCore","Optimizer","Cuts memory use by deduplicating block states and models."),
 ("Krypton","Optimizer","Leaner network stack for busy servers."),
 ("Fabric API","Platform","The library the mods above run on.")]
mb="".join(f'<div class="box"><div style="display:flex;justify-content:space-between;align-items:center"><div class="bt">{a}</div><span class="pill" style="background:{"#ff5a3c" if i<2 else "rgba(255,255,255,.12)"};color:{"#111" if i<2 else "var(--fg)"}">{b}</span></div><div class="bd">{c}</div></div>' for i,(a,b,c) in enumerate(mods))
inside=I("What's inside","Six mods, tested together on every version",f'<div class="grid" style="grid-template-columns:1fr 1fr 1fr;grid-template-rows:1fr 1fr">{mb}</div>')

tri=f'''<div class="grid" style="grid-template-columns:1fr auto 1fr auto 1fr;align-items:stretch">
<div class="box"><div style="font-family:Space Grotesk;font-weight:700;font-size:90px;color:var(--accent);line-height:1">1</div><div class="bt" style="margin-top:14px">Baseline the pack</div><div class="bd">Boot the pack as it ships and run a soak test. Expect <b style="color:#3ccf7a">PASS</b>.</div><div class="mono" style="font-size:25px;margin-top:20px;color:var(--fg)">/hh run chunks<br>--iterations=5</div></div>
<div style="align-self:center;font-size:70px;color:var(--accent)">→</div>
<div class="box"><div style="font-family:Space Grotesk;font-weight:700;font-size:90px;color:var(--accent);line-height:1">2</div><div class="bt" style="margin-top:14px">Drop in your suspect</div><div class="bd">Copy one mod from your server into <span class="mono">mods/</span>, restart, and replay the exact same run.</div><div class="mono" style="font-size:25px;margin-top:20px;color:var(--fg)">/hh rerun run-01</div></div>
<div style="align-self:center;font-size:70px;color:var(--accent)">→</div>
<div class="box"><div style="font-family:Space Grotesk;font-weight:700;font-size:90px;color:var(--accent);line-height:1">3</div><div class="bt" style="margin-top:14px">Read the diff</div><div class="bd">The verdict flips and the slope jumps when the suspect leaks. Spark shows where the time goes.</div><div class="mono" style="font-size:25px;margin-top:20px;color:#ff5a3c">PASS → SUSPICIOUS</div></div></div>'''
triage=I("How to use it","Find the mod that leaks, one suspect at a time",tri)

cmds=[("/hh doctor","Checks the server is ready to test"),("/spark profiler start","Starts recording CPU and ticks"),
 ("/hh run chunks --iterations=5","Runs a seeded, tick-budgeted soak test"),("/spark profiler stop","Uploads the flame graph"),("/hh report show last","Prints the verdict, slope and R²")]
cb="".join(f'<div style="display:flex;gap:40px;align-items:baseline;padding:20px 0;border-top:2px solid var(--line)"><div class="mono" style="font-size:40px;color:var(--accent);width:880px">{a}</div><div class="bd" style="margin:0;font-size:32px">{b}</div></div>' for a,b in cmds)
flow=I("Soak test","Five commands, one answer",cb)

vers=[("1.21.1","0.19.5"),("1.20.1","0.16.10+"),("1.18.2","0.15.11+"),("1.16.5","0.15.11+")]
vb="".join(f'<tr><td class="v">{a}</td><td>Fabric {b}</td><td>Java 21</td><td class="y">boots in CI</td></tr>' for a,b in vers)
css=".t{width:100%;border-collapse:collapse;font-family:'Space Grotesk';font-size:42px}.t th{font-size:28px;color:var(--muted);text-align:left;padding:12px;font-weight:500;text-transform:uppercase;letter-spacing:.12em}.t td{padding:18px 12px;border-top:2px solid var(--line)}.t td.v{font-weight:700}.y{color:#3ccf7a;font-weight:700}"
versions=I("Supported versions","Four Minecraft versions, all boot-tested",f'<table class="t"><tr><th>Minecraft</th><th>Loader</th><th>Runtime</th><th>Status</th></tr>{vb}</table><div class="bd" style="margin-top:26px">Every pack boots a real dedicated server in CI on each change and every week, and must load HeapHammer before it ships.</div>',css)

TB=dict(BRAND,name='Find the mod that leaks',eyebrow='HeapHammer Diagnostics Pack',tagline='A Fabric modpack that soak-tests your server: leak verdicts, flame graphs and safe optimizers in one install.')
cards=[('01-title',title_card(TB,H+'assets/heaphammer_banner.png')),
 ('02-triage',triage),
 ('03-suspicious',F(C+'hh_report_suspicious.png',"A leak shows up as SUSPICIOUS","Memory that climbs every cycle gets a slope, an R² and a replay line. This run: +266 MB per cycle in 62 seconds.")),
 ('04-inside',inside),
 ('05-diff',F(C+'hh_diff.png',"Before and after, side by side","/hh report diff compares two runs, so you see exactly what one added mod changed.")),
 ('06-flow',flow),
 ('07-doctor',F(C+'hh_doctor.png',"Ready check before you test","/hh doctor shows server status, loaded chunks and any test tickets still held, before you start a run.")),
 ('08-histogram',F(C+'hh_histogram.png',"See which classes pile up","/hh diagnostics histogram lists the top 10 classes by memory, so you can see what keeps piling up.")),
 ('09-versions',versions)]
render_all([(h,w,hh,O+f'g-{n}.png') for n,(h,w,hh) in cards])
bh,bw,bhh=header_banner(BRAND,H+'assets/heaphammer_banner.png')
bh=bh.replace('.word{font-size:118px}','.word{font-size:78px}')
render_all([(bh,bw,bhh,O+'banner.png')])
