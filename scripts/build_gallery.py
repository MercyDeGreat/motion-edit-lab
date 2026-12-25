#!/usr/bin/env python3
"""Build the offline technique gallery.

Reads library/techniques.json and writes a single self-contained
gallery/index.html (inline CSS, JS, and data) that works when opened
directly from disk or when served by scripts/review_studio.py.

Usage:
    python3 scripts/build_gallery.py
    python3 scripts/build_gallery.py --library path/to/techniques.json --out path/to/index.html
    python3 scripts/build_gallery.py --check      # validate the library only
"""
from __future__ import annotations

import argparse
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_LIBRARY = os.path.join(REPO, "library", "techniques.json")
DEFAULT_OUT = os.path.join(REPO, "gallery", "index.html")

EM_DASH = "\u2014"
BANNED = ("godsm" + "ercy", "open" + "sea", "cry" + "pto", "/work" + "space/")

REQUIRED = ("id", "name", "category", "cluster", "description", "why_it_works",
            "timing_pacing", "use_when", "avoid_when", "preview", "examples", "prompt")


def validate(lib: dict) -> list:
    problems = []
    fams = lib.get("families")
    if not isinstance(fams, list):
        return ["library has no 'families' list"]
    if lib.get("family_count") not in (None, len(fams)):
        problems.append("family_count does not match the number of families")
    ids = set()
    for i, f in enumerate(fams):
        for k in REQUIRED:
            if k not in f:
                problems.append("family %d (%s) is missing '%s'" % (i, f.get("id"), k))
        if f.get("id") in ids:
            problems.append("duplicate id %s" % f.get("id"))
        ids.add(f.get("id"))
        for e in f.get("examples", []):
            if not str(e.get("url", "")).startswith("http"):
                problems.append("%s has a non-public example link" % f.get("id"))
    raw = json.dumps(lib, ensure_ascii=False)
    if EM_DASH in raw:
        problems.append("library contains em dashes")
    low = raw.lower()
    for b in BANNED:
        if b in low:
            problems.append("library contains a banned term (%s)" % b)
    return problems

CSS = r"""
:root{--bg:#f6f3ec;--panel:#fffdf8;--ink:#1d1b18;--muted:#6b665d;--line:#ddd6c8;--accent:#b4442a;--stage:#ebe6db;--stage-ink:#23201c;--chip:#efe9dd;--shadow:0 1px 2px rgba(30,25,15,.06),0 8px 24px rgba(30,25,15,.05)}
[data-theme=dark]{--bg:#151412;--panel:#1d1c19;--ink:#ece7dc;--muted:#a39d91;--line:#33302b;--accent:#e0775a;--stage:#24221e;--stage-ink:#ece7dc;--chip:#2a2824;--shadow:0 1px 2px rgba(0,0,0,.4)}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "Inter","Helvetica Neue",Arial,sans-serif}
a{color:var(--accent)}
header.top{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line)}
.wrap{max-width:1280px;margin:0 auto;padding:0 24px}
.bar{display:flex;align-items:center;gap:16px;padding:16px 0;flex-wrap:wrap}
.brand{font-family:"Iowan Old Style","Palatino Linotype",Georgia,serif;font-size:24px;letter-spacing:-.01em;margin:0}
.brand small{font:500 12px/1 "Inter",Arial,sans-serif;color:var(--muted);letter-spacing:.08em;text-transform:uppercase;display:block;margin-bottom:4px}
.badge{border:1px solid var(--line);background:var(--chip);border-radius:999px;padding:4px 12px;font-size:13px;font-weight:600;white-space:nowrap}
.search{flex:1;min-width:220px}
.search input{width:100%;padding:10px 14px;border:1px solid var(--line);border-radius:10px;background:var(--panel);color:var(--ink);font-size:15px}
.search input:focus{outline:2px solid var(--accent);outline-offset:1px}
.btn{border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:8px;padding:8px 12px;font:inherit;font-size:13px;cursor:pointer;text-decoration:none}
.btn:hover{border-color:var(--muted)}
.btn[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.pills{display:flex;gap:8px;flex-wrap:wrap;padding:0 0 14px}
.pill{border:1px solid var(--line);background:transparent;color:var(--ink);border-radius:999px;padding:5px 12px;font:inherit;font-size:13px;cursor:pointer}
.pill[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.pill span{opacity:.6;margin-left:4px}
main{padding:24px 0 64px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:20px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:var(--shadow);display:flex;flex-direction:column}
.stage{position:relative;aspect-ratio:16/9;background:var(--stage);color:var(--stage-ink);overflow:hidden;container-type:inline-size;border-bottom:1px solid var(--line)}
.stage .lbl{position:absolute;left:10px;bottom:8px;font:600 10px/1 ui-monospace,Menlo,monospace;letter-spacing:.08em;text-transform:uppercase;opacity:.55;z-index:3}
.stage .replay{position:absolute;right:8px;top:8px;z-index:3;border:1px solid rgba(128,120,105,.5);background:var(--panel);color:var(--ink);border-radius:6px;font-size:11px;padding:3px 7px;cursor:pointer;opacity:0;transition:opacity .2s}
.stage:hover .replay,.stage .replay:focus{opacity:1}
body.paused .stage *,body.paused .stage *::before,body.paused .stage *::after{animation-play-state:paused!important}
.stage.replay *,.stage.replay *::before,.stage.replay *::after{animation:none!important}
.body{padding:14px 16px 16px;display:flex;flex-direction:column;gap:8px;flex:1}
.kicker{font:600 11px/1 ui-monospace,Menlo,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.card h2{font-family:"Iowan Old Style",Georgia,serif;font-weight:600;font-size:19px;line-height:1.25;margin:0}
.card p{margin:0}
.card .why{color:var(--muted);font-size:14px}
details{border-top:1px solid var(--line);margin-top:auto;padding-top:8px}
summary{cursor:pointer;font-size:13px;font-weight:600;color:var(--accent);list-style:none}
summary::-webkit-details-marker{display:none}
summary::before{content:"+ "}
details[open] summary::before{content:"- "}
dl{margin:10px 0 0;font-size:13.5px}
dt{font-weight:600;margin-top:8px}
dd{margin:2px 0 0;color:var(--muted)}
dd ul{margin:2px 0 0;padding-left:18px}
.prompt{position:relative;margin-top:10px;background:var(--chip);border:1px solid var(--line);border-radius:8px;padding:10px 64px 10px 10px;font:12.5px/1.45 ui-monospace,Menlo,monospace;white-space:pre-wrap}
.prompt button{position:absolute;right:6px;top:6px}
.empty{padding:48px;text-align:center;color:var(--muted)}
footer{border-top:1px solid var(--line);padding:20px 0;color:var(--muted);font-size:13px}
.pv{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-weight:700;overflow:hidden}
.pv .t{font-family:"Iowan Old Style",Georgia,serif;font-size:11cqw;line-height:1;letter-spacing:-.02em}
.pv .sans{font-family:"Inter",Arial,sans-serif;font-weight:800}
.ac{color:var(--accent)}
.soft{background:color-mix(in srgb,var(--stage-ink) 14%,transparent)}
.line{border:1.5px solid var(--stage-ink)}
"""

PREVIEWS = r"""
.ws span{position:absolute;animation:ws 3s steps(1,end) infinite}
.ws .w2{animation-delay:-2s}.ws .w3{animation-delay:-1s}
@keyframes ws{0%{opacity:1;transform:scale(1.25)}6%{transform:scale(1)}33%{opacity:1}33.01%,100%{opacity:0}}
.wsw .slot{display:inline-grid;margin:0 .25em;overflow:hidden;height:1.2em;border-bottom:3px solid var(--accent)}
.wsw .slot b{grid-area:1/1;font-family:Georgia,serif;font-size:8cqw;color:var(--accent);white-space:nowrap;animation:wsw 4.2s cubic-bezier(.2,.8,.2,1) infinite}
.wsw .slot b:nth-child(2){animation-delay:-2.8s}.wsw .slot b:nth-child(3){animation-delay:-1.4s}
@keyframes wsw{0%{transform:translateY(110%);opacity:0}6%,28%{transform:none;opacity:1}34%,100%{transform:translateY(-110%);opacity:0}}
.mm i{position:absolute;background:var(--accent)}
.mm .o{width:18cqw;height:18cqw;border-radius:50%;animation:mm1 4.5s ease-in-out infinite}
.mm .sq{width:18cqw;height:18cqw;border-radius:18%;background:var(--stage-ink);animation:mm2 4.5s ease-in-out infinite}
.mm .card{width:44cqw;height:26cqw;border-radius:6%;background:var(--stage-ink);animation:mm3 4.5s ease-in-out infinite}
@keyframes mm1{0%,25%{opacity:1;transform:translateX(-20cqw)}33%,100%{opacity:0}}
@keyframes mm2{0%,25%{opacity:0}33%,55%{opacity:1;transform:none}66%,100%{opacity:0;transform:scale(1.4)}}
@keyframes mm3{0%,55%{opacity:0;transform:scale(.4)}66%,92%{opacity:1;transform:none}100%{opacity:0}}
.mt .idea{position:absolute;font-size:7cqw;letter-spacing:.2em;animation:mtA 4s ease-in-out infinite}
.mt .bulb{position:absolute;width:14cqw;height:14cqw;border-radius:50%;background:var(--accent);animation:mtB 4s ease-in-out infinite}
.mt .bulb i{position:absolute;left:30%;right:30%;bottom:-22%;height:22%;background:var(--stage-ink);border-radius:0 0 3px 3px}
@keyframes mtA{0%,30%{opacity:1;transform:scale(1)}45%,100%{opacity:0;transform:scale(.6)}}
@keyframes mtB{0%,35%{opacity:0;transform:scale(.2)}55%,90%{opacity:1;transform:scale(1)}100%{opacity:0}}
.mc .face{position:relative;width:30cqw;height:30cqw;border-radius:50%;background:var(--accent);animation:mcB 1.6s cubic-bezier(.3,1.6,.5,1) infinite}
.mc .e{position:absolute;top:36%;width:9%;height:16%;border-radius:50%;background:var(--stage);animation:mcBlink 3.2s infinite}
.mc .l{left:28%}.mc .r{right:28%}
.mc .m{position:absolute;left:35%;right:35%;bottom:24%;height:8%;border-radius:0 0 20px 20px;background:var(--stage)}
@keyframes mcB{0%,100%{transform:translateY(0) scale(1,1)}40%{transform:translateY(-18%) scale(.95,1.05)}55%{transform:translateY(0) scale(1.08,.92)}}
@keyframes mcBlink{0%,44%,50%,100%{transform:scaleY(1)}47%{transform:scaleY(.1)}}
.al .half{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:6%}
.al .a{animation:alA 4s steps(1,end) infinite}.al .b{background:var(--stage-ink);animation:alB 4s steps(1,end) infinite}
.al .b i{width:18%;height:46%;background:var(--stage);border-radius:4px}
@keyframes alA{0%,49%{opacity:1}50%,100%{opacity:0}}@keyframes alB{0%,49%{opacity:0}50%,100%{opacity:1}}
.acc em{font-style:normal;display:inline-block;animation:accP 2.4s ease-in-out infinite}
@keyframes accP{0%,100%{transform:scale(1)}50%{transform:scale(1.12)}}
.st .world{position:absolute;left:0;top:0;bottom:0;width:300%;animation:stW 9s linear infinite}
.st i{position:absolute;bottom:22%;width:9%;height:40%;background:var(--stage-ink);border-radius:3px}
.st i.r{height:26%;width:7%;background:var(--accent);border-radius:50% 50% 3px 3px}
@keyframes stW{from{transform:translateX(0)}50%{transform:translateX(-33%)}to{transform:translateX(-66%)}}
.pi .frame{position:relative;width:60%;height:64%;border:2px solid var(--stage-ink);border-radius:6px;display:flex;align-items:center;justify-content:center;animation:piF 4s cubic-bezier(.6,0,.2,1) infinite}
.pi .dot{width:14%;height:22%;border-radius:50%;background:var(--accent)}
@keyframes piF{0%,15%{transform:scale(1)}70%,90%{transform:scale(5)}100%{transform:scale(1)}}
.pb .outer{position:absolute;inset:8%;border:2px solid var(--stage-ink);border-radius:6px;opacity:0;animation:pbO 4.5s ease-in-out infinite}
.pb .code{position:absolute;left:6%;top:20%;width:26%;height:4%;background:var(--accent)}
.pb .c2{top:34%;width:18%}
.pb .inner{position:absolute;inset:0;background:var(--stage-ink);color:var(--stage);display:flex;align-items:center;justify-content:center;border-radius:4px;animation:pbI 4.5s cubic-bezier(.5,0,.2,1) infinite}
@keyframes pbI{0%,20%{transform:scale(1)}70%,90%{transform:scale(.42) translate(40%,30%)}100%{transform:scale(1)}}
@keyframes pbO{0%,20%{opacity:0}40%,90%{opacity:1}100%{opacity:0}}
.wh .strip{position:absolute;display:flex;gap:4%;width:240%;height:70%;animation:whS 2.4s cubic-bezier(.8,0,.2,1) infinite}
.wh i{flex:1;background:var(--stage-ink);border-radius:6px}.wh i.b{background:var(--accent)}
@keyframes whS{0%,30%{transform:translateX(0);filter:blur(0)}42%{filter:blur(10px)}55%,85%{transform:translateX(-50%);filter:blur(0)}97%{filter:blur(10px)}100%{transform:translateX(-100%)}}
.ty .bar{width:74%;height:26%;border-radius:999px;display:flex;align-items:center;padding:0 5%;background:var(--panel)}
.ty .txt{height:14%;background:var(--stage-ink);border-radius:2px;animation:tyT 4s steps(18) infinite}
.ty .caret{width:2px;height:40%;background:var(--accent);margin-left:2px;animation:tyC 1s steps(1) infinite}
@keyframes tyT{0%{width:0}55%,85%{width:70%}100%{width:0}}@keyframes tyC{50%{opacity:0}}
.bp .shot{position:absolute;inset:0 0 22% 0;animation:bpS 2.4s steps(1,end) infinite}
.bp .s1{background:var(--stage-ink)}.bp .s2{background:var(--accent);animation-delay:-1.6s}.bp .s3{background:color-mix(in srgb,var(--stage-ink) 45%,var(--stage));animation-delay:-.8s}
.bp .wave{position:absolute;left:0;right:0;bottom:0;height:22%;background:repeating-linear-gradient(90deg,var(--stage-ink) 0 2px,transparent 2px 8%);opacity:.5}
.bp .wave::after{content:"";position:absolute;top:0;bottom:0;width:3px;background:var(--accent);animation:bpW 2.4s linear infinite}
@keyframes bpS{0%,33%{opacity:1}33.01%,100%{opacity:0}}@keyframes bpW{from{left:0}to{left:100%}}
.ec{flex-direction:column;gap:6%}
.ec .logo{width:14cqw;height:14cqw;border-radius:30%;background:var(--stage-ink);animation:ecL 5s cubic-bezier(.2,.9,.3,1.2) infinite}
.ec .cta{font-size:5cqw;background:var(--accent);color:#fff;padding:.3em .9em;border-radius:999px;animation:ecC 5s ease-out infinite}
.ec .url{font:500 3.5cqw ui-monospace,Menlo,monospace;animation:ecU 5s ease-out infinite}
@keyframes ecL{0%{opacity:0;transform:scale(.4)}12%,100%{opacity:1;transform:none}}
@keyframes ecC{0%,25%{opacity:0;transform:translateY(30%)}38%,100%{opacity:1;transform:none}}
@keyframes ecU{0%,50%{opacity:0}64%,100%{opacity:.7}}
.fs .mon{position:relative;width:62%;height:62%;animation:fsH 3s ease-in-out infinite}
.fs .scr{position:absolute;inset:0;border:4px solid var(--stage-ink);border-radius:4px;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center}
.fs .stand{position:absolute;left:42%;right:42%;top:100%;height:14%;background:var(--stage-ink)}
.fs .phone{position:absolute;right:6%;bottom:4%;width:14%;height:46%;border:3px solid var(--stage-ink);border-radius:8px;background:color-mix(in srgb,var(--stage) 70%,transparent);transform:rotate(8deg)}
@keyframes fsH{0%,100%{transform:translate(0,0) rotate(0)}50%{transform:translate(1.5%,-1%) rotate(.6deg)}}
.cm{flex-direction:column;align-items:flex-start;gap:5%;padding-left:10%}
.cm .c{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:1.5% 4%;font-size:4.2cqw;font-weight:600;animation:cmC 5s cubic-bezier(.2,.9,.3,1.2) infinite}
.cm .c2{animation-delay:.6s}.cm .c3{animation-delay:1.2s;font-weight:800}
@keyframes cmC{0%{opacity:0;transform:translateY(60%) scale(.9)}10%,90%{opacity:1;transform:none}100%{opacity:0}}
.kr .panel{position:absolute;left:15%;right:15%;top:12%;height:50%;border-radius:8px}
.kr .cap{position:absolute;bottom:14%;font-size:6cqw;font-weight:800}
.kr .cap span{animation:krK 3s steps(1,end) infinite}.kr .cap span:nth-child(2){animation-delay:-2s}.kr .cap span:nth-child(3){animation-delay:-1s}
@keyframes krK{0%,33%{color:var(--accent)}33.01%,100%{color:var(--stage-ink)}}
.bf .bgimg{position:absolute;inset:-10%;background:linear-gradient(135deg,var(--accent),var(--stage-ink));filter:blur(14px);opacity:.7}
.bf .still{position:absolute;top:8%;bottom:8%;left:32%;right:32%;background:linear-gradient(135deg,var(--accent),var(--stage-ink));border-radius:3px;animation:bfS 4s steps(1,end) infinite}
@keyframes bfS{50%{filter:hue-rotate(80deg)}}
.dg .obj{width:34%;height:44%;border-radius:40% 40% 8% 8%;background:var(--stage-ink)}
.dg svg{position:absolute;inset:0;width:100%;height:100%}
.dg path{animation:dgP 3.5s ease-in-out infinite}.dg circle{animation:dgC 3.5s infinite}
@keyframes dgP{0%{stroke-dashoffset:160}45%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:160}}
@keyframes dgC{0%,45%{opacity:0}55%,90%{opacity:1}100%{opacity:0}}
.tl .view{position:absolute;left:6%;right:6%;top:6%;height:52%;background:var(--stage-ink);color:var(--stage);display:flex;align-items:center;justify-content:center}
.tl .tracks{position:absolute;left:6%;right:6%;bottom:6%;height:30%}
.tl .tracks b{display:block;height:26%;margin-top:2%;background:var(--accent);border-radius:2px;width:40%}
.tl .b2{width:25%;margin-left:42%;background:var(--stage-ink)}.tl .b3{width:60%;background:color-mix(in srgb,var(--stage-ink) 40%,var(--stage))}
.tl .ph{position:absolute;top:0;bottom:0;width:2px;background:var(--accent);animation:tlP 4s linear infinite}
@keyframes tlP{from{left:0}to{left:100%}}
.sp .t{animation:spP 2.6s cubic-bezier(.2,1.6,.4,1) infinite}
.sp .hit{position:absolute;width:60%;height:70%;border:3px solid var(--accent);border-radius:50%;animation:spH 2.6s ease-out infinite}
@keyframes spP{0%{transform:scale(.2);opacity:0}18%{transform:scale(1.12);opacity:1}28%{transform:scale(.97)}36%,85%{transform:scale(1)}100%{opacity:0}}
@keyframes spH{0%,10%{opacity:0;transform:scale(.3)}30%{opacity:.8}50%,100%{opacity:0;transform:scale(1.3)}}
.cp .cap{position:absolute;top:9%;font-size:4.6cqw;font-weight:700;background:var(--stage-ink);color:var(--stage);padding:.2em .6em;border-radius:4px;animation:cpC 3s steps(1,end) infinite}
.cp .pic{position:absolute;left:20%;right:20%;top:32%;bottom:10%;border-radius:8px}
.cp .mute{position:absolute;right:6%;top:8%;width:5%;height:9%;border-radius:50%;border:2px solid var(--accent)}
@keyframes cpC{50%{opacity:.15}}
.sc .t{letter-spacing:.12em;animation:scS 3s steps(6) infinite}
@keyframes scS{0%{filter:blur(3px);opacity:.4;letter-spacing:.5em}30%,85%{filter:none;opacity:1;letter-spacing:.12em}100%{opacity:0}}
.to .word{animation:toW 4s ease-in-out infinite}
.to .door{position:absolute;width:16cqw;height:26cqw;border-radius:2px;background:var(--accent);transform-origin:left center;animation:toD 4s ease-in-out infinite}
@keyframes toW{0%,30%{opacity:1;letter-spacing:0}50%,100%{opacity:0;letter-spacing:.3em}}
@keyframes toD{0%,35%{opacity:0;transform:scaleX(.1)}55%,80%{opacity:1;transform:scaleX(1)}92%{transform:perspective(200px) rotateY(-60deg)}100%{opacity:0}}
.dl .dark{position:absolute;inset:0;background:#111;animation:dlD 4s ease-in-out infinite}
.dl .t{position:relative;animation:dlT 4s ease-in-out infinite}
@keyframes dlD{0%,25%{opacity:1}60%,85%{opacity:0}100%{opacity:1}}
@keyframes dlT{0%,25%{color:#eee;opacity:.2}60%,85%{color:var(--stage-ink);opacity:1}100%{opacity:.2;color:#eee}}
.wp .t{clip-path:inset(0 100% 0 0);animation:wpR 3.2s cubic-bezier(.7,0,.2,1) infinite}
.wp .mask{position:absolute;top:0;bottom:0;width:6%;background:var(--accent);animation:wpM 3.2s cubic-bezier(.7,0,.2,1) infinite}
@keyframes wpR{0%,10%{clip-path:inset(0 100% 0 0)}55%,90%{clip-path:inset(0 0 0 0)}100%{clip-path:inset(0 0 0 100%)}}
@keyframes wpM{0%,10%{left:8%;opacity:1}55%{left:88%;opacity:1}56%,90%{opacity:0}91%{left:8%}100%{left:88%;opacity:1}}
.gl .blob{position:absolute;width:50%;height:70%;border-radius:50%;background:radial-gradient(circle,var(--accent),transparent 70%);filter:blur(8px);animation:glB 4s ease-in-out infinite}
.gl .t{position:relative}
@keyframes glB{0%,100%{transform:scale(.7);opacity:.5}50%{transform:scale(1.15);opacity:.95}}
.lh .orb{width:16cqw;height:16cqw;border-radius:50%;background:var(--stage-ink);animation:lhO 6s ease-in-out infinite}
.lh .timer{position:absolute;left:10%;right:10%;bottom:10%;height:2px;background:var(--line)}
.lh .timer i{display:block;height:100%;background:var(--accent);animation:lhT 6s linear infinite}
@keyframes lhO{0%,100%{transform:scale(1)}50%{transform:scale(1.04)}}@keyframes lhT{from{width:0}to{width:100%}}
.ns .small{position:absolute;left:12%;bottom:16%;font-size:4cqw;font-family:Georgia,serif;animation:nsS 5s ease-in-out infinite}
@keyframes nsS{0%{opacity:0}20%,85%{opacity:1}100%{opacity:0}}
.si .bars{position:absolute;left:10%;right:10%;top:40%;height:20%;background:repeating-linear-gradient(90deg,var(--stage-ink) 0 3px,transparent 3px 9%);animation:siB 4s steps(1,end) infinite}
.si .key{position:absolute;animation:siK 4s cubic-bezier(.2,.9,.3,1.3) infinite}
@keyframes siB{0%,35%{opacity:.7}40%,90%{opacity:0}100%{opacity:.7}}
@keyframes siK{0%,45%{opacity:0;transform:scale(.6)}55%,90%{opacity:1;transform:scale(1)}100%{opacity:0}}
.os .track{position:absolute;left:8%;right:8%;bottom:24%;border-width:0 0 1.5px}
.os .chip{position:absolute;bottom:26%;width:14cqw;height:14cqw;border-radius:22%;background:var(--accent);animation:osC 3s cubic-bezier(.2,.8,.3,1) infinite}
@keyframes osC{0%{left:8%}45%{left:80%}55%{left:75%}62%{left:78.5%}68%,90%{left:78%}100%{left:8%}}
.sq2 .ball{position:absolute;width:14cqw;height:14cqw;border-radius:50%;background:var(--accent);animation:sqB 1.8s cubic-bezier(.5,0,.8,.5) infinite}
.sq2 .floor{position:absolute;left:20%;right:20%;bottom:18%;height:2px;background:var(--stage-ink)}
@keyframes sqB{0%,100%{bottom:62%;transform:scale(.9,1.1)}45%{bottom:18%;transform:scale(.92,1.08)}50%{bottom:18%;transform:scale(1.3,.7)}56%{bottom:20%;transform:scale(.9,1.1)}}
.cs{gap:3%}
.cs i{width:12%;height:44%;border-radius:4px;background:var(--stage-ink);animation:csC 3.2s cubic-bezier(.2,.9,.3,1.2) infinite}
.cs i:nth-child(2){animation-delay:.12s;background:var(--accent)}.cs i:nth-child(3){animation-delay:.24s}.cs i:nth-child(4){animation-delay:.36s}.cs i:nth-child(5){animation-delay:.48s}
@keyframes csC{0%{opacity:0;transform:translateY(60%)}18%,80%{opacity:1;transform:none}100%{opacity:0;transform:translateY(-20%)}}
.sr .road{position:absolute;left:0;right:0;bottom:30%;height:2px;background:var(--stage-ink);opacity:.4}
.sr .car{position:absolute;bottom:32%;width:12cqw;height:7cqw;border-radius:3px;background:var(--accent);animation:srC 3.6s infinite}
@keyframes srC{0%{left:4%;animation-timing-function:linear}30%{left:22%;animation-timing-function:cubic-bezier(.9,0,.1,1)}45%{left:70%;filter:blur(3px);animation-timing-function:cubic-bezier(0,.8,.2,1)}80%,100%{left:86%;filter:none}}
.dr .p{position:absolute;inset:0;animation:drP 3.6s steps(1,end) infinite}
.dr .p2{animation-delay:-2.4s;background:color-mix(in srgb,var(--stage-ink) 8%,transparent)}.dr .p3{animation-delay:-1.2s}
.dr i{position:absolute;top:42%;width:9cqw;height:9cqw;border-radius:50%;background:var(--accent);animation:drM 1.2s linear infinite}
.dr .p2 i{background:var(--stage-ink)}
@keyframes drP{0%,33%{opacity:1}33.01%,100%{opacity:0}}@keyframes drM{from{left:-10%}to{left:100%}}
.zt .ring{position:absolute;width:16cqw;height:16cqw;border-radius:50%;border:3cqw solid var(--accent);animation:ztR 3.4s cubic-bezier(.6,0,.9,.4) infinite}
.zt .next{position:absolute;inset:0;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;animation:ztN 3.4s infinite}
@keyframes ztR{0%{transform:scale(.4);opacity:0}15%{opacity:1}60%{transform:scale(9)}61%,100%{opacity:0}}
@keyframes ztN{0%,58%{opacity:0}62%,92%{opacity:1}100%{opacity:0}}
.lm .shape{width:22cqw;height:22cqw;background:var(--stage-ink);animation:lmS 5s ease-in-out infinite}
@keyframes lmS{0%,15%{border-radius:50%;transform:rotate(0)}40%,55%{border-radius:8%;transform:rotate(90deg)}80%,100%{border-radius:50% 0 50% 0;transform:rotate(180deg)}}
.as i{position:absolute;width:11cqw;height:11cqw;background:var(--stage-ink)}
.as .a2,.as .a3{background:var(--accent)}
.as .a1{animation:as1 4s cubic-bezier(.2,.9,.3,1.1) infinite}.as .a2{animation:as2 4s cubic-bezier(.2,.9,.3,1.1) infinite}
.as .a3{animation:as3 4s cubic-bezier(.2,.9,.3,1.1) infinite}.as .a4{animation:as4 4s cubic-bezier(.2,.9,.3,1.1) infinite}
@keyframes as1{0%{transform:translate(-40cqw,-25cqw);opacity:0}25%,85%{transform:translate(-5.7cqw,-5.7cqw);opacity:1}100%{opacity:0}}
@keyframes as2{0%{transform:translate(40cqw,-25cqw);opacity:0}30%,85%{transform:translate(5.7cqw,-5.7cqw);opacity:1}100%{opacity:0}}
@keyframes as3{0%{transform:translate(-40cqw,25cqw);opacity:0}35%,85%{transform:translate(-5.7cqw,5.7cqw);opacity:1}100%{opacity:0}}
@keyframes as4{0%{transform:translate(40cqw,25cqw);opacity:0}40%,85%{transform:translate(5.7cqw,5.7cqw);opacity:1}100%{opacity:0}}
.gd .cell{position:absolute;width:11%;height:20%;border-radius:3px;background:var(--stage-ink);animation:gdC 4s ease-in-out infinite}
.gd .cell:nth-child(3n){background:var(--accent)}
@keyframes gdC{0%,10%{opacity:0;transform:scale(.2)}30%,85%{opacity:1;transform:scale(1)}100%{opacity:0}}
.dc{flex-direction:column}.dc .num{font-size:20cqw;line-height:1;animation:dcN 3.6s cubic-bezier(.2,.9,.3,1.1) infinite}
.dc .sub{font-size:4cqw;letter-spacing:.1em;text-transform:uppercase;animation:dcS 3.6s ease-out infinite}
@keyframes dcN{0%{opacity:0;transform:translateY(30%) scale(.9)}15%,88%{opacity:1;transform:none}100%{opacity:0}}
@keyframes dcS{0%,20%{opacity:0}32%,88%{opacity:.7}100%{opacity:0}}
.cu{gap:8%}
.cu .roll{display:flex;height:1.1em;line-height:1.1em;overflow:hidden;font:800 18cqw/1.1em "Inter",Arial,sans-serif}
.cu .col span{display:block;height:1.1em;line-height:1.1em}
.cu .col{animation:cuR 3.6s cubic-bezier(.1,.7,.2,1) infinite}.cu .c2{animation-delay:.1s}.cu .c3{animation-delay:.2s}
.cu .pct{font-size:8cqw;align-self:flex-end;color:var(--accent)}
.cu .bars{display:flex;align-items:flex-end;gap:6%;height:50%;width:30%}
.cu .bars i{flex:1;background:var(--accent);border-radius:2px 2px 0 0;animation:cuB 3.6s cubic-bezier(.1,.7,.2,1) infinite;transform-origin:bottom}
.cu .bars i:nth-child(1){height:40%}.cu .bars i:nth-child(2){height:65%;animation-delay:.1s}.cu .bars i:nth-child(3){height:50%;animation-delay:.2s}.cu .bars i:nth-child(4){height:100%;animation-delay:.3s}
@keyframes cuR{0%{transform:translateY(0)}55%,90%{transform:translateY(-9.9em)}100%{transform:translateY(-9.9em);opacity:0}}
@keyframes cuB{0%{transform:scaleY(0)}55%,90%{transform:scaleY(1)}100%{transform:scaleY(1);opacity:0}}
.uf .screen{position:relative;width:62%;height:62%;background:var(--panel);border:1.5px solid var(--stage-ink);border-radius:6px;box-shadow:0 14px 30px rgba(0,0,0,.18);animation:ufF 5s ease-in-out infinite;z-index:1}
.uf .side{position:absolute;left:0;top:0;bottom:0;width:22%;background:color-mix(in srgb,var(--stage-ink) 12%,transparent);border-radius:5px 0 0 5px}
.uf .row{position:absolute;left:30%;height:7%;width:55%;top:22%;background:var(--stage-ink);border-radius:2px;opacity:.8}
.uf .r2{top:42%;width:40%;background:var(--accent)}.uf .r3{top:62%;width:48%}
.uf .shadow{position:absolute;bottom:10%;width:50%;height:5%;border-radius:50%;background:rgba(0,0,0,.18);filter:blur(4px);animation:ufS 5s ease-in-out infinite}
@keyframes ufF{0%,100%{transform:translateY(2%) rotate(-2deg)}50%{transform:translateY(-4%) rotate(1.5deg)}}
@keyframes ufS{0%,100%{transform:scale(1.05);opacity:.8}50%{transform:scale(.9);opacity:.5}}
.ly i{position:absolute;border-radius:6px}
.ly .l1{width:60%;height:56%;background:color-mix(in srgb,var(--stage-ink) 18%,transparent);animation:ly1 5s ease-out infinite}
.ly .l2{width:44%;height:40%;background:color-mix(in srgb,var(--stage-ink) 45%,transparent);animation:ly2 5s ease-out infinite}
.ly .l3{width:26%;height:24%;background:var(--accent);animation:ly3 5s ease-out infinite}
.ly .sent{position:absolute;bottom:6%;font-size:3.6cqw;letter-spacing:.08em;text-transform:uppercase;opacity:.6}
@keyframes ly1{0%{opacity:0;transform:translateY(20%)}10%,100%{opacity:1;transform:none}}
@keyframes ly2{0%,30%{opacity:0;transform:translateY(20%)}40%,100%{opacity:1;transform:none}}
@keyframes ly3{0%,60%{opacity:0;transform:scale(.5)}72%,100%{opacity:1;transform:none}}
.hm .paper{position:absolute;inset:0;background-image:radial-gradient(rgba(0,0,0,.10) 1px,transparent 1px);background-size:5px 5px;animation:hmP .5s steps(2) infinite}
.hm svg{position:relative;width:100%;height:100%}
.hm path{animation:hmD 4s ease-in-out infinite}
.hm circle{animation:hmC 4s infinite}
@keyframes hmD{0%{stroke-dashoffset:300}60%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:300}}
@keyframes hmC{0%,58%{opacity:0}65%,90%{opacity:1}100%{opacity:0}}
@keyframes hmP{50%{transform:translate(1px,1px)}}
.cg .cut{position:absolute;background:var(--stage-ink);animation:cgA 4s cubic-bezier(.2,.9,.3,1.2) infinite}
.cg .k1{width:30%;height:50%;left:8%;top:12%;clip-path:polygon(0 0,100% 8%,90% 100%,5% 92%);transform:rotate(-6deg)}
.cg .k2{width:34%;height:40%;right:8%;top:40%;background:var(--accent);clip-path:polygon(6% 0,100% 10%,94% 100%,0 88%);animation-delay:.3s;transform:rotate(5deg)}
.cg .k3{width:26%;height:26%;left:36%;bottom:8%;background:var(--panel);border:1.5px solid var(--stage-ink);animation-delay:.6s}
@keyframes cgA{0%{opacity:0;transform:translateY(-40%) rotate(12deg)}15%,88%{opacity:1}100%{opacity:0}}
.rc .win{position:relative;width:74%;height:74%;background:var(--panel);border:1.5px solid var(--stage-ink);border-radius:5px;overflow:hidden}
.rc .chrome{height:16%;background:color-mix(in srgb,var(--stage-ink) 15%,transparent);display:flex;align-items:center;gap:3%;padding-left:3%}
.rc .chrome i{width:4%;aspect-ratio:1;border-radius:50%;background:var(--stage-ink);opacity:.5}
.rc .page{position:absolute;left:8%;right:8%;top:26%;height:8%;background:var(--stage-ink);opacity:.7}
.rc .page.p2{top:42%;width:60%}.rc .page.p3{top:58%;width:70%;background:var(--accent);opacity:1}
.rc .cursor{position:absolute;width:0;height:0;border-left:2.2cqw solid var(--stage-ink);border-top:1.4cqw solid transparent;border-bottom:1.4cqw solid transparent;transform:rotate(-20deg);animation:rcC 4s ease-in-out infinite}
@keyframes rcC{0%,100%{left:20%;top:80%}40%{left:60%;top:50%}60%{left:62%;top:52%}80%{left:40%;top:66%}}
.po .word{position:absolute;top:10%;font-size:5cqw;letter-spacing:.1em;animation:poW 4.5s ease-in-out infinite}
.po .objwrap{position:relative;width:26cqw;height:22cqw;margin-top:10%}
.po .obj{position:absolute;inset:0;background:var(--stage-ink);border-radius:4px;animation:poO 4.5s ease-in-out infinite}
.po .arm{position:absolute;top:20%;width:30%;height:40%;border-radius:50%;background:var(--accent);animation:poA 4.5s cubic-bezier(.2,.9,.3,1.4) infinite}
.po .al{left:-26%}.po .ar{right:-26%;animation-delay:.1s}
@keyframes poW{0%,25%{opacity:1}40%,100%{opacity:.25}}
@keyframes poO{0%,30%{transform:scale(1)}55%,90%{transform:scale(1.15,1.05)}100%{transform:scale(1)}}
@keyframes poA{0%,35%{transform:scale(0)}60%,90%{transform:scale(1)}100%{transform:scale(0)}}
.bs .pane{position:absolute;top:0;bottom:0;width:50%;display:flex;align-items:center;justify-content:center;font-size:5cqw;letter-spacing:.1em}
.bs .before{left:0;background:color-mix(in srgb,var(--stage-ink) 25%,var(--stage));filter:grayscale(1)}
.bs .after{right:0;background:var(--accent);color:#fff}
.bs .after{clip-path:inset(0 0 0 0);animation:bsA 4s ease-in-out infinite}
.bs .handle{position:absolute;top:0;bottom:0;width:3px;background:var(--panel);animation:bsH 4s ease-in-out infinite}
.bs .handle::after{content:"";position:absolute;top:44%;left:-7px;width:16px;height:16px;border-radius:50%;background:var(--panel);border:2px solid var(--stage-ink)}
@keyframes bsA{0%,10%{clip-path:inset(0 0 0 100%)}50%,85%{clip-path:inset(0 0 0 0)}100%{clip-path:inset(0 0 0 100%)}}
@keyframes bsH{0%,10%{left:100%}50%,85%{left:50%}100%{left:100%}}
.pin .flash{position:absolute;inset:0;background:var(--accent);animation:pinF 3s steps(1,end) infinite}
.pin .norm{position:absolute;animation:pinN 3s steps(1,end) infinite}
.pin .bang{position:absolute;font-size:16cqw;color:#fff;animation:pinB 3s steps(1,end) infinite}
@keyframes pinF{0%,12%{opacity:1}12.01%,100%{opacity:0}}
@keyframes pinN{0%,12%{opacity:0}12.01%,100%{opacity:1}}
@keyframes pinB{0%,12%{opacity:1;transform:rotate(-8deg) scale(1.2)}12.01%,100%{opacity:0}}
.cl .claim{font-size:8cqw;animation:clC 3s ease-out infinite}
.cl .tag{position:absolute;top:8%;left:8%;font:600 3cqw ui-monospace,Menlo,monospace;opacity:.6}
@keyframes clC{0%{opacity:1;transform:none}80%{opacity:1}100%{opacity:0}}
.lp .ring{position:absolute;width:26cqw;height:26cqw;border-radius:50%;border:2.5cqw solid var(--stage-ink);border-top-color:var(--accent);animation:lpR 2.4s linear infinite}
.lp .dot{position:absolute;width:6cqw;height:6cqw;border-radius:50%;background:var(--accent)}
@keyframes lpR{to{transform:rotate(360deg)}}
.mcta .shape{position:absolute;width:18cqw;height:18cqw;border-radius:50%;background:var(--stage-ink);animation:mctaS 4.5s cubic-bezier(.5,0,.2,1) infinite}
.mcta .btn{position:absolute;font-size:5cqw;color:#fff;animation:mctaB 4.5s ease-out infinite}
@keyframes mctaS{0%,20%{width:18cqw;height:18cqw;border-radius:50%;background:var(--stage-ink)}55%,88%{width:46cqw;height:16cqw;border-radius:999px;background:var(--accent)}100%{width:18cqw;border-radius:50%}}
@keyframes mctaB{0%,50%{opacity:0}62%,88%{opacity:1}100%{opacity:0}}
.dg2 .wall{position:absolute;inset:0;background:repeating-linear-gradient(0deg,transparent 0 18%,color-mix(in srgb,var(--stage-ink) 12%,transparent) 18% 19%),repeating-linear-gradient(90deg,transparent 0 24%,color-mix(in srgb,var(--stage-ink) 12%,transparent) 24% 25%)}
.dg2 .sign{position:absolute;left:14%;top:22%;padding:2% 5%;border:2px solid var(--stage-ink);background:var(--panel);font-size:7cqw;transform:perspective(300px) rotateY(-18deg);animation:dg2S 4s steps(3,end) infinite}
.dg2 .cam{position:absolute;inset:0;animation:dg2C 8s ease-in-out infinite}
@keyframes dg2S{50%{filter:brightness(.92)}}
@keyframes dg2C{0%,100%{transform:translateX(-2%)}50%{transform:translateX(2%)}}
.nsp .w{font-size:7cqw}.nsp .obj{width:16cqw;height:24cqw;margin:0 4%;border-radius:4px 4px 8px 8px;background:var(--stage-ink);animation:nspO 4s cubic-bezier(.2,.9,.3,1.2) infinite}
.nsp .w{animation:nspW 4s ease-out infinite}
@keyframes nspO{0%{opacity:0;transform:translateY(80%) rotate(-10deg)}20%,85%{opacity:1;transform:none}100%{opacity:0}}
@keyframes nspW{0%,10%{opacity:0;letter-spacing:.3em}25%,85%{opacity:1;letter-spacing:0}100%{opacity:0}}
.fa .anchor{position:relative;z-index:2;width:16cqw;height:16cqw;border-radius:50%;background:var(--accent);border:3px solid var(--stage)}
.fa .bgw{position:absolute;inset:0;animation:faB 6s steps(1,end) infinite}
.fa .b1{background:var(--stage)}.fa .b2{background:var(--stage-ink);animation-delay:-4s}.fa .b3{background:color-mix(in srgb,var(--accent) 40%,var(--stage));animation-delay:-2s}
@keyframes faB{0%,33%{opacity:1}33.01%,100%{opacity:0}}
.pto .composer{position:absolute;left:12%;right:12%;bottom:14%;height:20%;border-radius:999px;background:var(--panel);display:flex;align-items:center;padding:0 5%;animation:ptoC 5s ease-in-out infinite}
.pto .composer i{height:16%;width:50%;background:var(--stage-ink);border-radius:2px}
.pto .out{position:absolute;top:10%;width:40%;height:52%;border-radius:6px;background:linear-gradient(135deg,var(--accent),var(--stage-ink));animation:ptoO 5s cubic-bezier(.2,.9,.3,1.1) infinite}
@keyframes ptoC{0%,40%{transform:none}60%,100%{transform:translateY(10%);opacity:.6}}
@keyframes ptoO{0%,40%{opacity:0;transform:translateY(60%) scale(.2)}60%,90%{opacity:1;transform:none}100%{opacity:0}}
.th .dots{display:flex;gap:3cqw;animation:thD 4s steps(1,end) infinite}
.th .dots i{width:4cqw;height:4cqw;border-radius:50%;background:var(--stage-ink);animation:thB 1.2s ease-in-out infinite}
.th .dots i:nth-child(2){animation-delay:.2s}.th .dots i:nth-child(3){animation-delay:.4s}
.th .label{position:absolute;bottom:14%;font:500 3.6cqw ui-monospace,Menlo,monospace;opacity:.7;animation:thD 4s steps(1,end) infinite}
.th .done{position:absolute;font-size:8cqw;animation:thR 4s cubic-bezier(.2,.9,.3,1.2) infinite}
@keyframes thB{0%,100%{transform:translateY(0);opacity:.4}50%{transform:translateY(-60%);opacity:1}}
@keyframes thD{0%,60%{opacity:1}60.01%,100%{opacity:0}}
@keyframes thR{0%,62%{opacity:0;transform:scale(.5)}72%,92%{opacity:1;transform:none}100%{opacity:0}}
.rm .card2{position:absolute;width:56%;height:50%;border-radius:6px;background:var(--panel);border:1.5px solid var(--stage-ink);display:flex;align-items:center;justify-content:center;font-size:4.5cqw;animation:rmC 2.4s steps(1,end) infinite}
.rm .r2{animation-delay:-1.8s;background:var(--accent);color:#fff}.rm .r3{animation-delay:-.6s;background:var(--stage-ink);color:var(--stage)}
@keyframes rmC{0%,25%{opacity:1;transform:rotate(-2deg)}25.01%,100%{opacity:0}}
.bk .frame2{position:absolute;inset:10%;border:3px solid var(--stage-ink);border-radius:6px;display:flex;align-items:center;justify-content:center}
.bk .frame2 span{font-size:7cqw;animation:bkS 5s ease-in-out infinite}
@keyframes bkS{0%,40%{opacity:1}50%,90%{opacity:1}100%{opacity:1}}
.tv .a{font-family:"Inter",Arial,sans-serif;font-weight:800;font-size:8cqw;animation:tvA 4s ease-out infinite}
.tv .b{font-family:Georgia,serif;font-style:italic;font-size:9cqw;color:var(--accent);margin-left:.25em;animation:tvB 4s ease-out infinite}
@keyframes tvA{0%{opacity:0;transform:translateX(-20%)}12%,88%{opacity:1;transform:none}100%{opacity:0}}
@keyframes tvB{0%,25%{opacity:0;transform:translateY(30%)}40%,88%{opacity:1;transform:none}100%{opacity:0}}
.mi .tiny{font-size:3.2cqw;letter-spacing:.18em;text-transform:uppercase;animation:miT 5s ease-in-out infinite}
@keyframes miT{0%{opacity:0}15%,85%{opacity:1}100%{opacity:0}}
.di .scene{position:absolute;inset:0;background:linear-gradient(160deg,color-mix(in srgb,var(--accent) 35%,var(--stage)),var(--stage));animation:diS 6s ease-in-out infinite}
.di .ident{position:absolute;width:18cqw;height:18cqw;border-radius:30%;background:var(--stage-ink);animation:diI 6s cubic-bezier(.2,.9,.3,1.2) infinite}
@keyframes diS{0%,55%{transform:scale(1)}100%{transform:scale(1.08)}}
@keyframes diI{0%,60%{opacity:0;transform:scale(.3)}72%,92%{opacity:1;transform:none}100%{opacity:0}}
.dp .quiet{position:absolute;left:8%;top:44%;height:12%;width:30%;background:repeating-linear-gradient(90deg,var(--stage-ink) 0 2px,transparent 2px 10%);opacity:.5;animation:dpQ 5s steps(1,end) infinite}
.dp .wall{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:2%;animation:dpW 5s steps(1,end) infinite}
.dp .wall i{width:5%;background:var(--accent);animation:dpE .4s ease-in-out infinite alternate}
.dp .wall i:nth-child(odd){background:var(--stage-ink)}
@keyframes dpQ{0%,40%{opacity:.5}40.01%,100%{opacity:0}}
@keyframes dpW{0%,40%{opacity:0}40.01%,100%{opacity:1}}
@keyframes dpE{from{height:20%}to{height:80%}}
.pu .blk{width:40%;height:50%;border-radius:6px;background:var(--stage-ink);animation:puP .5s ease-in-out infinite}
@keyframes puP{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(.94);opacity:.8}}
.gw .lane{position:absolute;left:0;right:0;height:1px;background:var(--stage-ink);opacity:.25}
.gw .tick{position:absolute;top:0;bottom:0;width:1px;background:var(--stage-ink);opacity:.15}
.gw .who{position:absolute;height:8%;width:18%;border-radius:999px;background:linear-gradient(90deg,transparent,var(--accent));animation:gwW 1.6s cubic-bezier(.3,0,.2,1) infinite}
.gw .w2{animation-delay:.8s;top:60%!important}
@keyframes gwW{0%{left:-20%;opacity:0}20%{opacity:1}80%{opacity:1}100%{left:100%;opacity:0}}
.sx .kick{position:absolute;bottom:8%;left:0;right:0;height:10%;background:repeating-linear-gradient(90deg,color-mix(in srgb,var(--stage-ink) 30%,transparent) 0 6%,transparent 6% 25%)}
.sx .sfx{position:absolute;top:8%;width:2%;height:14%;background:var(--accent);border-radius:2px}
.sx .shot2{position:absolute;inset:26% 0 22% 0;animation:sxS 3s steps(1,end) infinite}
.sx .q1{background:var(--stage-ink)}.sx .q2{background:color-mix(in srgb,var(--stage-ink) 50%,var(--stage));animation-delay:-2s}.sx .q3{background:var(--accent);animation-delay:-1s}
@keyframes sxS{0%,33%{opacity:1}33.01%,100%{opacity:0}}
.fo .ball2{position:absolute;width:14cqw;height:14cqw;border-radius:50%;background:var(--accent);animation:foB 2.4s cubic-bezier(.4,0,.6,1) infinite}
.fo .pop{position:absolute;font-size:5cqw;color:var(--accent);animation:foP 2.4s ease-out infinite}
@keyframes foB{0%{left:8%;bottom:30%}30%{left:30%;bottom:62%}50%{left:46%;bottom:24%;transform:scale(1.3,.7)}70%{left:64%;bottom:56%}100%{left:86%;bottom:26%}}
@keyframes foP{0%,46%{opacity:0;transform:scale(.4)}52%{opacity:1;transform:scale(1.2)}64%,100%{opacity:0;transform:scale(1.5)}}
.up .ctl{position:absolute;border-radius:6px;background:var(--panel);border:1.5px solid var(--stage-ink);animation:upC .9s ease-out infinite}
.up .k1{left:10%;top:20%;width:24%;height:22%}.up .k2{left:40%;top:50%;width:22%;height:24%;animation-delay:.3s;background:var(--accent)}
.up .k3{right:10%;top:18%;width:26%;height:20%;animation-delay:.6s;border-radius:999px}
@keyframes upC{0%{transform:scale(1)}15%{transform:scale(.9)}40%{transform:scale(1.04)}60%,100%{transform:scale(1)}}
.ms .thread{position:absolute;inset:8% 14%;display:flex;flex-direction:column;gap:5%;justify-content:flex-end}
.ms .bub{max-width:70%;padding:2% 4%;border-radius:12px;font-size:3.8cqw;font-weight:600;background:var(--panel);border:1px solid var(--line);animation:msB 5s cubic-bezier(.2,.9,.3,1.2) backwards infinite}
.ms .me{align-self:flex-end;background:var(--accent);color:#fff;border-color:transparent}
.ms .b2{animation-delay:.8s}.ms .b3{animation-delay:1.6s}
.ms .typing3{align-self:flex-start;letter-spacing:.2em;animation-delay:2.2s}
@keyframes msB{0%{opacity:0;transform:translateY(40%) scale(.9)}8%,100%{opacity:1;transform:none}}
.yc .yr{position:absolute;font:800 18cqw/1 "Inter",Arial,sans-serif;animation:ycA 4.5s ease-in-out infinite}
.yc .yr2{color:var(--accent);animation-name:ycB}
.yc .stroke{position:absolute;bottom:22%;width:40%;height:3px;background:var(--accent);transform-origin:left;animation:ycS 4.5s ease-in-out infinite}
@keyframes ycA{0%,30%{opacity:1;filter:none}45%,100%{opacity:0;filter:blur(4px)}}
@keyframes ycB{0%,30%{opacity:0;filter:blur(4px)}45%,75%{opacity:1;filter:none}88%,100%{opacity:0;transform:scale(.1)}}
@keyframes ycS{0%{transform:scaleX(0)}30%,75%{transform:scaleX(1)}88%,100%{transform:scaleX(0)}}
.ck .pill2{position:absolute;padding:2% 6%;border-radius:999px;background:var(--accent);color:#fff;font-size:4.5cqw;animation:ckP 5s cubic-bezier(.5,0,.2,1) infinite}
.ck .cursor2{position:absolute;left:58%;top:58%;width:0;height:0;border-left:2.4cqw solid var(--stage-ink);border-top:1.5cqw solid transparent;border-bottom:1.5cqw solid transparent;transform:rotate(-25deg);animation:ckC 5s ease-in-out infinite}
.ck .shot3{position:absolute;inset:0;background:linear-gradient(160deg,#1d3557,#457b9d);animation:ckS 5s cubic-bezier(.5,0,.2,1) infinite}
@keyframes ckP{0%,25%{transform:scale(1);border-radius:999px}40%{transform:scale(.9)}50%{width:14cqw;height:14cqw;padding:0;border-radius:50%;font-size:0}60%{transform:scale(.3)}61%,100%{opacity:0}}
@keyframes ckC{0%{transform:rotate(-25deg) translate(20cqw,10cqw)}20%,30%{transform:rotate(-25deg)}35%{transform:rotate(-25deg) scale(.8)}45%,100%{opacity:0}}
@keyframes ckS{0%,58%{clip-path:circle(0% at 50% 50%)}80%,94%{clip-path:circle(75% at 50% 50%)}100%{clip-path:circle(0% at 50% 50%)}}
.rt .list{position:absolute;inset:8% 10%;display:flex;flex-direction:column;gap:4%}
.rt .item{display:flex;gap:3%;align-items:center;font-size:3.6cqw;font-weight:600;animation:rtI 5s ease-out backwards infinite}
.rt .item i{width:5cqw;height:5cqw;border-radius:50%;background:var(--stage-ink);flex:none}
.rt .item:nth-child(2){animation-delay:.5s}.rt .item:nth-child(3){animation-delay:1s}.rt .item:nth-child(4){animation-delay:1.5s}
.rt .item:nth-child(even) i{background:var(--accent)}
@keyframes rtI{0%{opacity:0;transform:translateX(-8%)}8%,100%{opacity:1;transform:none}}
.tr{perspective:600px}
.tr .plane{position:relative;width:64%;height:62%;transform-style:preserve-3d;animation:trP 6s ease-in-out infinite}
.tr .plane .ui{position:absolute;inset:0;border-radius:6px;background:var(--panel);border:1.5px solid var(--stage-ink);box-shadow:0 20px 40px rgba(0,0,0,.2)}
.tr .plane .ui b{position:absolute;left:8%;height:8%;border-radius:2px;background:var(--stage-ink)}
.tr .plane .front{transform:translateZ(40px);animation:trF 6s ease-in-out infinite}
.tr .plane .back{transform:translateZ(-40px) translateX(14%);animation:trB 6s ease-in-out infinite}
.tr .plane .back b{background:var(--accent)}
@keyframes trP{0%,100%{transform:rotateX(18deg) rotateY(-28deg)}50%{transform:rotateX(14deg) rotateY(-20deg)}}
@keyframes trF{0%,35%{filter:blur(0);opacity:1}60%,85%{filter:blur(3px);opacity:.45}100%{filter:blur(0);opacity:1}}
@keyframes trB{0%,35%{filter:blur(3px);opacity:.45}60%,85%{filter:blur(0);opacity:1}100%{filter:blur(3px);opacity:.45}}
.ll .meter{position:absolute;left:8%;right:8%;bottom:12%;height:14%;display:flex;align-items:flex-end;gap:1%}
.ll .meter i{flex:1;background:var(--stage-ink);opacity:.6;animation:llM 4s ease-in-out infinite}
.ll .word2{font-size:9cqw;animation:llW 4s ease-in-out infinite}
@keyframes llM{0%,45%{height:35%}55%,90%{height:85%;background:var(--accent);opacity:1}100%{height:35%}}
@keyframes llW{0%,45%{transform:scale(1)}55%,90%{transform:scale(1.12)}100%{transform:scale(1)}}
.se .photo{position:absolute;inset:0;background:linear-gradient(140deg,#6b7f6a,#c9b99a 60%,#8a6f55)}
.se .ov{position:absolute;border:2px solid #fff;color:#fff;font:700 4cqw ui-monospace,Menlo,monospace;padding:1% 3%;animation:seO 3s steps(6,end) infinite}
.se .o1{left:10%;top:14%}.se .o2{right:10%;bottom:16%;animation-delay:.5s;background:rgba(255,255,255,.2)}
.se .arrow{position:absolute;left:30%;top:40%;width:40%;height:3px;background:#fff;transform-origin:left;transform:rotate(-12deg);animation:seA 3s steps(6,end) infinite}
@keyframes seO{0%{opacity:0;transform:translateY(6px)}20%,90%{opacity:1;transform:none}100%{opacity:0}}
@keyframes seA{0%,20%{transform:rotate(-12deg) scaleX(0)}45%,90%{transform:rotate(-12deg) scaleX(1)}100%{opacity:0}}
.bb .lay{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:8cqw}
.bb .la{background:var(--stage-ink);color:var(--stage);animation:bbA 4s cubic-bezier(.5,0,.5,1) infinite}
.bb .lb{background:var(--accent);color:#fff;animation:bbB 4s cubic-bezier(.5,0,.5,1) infinite}
@keyframes bbA{0%,30%{transform:scale(1);filter:blur(0)}50%{transform:scale(.7);filter:blur(8px);opacity:1}52%,100%{opacity:0}}
@keyframes bbB{0%,48%{opacity:0;transform:scale(1.3);filter:blur(8px)}50%{opacity:1}70%,100%{transform:scale(1);filter:blur(0);opacity:1}}
.drs .scene3{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4%;background:#111;color:#eee;animation:drsS 6s ease-in-out infinite}
.drs .scene3 span{font-size:6cqw;letter-spacing:.2em}
.drs .scene3 i{width:14%;height:2px;background:var(--accent)}
.drs .before3{position:absolute;inset:0;background:var(--accent);animation:drsB 6s steps(1,end) infinite}
@keyframes drsB{0%,30%{opacity:1}30.01%,100%{opacity:0}}
@keyframes drsS{0%,30%{opacity:0}36%,92%{opacity:1}100%{opacity:0}}
.ab svg{position:absolute;inset:0;width:100%;height:100%}
.ab .mover{position:absolute;width:9cqw;height:9cqw;border-radius:50%;background:var(--accent);offset-path:path('M 20 90 C 60 10, 160 10, 200 80');animation:abM 3.6s cubic-bezier(.4,0,.3,1) infinite}
.ab .smear{position:absolute;width:16cqw;height:6cqw;border-radius:50%;background:var(--accent);opacity:.35;offset-path:path('M 20 90 C 60 10, 160 10, 200 80');animation:abM 3.6s cubic-bezier(.4,0,.3,1) infinite;animation-delay:.08s}
@keyframes abM{0%{offset-distance:0%;transform:scale(1.4,.7)}50%{offset-distance:50%;transform:scale(1.6,.6)}100%{offset-distance:100%;transform:scale(1)}}
.wsy .cap2{position:absolute;bottom:14%;display:flex;gap:.4em;font-size:6cqw;font-weight:800}
.wsy .cap2 span{opacity:.35;animation:wsyW 3.6s steps(1,end) infinite}
.wsy .cap2 span:nth-child(2){animation-delay:-2.7s}.wsy .cap2 span:nth-child(3){animation-delay:-1.8s}.wsy .cap2 span:nth-child(4){animation-delay:-.9s}
.wsy .voice{position:absolute;top:16%;display:flex;gap:2%;align-items:center;height:30%;width:40%}
.wsy .voice i{flex:1;background:var(--accent);border-radius:2px;animation:wsyV .6s ease-in-out infinite alternate}
.wsy .voice i:nth-child(2){animation-delay:.1s}.wsy .voice i:nth-child(3){animation-delay:.2s}.wsy .voice i:nth-child(4){animation-delay:.3s}.wsy .voice i:nth-child(5){animation-delay:.15s}
@keyframes wsyW{0%,25%{opacity:1;color:var(--accent);transform:translateY(-8%)}25.01%,100%{opacity:.35;color:var(--stage-ink)}}
@keyframes wsyV{from{height:20%}to{height:100%}}
.mg .safe{position:absolute;inset:7%;border:1.5px dashed var(--accent);opacity:.8}
.mg .obj3{position:absolute;width:26%;height:40%;border-radius:6px;background:var(--stage-ink);animation:mgO 5s ease-in-out infinite}
.mg .bbox{position:absolute;inset:-6%;border:1.5px solid var(--accent)}
.mg .warn{position:absolute;right:8%;top:8%;font:700 3.4cqw ui-monospace,Menlo,monospace;color:var(--accent);animation:mgW 5s steps(1,end) infinite}
@keyframes mgO{0%,20%{left:36%;top:30%}50%,70%{left:70%;top:30%}100%{left:36%;top:30%}}
@keyframes mgW{0%,45%{opacity:0}50%,72%{opacity:1}72.01%,100%{opacity:0}}
.cel .depth{position:absolute;inset:0;background:linear-gradient(#cfd8dc,#ece6d8);animation:celD 8s ease-in-out infinite}
.cel .hill{position:absolute;left:-10%;right:-10%;bottom:0;height:40%;background:#8a9a7b;border-radius:50% 50% 0 0;animation:celH 8s ease-in-out infinite}
.cel .char{position:absolute;bottom:14%;width:16cqw;height:26cqw;animation:celC 1s steps(3,end) infinite}
.cel .char .hd{position:absolute;left:25%;top:0;width:50%;height:32%;border-radius:50%;background:#f1d2b0;border:2px solid #23201c}
.cel .char .bd{position:absolute;left:10%;right:10%;top:32%;bottom:0;background:var(--accent);border:2px solid #23201c;border-radius:30% 30% 10% 10%}
@keyframes celD{0%,100%{transform:translateX(-1%)}50%{transform:translateX(1%)}}
@keyframes celH{0%,100%{transform:translateX(2%)}50%{transform:translateX(-2%)}}
@keyframes celC{0%{transform:translateX(-14cqw) translateY(0)}50%{transform:translateX(0) translateY(-6%)}100%{transform:translateX(14cqw)}}
.clk .vp{position:absolute;left:6%;top:10%;width:40%;height:76%;border:1.5px solid var(--stage-ink);border-radius:4px;overflow:hidden}
.clk .ai{position:absolute;right:6%;top:10%;width:40%;height:76%;border:1.5px solid var(--accent);border-radius:4px;overflow:hidden}
.clk .tag2{position:absolute;top:3%;font:600 2.8cqw ui-monospace,Menlo,monospace;opacity:.7}
.clk .t1{left:6%}.clk .t2{right:6%}
.clk .cube{position:absolute;left:35%;top:35%;width:30%;height:30%;background:var(--stage-ink);animation:clkM 4s ease-in-out infinite}
.clk .ai .cube{background:var(--accent);border-radius:20%}
.clk .gridvp{position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 19%,rgba(0,0,0,.08) 19% 20%),repeating-linear-gradient(0deg,transparent 0 24%,rgba(0,0,0,.08) 24% 25%)}
@keyframes clkM{0%,100%{transform:translate(-30%,10%) rotate(0)}50%{transform:translate(40%,-15%) rotate(25deg)}}
.dt .plate{position:absolute;inset:0;background:linear-gradient(150deg,#3a4a5a,#8d7b68)}
.dt .word3{position:absolute;font-size:16cqw;color:#fff;letter-spacing:.04em;animation:dtW 6s ease-in-out infinite}
.dt .fg{position:absolute;bottom:0;width:30%;height:70%;background:#1c1a17;border-radius:40% 40% 0 0;left:36%;animation:dtF 6s ease-in-out infinite}
@keyframes dtW{0%,100%{transform:translateX(-12%)}50%{transform:translateX(12%)}}
@keyframes dtF{0%,100%{transform:translateX(-30%) scale(1)}50%{transform:translateX(30%) scale(1.05)}}
"""

MARKUP = {
 "word-slam": '<div class="pv ws"><span class="t sans w1">BIG</span><span class="t sans w2">BOLD</span><span class="t sans w3">NOW</span></div>',
 "word-swap": '<div class="pv wsw"><span class="t">Make </span><span class="slot"><b>videos</b><b>launches</b><b>stories</b></span></div>',
 "match-morph": '<div class="pv mm"><i class="o"></i><i class="sq"></i><i class="card"></i></div>',
 "metaphor": '<div class="pv mt"><span class="idea">IDEA</span><span class="bulb"><i></i></span></div>',
 "mascot": '<div class="pv mc"><div class="face"><i class="e l"></i><i class="e r"></i><i class="m"></i></div></div>',
 "alternation": '<div class="pv al"><div class="half a"><span class="t">PLAN</span></div><div class="half b"><i></i><i></i><i></i></div></div>',
 "accent": '<div class="pv acc"><span class="t">Only <em class="ac">one</em> thing moves</span></div>',
 "single-take": '<div class="pv st"><div class="world"><i style="left:5%"></i><i style="left:22%" class="r"></i><i style="left:40%"></i><i style="left:58%" class="r"></i><i style="left:76%"></i><i style="left:92%" class="r"></i></div></div>',
 "push-in": '<div class="pv pi"><div class="frame"><i class="dot"></i></div></div>',
 "pull-back": '<div class="pv pb"><div class="outer"><i class="code"></i><i class="code c2"></i><div class="inner"><span class="t">AD</span></div></div></div>',
 "whip": '<div class="pv wh"><div class="strip"><i></i><i class="b"></i><i></i><i class="b"></i></div></div>',
 "typing": '<div class="pv ty"><div class="bar line"><span class="txt"></span><i class="caret"></i></div></div>',
 "beat-pulse": '<div class="pv bp"><div class="shot s1"></div><div class="shot s2"></div><div class="shot s3"></div><div class="wave"></div></div>',
 "end-card": '<div class="pv ec"><div class="logo"></div><span class="cta">Get started</span><span class="url">studio.example</span></div>',
 "filmed-screen": '<div class="pv fs"><div class="mon"><div class="scr"><span class="t">PLAY</span></div><i class="stand"></i></div><div class="phone"></div></div>',
 "comments": '<div class="pv cm"><div class="c c1">prompts pls</div><div class="c c2">how did you make this?</div><div class="c c3 ac">Comment PROMPTS</div></div>',
 "karaoke": '<div class="pv kr"><div class="panel soft"></div><div class="cap"><span>make</span> <span>it</span> <span>clear</span></div></div>',
 "blur-fill": '<div class="pv bf"><div class="bgimg"></div><div class="still"></div></div>',
 "diagram": '<div class="pv dg"><div class="obj"></div><svg viewBox="0 0 160 90" preserveAspectRatio="none"><path d="M30 70 Q80 5 130 60" fill="none" stroke="var(--accent)" stroke-width="2.5" stroke-dasharray="160"/><circle cx="130" cy="60" r="4" fill="var(--accent)"/></svg></div>',
 "timeline": '<div class="pv tl"><div class="view"><span class="t">SCENE</span></div><div class="tracks"><i class="ph"></i><b></b><b class="b2"></b><b class="b3"></b></div></div>',
 "spring-pop": '<div class="pv sp"><span class="t sans">HERO</span><i class="hit"></i></div>',
 "captions": '<div class="pv cp"><div class="cap">Captions stay readable sound-off</div><div class="pic soft"></div><i class="mute"></i></div>',
 "scramble": '<div class="pv sc"><span class="t sans">MOTION</span></div>',
 "type-object": '<div class="pv to"><span class="t sans word">OPEN</span><div class="door line"></div></div>',
 "dark-to-light": '<div class="pv dl"><div class="dark"></div><span class="t">Reveal</span></div>',
 "wipe": '<div class="pv wp"><span class="t sans">REVEAL</span><div class="mask"></div></div>',
 "glow": '<div class="pv gl"><div class="blob"></div><span class="t">Glow</span></div>',
 "long-hold": '<div class="pv lh"><div class="orb"></div><div class="timer"><i></i></div></div>',
 "negative-space": '<div class="pv ns"><span class="small">less</span></div>',
 "silence": '<div class="pv si"><div class="bars"></div><span class="t key">Now.</span></div>',
 "overshoot": '<div class="pv os"><div class="track line"></div><div class="chip"></div></div>',
 "squash": '<div class="pv sq2"><div class="ball"></div><div class="floor"></div></div>',
 "cascade": '<div class="pv cs"><i></i><i></i><i></i><i></i><i></i></div>',
 "speed-ramp": '<div class="pv sr"><div class="road"></div><div class="car"></div></div>',
 "direction": '<div class="pv dr"><div class="p p1"><i></i></div><div class="p p2"><i></i></div><div class="p p3"><i></i></div></div>',
 "zoom-through": '<div class="pv zt"><div class="ring"></div><div class="next"><span class="t">NEXT</span></div></div>',
 "logo-morph": '<div class="pv lm"><div class="shape"></div></div>',
 "assembly": '<div class="pv as"><i class="a1"></i><i class="a2"></i><i class="a3"></i><i class="a4"></i></div>',
 "grid": '<div class="pv gd">' + "".join('<i class="cell" style="left:%d%%;top:%d%%;animation-delay:%.2fs"></i>' % (8 + c * 14.5, 12 + r * 27, (r * 6 + c) * 0.05) for r in range(3) for c in range(6)) + '</div>',
 "data-card": '<div class="pv dc"><span class="num sans">20M+</span><span class="sub">users, one canvas</span></div>',
 "count-up": '<div class="pv cu"><div class="roll"><div class="col"><span>0</span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6</span><span>7</span><span>8</span><span>9</span></div><div class="col c2"><span>0</span><span>4</span><span>8</span><span>2</span><span>6</span><span>0</span><span>3</span><span>7</span><span>1</span><span>5</span></div><div class="col c3"><span>0</span><span>9</span><span>3</span><span>7</span><span>1</span><span>5</span><span>8</span><span>2</span><span>6</span><span>4</span></div><span class="pct">%</span></div><div class="bars"><i></i><i></i><i></i><i></i></div></div>',
 "ui-float": '<div class="pv uf"><div class="screen"><i class="side"></i><i class="row"></i><i class="row r2"></i><i class="row r3"></i></div><div class="shadow"></div></div>',
 "layers": '<div class="pv ly"><i class="l1"></i><i class="l2"></i><i class="l3"></i><span class="sent">one layer per sentence</span></div>',
 "handmade": '<div class="pv hm"><div class="paper"></div><svg viewBox="0 0 200 110"><path d="M30 80 C 50 10, 90 10, 100 55 S 150 100, 172 30" fill="none" stroke="var(--stage-ink)" stroke-width="3" stroke-linecap="round" stroke-dasharray="300"/><circle cx="172" cy="30" r="6" fill="var(--accent)"/></svg></div>',
 "collage": '<div class="pv cg"><i class="cut k1"></i><i class="cut k2"></i><i class="cut k3"></i></div>',
 "screen-rec": '<div class="pv rc"><div class="win"><div class="chrome"><i></i><i></i><i></i></div><i class="page"></i><i class="page p2"></i><i class="page p3"></i><i class="cursor"></i></div></div>',
 "product-object": '<div class="pv po"><span class="word">PRETTY BUFF</span><div class="objwrap"><i class="arm al"></i><i class="arm ar"></i><i class="obj"></i></div></div>',
 "split": '<div class="pv bs"><div class="pane before">BEFORE</div><div class="pane after">AFTER</div><div class="handle"></div></div>',
 "interrupt": '<div class="pv pin"><span class="t norm">calm opening</span><div class="flash"></div><span class="bang">?!</span></div>',
 "claim": '<div class="pv cl"><span class="tag">FRAME 1</span><span class="t claim">Ship in a day.</span></div>',
 "loop": '<div class="pv lp"><div class="ring"></div><div class="dot"></div></div>',
 "morph-cta": '<div class="pv mcta"><div class="shape"></div><span class="btn">Try it free</span></div>',
 "diegetic": '<div class="pv dg2"><div class="cam"><div class="wall"></div><div class="sign">OPEN</div></div></div>',
 "name-split": '<div class="pv nsp"><span class="w">The Mighty</span><i class="obj"></i><span class="w">Mini</span></div>',
 "anchor": '<div class="pv fa"><div class="bgw b1"></div><div class="bgw b2"></div><div class="bgw b3"></div><div class="anchor"></div></div>',
 "prompt-output": '<div class="pv pto"><div class="out"></div><div class="composer line"><i></i></div></div>',
 "thinking": '<div class="pv th"><div class="dots"><i></i><i></i><i></i></div><span class="label">Thinking</span><span class="t done">Done.</span></div>',
 "receipts": '<div class="pv rm"><div class="card2">Press review</div><div class="card2 r2">★★★★★</div><div class="card2 r3">Featured</div></div>',
 "bookend": '<div class="pv bk"><div class="frame2"><span class="t">Launch day.</span></div></div>',
 "two-voice": '<div class="pv tv"><span class="a">Launch is</span><span class="b">tomorrow.</span></div>',
 "micro-type": '<div class="pv mi"><span class="tiny">Forged aluminium unibody</span></div>',
 "delayed-ident": '<div class="pv di"><div class="scene"></div><div class="ident"></div></div>',
 "drop": '<div class="pv dp"><div class="quiet"></div><div class="wall"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div>',
 "pump": '<div class="pv pu"><div class="blk"></div></div>',
 "whoosh": '<div class="pv gw"><i class="lane" style="top:35%"></i><i class="lane" style="top:65%"></i><i class="tick" style="left:25%"></i><i class="tick" style="left:50%"></i><i class="tick" style="left:75%"></i><i class="who" style="top:31%"></i><i class="who w2" style="top:61%"></i></div>',
 "sfx-cut": '<div class="pv sx"><div class="shot2 q1"></div><div class="shot2 q2"></div><div class="shot2 q3"></div><i class="sfx" style="left:33%"></i><i class="sfx" style="left:66%"></i><div class="kick"></div></div>',
 "foley": '<div class="pv fo"><div class="ball2"></div><span class="pop">pop</span></div>',
 "ui-percussion": '<div class="pv up"><i class="ctl k1"></i><i class="ctl k2"></i><i class="ctl k3"></i></div>',
 "messenger": '<div class="pv ms"><div class="thread"><div class="bub">Can you make the launch film?</div><div class="bub me b2">On it.</div><div class="bub typing3 b3">...</div></div></div>',
 "year-count": '<div class="pv yc"><span class="yr">1986</span><span class="yr yr2">2026</span><i class="stroke"></i></div>',
 "click-morph": '<div class="pv ck"><div class="shot3"></div><div class="pill2">Watch now</div><div class="cursor2"></div></div>',
 "reactions": '<div class="pv rt"><div class="list"><div class="item"><i></i>this transition is so clean</div><div class="item"><i></i>how is this made?</div><div class="item"><i></i>saving this</div><div class="item"><i></i>the sound design though</div></div></div>',
 "tilt-rack": '<div class="pv tr"><div class="plane"><div class="ui back"><b style="top:20%;width:60%"></b><b style="top:42%;width:40%"></b><b style="top:64%;width:52%"></b></div><div class="ui front"><b style="top:20%;width:50%"></b><b style="top:42%;width:70%"></b><b style="top:64%;width:36%"></b></div></div></div>',
 "loudness-lift": '<div class="pv ll"><span class="t word2">COMMIT</span><div class="meter">' + "".join("<i></i>" for _ in range(24)) + '</div></div>',
 "stepped": '<div class="pv se"><div class="photo"></div><div class="ov o1">FIG. 01</div><div class="arrow"></div><div class="ov o2">note: stepped 12 fps</div></div>',
 "blur-bridge": '<div class="pv bb"><div class="lay la">A</div><div class="lay lb">B</div></div>',
 "dark-reset": '<div class="pv drs"><div class="scene3"><span>ACT TWO</span><i></i></div><div class="before3"></div></div>',
 "arc-blocking": '<div class="pv ab"><svg viewBox="0 0 220 124" preserveAspectRatio="none"><path d="M 20 90 C 60 10, 160 10, 200 80" fill="none" stroke="var(--stage-ink)" stroke-width="1" stroke-dasharray="3 3" opacity=".5"/></svg><div class="smear"></div><div class="mover"></div></div>',
 "word-sync": '<div class="pv wsy"><div class="voice"><i></i><i></i><i></i><i></i><i></i></div><div class="cap2"><span>every</span><span>word</span><span>lands</span><span>on cue</span></div></div>',
 "margin-guard": '<div class="pv mg"><div class="safe"></div><div class="obj3"><div class="bbox"></div></div><span class="warn">MARGIN &lt; 3%</span></div>',
 "cel": '<div class="pv cel"><div class="depth"></div><div class="hill"></div><div class="char"><i class="hd"></i><i class="bd"></i></div></div>',
 "camera-lock": '<div class="pv clk"><span class="tag2 t1">PREVIS</span><span class="tag2 t2">AI PLATE</span><div class="vp"><div class="gridvp"></div><div class="cube"></div></div><div class="ai"><div class="cube"></div></div></div>',
 "depth-type": '<div class="pv dt"><div class="plate"></div><div class="word3 sans">DEPTH</div><div class="fg"></div></div>',
}

APP_JS = r"""
(function(){
"use strict";
var LIB = JSON.parse(document.getElementById("library-data").textContent);
var PREVIEWS = JSON.parse(document.getElementById("preview-data").textContent);
var F = LIB.families;
var grid = document.getElementById("grid");
var search = document.getElementById("search");
var pills = document.getElementById("pills");
var shown = document.getElementById("shown");
var state = {q: "", cluster: "all"};

function esc(s){return String(s == null ? "" : s).replace(/[&<>"']/g, function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c];});}

function fmtTime(t){ if (t == null) return ""; t = Number(t); var m = Math.floor(t / 60), s = (t - m * 60); return m + ":" + (s < 10 ? "0" : "") + s.toFixed(1); }

function card(f, idx){
  var pv = PREVIEWS[f.preview] || PREVIEWS["spring-pop"];
  var ex = (f.examples || []).map(function(e){
    return '<li><a href="' + esc(e.url) + '" target="_blank" rel="noopener">' + esc(e.creator || "Reference") + '</a>' +
      (e.timestamp_s != null ? ' <span>at ' + esc(fmtTime(e.timestamp_s)) + '</span>' : '') + ': ' + esc(e.what) + '</li>';
  }).join("");
  return '<article class="card" data-id="' + esc(f.id) + '" id="' + esc(f.id) + '">' +
    '<div class="stage" data-preview="' + esc(f.preview) + '">' + pv +
      '<span class="lbl">' + esc(f.preview.replace(/-/g, " ")) + '</span>' +
      '<button class="replay" type="button" title="Replay preview">Replay</button></div>' +
    '<div class="body">' +
      '<div class="kicker">' + String(idx + 1).padStart(2, "0") + ' / ' + esc(f.cluster) + '</div>' +
      '<h2>' + esc(f.name) + '</h2>' +
      '<p class="why">' + esc(f.why_it_works) + '</p>' +
      '<details><summary>Details, references, and prompt</summary><dl>' +
        '<dt>Description</dt><dd>' + esc(f.description) + '</dd>' +
        '<dt>Timing and pacing</dt><dd>' + esc(f.timing_pacing) + '</dd>' +
        '<dt>When to use</dt><dd>' + esc(f.use_when) + '</dd>' +
        '<dt>When to avoid</dt><dd>' + esc(f.avoid_when) + '</dd>' +
        (ex ? '<dt>References</dt><dd><ul>' + ex + '</ul></dd>' : '') +
      '</dl><div class="prompt"><button class="btn copy" type="button">Copy</button>' + esc(f.prompt) + '</div>' +
      '</details>' +
    '</div></article>';
}

function haystack(f){
  return [f.id, f.name, f.cluster, f.category, f.description, f.why_it_works, f.use_when, f.avoid_when, f.timing_pacing, (f.aliases || []).join(" "),
    (f.examples || []).map(function(e){return e.creator + " " + e.what;}).join(" ")].join(" ").toLowerCase();
}
F.forEach(function(f){ f._h = haystack(f); });

function render(){
  var terms = state.q.toLowerCase().split(/\s+/).filter(Boolean);
  var list = F.filter(function(f){
    if (state.cluster !== "all" && f.cluster !== state.cluster) return false;
    return terms.every(function(t){ return f._h.indexOf(t) !== -1; });
  });
  grid.innerHTML = list.length ? list.map(function(f){ return card(f, F.indexOf(f)); }).join("") : '<p class="empty">No technique families match this search.</p>';
  shown.textContent = list.length === F.length ? F.length + " technique families" : list.length + " of " + F.length + " technique families";
  Array.prototype.forEach.call(pills.querySelectorAll(".pill"), function(p){ p.setAttribute("aria-pressed", String(p.dataset.cluster === state.cluster)); });
}

var counts = {};
F.forEach(function(f){ counts[f.cluster] = (counts[f.cluster] || 0) + 1; });
var clusters = Object.keys(counts).sort();
pills.innerHTML = '<button class="pill" type="button" data-cluster="all">All<span>' + F.length + '</span></button>' +
  clusters.map(function(c){ return '<button class="pill" type="button" data-cluster="' + esc(c) + '">' + esc(c) + '<span>' + counts[c] + '</span></button>'; }).join("");
pills.addEventListener("click", function(ev){
  var b = ev.target.closest(".pill"); if (!b) return;
  state.cluster = b.dataset.cluster; render();
});
search.addEventListener("input", function(){ state.q = search.value; render(); });

grid.addEventListener("click", function(ev){
  var r = ev.target.closest(".replay");
  if (r){
    var st = r.closest(".stage");
    st.classList.add("replay"); void st.offsetWidth; st.classList.remove("replay");
    return;
  }
  var c = ev.target.closest(".copy");
  if (c){
    var text = c.parentNode.textContent.replace(/^Copy/, "").trim();
    var done = function(){ c.textContent = "Copied"; setTimeout(function(){ c.textContent = "Copy"; }, 1200); };
    if (navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(text).then(done, function(){ fallbackCopy(text); done(); }); }
    else { fallbackCopy(text); done(); }
  }
});
function fallbackCopy(text){
  var ta = document.createElement("textarea"); ta.value = text; document.body.appendChild(ta); ta.select();
  try { document.execCommand("copy"); } catch (e) {}
  document.body.removeChild(ta);
}

var pauseBtn = document.getElementById("pause");
pauseBtn.addEventListener("click", function(){
  var paused = document.body.classList.toggle("paused");
  pauseBtn.setAttribute("aria-pressed", String(paused));
  pauseBtn.textContent = paused ? "Play previews" : "Pause previews";
});

var themeBtn = document.getElementById("theme");
function setTheme(t){
  document.documentElement.setAttribute("data-theme", t);
  themeBtn.textContent = t === "dark" ? "Light mode" : "Dark mode";
  try { localStorage.setItem("mel-gallery-theme", t); } catch (e) {}
}
var saved = null;
try { saved = localStorage.getItem("mel-gallery-theme"); } catch (e) {}
setTheme(saved || (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
themeBtn.addEventListener("click", function(){
  setTheme(document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark");
});

render();
if (location.hash){ var el = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (el){ var d = el.querySelector("details"); if (d) d.open = true; el.scrollIntoView(); } }
})();
"""

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Motion Edit Lab: Technique Gallery</title>
<meta name="description" content="Interactive gallery of __COUNT__ reverse-engineered motion technique families with animated previews.">
<style>__CSS__
__PREVIEWS__</style>
</head>
<body>
<header class="top"><div class="wrap">
  <div class="bar">
    <h1 class="brand"><small>Motion Edit Lab</small>Technique Gallery</h1>
    <span class="badge" id="shown">__COUNT__ technique families</span>
    <label class="search"><input id="search" type="search" placeholder="Search techniques, uses, references..." aria-label="Search technique families"></label>
    <button class="btn" id="pause" type="button" aria-pressed="false">Pause previews</button>
    <button class="btn" id="theme" type="button">Dark mode</button>
    <a class="btn" id="studio-link" href="../" hidden>Review Studio</a>
  </div>
  <nav class="pills" id="pills" aria-label="Filter by cluster"></nav>
</div></header>
<main class="wrap"><div class="grid" id="grid"></div></main>
<footer><div class="wrap">__COUNT__ technique families reverse-engineered from __VIDEOS__ reference videos. Hover a preview and press Replay to restart it. Works offline.</div></footer>
<script type="application/json" id="library-data">__DATA__</script>
<script type="application/json" id="preview-data">__MARKUP__</script>
<script>__APP__
if (location.protocol !== "file:") { document.getElementById("studio-link").hidden = false; }
</script>
</body>
</html>
"""


def build(lib: dict) -> str:
    data = json.dumps(lib, ensure_ascii=False).replace("</", "<\\/")
    markup = json.dumps(MARKUP, ensure_ascii=False).replace("</", "<\\/")
    out = (PAGE.replace("__CSS__", CSS).replace("__PREVIEWS__", PREVIEWS)
           .replace("__APP__", APP_JS).replace("__DATA__", data).replace("__MARKUP__", markup)
           .replace("__COUNT__", str(len(lib["families"])))
           .replace("__VIDEOS__", str(lib.get("reference_video_count", ""))))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build the offline technique gallery from library/techniques.json")
    ap.add_argument("--library", default=DEFAULT_LIBRARY, help="technique library JSON (default library/techniques.json)")
    ap.add_argument("--out", default=DEFAULT_OUT, help="output HTML (default gallery/index.html)")
    ap.add_argument("--check", action="store_true", help="validate the library and exit without writing")
    args = ap.parse_args(argv)
    try:
        with open(args.library, encoding="utf-8") as fh:
            lib = json.load(fh)
    except (OSError, ValueError) as exc:
        print("error: cannot read library: %s" % exc, file=sys.stderr)
        return 2
    problems = validate(lib)
    missing = sorted({f.get("preview") for f in lib.get("families", [])} - set(MARKUP))
    if missing:
        problems.append("no preview defined for: " + ", ".join(missing))
    if problems:
        for p in problems:
            print("problem: " + p, file=sys.stderr)
        return 1
    if args.check:
        print("ok: %d families, library valid" % len(lib["families"]))
        return 0
    html_out = build(lib)
    if EM_DASH in html_out:
        print("problem: generated gallery contains em dashes", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(html_out)
    print("wrote %s (%d families, %d bytes)" % (os.path.relpath(args.out, REPO) if args.out.startswith(REPO) else args.out,
                                              len(lib["families"]), len(html_out.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
