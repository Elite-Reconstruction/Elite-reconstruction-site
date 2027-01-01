#!/usr/bin/env python3
"""Builds the Elite Reconstruction website.

Edit the SETTINGS block, then run:  python3 build.py
Output:  dist/     -> upload/deploy this folder to Netlify (clean URLs like /water-damage/)
         preview/  -> same site with relative links, for previewing without a server
"""
import html, json, os, shutil, sys
from datetime import date

# ---------------- SETTINGS ----------------
PHONE = "(281) 407-4859"            # your real business phone
EMAIL = "office@elite-reconstruction.com"
INDEXNOW_KEY = "feae50115a1a4542b872371e284ef519"   # lets Bing and other IndexNow engines know about page updates
DOMAIN = "https://elite-reconstruction.com"
ADDRESS = {"street": "500 Bardash St", "city": "Cleveland", "region": "TX", "zip": "77327"}
AREAS = ["Cleveland", "Livingston", "Onalaska", "Shepherd", "Coldspring",
         "Splendora", "New Caney", "Porter", "Humble", "North Houston"]

# Local detail for each town page. Keep it factual: county, roads, lakes and rivers, nearby communities.
TOWN_INFO = {
 "Cleveland": dict(county="Liberty County", near="Our shop is right here on Bardash St, so Cleveland gets our fastest response.",
   roads="US 59, SH 105 and SH 321", risk="Older homes near downtown and newer builds on the edges of town both see slab leaks, burst pipes in hard freezes and storm damage from falling pines."),
 "Livingston": dict(county="Polk County", near="Livingston is the Polk County seat, an easy run up US 59 from our Cleveland shop.",
   roads="US 59 and US 190", risk="Homes around Lake Livingston deal with heavy humidity, storm runoff and wind-driven rain, which is why we see so much hidden moisture and mold here."),
 "Onalaska": dict(county="Polk County", near="We cover Onalaska and the communities along the west shore of Lake Livingston.",
   roads="US 190", risk="Lake homes and weekend places can sit for days before anyone notices a leak, so water often has time to soak floors and walls before it is found."),
 "Shepherd": dict(county="San Jacinto County", near="Shepherd is a short drive up US 59 from our Cleveland shop.",
   roads="US 59 and SH 150", risk="Rural homes, mobile homes and properties on well water see frozen and burst lines in winter and roof leaks after spring storms."),
 "Coldspring": dict(county="San Jacinto County", near="Coldspring is the San Jacinto County seat, between Lake Livingston and the Sam Houston National Forest.",
   roads="SH 150 and SH 156", risk="Wooded lots mean fallen limbs and trees through roofs after storms, and shaded, humid homes are prone to mold after any leak."),
 "Splendora": dict(county="Montgomery County", near="Splendora sits along US 59 between Cleveland and New Caney, right in our core area.",
   roads="US 59 and FM 2090", risk="Fast-growing subdivisions and older country homes both see supply-line failures, water heater leaks and storm damage."),
 "New Caney": dict(county="Montgomery County", near="New Caney is along US 59 just south of Splendora, close to our Cleveland shop.",
   roads="US 59 and FM 1485", risk="New construction and established neighborhoods alike see burst pipes in hard freezes, slab leaks and roof leaks after heavy rain."),
 "Porter": dict(county="Montgomery County", near="We serve Porter and Porter Heights along US 59 and the Grand Parkway corridor.",
   roads="US 59, FM 1314 and the Grand Parkway", risk="Newer subdivisions see a lot of supply-line, water heater and AC drain-line leaks that soak drywall and flooring."),
 "Humble": dict(county="Harris County", near="We cover Humble along with nearby Atascocita and Kingwood.",
   roads="US 59, FM 1960 and Beltway 8", risk="Homes near Lake Houston and the San Jacinto River know flooding all too well after Hurricane Harvey in 2017, and heavy rain still sends water into homes and garages."),
 "North Houston": dict(county="Harris County", near="We serve north Houston neighborhoods including Greenspoint, Aldine and the Spring area.",
   roads="I-45, US 59 and Beltway 8", risk="Older homes and apartments see plumbing failures, roof leaks and storm flooding, and commercial properties need fast mitigation to stay open."),
}
# ------------------------------------------

TEL = "tel:+1" + "".join(c for c in PHONE if c.isdigit())
PHONE_SET = any(c.isdigit() and c != "0" for c in PHONE)
e = html.escape
slug = lambda s: s.lower().replace(" ", "-") + "-tx"

ICON = {
 "water": '<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="#2F7BFF" aria-hidden="true"><path d="M12 2.5s-6.5 7.2-6.5 12a6.5 6.5 0 0 0 13 0c0-4.8-6.5-12-6.5-12z"/></svg>',
 "fire": '<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="#FF6A1F" aria-hidden="true"><path d="M12 2c1 4-3 5.5-3 9.5a3 3 0 0 0 6 0c0-1.5-.6-2.5-1-3.5 2.5 1.5 4 4 4 6.5a6 6 0 0 1-12 0C6 9 11 7 12 2z"/></svg>',
 "mold": '<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="#3DBE5A" aria-hidden="true"><circle cx="9" cy="10" r="5"/><circle cx="17" cy="15" r="3.5"/><circle cx="18" cy="6" r="2"/><circle cx="7" cy="19" r="2"/></svg>',
 "bio": '<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="#FFD43B" stroke-width="2.2" aria-hidden="true"><circle cx="12" cy="7" r="4"/><circle cx="7.5" cy="15" r="4"/><circle cx="16.5" cy="15" r="4"/><circle cx="12" cy="12.4" r="1.6" fill="#FFD43B"/></svg>',
 "storm": '<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="#C9D2E0" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M3 4h18M5 8h14M7 12h10M9 16h6M11 20h2"/></svg>',
}
ic = lambda k, s: ICON[k].replace("{s}", str(s))

S = {
 "water": dict(path="water-damage/", name="Water damage", glow="47,123,255", tint="#6B9BFF", lbl="#8FB2FF",
   title="Water Damage Restoration in Cleveland & North Houston, TX | 24/7",
   desc="24/7 water damage restoration in Cleveland, Humble, Livingston & North Houston. Extraction, drying and full rebuild. We work directly with your insurance.",
   h1a="Water in your home?", h1b="Stop it before it's mold.",
   sub="Burst pipe, roof leak, water heater, flood — we extract it, dry the structure and rebuild what's damaged. We work with your insurance carrier.",
   ticks=["24/7 crews", "Insurance handled", "Cleanup + rebuild"], formH="Send a crew",
   q=("Is water still coming in?", ["Yes — it's active now", "No — it's stopped"]),
   pl="Every hour counts", ph="Water spreads fast. Mold follows.",
   pp="Water wicks into drywall, insulation and subfloors within hours. Left wet, mold can start in as little as 24–48 hours — and that's when a covered claim becomes a much bigger bill.",
   list=["Emergency extraction & shut-off", "Moisture mapping with pro meters", "Commercial dehumidifiers & air movers", "Wet drywall, carpet & pad removal", "Photo documentation for your claim", "Full rebuild — drywall, floors, paint"],
   steps=[("You call", "We answer 24/7 and dispatch a crew."), ("Extract & dry", "Water out, drying gear in, daily checks."), ("Claim handled", "We work directly with your adjuster."), ("We rebuild", "Same crew. No second contractor.")],
   faq=[("Does insurance cover water damage?", "Sudden, accidental damage like a burst pipe usually is. We document everything and work with your adjuster."), ("What should I do right now?", "Shut off the main water valve, cut power to wet areas, move valuables up — then call us."), ("Can I choose my own restoration company?", "Yes. In Texas, you choose who works on your home — not your insurer.")],
   cta="Don't let it sit another hour.", short="Burst pipes, roof leaks, floods. Extraction, drying, rebuild."),
 "fire": dict(path="fire-damage/", name="Fire & smoke", glow="255,106,31", tint="#FF8A4C", lbl="#FFA26B",
   title="Fire & Smoke Damage Restoration | Cleveland & North Houston, TX",
   desc="Fire and smoke damage restoration near Cleveland & North Houston: board-up, soot and odor removal, and full reconstruction. We work with your insurance.",
   h1a="After the fire,", h1b="we take it from here.",
   sub="Board-up, soot and smoke cleanup, odor removal and full reconstruction — one local team working directly with your insurance company. You focus on your family.",
   ticks=["Emergency board-up", "Insurance handled", "Cleanup + rebuild"], formH="Get help today",
   q=("Can you stay in the home?", ["No — we need help now", "Yes, for now"]),
   pl="The damage you can't see", ph="The flames are out. The damage isn't.",
   pp="Soot is acidic — it etches surfaces, stains walls and gets into your HVAC. Water from firefighting adds its own damage. The sooner it's cleaned, the more can be saved.",
   list=["Emergency board-up & roof tarping", "Soot & smoke residue cleaning", "Odor removal & air scrubbing", "Water cleanup from firefighting", "Detailed documentation for your claim", "Full reconstruction — framing to paint"],
   steps=[("Secure", "Board-up and tarping to protect what's left."), ("Clean", "Soot, smoke, water and odor removal."), ("Claim", "We document and work with your adjuster."), ("Rebuild", "Full reconstruction by the same team.")],
   faq=[("Is fire & smoke damage covered?", "Fire is a covered peril on most homeowners policies. We document the loss and work with your adjuster from day one."), ("Can smoke odor really be removed?", "Yes — with proper cleaning, air scrubbing and deodorization. Not air fresheners or paint."), ("Do you rebuild, or just clean?", "Both. Our construction crew handles the full rebuild — no second contractor.")],
   cta="You don't have to do this alone.", short="Board-up, soot & odor removal, full rebuild."),
 "mold": dict(path="mold-remediation/", name="Mold remediation", glow="61,190,90", tint="#6EE08A", lbl="#6EE08A",
   title="Mold Remediation & Removal | Cleveland & North Houston, TX",
   desc="Mold inspection and remediation near Cleveland, Humble & North Houston. We find the moisture source, remove the mold safely and rebuild.",
   h1a="See it? Smell it?", h1b="Gone for good.",
   sub="Bleach and paint only hide it. We find the moisture source, contain the area, remove the mold safely and rebuild — so it doesn't come back.",
   ticks=["Free inspection", "Source found & fixed", "Repairs included"], formH="Book your inspection",
   q=("Where is it?", ["Bathroom", "Walls / ceiling", "Attic", "Under sink / cabinets", "Not sure — I smell it"]),
   pl="Warning signs", ph="What you see is the small part.",
   pp="A musty smell, stains that keep coming back, peeling paint or a past leak are all signs. The rest usually hides behind drywall, under floors or in the attic.",
   list=["Visual & moisture-meter inspection", "Containment so spores don't spread", "HEPA air filtration", "Removal of affected materials", "Fixing the leak or moisture source", "Rebuild — drywall, paint, flooring"],
   steps=[("Inspect", "Find the mold and what's feeding it."), ("Contain", "Seal the area and filter the air."), ("Remove", "Safely remove and clean affected materials."), ("Restore", "Fix the source and rebuild like new.")],
   faq=[("Can I just bleach it myself?", "Bleach lightens surface stains but doesn't fix the moisture or reach mold inside porous materials. It usually comes back."), ("Will insurance pay for mold removal?", "It depends on your policy and the cause. Mold from a sudden covered leak is more likely to be covered — we'll help you find out."), ("How long does it take?", "Most home jobs take a few days. You'll get a clear timeline at your inspection.")],
   cta="Mold only spreads. Let's stop it.", short="Contain, remove, fix the source for good."),
 "storm": dict(path="storm-damage/", name="Storm & roof", glow="200,210,225", tint="#DCE3EE", lbl="#C9D2E0",
   title="Storm & Roof Damage Repair | Cleveland & North Houston, TX",
   desc="Hail and wind damage repair, emergency tarping and roof replacement near Cleveland & North Houston. We document your claim and rebuild.",
   h1a="Hail. Wind. Fallen trees.", h1b="We tarp it, fix it, rebuild it.",
   sub="Storm damage gets worse with the next rain. We tarp and secure your home fast, document everything for your claim, and repair or replace your roof.",
   ticks=["Emergency tarping", "Insurance handled", "Roof repair & replacement"], formH="Free roof inspection",
   q=("Is water coming inside?", ["Yes", "No", "Not sure"]),
   pl="After the storm", ph="Don't wait for the next rain.",
   pp="Lifted shingles and small punctures let water in slowly — you may not see it until there's a ceiling stain or mold. A free inspection tells you exactly where you stand.",
   list=["Emergency roof tarping & board-up", "Hail & wind damage inspection", "Photo documentation for your claim", "Roof repair & full replacement", "Interior water damage repair", "Siding, gutters & exterior repair"],
   steps=[("Secure", "Tarping and board-up to stop more damage."), ("Inspect", "Roof and interior inspection with photos."), ("Claim", "We meet your adjuster and document the loss."), ("Rebuild", "Roof and interior restored by one crew.")],
   faq=[("Is storm damage covered?", "Wind and hail damage is covered on most Texas homeowners policies, subject to your deductible."), ("Do I need to call insurance first?", "You can call us first — we can secure the home and help you document the damage for your claim."), ("Do you replace whole roofs?", "Yes. We handle residential roof repair and full replacement.")],
   cta="Storm damage? Get it secured today.", short="Hail & wind damage, tarping, roof replacement."),
 "bio": dict(path="biohazard-cleanup/", name="Biohazard cleanup", glow="245,196,0", tint="#FFD43B", lbl="#FFD43B",
   title="Biohazard Cleanup | Trauma, Unattended Death & Sewage | Cleveland & North Houston, TX",
   desc="24/7 biohazard cleanup near Cleveland, Humble & North Houston: trauma and crime scene cleanup, unattended death, blood and bodily fluids, sewage and hoarding. Discreet and compassionate.",
   h1a="Biohazard cleanup.", h1b="Handled with care.",
   sub="When something traumatic happens at home, you shouldn't have to clean it up. Our team safely removes and disinfects blood, bodily fluids and other biohazards — discreetly, respectfully, and with your insurance if it applies.",
   ticks=["Available 24/7", "Discreet & respectful", "Insurance help"], formH="Talk to our team", formLbl="Confidential", formBtn="Request a callback",
   q=("Type of situation", ["Trauma / crime scene", "Unattended death", "Blood or bodily fluids", "Sewage backup", "Hoarding", "Other"]),
   pl="Why it takes professionals", ph="What looks clean often isn't.",
   pp="Blood and bodily fluids can carry bloodborne pathogens, and they soak into flooring, drywall and subfloors far past what you can see. Proper cleanup means protective equipment, safe removal of contaminated materials, hospital-grade disinfection and correct disposal.",
   list=["Trauma & crime scene cleanup", "Unattended death cleanup", "Blood & bodily fluid removal", "Sewage backup cleanup", "Hoarding & heavy-contamination cleanup", "Odor removal, disinfection & rebuild"],
   steps=[("You call", "Speak with a real person, any hour. No pressure."), ("Assess", "A private, respectful walkthrough and a clear plan."), ("Remove & disinfect", "Safe removal, disinfection and proper disposal."), ("Restore", "We replace damaged materials so the room is livable again.")],
   faq=[("Does insurance cover biohazard cleanup?", "It often can, depending on your policy and what happened. We'll help you check and work directly with your adjuster."), ("Can family members clean it themselves?", "We don't recommend it. Blood and bodily fluids can carry bloodborne pathogens, and contamination usually goes deeper than it looks. Let us handle it so your family doesn't have to."), ("Will my neighbors know?", "We work as discreetly as possible and keep your situation private."), ("Do you handle sewage backups?", "Yes. Sewage is a biohazard — we remove it, disinfect affected areas and rebuild what's damaged.")],
   cta="You don't have to face this alone.", short="Trauma, unattended death, sewage & hoarding cleanup."),
}
ORDER = ["water", "fire", "mold", "storm", "bio"]
TOWN_SERVICES = ["water", "mold", "bio"]   # services that also get a landing page per town


class Site:
    def __init__(self, preview):
        self.preview = preview

    def ic(self, k, size, depth):
        return f'<img src="{self.u("assets/icons/" + k + ".png", depth)}" width="{size}" height="{size}" alt="" style="width:{size}px;height:{size}px;object-fit:contain;filter:drop-shadow(0 4px 10px rgba(0,0,0,.45))">'

    # link from the current page (at `depth` folders deep) to a site path like "water-damage/"
    def u(self, path, depth):
        if not self.preview:
            return "/" + path
        rel = "../" * depth + path
        if rel == "" or rel.endswith("/"):
            rel += "index.html"
        return rel

    def page(self, path, depth, title, desc, body, schema=None, noindex=False, og_type="website", og_image=None):
        u = lambda p: self.u(p, depth)
        canon = DOMAIN + "/" + path
        ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in (schema or []))
        cur = lambda p: ' aria-current="page"' if p == path else ""
        tel = TEL
        phone = e(PHONE)
        banner = '<div class="demo">Preview — reviews and photos are placeholders. Forms go live on Netlify.</div>' if self.preview else ""
        return f"""<!DOCTYPE html>
<html lang="en"{' data-preview' if self.preview else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og_image or DOMAIN + '/assets/og-image.jpg'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#05070B">
<link rel="icon" type="image/png" href="{u('assets/favicon.png')}">
<link rel="apple-touch-icon" href="{u('assets/apple-touch-icon.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Saira:wdth,wght@100..125,400..900&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{u('assets/styles.css')}">
{ld}
</head>
<body>
{banner}
<div class="navw"><div class="wrap">
<header class="nav glass">
<a href="{u('')}" aria-label="Elite Reconstruction home"><img src="{u('assets/logo-horizontal-dark.png')}" alt="Elite Reconstruction" width="720" height="218"></a>
<nav class="links" aria-label="Main">
<a href="{u('water-damage/')}"{cur('water-damage/')}>Water</a><a href="{u('fire-damage/')}"{cur('fire-damage/')}>Fire</a><a href="{u('mold-remediation/')}"{cur('mold-remediation/')}>Mold</a><a href="{u('storm-damage/')}"{cur('storm-damage/')}>Storm</a><a href="{u('biohazard-cleanup/')}"{cur('biohazard-cleanup/')}>Biohazard</a><a href="{u('gallery/')}"{cur('gallery/')}>Our Work</a><a href="{u('service-areas/')}"{cur('service-areas/')}>Service Areas</a><a href="{u('blog/')}"{cur('blog/')}>Blog</a>
</nav>
<div style="display:flex;gap:8px;align-items:center">
<a class="callpill" href="{tel}" aria-label="Call {phone}"><span class="dot"></span><span class="num">{phone}</span></a>
<button class="burger" id="burger" aria-label="Open menu" aria-expanded="false" aria-controls="drawer"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
</div>
</header>
<nav class="drawer" id="drawer" aria-label="Mobile">
<a href="{u('water-damage/')}">Water damage</a><a href="{u('fire-damage/')}">Fire &amp; smoke</a><a href="{u('mold-remediation/')}">Mold remediation</a><a href="{u('storm-damage/')}">Storm &amp; roof</a><a href="{u('biohazard-cleanup/')}">Biohazard cleanup</a><a href="{u('gallery/')}">Our work</a><a href="{u('service-areas/')}">Service areas</a><a href="{u('blog/')}">Blog</a><a href="{u('')}#faq">FAQ</a><a href="{tel}">Call {phone}</a>
</nav>
</div></div>
<main>
{body}
</main>
<footer><div class="wrap">
<div class="fcols">
<img src="{u('assets/logo-full-dark.png')}" alt="Elite Reconstruction — Water, Fire, Mold, Storm" width="900" height="388" style="width:360px;height:auto">
<div><span class="lbl">Contact</span><span>{ADDRESS['street']}<br>{ADDRESS['city']}, {ADDRESS['region']} {ADDRESS['zip']}</span><a href="{tel}" style="color:#fff;font-weight:700">{phone}</a><a href="mailto:{EMAIL}">{EMAIL}</a><span>Emergency service 24/7/365</span></div>
<div><span class="lbl">Services</span>{''.join(f'<a href="{u(S[k]["path"])}">{e(S[k]["name"])}</a>' for k in ORDER)}<a href="{u('gallery/')}">Our work gallery</a><a href="{u('blog/')}">Homeowner blog</a></div>
<div><span class="lbl">Areas</span>{''.join(f'<a href="{u("service-areas/" + slug(a) + "/")}">{a}</a>' for a in AREAS[:5])}<a href="{u('service-areas/')}">All service areas</a></div>
</div>
<div style="padding-bottom:32px;font-size:13px;color:#7C8799">© {date.today().year} Elite Reconstruction LLC · Rebuilding lives and restoring properties.</div>
</div></footer>
<div class="mbar"><a href="{tel}" style="background:var(--acc);color:#fff">Call 24/7</a><a href="#quote" style="border:1px solid rgba(255,255,255,.25)">Free inspection</a></div>
<script src="{u('assets/site.js')}" defer></script>
</body>
</html>
"""

    # ---------- building blocks ----------
    def form(self, depth, source, key=None):
        s = S.get(key)
        q = s["q"] if s else ("Damage type", ["Water", "Fire / smoke", "Mold", "Storm / roof", "Rebuild / remodel"])
        opts = "".join(f"<option>{e(o)}</option>" for o in q[1])
        thanks = self.u("thank-you/", depth)
        return f"""<form class="glass lead" id="quote" name="inspection" method="POST" action="{'/thank-you/' if not self.preview else thanks}" data-thanks="{thanks}" data-netlify="true" netlify-honeypot="bot-field" novalidate>
<input type="hidden" name="form-name" value="inspection">
<input type="hidden" name="source" value="{e(source)}">
<p class="hp" aria-hidden="true"><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="new-password"></label></p>
<div style="display:flex;justify-content:space-between;align-items:center;gap:10px"><span class="lbl">{e(s.get('formLbl', 'Free inspection') if s else 'Free inspection')}</span><span style="font-size:12px;font-weight:700;color:#4ADE80">● Available 24/7</span></div>
<h2 class="h" style="font-size:26px">{e(s['formH'] if s else 'Get help today')}</h2>
<label class="fld">Name<input name="name" autocomplete="name" placeholder="Full name" required></label>
<label class="fld">Phone<input name="phone" type="tel" autocomplete="tel" placeholder="(555) 555-5555" required></label>
<div class="row2"><label class="fld">ZIP code<input name="zip" inputmode="numeric" autocomplete="postal-code" placeholder="77327"></label>
<label class="fld">{e(q[0])}<select name="details">{opts}</select></label></div>
<label class="fld">Insurance claim?<select name="insurance"><option>Yes</option><option>Not sure yet</option><option>No</option></select></label>
<p class="err" aria-live="polite"></p>
<button class="btn" type="submit" style="width:100%">{e(s.get('formBtn', 'Request inspection') if s else 'Request inspection')}</button>
<p class="small">No cost. No obligation. Emergency? Call <a href="{TEL}" style="color:#fff;font-weight:700">{e(PHONE)}</a></p>
</form>"""

    def marquee(self, depth):
        row = "".join(f'<a href="{self.u("service-areas/" + slug(a) + "/", depth)}" style="text-decoration:none"><span>{a}</span></a><b>◆</b>' for a in AREAS)
        return f'<div class="mq" aria-label="Service areas"><div class="mqt">{row}<span aria-hidden="true" style="display:contents">{row}</span></div></div>'

    def reviews(self, title):
        cards = "".join(f'<figure class="glass rev"><span style="color:#FBBF24" aria-label="5 out of 5 stars">★★★★★</span><blockquote>{e(t)}</blockquote><figcaption class="muted" style="font-weight:600">{e(n)} · Google review</figcaption></figure>' for n, t in REVIEWS)
        return f"""<section class="sec"><div class="wrap">
<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:16px;margin-bottom:36px"><div class="head" style="margin:0"><span class="lbl">Reviews</span><h2 class="h h2">{e(title)}</h2></div><a class="glass chip" style="font-size:15px;text-decoration:none" href="{GOOGLE_REVIEWS_URL}" target="_blank" rel="noopener"><span style="color:#FBBF24">★★★★★</span>&nbsp; {GOOGLE_RATING} on Google · {GOOGLE_REVIEW_COUNT} reviews →</a></div>
<div class="grid">{cards}</div></div></section>"""

    def faq(self, items, title, sid="faq"):
        rows = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items)
        return f'<section class="sec alt" id="{sid}"><div class="wrap split"><div class="head" style="flex:1 1 300px"><span class="lbl">FAQ</span><h2 class="h h2">{e(title)}</h2></div><div class="faq">{rows}</div></div></section>'

    def cta(self, h, sub, big="24/7"):
        return f"""<section class="sec"><div class="wrap"><div class="cta">
<div class="h bg" aria-hidden="true">{big}</div>
<div style="position:relative;display:flex;flex-direction:column;gap:12px"><h2 class="h" style="font-size:clamp(32px,4.2vw,50px)">{e(h)}</h2><p style="margin:0;font-size:18px;color:#DCE6FF">{e(sub)}</p></div>
<a class="white" href="{TEL}">{e(PHONE)}</a>
</div></div></section>"""

    def steps(self, arr, tint):
        out = []
        for i, (t, d) in enumerate(arr):
            last = i == 3
            out.append(f'<div class="glass step"{f" style=\"border-color:{tint}88\"" if last else ""}><div class="h {"" if last else "outline"}" style="font-size:64px;{f"color:{tint}" if last else ""}">0{i+1}</div><h3>{e(t)}</h3><p>{e(d)}</p></div>')
        return f'<div class="grid">{"".join(out)}</div>'

    def tile(self, k, depth, big=False, town=None):
        s = S[k]
        href = self.u(s['path'] + slug(town) + "/" if town and k in TOWN_SERVICES else s['path'], depth)
        return f"""<a href="{href}" class="glass tile{' big' if big else ''}" style="background:radial-gradient(110% 85% at 100% 0%, rgba({s['glow']},{'.35' if big else '.26'}), rgba(255,255,255,.03) 62%)">
{self.ic(k, 76 if big else 56, depth)}<div style="display:flex;flex-direction:column;gap:12px"><h3 class="h" style="font-size:{40 if big else 24}px">{e(s['name'])}</h3><p style="margin:0;color:var(--soft)">{e(s['short'])}</p><span style="font-weight:700;color:{s['lbl']}">Learn more →</span></div></a>"""

    def crumb(self, depth, items):
        parts = [f'<a href="{self.u("", depth)}">Home</a>'] + [f'<a href="{self.u(p, depth)}">{e(n)}</a>' if p else e(n) for n, p in items]
        return '<nav class="crumb" aria-label="Breadcrumb">' + " › ".join(parts) + "</nav>"

    # ---------- schema ----------
    def business(self):
        d = {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "name": "Elite Reconstruction LLC",
             "url": DOMAIN + "/", "logo": DOMAIN + "/assets/logo-full-dark.png", "image": DOMAIN + "/assets/og-image.jpg",
             "address": {"@type": "PostalAddress", "streetAddress": ADDRESS["street"], "addressLocality": ADDRESS["city"], "addressRegion": ADDRESS["region"], "postalCode": ADDRESS["zip"], "addressCountry": "US"},
             "areaServed": [{"@type": "City", "name": a + ", TX"} for a in AREAS],
             "openingHours": "Mo-Su 00:00-23:59", "email": EMAIL,
             "description": "24/7 water, fire, mold, storm damage and biohazard cleanup, restoration and reconstruction, plus kitchen, bathroom and whole-house remodels. IICRC Certified Firm with an IICRC Certified Master Restorer and over 24 years experience."}
        if PHONE_SET:
            d["telephone"] = "+1" + "".join(c for c in PHONE if c.isdigit())
        return d

    def faqschema(self, items):
        return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

    def bcschema(self, items):
        return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + "/" + p} for i, (n, p) in enumerate([("Home", "")] + items)]}

    # ---------- pages ----------
    def home(self):
        d = 0
        faq = [("How fast can you get here?", "We answer 24/7 and dispatch a crew right away."), ("Will insurance cover it?", "Most sudden water, fire and storm damage is covered. We document everything and work with your adjuster."), ("Do I have to use my insurer's preferred company?", "No. In Texas, you choose who works on your home."), ("Do you really do the rebuild too?", "Yes. Cleanup, drying and full reconstruction — one team.")]
        chips = "".join(f'<a href="{self.u(S[k]["path"], d)}" class="glass chip">{self.ic(k, 22, d)}{e(S[k]["name"].split(" ")[0])}</a>' for k in ORDER)
        areas = "".join(f'<a href="{self.u("service-areas/" + slug(a) + "/", d)}">{a}</a>' for a in AREAS)
        body = f"""<section class="gridbg">
<div class="glow" aria-hidden="true" style="right:-200px;top:-300px;background:radial-gradient(circle,rgba(20,87,224,.45),transparent 62%)"></div>
<img src="{self.u('assets/er-mark-dark.png', d)}" alt="" aria-hidden="true" style="position:absolute;right:-40px;top:40px;width:min(620px,60vw);opacity:.07;pointer-events:none">
<div class="wrap hero">
<div><span class="lbl">— Restoration | Reconstruction —</span>
<h1 class="h h1">We restore.<br><span style="color:var(--blue)">We rebuild.</span></h1>
<p class="lead">Water, fire, mold, storm or biohazard — one local crew takes your home from emergency cleanup to move-in ready. We deal with your insurance company so you don't have to.</p>
<div style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn" href="{TEL}">Call 24/7 — {e(PHONE)}</a><a class="ghost" href="#quote">Free inspection →</a></div>
<div class="chips">{chips}</div></div>
{self.form(d, 'Home page')}
</div></section>
{self.marquee(d)}
<section class="sec" id="services"><div class="wrap">
<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:20px;margin-bottom:40px"><div class="head" style="margin:0"><span class="lbl">What we do</span><h2 class="h h2">Every disaster.<br>One crew.</h2></div><p class="muted" style="margin:0;max-width:400px;font-size:17px">From the first call to the final coat of paint — no hand-offs, no second contractor.</p></div>
<div class="bento">{self.tile('water', d, True)}{self.tile('fire', d)}{self.tile('mold', d)}{self.tile('storm', d)}{self.tile('bio', d)}
<div class="glass tile wide rebuild"><div style="display:flex;flex-direction:column;gap:12px;flex:1 1 280px"><span class="h" style="font-size:40px;color:var(--blue)">ER</span><h3 class="h" style="font-size:24px">Rebuild &amp; remodel</h3><span class="chip glass" style="align-self:flex-start;font-size:13px">Residential &amp; commercial</span></div>
<ul class="rlist">{''.join(f'<li><span style="color:var(--blue)">✓</span>{t}</li>' for t in ['Complete rebuild services', 'Kitchen remodels', 'Bathroom remodels', 'Whole-house remodels'])}</ul></div></div>
</div></section>
<section class="sec alt" id="why"><div class="wrap">
<div class="head"><span class="lbl">Why Elite</span><h2 class="h h2">Most companies dry it out and leave.</h2><p class="muted" style="margin:0;font-size:19px">Then you're on your own finding someone to rebuild. Not with us.</p></div>
<div class="cmp"><div class="glass" style="color:var(--mute)"><span class="lbl" style="color:#7C8799">Typical restoration company</span><div>✕ &nbsp;Cleans up, then leaves</div><div>✕ &nbsp;You find a separate contractor</div><div>✕ &nbsp;Two schedules, two invoices</div><div>✕ &nbsp;National call center</div></div>
<div class="glass win"><span class="lbl">Elite Reconstruction</span><div><b>✓ &nbsp;Emergency cleanup and full rebuild</b></div><div><b>✓ &nbsp;One crew, start to finish</b></div><div><b>✓ &nbsp;We work directly with your insurer</b></div><div><b>✓ &nbsp;Local — {ADDRESS['street']}, {ADDRESS['city']} TX</b></div></div></div>
<div class="grid" style="margin-top:44px"><div class="stat"><div class="h">24/7</div><div class="muted">Emergency response</div></div><div class="stat"><div class="h">24+</div><div class="muted">Years of experience</div></div><div class="stat"><div class="h">{len(AREAS)}</div><div class="muted">Towns served</div></div><div class="stat"><div class="h">1</div><div class="muted">Crew, start to finish</div></div></div>
</div></section>
<section class="sec" id="process"><div class="wrap"><div class="head"><span class="lbl">Insurance claims, handled</span><h2 class="h h2">You call once. We handle the rest.</h2></div>
{self.steps([('Call us 24/7', 'A crew is dispatched to stop the damage spreading.'), ('We document it', 'Photos, moisture readings and a detailed scope.'), ('We work your claim', 'We work with your insurance carrier and adjuster.'), ('We rebuild', 'Same crew, start to finish. Home again.')], '#6B9BFF')}</div></section>
{self.gallery_strip(d, 'Recent projects', limit=6)}
<div class="alt">{self.reviews('Rebuilding lives.')}</div>
<section class="sec"><div class="wrap"><div class="head"><span class="lbl">Service areas</span><h2 class="h h2">East Texas &amp; North Houston</h2></div><div class="areas">{areas}</div></div></section>
{self.faq(faq, 'Straight answers.')}
{self.cta('Damage gets worse by the hour.', 'Call now — day or night, we pick up.')}"""
        return self.page("", d, "Elite Reconstruction | 24/7 Water, Fire, Mold & Storm Restoration — Cleveland, TX",
                         "Local 24/7 water, fire, mold and storm damage restoration in Cleveland, Humble, Livingston & North Houston, TX. Cleanup and full rebuild — we work with your insurance.",
                         body, [self.business(), self.faqschema(faq)])

    def service(self, k, town=None):
        s = S[k]
        if town:
            return self.service_town(k, town)
        d = 1
        stats ="".join(f'<div><div class="h" style="font-size:30px">{a}</div><div class="muted" style="font-size:14px;margin-top:4px">{b}</div></div>' for a, b in [("24/7", "Emergency crews"), ("Insurance", "We work with your carrier"), ("24+", "Years experience"), ("Local", "Cleveland, TX based")])
        lst = "".join(f'<div><span style="color:{s["tint"]}">✓</span>{e(t)}</div>' for t in s["list"])
        others = "".join(f'<a href="{self.u(S[o]["path"], d)}">{e(S[o]["name"])}</a>' for o in ORDER if o != k)
        body = f"""<section class="gridbg" style="--tint:{s['lbl']}">
<div class="glow" aria-hidden="true" style="left:-240px;top:-300px;background:radial-gradient(circle,rgba({s['glow']},.38),transparent 62%)"></div>
<div class="wrap" style="position:relative;padding-top:20px">{self.crumb(d, [(s['name'], '')])}</div>
<div class="wrap hero" style="padding-top:40px">
<div><span class="lbl" style="display:inline-flex;gap:10px;align-items:center">{self.ic(k, 24, d)}{e(s['name'])} · Cleveland &amp; North Houston</span>
<h1 class="h h1" style="font-size:clamp(40px,5.6vw,66px)">{e(s['h1a'])}<br><span style="color:{s['tint']}">{e(s['h1b'])}</span></h1>
<p class="lead">{e(s['sub'])}</p>
<a class="btn" href="{TEL}" style="align-self:flex-start">Call 24/7 — {e(PHONE)}</a>
<div class="ticks">{''.join(f'<span>✓ {e(t)}</span>' for t in s['ticks'])}</div></div>
{self.form(d, s['name'] + ' page', k)}
</div></section>
<div class="alt" style="border-bottom:1px solid rgba(255,255,255,.06)"><div class="wrap grid" style="padding-top:30px;padding-bottom:30px">{stats}</div></div>
<section class="sec" style="--tint:{s['lbl']}"><div class="wrap split">
<div class="head" style="flex:1 1 420px;margin:0"><span class="lbl">{e(s['pl'])}</span><h2 class="h h2">{e(s['ph'])}</h2><p class="muted" style="margin:0;font-size:18px">{e(s['pp'])}</p></div>
<div class="glass list" style="flex:1 1 420px">{lst}</div>
</div></section>
<section class="sec alt" style="--tint:{s['lbl']}"><div class="wrap"><div class="head"><span class="lbl">How it works</span><h2 class="h h2">Damage to done.</h2></div>{self.steps(s['steps'], s['tint'])}</div></section>
{self.gallery_strip(d, 'Recent ' + s['name'].lower() + ' projects', svc=k) if k != 'bio' else ''}
{self.reviews("Neighbors we've helped")}
{self.faq(s['faq'], 'Quick answers')}
{self.town_links(k, d) if k in TOWN_SERVICES else ''}
<section class="sec" style="padding-bottom:0"><div class="wrap"><span class="lbl">Other services</span><div class="areas" style="margin-top:16px">{others}</div></div></section>
{self.cta(s['cta'], ' · '.join(AREAS[:6]))}"""
        return self.page(s["path"], d, s["title"], s["desc"], body, [self.business(), self.faqschema(s["faq"]), self.bcschema([(s["name"], s["path"])])])

    def town_links(self, k, depth, skip=None):
        s = S[k]
        links = "".join(f'<a href="{self.u(s["path"] + slug(a) + "/", depth)}">{e(s["name"])} in {a}</a>' for a in AREAS if a != skip)
        return f'<section class="sec" style="padding-bottom:0"><div class="wrap"><span class="lbl">{e(s["name"])} near you</span><div class="areas" style="margin-top:16px">{links}</div></div></section>'

    def service_town(self, k, town):
        """A landing page for one service in one town, e.g. /biohazard-cleanup/humble-tx/."""
        s, d = S[k], 2
        path = s["path"] + slug(town) + "/"
        lst = "".join(f'<div><span style="color:{s["tint"]}">✓</span>{e(t)}</div>' for t in s["list"])
        t = TOWN_INFO[town]
        faq = [(f"Do you offer {s['name'].lower()} in {town}, TX?", f"Yes. We serve homes and businesses throughout {town} and the rest of {t['county']}, 24 hours a day."),
               (f"How fast can you get to {town}?", f"We answer 24/7 and send a crew right away. {t['near']}")] + s["faq"]
        local = f"""<section class="sec"><div class="wrap" style="max-width:880px"><div class="head" style="margin:0"><span class="lbl">Local to {town}</span><h2 class="h h2">{e(s['name'])} for {town} homes</h2>
<p class="muted" style="margin:0;font-size:18px">{e(t['near'])} {e(t['risk'])} We reach homes and businesses across {town} by {e(t['roads'])}.</p>
<p class="muted" style="margin:0;font-size:18px">Elite Reconstruction is an IICRC Certified Firm with an IICRC Certified Master Restorer and over 24 years experience. We document every job with photos and moisture readings, work with your insurance carrier, and rebuild with the same crew.</p></div></div></section>"""
        body = f"""<section class="gridbg" style="--tint:{s['lbl']}">
<div class="glow" aria-hidden="true" style="left:-240px;top:-300px;background:radial-gradient(circle,rgba({s['glow']},.32),transparent 62%)"></div>
<div class="wrap" style="position:relative;padding-top:20px">{self.crumb(d, [(s['name'], s['path']), (town + ', TX', '')])}</div>
<div class="wrap hero" style="padding-top:40px">
<div><span class="lbl" style="display:inline-flex;gap:10px;align-items:center">{self.ic(k, 24, d)}{e(s['name'])} · {town}, TX</span>
<h1 class="h h1" style="font-size:clamp(38px,5.2vw,62px)">{e(s['name'])} in<br><span style="color:{s['tint']}">{town}, TX</span></h1>
<p class="lead">{e(s['sub'])} Our crew is based in {ADDRESS['city']} and responds to {town} day or night.</p>
<a class="btn" href="{TEL}" style="align-self:flex-start">Call 24/7 — {e(PHONE)}</a>
<div class="ticks">{''.join(f'<span>✓ {e(t)}</span>' for t in s['ticks'])}</div></div>
{self.form(d, s['name'] + ' — ' + town, k)}
</div></section>
<section class="sec" style="--tint:{s['lbl']}"><div class="wrap split">
<div class="head" style="flex:1 1 420px;margin:0"><span class="lbl">{e(s['pl'])}</span><h2 class="h h2">{e(s['ph'])}</h2><p class="muted" style="margin:0;font-size:18px">{e(s['pp'])}</p></div>
<div class="glass list" style="flex:1 1 420px">{lst}</div>
</div></section>
{local}
<section class="sec alt" style="--tint:{s['lbl']}"><div class="wrap"><div class="head"><span class="lbl">How it works</span><h2 class="h h2">What happens when you call</h2></div>{self.steps(s['steps'], s['tint'])}</div></section>
{self.faq(faq, town + ' questions')}
{self.town_links(k, d, skip=town)}
<section class="sec" style="padding-bottom:0"><div class="wrap"><span class="lbl">More in {town}</span><div class="areas" style="margin-top:16px"><a href="{self.u('service-areas/' + slug(town) + '/', d)}">All services in {town}</a><a href="{self.u(s['path'], d)}">About our {e(s['name'].lower())}</a></div></div></section>
{self.cta(s['cta'], f'Serving {town} and nearby towns, 24 hours a day.')}"""
        tnames = {"water": "Water Damage Restoration", "mold": "Mold Remediation", "bio": "Biohazard Cleanup"}
        title = f"{tnames.get(k, s['name'])} in {town}, TX | 24/7 | Elite Reconstruction"
        descs = {"bio": f"24/7 biohazard cleanup in {town}, TX: trauma, unattended death, blood and bodily fluids, sewage and hoarding. Local, discreet crew from {ADDRESS['city']}, TX.",
                 "water": f"24/7 water damage restoration in {town}, TX. Extraction, drying and full rebuild by an IICRC Certified Firm. We work with your insurance carrier.",
                 "mold": f"Mold inspection and remediation in {town}, TX. We find the moisture source, remove mold safely and rebuild. IICRC Certified Firm, 24/7."}
        desc = descs.get(k, s["desc"])
        return self.page(path, d, title, desc, body, [self.business(), self.faqschema(faq), self.bcschema([(s["name"], s["path"]), (town + ", TX", path)])])

    def areas_index(self):
        d = 1
        tiles = "".join(f'<a href="{self.u("service-areas/" + slug(a) + "/", d)}" class="glass tile" style="padding:28px;display:flex;justify-content:space-between;align-items:center;gap:12px"><span class="h" style="font-size:22px">{a}</span><span style="color:var(--blue);font-weight:700">→</span></a>' for a in AREAS)
        body = f"""<section class="gridbg"><div class="glow" aria-hidden="true" style="right:-220px;top:-300px;background:radial-gradient(circle,rgba(20,87,224,.42),transparent 62%)"></div>
<div class="wrap hero" style="padding-top:20px">
<div>{self.crumb(d, [('Service areas', '')])}
<h1 class="h h1" style="margin-top:20px;font-size:clamp(40px,5.6vw,66px)">Where we work</h1>
<p class="lead">Based in Cleveland, TX and serving homeowners across East Texas and North Houston, 24/7.</p>
<a class="btn" href="{TEL}" style="align-self:flex-start">Call 24/7 — {e(PHONE)}</a></div>
{self.form(d, 'Service areas page')}
</div></section>
<section class="sec"><div class="wrap grid">{tiles}</div></section>
{self.cta('Not sure if we cover you?', 'Call — if you are near Cleveland or North Houston, we probably do.')}"""
        return self.page("service-areas/", d, "Service Areas | Elite Reconstruction — Cleveland, Humble, Livingston & North Houston",
                         "Elite Reconstruction serves Cleveland, Livingston, Onalaska, Shepherd, Coldspring, Splendora, New Caney, Porter, Humble and North Houston, TX — 24/7.",
                         body, [self.business(), self.bcschema([("Service areas", "service-areas/")])])

    def area(self, name):
        d, path = 2, "service-areas/" + slug(name) + "/"
        faq = [(f"Do you offer emergency service in {name}?", f"Yes — we answer 24/7 and send a crew to {name} day or night."),
               ("Do you work with my insurance?", "Yes. We document the damage and work directly with your adjuster."),
               (f"What areas near {name} do you serve?", ", ".join(a for a in AREAS if a != name) + ".")]
        tiles = "".join(self.tile(k, d, town=name) for k in ORDER)
        near = "".join(f'<a href="{self.u("service-areas/" + slug(a) + "/", d)}">{a}</a>' for a in AREAS if a != name)
        body = f"""<section class="gridbg">
<div class="glow" aria-hidden="true" style="right:-220px;top:-300px;background:radial-gradient(circle,rgba(20,87,224,.42),transparent 62%)"></div>
<div class="wrap" style="position:relative;padding-top:20px;padding-bottom:96px;display:flex;flex-direction:column;gap:24px">
{self.crumb(d, [('Service areas', 'service-areas/'), (name + ', TX', '')])}
<span class="lbl" style="margin-top:28px">— Local to {name}, Texas —</span>
<h1 class="h h1" style="font-size:clamp(38px,5.4vw,64px);max-width:980px">Water, fire &amp; mold restoration in <span style="color:var(--blue)">{name}, TX</span></h1>
<p class="lead" style="max-width:760px">When disaster hits a {name} home, Elite Reconstruction is on the way 24/7 — from emergency cleanup to the final rebuild. We work directly with your insurance company, one local crew start to finish.</p>
<div style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn" href="{TEL}">Call 24/7 — {e(PHONE)}</a><a class="ghost" href="#quote">Free inspection →</a></div>
</div></section>
<section class="sec"><div class="wrap"><div class="head"><span class="lbl">Services in {name}</span><h2 class="h h2">What we fix</h2></div><div class="grid">{tiles}</div></div></section>
<section class="sec alt"><div class="wrap split" style="align-items:center">
<div class="head" style="flex:1 1 440px;margin:0"><span class="lbl">Your neighbors, not a franchise</span><h2 class="h h2">Why {name} calls Elite</h2>
<p class="muted" style="margin:0;font-size:18px">{e(TOWN_INFO[name]['near'])} {e(TOWN_INFO[name]['risk'])}</p>
<p class="muted" style="margin:0;font-size:18px">Our shop is at {ADDRESS['street']} in {ADDRESS['city']}. We respond to homes across {name} and {TOWN_INFO[name]['county']} day or night, work with your insurance carrier, and rebuild with the same crew that did the cleanup. We are an IICRC Certified Firm with over 24 years experience.</p>
<div style="display:flex;flex-direction:column;gap:10px;font-weight:600"><div><span style="color:var(--blue)">✓</span> 24/7 emergency response to {name}</div><div><span style="color:var(--blue)">✓</span> We work with your insurance carrier</div><div><span style="color:var(--blue)">✓</span> IICRC Certified Firm and Master Restorer</div><div><span style="color:var(--blue)">✓</span> Cleanup and rebuild, one crew</div></div></div>
{self.form(d, name + ' page')}
</div></section>
{self.faq(faq, name + ' FAQ')}
<section class="sec" style="padding-bottom:0"><div class="wrap"><span class="lbl">Also serving</span><div class="areas" style="margin-top:16px">{near}</div></div></section>
{self.cta(f"Damage in {name}? We're close by.", 'Call now — 24 hours a day, 7 days a week.')}"""
        return self.page(path, d, f"Water, Fire & Mold Restoration in {name}, TX | Elite Reconstruction",
                         f"24/7 water damage, fire, mold and storm restoration in {name}, TX. Local crew from Cleveland, TX — cleanup and full rebuild, insurance handled.",
                         body, [self.business(), self.faqschema(faq), self.bcschema([("Service areas", "service-areas/"), (name + ", TX", path)])])

    def thanks(self):
        d = 1
        body = f"""<section class="gridbg"><div class="glow" aria-hidden="true" style="right:-220px;top:-300px;background:radial-gradient(circle,rgba(20,87,224,.42),transparent 62%)"></div>
<div class="wrap" style="position:relative;padding-top:80px;padding-bottom:120px;display:flex;flex-direction:column;gap:24px;max-width:820px">
<span class="lbl" style="color:#4ADE80">Request received</span>
<h1 class="h h1" style="font-size:clamp(40px,5.6vw,64px)">Thank you. We're on it.</h1>
<p class="lead">Our team will call you back shortly. If water is still coming in, there's fire or smoke, or it's an emergency, call us right now — we answer 24/7.</p>
<div style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn" href="{TEL}">Call 24/7 — {e(PHONE)}</a><a class="ghost" href="{self.u('', d)}">Back to home</a></div>
</div></section>"""
        return self.page("thank-you/", d, "Thank You | Elite Reconstruction", "We received your request.", body, noindex=True)

    def notfound(self):
        body = f"""<section class="gridbg"><div class="wrap" style="padding-top:80px;padding-bottom:120px;display:flex;flex-direction:column;gap:24px">
<h1 class="h h1">Page not found</h1><p class="lead">That page doesn't exist — but we can still help.</p>
<div style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn" href="{TEL}">Call 24/7 — {e(PHONE)}</a><a class="ghost" href="/">Go to home</a></div></div></section>"""
        return self.page("404", 0, "Page Not Found | Elite Reconstruction", "Page not found.", body, noindex=True)

    # ---------- gallery ----------
    def gitem(self, it, depth):
        svc = S.get(it["svc"]) or GAL_EXTRA.get(it["svc"], {"name": it["svc"].title(), "lbl": "#8FB2FF"})
        meta = f'<figcaption class="gcap"><b>{e(it["title"])}</b><span>{e(it["town"])}, TX · <span style="color:{svc["lbl"]}">{e(svc["name"])}</span></span></figcaption>'
        if it.get("placeholder"):
            meta = f'<figcaption class="gcap"><b><span style="color:#FBBF24">Placeholder</span> · {e(it["title"])}</b><span>Replace with a real job photo</span></figcaption>'
            return f"""<figure class="glass gitem" data-svc="{it['svc']}"><div class="ba"><div class="phimg after">After photo</div><div class="phimg before">Before photo</div><span class="ba-tag l">Before</span><span class="ba-tag r">After</span><span class="ba-line" aria-hidden="true"></span><input type="range" min="0" max="100" value="50" aria-label="Before and after slider: {e(it['title'])}"></div>{meta}</figure>"""
        src = lambda k: self.u("assets/gallery/" + it["out"][k], depth)
        if all(k in it["out"] for k in ("before", "during", "after")):
            t = e(it["title"])
            imgs = "".join(f'<img class="st{" on" if k == "before" else ""}" data-stage="{k}" src="{src(k)}" alt="{k.title()}: {t}" loading="lazy">' for k in ("before", "during", "after"))
            btns = "".join(f'<button type="button" data-stage="{k}" aria-pressed="{"true" if k == "before" else "false"}">{k.title()}</button>' for k in ("before", "during", "after"))
            return f"""<figure class="glass gitem" data-svc="{it['svc']}"><div class="stages">{imgs}<div class="stage-btns" role="group" aria-label="Job stages: {t}">{btns}</div></div>{meta}</figure>"""
        if "before" in it["out"] and "after" in it["out"]:
            return f"""<figure class="glass gitem" data-svc="{it['svc']}"><div class="ba"><img src="{src('after')}" alt="After: {e(it['title'])}" loading="lazy"><img class="before" src="{src('before')}" alt="Before: {e(it['title'])}" loading="lazy"><span class="ba-tag l">Before</span><span class="ba-tag r">After</span><span class="ba-line" aria-hidden="true"></span><input type="range" min="0" max="100" value="50" aria-label="Before and after slider: {e(it['title'])}"></div>{meta}</figure>"""
        k = next(iter(it["out"]))
        return f"""<figure class="glass gitem" data-svc="{it['svc']}"><button class="gsingle" type="button" data-full="{src(k)}" data-cap="{e(it['title'])} — {e(it['town'])}, TX" aria-label="Enlarge photo: {e(it['title'])}"><img src="{src(k)}" alt="{e(it['title'])}" loading="lazy"></button>{meta}</figure>"""

    def gallery_grid(self, depth, svc=None, limit=None):
        items = [it for it in self.gal if svc is None or it["svc"] == svc]
        if limit and svc is None:
            items = [it for it in items if it["svc"] != "bio"]   # keep biohazard off the home page
        if limit:
            items = items[:limit]
        return f'<div class="gal">{"".join(self.gitem(it, depth) for it in items)}</div>' if items else ""

    def gallery_strip(self, depth, title, svc=None, limit=3, alt=False):
        grid = self.gallery_grid(depth, svc, limit)
        if not grid:
            return ""
        link = self.u("gallery/", depth) + (f"#{svc}" if svc else "")
        return f"""<section class="sec{' alt' if alt else ''}"><div class="wrap">
<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:16px;margin-bottom:36px"><div class="head" style="margin:0"><span class="lbl">Our work</span><h2 class="h h2">{e(title)}</h2></div><a class="ghost" href="{link}">See the full gallery →</a></div>
{grid}</div></section>"""

    def gallery_page(self):
        d = 1
        svcs = [k for k in ORDER + list(GAL_EXTRA) if any(it["svc"] == k for it in self.gal)]
        chips = '<button type="button" data-filter="all" aria-pressed="true">All work</button>' + "".join(f'<button type="button" data-filter="{k}" aria-pressed="false">{e((S.get(k) or GAL_EXTRA[k])["name"])}</button>' for k in svcs)
        body = f"""<section class="gridbg"><div class="glow" aria-hidden="true" style="right:-220px;top:-300px;background:radial-gradient(circle,rgba(20,87,224,.42),transparent 62%)"></div>
<div class="wrap" style="position:relative;padding-top:20px;padding-bottom:72px;display:flex;flex-direction:column;gap:22px">
{self.crumb(d, [('Our work', '')])}
<span class="lbl" style="margin-top:24px">— Before | After —</span>
<h1 class="h h1" style="font-size:clamp(40px,5.6vw,66px)">Our work speaks<br><span style="color:var(--blue)">for itself.</span></h1>
<p class="lead">Real homes across Cleveland, Humble, Livingston and North Houston. Drag the slider on any photo to see the before and after.</p>
</div></section>
<section class="sec" style="padding-top:48px"><div class="wrap">
<div class="filters" role="group" aria-label="Filter by service">{chips}</div>
{self.gallery_grid(d)}
<p class="muted gempty" hidden>No photos in this category yet.</p>
</div></section>
{self.cta('Want results like these?', 'Call now — free inspection, 24/7.')}
<dialog class="lb" id="lb"><div class="lbbar"><span id="lbcap"></span><button class="ghost" type="button" id="lbclose" style="min-height:44px">Close</button></div><img id="lbimg" alt=""></dialog>"""
        return self.page("gallery/", d, "Our Work — Before & After Gallery | Elite Reconstruction",
                         "Before and after photos of water, fire, mold and storm damage restoration by Elite Reconstruction in Cleveland, Humble, Livingston and North Houston, TX.",
                         body, [self.business(), self.bcschema([("Our work", "gallery/")])])

    # ---------- blog ----------
    def blog_index(self):
        d = 1
        cards = []
        for p in self.posts:
            img = f'<img src="{self.u("assets/blog/" + p["image"], d)}" alt="{e(p["image_alt"])}" loading="lazy" style="width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:16px">' if p.get("image") else ""
            cards.append(f"""<a href="{self.u("blog/" + p["slug"] + "/", d)}" class="glass tile post-card" style="padding:22px;display:flex;flex-direction:column;gap:14px;text-decoration:none">{img}<time class="muted" datetime="{p["date"]}" style="font-size:14px">{p["date_h"]}</time><h2 class="h" style="font-size:24px;margin:0">{e(p["title"])}</h2><p class="muted" style="margin:0">{e(p["description"])}</p><span style="font-weight:700;color:var(--blue)">Read the article →</span></a>""")
        body = f"""<section class="gridbg"><div class="glow" aria-hidden="true" style="right:-220px;top:-300px;background:radial-gradient(circle,rgba(20,87,224,.42),transparent 62%)"></div>
<div class="wrap" style="position:relative;padding-top:20px;padding-bottom:56px;display:flex;flex-direction:column;gap:22px">
{self.crumb(d, [('Blog', '')])}
<span class="lbl" style="margin-top:24px">— Homeowner tips —</span>
<h1 class="h h1" style="font-size:clamp(40px,5.6vw,66px)">The Elite Reconstruction blog</h1>
<p class="lead">Plain, practical advice on water, fire, mold and storm damage, insurance claims and rebuilding, from our crew in {ADDRESS['city']}, TX.</p>
</div></section>
<section class="sec" style="padding-top:40px"><div class="wrap grid blog-grid">{''.join(cards) or '<p class="muted">Articles coming soon.</p>'}</div></section>
<section class="sec alt"><div class="wrap split" style="align-items:center"><div class="head" style="flex:1 1 420px;margin:0"><span class="lbl">Need help now?</span><h2 class="h h2">Damage at your place?</h2><p class="muted" style="margin:0;font-size:18px">Call {e(PHONE)} any time, or request a free inspection.</p></div>{self.form(d, 'Blog index')}</div></section>
{self.cta('Damage gets worse by the hour.', 'Call now — day or night, we pick up.')}"""
        schema = {"@context": "https://schema.org", "@type": "Blog", "name": "Elite Reconstruction blog", "url": DOMAIN + "/blog/",
                  "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": DOMAIN + "/blog/" + p["slug"] + "/", "datePublished": p["date"]} for p in self.posts]}
        return self.page("blog/", d, "Homeowner Blog | Water, Fire, Mold & Storm Tips | Elite Reconstruction",
                         "Practical advice from Elite Reconstruction in Cleveland, TX on water, fire, mold and storm damage, insurance claims and rebuilding.",
                         body, [self.business(), schema, self.bcschema([("Blog", "blog/")])])

    def blog_post(self, p):
        d = 2
        path = "blog/" + p["slug"] + "/"
        k = p.get("service")
        img = ""
        if p.get("image"):
            cap = f'<figcaption class="muted" style="font-size:14px;margin-top:10px">{e(p["image_caption"])}</figcaption>' if p.get("image_caption") else ""
            img = f'<figure style="margin:0 0 32px"><img src="{self.u("assets/blog/" + p["image"], d)}" alt="{e(p["image_alt"])}" width="1600" height="900" style="width:100%;height:auto;border-radius:20px">{cap}</figure>'
        more = "".join(f'<a href="{self.u("blog/" + o["slug"] + "/", d)}">{e(o["title"])}</a>' for o in self.posts if o["slug"] != p["slug"])[:4000]
        body = f"""<section class="gridbg"><div class="glow" aria-hidden="true" style="left:-240px;top:-300px;background:radial-gradient(circle,rgba({S[k]['glow'] if k in S else '20,87,224'},.32),transparent 62%)"></div>
<div class="wrap" style="position:relative;padding-top:20px;padding-bottom:40px;display:flex;flex-direction:column;gap:20px;max-width:880px">
{self.crumb(d, [('Blog', 'blog/'), (p['title'], '')])}
<span class="lbl" style="margin-top:24px">{e(S[k]['name']) if k in S else 'Homeowner tips'} · <time datetime="{p['date']}">{p['date_h']}</time></span>
<h1 class="h h1" style="font-size:clamp(34px,4.6vw,56px)">{e(p['title'])}</h1>
<p class="lead" style="max-width:none">{e(p['description'])}</p>
<div style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn" href="{TEL}">Call 24/7 — {e(PHONE)}</a><a class="ghost" href="#quote">Free inspection →</a></div>
</div></section>
<section class="sec" style="padding-top:24px"><div class="wrap" style="max-width:880px"><article class="prose">{img}{p['body']}<p class="muted" style="font-size:14px">By the Elite Reconstruction team · IICRC Certified Firm · Cleveland, TX</p></article></div></section>
{self.faq(p['faq'], 'Common questions') if p['faq'] else ''}
<section class="sec"><div class="wrap split" style="align-items:center"><div class="head" style="flex:1 1 420px;margin:0"><span class="lbl">Free inspection</span><h2 class="h h2">Want a professional to take a look?</h2><p class="muted" style="margin:0;font-size:18px">We answer 24/7, work with your insurance carrier, and handle cleanup and the rebuild with one crew.</p>{f'<a class="ghost" href="{self.u(S[k]["path"], d)}" style="align-self:flex-start">About our {e(S[k]["name"].lower())} service →</a>' if k in S else ''}</div>{self.form(d, 'Blog: ' + p['title'], k)}</div></section>
{f'<section class="sec" style="padding-top:0;padding-bottom:0"><div class="wrap"><span class="lbl">More articles</span><div class="areas" style="margin-top:16px">{more}</div></div></section>' if more else ''}
{self.cta(S[k]['cta'] if k in S else 'Damage gets worse by the hour.', 'Call now — day or night, we pick up.')}"""
        img_url = DOMAIN + "/assets/blog/" + p["image"] if p.get("image") else DOMAIN + "/assets/og-image.jpg"
        art = {"@context": "https://schema.org", "@type": "Article", "headline": p["title"], "description": p["description"],
               "datePublished": p["date"], "dateModified": p.get("updated", p["date"]), "image": [img_url],
               "mainEntityOfPage": DOMAIN + "/" + path,
               "author": {"@type": "Organization", "name": "Elite Reconstruction LLC", "url": DOMAIN + "/"},
               "publisher": {"@type": "Organization", "name": "Elite Reconstruction LLC", "logo": {"@type": "ImageObject", "url": DOMAIN + "/assets/logo-full-dark.png"}}}
        schema = [art, self.bcschema([("Blog", "blog/"), (p["title"], path)])] + ([self.faqschema(p["faq"])] if p["faq"] else [])
        return self.page(path, d, p.get("seo_title") or p["title"] + " | Elite Reconstruction", p["description"], body, schema, og_type="article", og_image=img_url)

    def build(self, out):
        if os.path.exists(out):
            shutil.rmtree(out)
        shutil.copytree(os.path.join(HERE, "src", "assets"), os.path.join(out, "assets"))
        self.gal = load_gallery(os.path.join(out, "assets", "gallery"))
        self.posts = load_posts(os.path.join(out, "assets", "blog"))
        pages = {"": self.home(), "service-areas/": self.areas_index(), "gallery/": self.gallery_page(), "thank-you/": self.thanks(), "blog/": self.blog_index()}
        for p in self.posts:
            pages["blog/" + p["slug"] + "/"] = self.blog_post(p)
        for k in ORDER:
            pages[S[k]["path"]] = self.service(k)
        for a in AREAS:
            pages["service-areas/" + slug(a) + "/"] = self.area(a)
            for k in TOWN_SERVICES:
                pages[S[k]["path"] + slug(a) + "/"] = self.service(k, a)
        for p, content in pages.items():
            os.makedirs(os.path.join(out, p), exist_ok=True)
            open(os.path.join(out, p, "index.html"), "w").write(content)
        if not self.preview:
            open(os.path.join(out, "404.html"), "w").write(self.notfound())
            urls = [p for p in pages if p != "thank-you/"]
            today = date.today().isoformat()
            post_dates = {"blog/" + p["slug"] + "/": p.get("updated", p["date"]) for p in self.posts}
            sm = "".join(f"<url><loc>{DOMAIN}/{p}</loc><lastmod>{post_dates.get(p, today)}</lastmod></url>" for p in urls)
            open(os.path.join(out, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
            open(os.path.join(out, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
            open(os.path.join(out, INDEXNOW_KEY + ".txt"), "w").write(INDEXNOW_KEY)
        return len(pages)


HERE = os.path.dirname(os.path.abspath(__file__))

# Shown only until real photos are added to src/gallery/
PLACEHOLDERS = [("water", "Humble", "Kitchen water damage rebuild"), ("fire", "Cleveland", "Living room fire restoration"),
                ("mold", "Livingston", "Bathroom mold remediation"), ("storm", "Porter", "Roof replacement after hail"),
                ("water", "New Caney", "Flooded bedroom rebuild"), ("fire", "Splendora", "Smoke damage cleanup"),
                ("mold", "Shepherd", "Attic mold removal"), ("storm", "Humble", "Wind damage repair"),
                ("water", "Cleveland", "Burst pipe repair")]


# Gallery-only categories (no service page of their own)
GAL_EXTRA = {"remodel": {"name": "Rebuild & Remodel", "lbl": "#C9D3E6"}}


# Real Google reviews (copied from the Google Business Profile, Dec 31 2026).
# To refresh: update these lines and the rating/count below.
GOOGLE_RATING = "5.0"
GOOGLE_REVIEW_COUNT = 9
GOOGLE_REVIEWS_URL = "https://www.google.com/maps?cid=9530552048764818520"
REVIEWS = [
    ("Cameron I.", "We used them for a roof repair, as well as a water restoration. Both times they were at our house within the hour and helped get everything started. Super easy to work with and very honest and trust worthy. We would highly recommend."),
    ("Joe L.", "Choosing Elite Reconstruction was a great choice and a great experience. They gave me a quick quote at a reasonable price. They showed up on time, the day we scheduled, and ready to work. The people that showed up were very respectful to my wife, afterwards they sent me a quick email highlighting the work they done and thanking me for my business."),
    ("Brandy B.", "I needed a quote for a roof repair and Elite Construction caught things that the inspector didn\u2019t even catch! I highly recommend them. They are courteous, professional and honest."),
    ("Michelle B.", "Matt and his associate promptly came out and assisted with our needs. They were both friendly and professional. Highly recommend them!!"),
    ("Carol S.", "Can't say enough good things about this company! They were professional and quality workers. I would definitely use them again and refer them to anyone!!! Honest and trustworthy!"),
    ("Morgan W.", "Phenomenal customer service, was pleased to have someone come out and work for me who felt like cared and took care of every concern or thing I needed. Highly satisfied!!"),
]


def load_gallery(out_dir):
    """Reads photos from src/gallery/. File name format:
         service__town__short-title__before.jpg   and   ...__after.jpg   (a before/after pair, shown as a slider)
         add ...__during.jpg too for a 3-stage job (Before / During / After buttons)
         service__town__short-title.jpg                                  (a single photo)
       service is one of: water, fire, mold, storm, bio, remodel.  Example: water__humble__kitchen-rebuild__before.jpg
       Photos are resized for the web automatically."""
    src = os.path.join(HERE, "src", "gallery")
    files = sorted(f for f in os.listdir(src) if os.path.splitext(f)[1].lower() in (".jpg", ".jpeg", ".png", ".webp")) if os.path.isdir(src) else []
    items = {}
    for f in files:
        parts = os.path.splitext(f)[0].split("__")
        if len(parts) < 3:
            print(f"Skipping gallery photo with unexpected name: {f}", file=sys.stderr)
            continue
        svc, town, title = parts[0].lower(), parts[1], parts[2]
        kind = parts[3].lower() if len(parts) > 3 else "photo"
        it = items.setdefault((svc, town, title), {"svc": svc, "town": town.replace("-", " ").title(), "title": title.replace("-", " ").capitalize(), "files": {}, "out": {}})
        it["files"][kind] = f
    if not items:
        return [{"svc": s, "town": t, "title": ti, "placeholder": True} for s, t, ti in PLACEHOLDERS]
    from PIL import Image, ImageOps
    os.makedirs(out_dir, exist_ok=True)
    for it in items.values():
        for kind, f in it["files"].items():
            name = os.path.splitext(f)[0] + ".jpg"
            im = ImageOps.exif_transpose(Image.open(os.path.join(src, f))).convert("RGB")
            im.thumbnail((1600, 1600))
            im.save(os.path.join(out_dir, name), quality=82, optimize=True, progressive=True)
            it["out"][kind] = name
    return list(items.values())


def load_posts(out_dir):
    """Reads blog posts from src/blog/. One file per post, named YYYY-MM-DD-slug.html:
         key: value lines (title, seo_title, description, date, image, image_alt, image_caption, service, faq)
         a line with only ---
         the article body in HTML (use <h2> subheads; the page adds the H1).
       faq is a JSON list of [question, answer] pairs. image is a file in src/blog/images/.
       Posts are listed newest first."""
    src = os.path.join(HERE, "src", "blog")
    if not os.path.isdir(src):
        return []
    posts = []
    for f in sorted(os.listdir(src)):
        if not f.endswith(".html"):
            continue
        head, body = open(os.path.join(src, f), encoding="utf-8").read().split("\n---\n", 1)
        meta = {}
        for line in head.splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                meta[key.strip()] = val.strip()
        meta["faq"] = [tuple(x) for x in json.loads(meta.get("faq", "[]"))]
        meta["slug"] = f[11:-5]
        meta["body"] = body.strip()
        y, m, dd = (int(x) for x in meta["date"].split("-"))
        meta["date_h"] = date(y, m, dd).strftime("%B %-d, %Y")
        if meta.get("image"):
            from PIL import Image, ImageOps
            os.makedirs(out_dir, exist_ok=True)
            im = ImageOps.exif_transpose(Image.open(os.path.join(src, "images", meta["image"]))).convert("RGB")
            im.thumbnail((1600, 1600))
            meta["image"] = os.path.splitext(meta["image"])[0] + ".jpg"
            im.save(os.path.join(out_dir, meta["image"]), quality=82, optimize=True, progressive=True)
        posts.append(meta)
    return sorted(posts, key=lambda p: p["date"], reverse=True)


if __name__ == "__main__":
    n = Site(False).build(os.path.join(HERE, "dist"))
    Site(True).build(os.path.join(HERE, "preview"))
    print(f"Built {n} pages into dist/ and preview/")
    if not PHONE_SET:
        print("NOTE: PHONE is still a placeholder — set it in SETTINGS before going live.", file=sys.stderr)
