#!/usr/bin/env python3
"""Render every data/YYYY-MM-DD.json into the HMI Daily archive page.
  python3 build.py            -> fragment (Claude Artifact)
  python3 build.py standalone -> full document -> index.html
"""
import json, os, sys, glob, html
from datetime import date as _date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

# fallback panel colours, keyed by category
# one hue per category — pill colour and photo-fallback panel
CAT = {
    "micromobility": "#E5342A",   # the desk's own beat rides the red
    "cockpit":       "#7B5CF0",
    "interaction":   "#17A472",
    "ai":            "#DB3A9C",
    "design":        "#E07A18",
    "visual":        "#2E6BE6",   # graphic / 2D / motion graphics
    "industrial":    "#B08900",   # product & industrial design, CMF
    "motion":        "#0FA3B1",   # motion design, title sequences, brand films, UI animation
    "realtime":      "#8A2BE2",   # game graphics, engines, shaders, real-time rendering, XR
}
DEFAULT_CAT = "#5B5750"


def cat_colour(tag):
    return CAT.get((tag or "").strip().lower(), DEFAULT_CAT)

CSS = """
:root{
  --ground:#E3E2DD; --paper:#E3E2DD; --ink:#111110; --muted:#6A6862;
  --rule:#111110; --hair:#111110; --red:#E5342A; --onred:#FFFFFF;
  --footer:#151513; --footer-ink:#E3E2DD; --shade:#D7D6D0;
}
@media (prefers-color-scheme:dark){
  :root:not([data-theme="light"]){
    --ground:#111110; --paper:#111110; --ink:#EDEBE4; --muted:#918D83;
    --rule:#EDEBE4; --hair:#EDEBE4; --red:#FF4A3D; --onred:#141412;
    --footer:#080807; --footer-ink:#EDEBE4; --shade:#1E1D1A;
  }
}
:root[data-theme="dark"]{
  --ground:#111110; --paper:#111110; --ink:#EDEBE4; --muted:#918D83;
  --rule:#EDEBE4; --hair:#EDEBE4; --red:#FF4A3D; --onred:#141412;
  --footer:#080807; --footer-ink:#EDEBE4; --shade:#1E1D1A;
}
*{box-sizing:border-box}
body{
  margin:0; background:var(--ground); color:var(--ink);
  font-family:"Helvetica Neue",Helvetica,-apple-system,BlinkMacSystemFont,Arial,"PingFang SC","Hiragino Sans GB","Apple SD Gothic Neo","Malgun Gothic",sans-serif;
  font-size:15px; line-height:1.55; -webkit-font-smoothing:antialiased;
}
img{max-width:100%; display:block}
.sheet{max-width:1180px; margin:0 auto}
.shell{max-width:1180px; margin:0 auto; padding:0 34px}
@media (max-width:700px){ .shell{padding:0 20px} }

.top{
  display:flex; align-items:center; justify-content:space-between; gap:14px;
  padding:22px 0 6px; flex-wrap:wrap;
  font-size:10px; font-weight:700; letter-spacing:.16em; text-transform:uppercase;
}
@media (max-width:700px){
  .top{gap:12px; padding:18px 0 4px}
}
.top .wordmark{font-family:"Archivo Black",Impact,sans-serif; font-size:15px; letter-spacing:.02em}
.masthead{padding:46px 0 36px; text-align:center; border-bottom:1px solid var(--ink)}
.masthead h1{
  font-family:"Archivo Black",Impact,sans-serif; margin:0;
  font-size:clamp(36px,7.6vw,78px); line-height:.9; letter-spacing:-.035em;
  text-transform:uppercase; text-wrap:balance;
}
.masthead .kicker{
  margin-top:9px; font-size:9.5px; font-weight:600; letter-spacing:.18em;
  text-transform:uppercase; color:var(--muted);
}
@media (max-width:700px){ .masthead{padding:30px 0 22px} }

/* ---- category filter ---- */
.fwrap{border-bottom:1px solid var(--ink); display:none}
@media (max-width:700px){ .fwrap{display:block} }
.filters{
  display:flex; gap:22px; justify-content:center; align-items:center; flex-wrap:wrap;
  padding:14px 0;
}
.filters button{
  appearance:none; cursor:pointer; background:transparent; border:0; border-radius:999px;
  color:var(--ink); font:inherit; font-size:10px; font-weight:600;
  letter-spacing:.13em; text-transform:uppercase; padding:0; white-space:nowrap;
  transition:color .12s;
}
.filters button:hover{color:var(--red)}
.filters button[aria-pressed="true"]{
  background:var(--ink); color:var(--ground);
  padding:7px 14px; font-weight:700;
}
.filters button[data-f]:not([data-f=""])[aria-pressed="true"]{
  background:var(--cat); color:#fff;
}
@media (max-width:700px){
  .filters{flex-wrap:nowrap; overflow-x:auto; justify-content:flex-start;
           -webkit-overflow-scrolling:touch; padding:12px 20px; gap:20px;
           margin-left:-20px; margin-right:-20px;
           scrollbar-width:none}
  .filters::-webkit-scrollbar{display:none}
}

/* ---- filtered view: one uniform grid ---- */
html[data-filter="micromobility"] article:not([data-tag="micromobility"]){display:none}
html[data-filter="cockpit"] article:not([data-tag="cockpit"]){display:none}
html[data-filter="interaction"] article:not([data-tag="interaction"]){display:none}
html[data-filter="ai"] article:not([data-tag="ai"]){display:none}
html[data-filter="design"] article:not([data-tag="design"]){display:none}
html[data-filter="visual"] article:not([data-tag="visual"]){display:none}
html[data-filter="industrial"] article:not([data-tag="industrial"]){display:none}
html[data-filter="motion"] article:not([data-tag="motion"]){display:none}
html[data-filter="realtime"] article:not([data-tag="realtime"]){display:none}
html[data-filter] .band,html[data-filter] .col,html[data-filter] .duo,html[data-filter] .rest{display:contents}
html[data-filter] .day{padding-top:26px; display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:34px 28px}
html[data-filter] .day article{border:0; padding:0}
html[data-filter] .ph{aspect-ratio:3/2}
html[data-filter] .hl{font-size:19px; line-height:1.18}
html[data-filter] .tx{font-size:12.5px}
html[data-filter] .col.side ~ *{text-align:left}
html[data-filter] .tagrow{margin-left:0; margin-right:0; justify-content:flex-start}
html[data-filter] article{text-align:left}

/* ---- date band ---- */
.day{padding:6px 0 12px}
.day + .day{padding-top:34px}
.day + .day{border-top:2px solid var(--ink)}
.dayhead{display:flex; align-items:baseline; gap:14px; margin-bottom:24px}
.dayhead h2{
  font-family:"Archivo Black",Impact,sans-serif; margin:0;
  font-size:clamp(17px,2.1vw,22px); letter-spacing:-.01em;
  font-variant-numeric:tabular-nums; text-transform:uppercase;
}
.dayhead .rule{flex:1; height:1px; background:var(--hair)}
.dayhead .meta{
  font-size:9.5px; font-weight:700; letter-spacing:.15em; text-transform:uppercase;
  color:var(--muted); white-space:nowrap;
}

/* ---- newspaper grid: lead | middle | narrow rail ---- */
.band{
  display:grid; grid-template-columns:1.62fr 1fr .78fr; gap:0;
}
.col{padding:22px 26px 30px; border-left:1px solid var(--hair); min-width:0}
.col:first-child{padding-left:0; border-left:0}
.col:last-child{padding-right:0}
.col.mid,.col.side{display:grid; gap:24px; align-content:start}
.col.mid > article + article{border-top:1px solid var(--hair); padding-top:24px}
.col.side{text-align:center}
.col.side .tagrow{margin-left:auto; margin-right:auto; display:flex; justify-content:center}
.col.side .tx{margin-left:auto; margin-right:auto}
.col.side > article + article{border-top:1px solid var(--hair); padding-top:24px}
.duo{
  display:grid; grid-template-columns:1fr 1.25fr; gap:0;
  border-top:1px solid var(--hair); margin-top:28px;
}
.duo > article{padding:22px 0 0}
.duo > article + article{border-left:1px solid var(--hair); padding-left:24px; margin-left:24px}
.a-duo .hl{font-size:19px; line-height:1.18}
.a-duotx .hl{font-size:clamp(21px,2.2vw,27px); line-height:1.12}
.ph-duo{aspect-ratio:4/3}

/* ---- lower well: ragged newsprint columns ---- */
.rest{
  columns:4; column-gap:28px; column-rule:1px solid var(--hair);
  border-top:1px solid var(--ink); padding-top:22px; margin-top:6px;
}
.rest > article{break-inside:avoid; padding:0 0 26px; margin-bottom:2px;
  border-bottom:1px solid var(--hair)}
.rest .ph{aspect-ratio:auto}
.rest .ph.fb{aspect-ratio:4/5}
.a-foot .hl{font-size:17px; line-height:1.2}
@media (max-width:980px){
  .band{grid-template-columns:1.3fr 1fr}
  .col.side{grid-column:1 / -1; grid-template-columns:1fr 1fr 1fr;
            border-left:0; padding:16px 0 0; border-top:1px solid var(--hair)}
  .col.side > article + article{border-top:0; border-left:1px solid var(--hair);
            padding-top:0; padding-left:18px}
  .duo{grid-template-columns:1fr}
  .duo > article + article{border-left:0; padding-left:0; margin-left:0;
    border-top:1px solid var(--hair); margin-top:20px}
  .rest{columns:2}
}
@media (max-width:660px){
  .day{columns:2; column-gap:20px; column-rule:1px solid var(--hair)}
  .band,.col.mid,.col.side,.duo,.rest{display:contents}
  .col{padding:0; border:0}
  .col.lead{display:block; column-span:all; padding:22px 0 28px}
  .col.mid > article,.col.side > article,.duo > article,.rest > article{
    display:block; break-inside:avoid; text-align:left;
    border-top:1px solid var(--ink); border-bottom:0; border-left:0;
    padding:14px 0 24px; margin:0;
  }
  .col.side .tagrow{margin:0 0 10px; display:inline-flex; justify-content:flex-start}
}

/* ---- trade-show special: directly under the lead, before the rest of the paper ---- */
.daytop{
  display:grid; grid-template-columns:1.62fr 1fr; align-items:start;
  grid-template-areas:"lead companion" "show show";
}
.daytop .col.lead{grid-area:lead}
.daytop .col.mid{grid-area:companion}
.daytop .showstack{grid-area:show; min-width:0}
.daytop.solo{grid-template-columns:1fr; grid-template-areas:"lead" "show"}
.showband{
  margin:8px 0 10px; padding:18px 18px 6px;
  background:var(--ink); color:var(--ground); border-radius:6px;
}
.showtitle{
  display:flex; flex-wrap:wrap; align-items:baseline; gap:6px 12px; margin:0;
  font-family:"Archivo Black",Impact,sans-serif;
  font-size:clamp(22px,2.6vw,34px); line-height:1.05; letter-spacing:-.02em;
  text-transform:uppercase;
}
.showmark{color:var(--red)}
.showdot{color:var(--red)}
.showname{min-width:0; overflow-wrap:anywhere}
.showtitle .lk{display:none}
.showtitle .lk.en{display:inline}
html[data-lang="zh"] .showtitle .lk{display:none}
html[data-lang="zh"] .showtitle .lk.zh{display:inline}
html[data-lang="ko"] .showtitle .lk{display:none}
html[data-lang="ko"] .showtitle .lk.ko{display:inline}
.showcards{
  display:grid; grid-template-columns:repeat(4,minmax(0,1fr));
  gap:18px 16px; margin-top:16px;
}
.showband article{min-width:0; padding-bottom:14px}
.showband .ph{border-radius:4px}
.showband .hl{
  font-size:clamp(17px,1.4vw,22px); line-height:1.14; color:var(--ground);
  overflow-wrap:break-word;
}
.showband .tx{color:var(--ground); opacity:.84; max-width:none; overflow-wrap:break-word}
.showband .tag{color:var(--ground); border-color:currentColor}
.showband .adate{color:var(--ground); opacity:.62}
.showband .heart,.showband .skip{color:var(--ground)}
.showband .skip{opacity:.72}
.showband .skip:hover,.showband .skip[aria-pressed="true"]{color:var(--ground); opacity:1}
.showband .heart:hover,.showband .heart[aria-pressed="true"]{color:var(--red)}
.ph-show{aspect-ratio:3/2}
html:not([data-lang="zh"]):not([data-lang="ko"]) .showband .tx.en,
html[data-lang="zh"] .showband .tx.zh,
html[data-lang="ko"] .showband .tx.ko{
  display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:4; overflow:hidden;
}
@media (max-width:980px){
  .showcards{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media (max-width:660px){
  .day.has-show{columns:auto}
  .day.has-show .daytop{display:flex; flex-direction:column}
  .day.has-show .col.lead{column-span:none; padding:18px 0 4px}
  .day.has-show .col.mid{display:block; text-align:left; border-left:0; padding:0}
  .day.has-show .col.mid > article{
    display:block; text-align:left; border-top:1px solid var(--ink); border-left:0;
    padding:14px 0 22px; margin:0;
  }
  .showband{margin:4px 0 8px; padding:16px 14px 4px}
  .showcards{grid-template-columns:minmax(0,1fr)}
  .showtitle{font-size:26px}
}
html[data-filter] .daytop,
html[data-filter] .showstack,
html[data-filter] .showband,
html[data-filter] .showcards{display:contents}
html[data-filter] .showtitle{display:none}

/* ---- photos ---- */
.ph{margin:0 0 14px; overflow:hidden; background:var(--shade)}
.ph img{width:100%; height:100%; object-fit:cover}
.ph-lead{aspect-ratio:16/9}
.ph-mid{aspect-ratio:4/3}
.ph-side{aspect-ratio:1/1}
.ph-foot{aspect-ratio:3/2}
.ph.fb{display:flex; align-items:flex-end; padding:10px}
.ph.fb span{
  font-family:"Archivo Black",Impact,sans-serif; text-transform:uppercase;
  line-height:.86; letter-spacing:-.02em; word-break:break-word;
}
.ph-lead.fb span{font-size:clamp(26px,3.6vw,44px)}
.ph-mid.fb span{font-size:21px}
.ph-side.fb span{font-size:15px}
.ph-foot.fb span{font-size:19px}

/* ---- pills ---- */
.tagrow{display:inline-flex; align-items:center; gap:7px; margin-bottom:10px}
.tag{
  display:inline-flex; align-items:center;
  background:transparent; color:var(--ink);
  border:1.5px solid var(--cat,var(--red));
  font-size:10px; font-weight:600; letter-spacing:.05em; text-transform:uppercase;
  padding:6px 13px; border-radius:999px; line-height:1;
}

/* ---- headlines & text ---- */
.hl{
  font-family:"Noto Serif Display","Times New Roman","Iowan Old Style",Georgia,"Songti SC","Apple SD Gothic Neo",serif;
  font-weight:550; font-stretch:80%; margin:0 0 10px;
  line-height:1.08; letter-spacing:-.01em; text-wrap:balance;
}
.a-lead .hl{font-size:clamp(30px,3.9vw,44px); line-height:1.05; margin-bottom:12px}
.a-mid .hl{font-size:clamp(20px,2.2vw,26px); line-height:1.14}
.a-side .hl{font-size:17px; line-height:1.2}
.tx{display:none; margin:0; max-width:60ch; color:var(--ink)}
.tx.en{display:block}
html[data-lang="zh"] .tx.en,html[data-lang="ko"] .tx.en{display:none}
html[data-lang="zh"] .tx.zh{display:block}
html[data-lang="ko"] .tx.ko{display:block}
.a-lead .tx{font-size:14px; line-height:1.6; color:var(--muted)}
.a-mid .tx{font-size:13px; line-height:1.55; color:var(--muted)}
.a-foot .tx,.a-side .tx{font-size:12.5px; line-height:1.5; color:var(--muted)}
/* the reference runs headline-only in the narrow cells; keep that in English,
   but show the translated line when a reader picks 中文 / 한국어 */
html:not([data-lang="zh"]):not([data-lang="ko"]) .a-side .tx,
html:not([data-lang="zh"]):not([data-lang="ko"]) .a-mid .tx,
html:not([data-lang="zh"]):not([data-lang="ko"]) .a-foot .tx{display:none}
@media (max-width:660px){
  .hl{font-weight:600}
  .a-lead .hl{font-size:34px; line-height:1.04}
  .a-lead .tx{font-size:15.5px}
  .a-mid .hl,.a-side .hl,.a-foot .hl{font-size:20px; line-height:1.18}
  .a-mid .tx{font-size:14px}
  .ph-mid,.ph-side,.ph-foot{aspect-ratio:auto}
  .ph-mid.fb,.ph-side.fb,.ph-foot.fb{aspect-ratio:4/5}
  .tag{font-size:9.5px; padding:6px 12px}
  .filters button{font-size:10.5px}
  .src{font-size:10px}
}

.ctrls{position:relative}
.menubtn{
  appearance:none; cursor:pointer; background:transparent; border:1px solid var(--ink);
  border-radius:999px; width:34px; height:28px; padding:0;
  display:inline-flex; align-items:center; justify-content:center; color:var(--ink);
}
.menubtn:hover{background:var(--shade)}
.menubtn svg{width:14px; height:14px; display:block}
.menu{
  position:absolute; right:0; top:calc(100% + 10px); z-index:60;
  background:var(--ground); border:1px solid var(--ink);
  padding:16px; display:grid; gap:14px; min-width:216px;
  box-shadow:0 10px 28px rgba(0,0,0,.14); text-align:left;
}
.menu[hidden]{display:none}
.menu-team{
  border-top:1px solid var(--hair); padding-top:13px; display:grid; gap:6px;
}
.menu-team .dedication{
  font-family:"Noto Serif Display","Times New Roman",Georgia,serif; font-style:italic;
  font-size:13px; color:var(--ink); text-transform:none; letter-spacing:0;
}
.menu-team .team-names{
  font-size:10.5px; font-weight:600; letter-spacing:.05em; color:var(--muted);
  text-transform:uppercase; line-height:1.7;
}
.menu .mlabel{
  display:block; font-size:9px; font-weight:700; letter-spacing:.16em;
  text-transform:uppercase; color:var(--muted); margin-bottom:7px;
}
.langsw{display:flex; gap:0; border:1px solid var(--ink); border-radius:999px; overflow:hidden}
.langsw button{flex:1 1 0}
.langsw button{
  appearance:none; border:0; background:transparent; color:var(--ink); cursor:pointer;
  font:inherit; font-size:9.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase;
  padding:5px 10px; line-height:1.4; text-align:center; white-space:nowrap;
}
.langsw button + button{border-left:1px solid var(--ink)}
.langsw button[aria-pressed="true"]{background:var(--red); color:var(--onred)}
.langsw button:hover:not([aria-pressed="true"]){background:var(--shade)}
.themesw{
  appearance:none; cursor:pointer; font:inherit; font-size:9.5px; font-weight:700;
  letter-spacing:.12em; text-transform:uppercase; padding:5px 12px; line-height:1.4;
  border:1px solid var(--ink); border-radius:999px;
  background:transparent; color:var(--ink);
}
.themesw:hover{background:var(--shade)}
.top .ctrls{display:flex; align-items:center; gap:10px}
.src{
  display:inline-block; margin-top:9px; color:var(--red); text-decoration:none;
  font-size:9.5px; font-weight:700; letter-spacing:.1em; text-transform:uppercase;
  border-bottom:1px solid transparent; padding-bottom:1px;
}
.src:hover,.src:focus-visible{border-bottom-color:var(--red)}
.adate{
  display:block; margin-top:7px; font-size:9px; font-weight:600;
  letter-spacing:.14em; color:var(--muted); font-variant-numeric:tabular-nums;
}
.col.side .adate{text-align:center}
@media (max-width:660px){ .col.side .adate{text-align:left} }
:focus-visible{outline:2px solid var(--red); outline-offset:3px}

.morebar{
  display:block; margin:26px 0 8px; padding:15px; border-radius:999px;
  background:var(--ink); color:var(--ground); text-decoration:none; text-align:center;
  font-size:10px; font-weight:700; letter-spacing:.2em; text-transform:uppercase;
}
.morebar:hover{background:var(--red); color:#fff}
/* ---- edition date bar + calendar ---- */
.datebar{display:flex; align-items:center; justify-content:center; gap:10px; margin:34px 0 4px; padding-top:22px; border-top:1px solid var(--ink); position:relative}
.datebar a,.datebar button{
  appearance:none; cursor:pointer; background:transparent; border:1px solid var(--ink); border-radius:999px;
  color:var(--ink); font:inherit; font-size:10px; font-weight:700; letter-spacing:.14em; text-transform:uppercase;
  padding:6px 12px; line-height:1.4; text-decoration:none; display:inline-flex; align-items:center; gap:6px;
}
.datebar a:hover,.datebar button:hover{background:var(--shade)}
.datebar a[aria-disabled="true"]{opacity:.3; pointer-events:none}
.datebar .arrow{padding:6px 10px}
.datebar .cur{font-variant-numeric:tabular-nums; letter-spacing:.1em}
.datebar .cur svg{width:13px; height:13px; display:block; stroke:currentColor; stroke-width:1.8; fill:none}
.cal{
  position:absolute; bottom:calc(100% + 10px); left:50%; transform:translateX(-50%); z-index:70;
  background:var(--ground); border:1px solid var(--ink); padding:14px; width:292px;
  box-shadow:0 10px 28px rgba(0,0,0,.14); text-align:left;
}
.cal[hidden]{display:none}
.calhead{display:flex; align-items:center; justify-content:space-between; margin-bottom:10px}
.calhead .mon{font-family:"Archivo Black",Impact,sans-serif; font-size:13px; letter-spacing:.04em; text-transform:uppercase}
.calhead button{appearance:none; cursor:pointer; background:transparent; border:1px solid var(--ink); border-radius:999px;
  color:var(--ink); width:28px; height:24px; font:inherit; font-size:12px; line-height:1; padding:0}
.calhead button:hover{background:var(--shade)}
.calgrid{display:grid; grid-template-columns:repeat(7,1fr); gap:3px}
.calgrid .wd{font-size:8.5px; font-weight:700; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); text-align:center; padding:3px 0 5px}
.calgrid .d{aspect-ratio:1; display:flex; align-items:center; justify-content:center; font-size:12px;
  color:var(--muted); border-radius:999px; text-decoration:none; font-variant-numeric:tabular-nums}
.calgrid .d.has{color:var(--ink); font-weight:700; border:1.5px solid var(--ink)}
.calgrid .d.has:hover{background:var(--ink); color:var(--ground)}
.calgrid .d.now{background:var(--red); color:var(--onred); border-color:var(--red)}
.calgrid .d.off{opacity:.35}
.calfoot{margin-top:10px; padding-top:9px; border-top:1px solid var(--hair); display:flex; justify-content:space-between;
  font-size:9px; font-weight:700; letter-spacing:.12em; text-transform:uppercase; color:var(--muted)}
.calfoot a{color:var(--red); text-decoration:none}

/* ---- top nav (Daily / Weekly / My) ---- */
.topnav{display:flex; gap:18px; align-items:center}
.topnav a{color:var(--ink); text-decoration:none; padding-bottom:2px; border-bottom:1.5px solid transparent}
.topnav a:hover{color:var(--red)}
.topnav a[aria-current="page"]{border-bottom-color:var(--red)}
.topnav .badge{
  display:inline-block; min-width:16px; padding:1px 5px; margin-left:4px; border-radius:999px;
  background:var(--red); color:var(--onred); font-size:9px; text-align:center; line-height:1.4;
}
.topnav .badge:empty{display:none}

/* ---- hearts ---- */
.acts{display:flex; align-items:center; gap:14px; margin-top:9px}
.acts .src{margin-top:0}
.col.side .acts{justify-content:center}
@media (max-width:660px){ .col.side .acts{justify-content:flex-start} }
html[data-filter] .col.side .acts{justify-content:flex-start}
.heart{
  appearance:none; cursor:pointer; background:transparent; border:0; padding:8px; margin:-8px;
  display:inline-flex; align-items:center; gap:5px; color:var(--muted);
  font:inherit; font-size:10px; font-weight:700; letter-spacing:.08em; line-height:1;
  transition:color .12s, transform .12s;
}
.heart svg{width:15px; height:15px; display:block; fill:none; stroke:currentColor; stroke-width:1.8; stroke-linejoin:round}
.heart:hover{color:var(--red)}
.heart[aria-pressed="true"]{color:var(--red)}
.heart[aria-pressed="true"] svg{fill:currentColor}
.heart.pop{transform:scale(1.25)}
.heart .cnt:empty{display:none}
a.vid{display:block; position:relative; color:inherit}
.ph{position:relative}
.ph .play{position:absolute; left:50%; top:50%; width:46px; height:46px; margin:-23px 0 0 -23px; border-radius:50%;
  background:rgba(17,17,16,.72); display:flex; align-items:center; justify-content:center; pointer-events:none}
.ph .play svg{width:22px; height:22px; fill:#fff; margin-left:3px}
.vlink{margin-top:0}
.skip{
  appearance:none; cursor:pointer; background:transparent; border:0; padding:8px; margin:-8px;
  display:inline-flex; align-items:center; gap:5px; color:var(--muted); opacity:.55;
  font:inherit; font-size:10px; font-weight:700; letter-spacing:.08em; line-height:1;
  transition:color .12s, opacity .12s, transform .12s;
}
.skip svg{width:15px; height:15px; display:block; fill:none; stroke:currentColor; stroke-width:1.8; stroke-linecap:round; stroke-linejoin:round}
.skip:hover{opacity:1; color:var(--ink)}
.skip[aria-pressed="true"]{opacity:1; color:var(--ink)}
.skip.pop{transform:scale(1.2)}
.skip .cnt:empty{display:none}
article.skipped .ph, article.skipped .tx{display:none}
article.skipped .hl{opacity:.4; text-decoration:line-through; text-decoration-thickness:1px}
article.skipped .tagrow{opacity:.4}
article.skipped .acts .src{opacity:.4}
.myhead{margin-top:34px}
.hidlist{list-style:none; margin:10px 0 0; padding:0; display:grid; gap:8px}
.hidlist li{display:flex; align-items:center; gap:12px; font-size:13px; color:var(--muted)}
.hidlist li a{color:var(--muted); text-decoration:none; text-decoration:line-through}
.hidlist li a:hover{color:var(--ink)}
.hidlist .skip{opacity:1; color:var(--ink)}

/* ---- uniform grid (My page, Weekly picks) ---- */
.grid{display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:34px 28px; padding-top:26px}
.grid article{text-align:left}
.grid .ph{aspect-ratio:3/2}
.grid .hl{font-size:19px; line-height:1.18}
.grid .tx{font-size:12.5px; line-height:1.5; color:var(--muted)}
.grid .tagrow{margin-left:0; margin-right:0}
.empty{padding:60px 0 40px; text-align:center; color:var(--muted); font-size:14px; line-height:1.7}
.empty .tx{margin:0 auto}
.empty .big{font-family:"Archivo Black",Impact,sans-serif; font-size:clamp(24px,4vw,40px); color:var(--ink); text-transform:uppercase; line-height:1; margin-bottom:14px}
.clearbtn{
  appearance:none; cursor:pointer; background:transparent; border:1px solid var(--ink); border-radius:999px;
  color:var(--ink); font:inherit; font-size:9.5px; font-weight:700; letter-spacing:.12em; text-transform:uppercase;
  padding:5px 12px; line-height:1.4;
}
.clearbtn:hover{background:var(--shade)}

/* ---- weekly ---- */
.week{padding:6px 0 12px}
.week + .week{padding-top:34px; border-top:2px solid var(--ink)}
.wtitle{
  font-family:"Noto Serif Display","Times New Roman",Georgia,"Songti SC","Apple SD Gothic Neo",serif;
  font-weight:550; font-stretch:80%; font-size:clamp(26px,3.6vw,40px); line-height:1.08; letter-spacing:-.01em;
  margin:0 0 14px; text-wrap:balance;
}
.wintro .tx{max-width:70ch; font-size:15px; line-height:1.65}
.wtabs{position:sticky; top:0; z-index:20; background:var(--ground); border-top:1px solid var(--ink); border-bottom:1px solid var(--ink); margin-top:26px}
.wtabs .filters{padding:12px 0}
.wtabs .filters a{
  appearance:none; cursor:pointer; background:transparent; border:0; border-radius:999px; text-decoration:none;
  color:var(--ink); font:inherit; font-size:10px; font-weight:600; letter-spacing:.13em; text-transform:uppercase;
  padding:7px 14px; white-space:nowrap; transition:color .12s, background .12s;
}
.wtabs .filters a:hover{color:var(--red)}
.wtabs .filters a[aria-current="true"]{background:var(--cat); color:#fff; font-weight:700}
@media (max-width:700px){
  .wtabs .filters{flex-wrap:nowrap; overflow-x:auto; justify-content:flex-start; -webkit-overflow-scrolling:touch;
    padding:10px 20px; gap:14px; margin-left:-20px; margin-right:-20px; scrollbar-width:none}
  .wtabs .filters::-webkit-scrollbar{display:none}
}
.wcat{scroll-margin-top:64px; border-radius:6px; transition:background .35s, box-shadow .35s}
.wcat.hit{background:var(--shade); box-shadow:0 0 0 12px var(--shade)}
.wcat.hit .tag{background:var(--cat); color:#fff}
.wcats{display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:0 34px}
.wcat{padding:22px 0 24px; border-bottom:1px solid var(--hair); break-inside:avoid}
.wcat .tx{max-width:none; font-size:13.5px; line-height:1.6}
.wcat ul{list-style:none; margin:12px 0 0; padding:0; display:grid; gap:7px}
.wcat li{display:flex; align-items:baseline; gap:10px; font-size:13px; line-height:1.35}
.wcat li a{color:var(--ink); text-decoration:none; border-bottom:1px solid var(--hair)}
.wcat li a:hover{color:var(--red); border-bottom-color:var(--red)}
.wcat li .who{font-size:9.5px; font-weight:700; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); white-space:nowrap}
.wtop{margin-top:30px}
.wtop h3{
  font-family:"Archivo Black",Impact,sans-serif; font-size:13px; letter-spacing:.06em; text-transform:uppercase;
  margin:0 0 4px; display:flex; align-items:center; gap:8px;
}
.wtop h3 svg{width:15px; height:15px; fill:var(--red); stroke:var(--red); stroke-width:1.8}
.wtop ol{list-style:none; margin:0; padding:0; counter-reset:n; display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:0 28px}
.wtop li{counter-increment:n; display:flex; gap:12px; align-items:baseline; padding:12px 0; border-bottom:1px solid var(--hair)}
.wtop li::before{content:counter(n,decimal-leading-zero); font-family:"Archivo Black",Impact,sans-serif; font-size:18px; color:var(--red); line-height:1}
.wtop li a{color:var(--ink); text-decoration:none; font-size:14px; line-height:1.3; flex:1}
.wtop li a:hover{color:var(--red)}
.wtop li .n{font-size:10px; font-weight:700; color:var(--muted); letter-spacing:.06em; white-space:nowrap}
.wtop.wskip h3 svg{fill:none; stroke:var(--ink); stroke-linecap:round}
.wtop.wskip li::before{color:var(--muted)}
.wfb{margin-top:34px; padding-top:22px; border-top:1px solid var(--ink)}
.wfb h3{font-family:"Archivo Black",Impact,sans-serif; font-size:13px; letter-spacing:.14em; text-transform:uppercase; margin:0 0 12px}
.wfb .fbgrid{display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:18px 34px}
.wfb table{width:100%; border-collapse:collapse; font-size:12.5px}
.wfb th{text-align:left; font-size:9.5px; font-weight:700; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); padding:0 0 6px; border-bottom:1px solid var(--ink)}
.wfb th.num, .wfb td.num{text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap}
.wfb td{padding:6px 0; border-bottom:1px solid var(--hair); vertical-align:baseline}
.wfb td .bar{display:inline-block; height:7px; border-radius:2px; vertical-align:middle; margin-right:6px}
.wfb td .bar.l{background:var(--red)}
.wfb td .bar.s{background:var(--muted); opacity:.55}
.wfb .fbnote{font-size:11px; color:var(--muted); margin-top:8px}
.wact{margin-top:26px; padding:18px 20px; background:var(--shade); border-radius:6px}
.wact h3{font-family:"Archivo Black",Impact,sans-serif; font-size:13px; letter-spacing:.14em; text-transform:uppercase; margin:0 0 10px}
.wact .tx{max-width:none; font-size:14px; line-height:1.65}

.foot{background:var(--footer); color:var(--footer-ink); margin-top:30px; padding:44px 0 50px}
.foot-grid{display:flex; justify-content:space-between; gap:18px; flex-wrap:wrap; align-items:center}
.foot .wordmark{font-family:"Archivo Black",Impact,sans-serif; font-size:19px; letter-spacing:.02em; text-transform:uppercase}
.foot .note{font-size:10px; font-weight:600; letter-spacing:.16em; text-transform:uppercase; opacity:.62}
"""


def esc(s): return html.escape(s, quote=False)


SKIP_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 3l18 18M10.6 5.3A11 11 0 0 1 12 5.2c5 0 9 3.6 10.2 6.8-.5 1.3-1.4 2.7-2.6 3.9M6.6 6.6C4.3 8 2.6 10 1.8 12c1.2 3.2 5.2 6.8 10.2 6.8 1.8 0 3.4-.4 4.8-1.1M9.9 9.9a3 3 0 0 0 4.2 4.2"/></svg>')
HEART_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-9.3-9.4C1.5 7.7 3.6 4.5 6.9 4.5c2 0 3.4 1.1 4.1 2.2.7-1.1 2.1-2.2 4.1-2.2 3.3 0 5.4 3.2 4.2 6.6-1.8 4.8-9.3 9.4-9.3 9.4z"/></svg>')


def site_cfg():
    try:
        return json.load(open(os.path.join(HERE, "site.json")))
    except Exception:
        return {}


def load_likes():
    """likes.json is a snapshot of the shared reaction counts, refreshed by the runner.
    Returns (hearts, skips) as {id: n}."""
    try:
        j = json.load(open(os.path.join(HERE, "likes.json")))
        return j.get("counts", {}), j.get("skips", {})
    except Exception:
        return {}, {}


def slug(tag):
    return "".join(ch for ch in (tag or "").lower() if ch.isalpha())


def item_id(d, i):
    return "%s-%d" % (d, i + 1)


PLAY_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>'


def photo(it, kind):
    if it.get("img"):
        fig = '<figure class="ph ph-%s"><img src="%s" alt="" loading="lazy">%s</figure>' % (
            kind, esc(it["img"]), '<span class="play">%s</span>' % PLAY_SVG if it.get("video") else "")
    else:
        fig = ('<figure class="ph ph-%s fb" style="background:%s;color:#fff">'
               '<span>%s</span>%s</figure>') % (
            kind, cat_colour(it.get("tag")), esc(it.get("tag", "News")),
            '<span class="play">%s</span>' % PLAY_SVG if it.get("video") else "")
    if it.get("video"):
        return '<a class="vid" href="%s" target="_blank" rel="noopener" aria-label="Watch the video">%s</a>' % (
            esc(it["video"]), fig)
    return fig


def heart(iid):
    return ('<button type="button" class="heart" data-id="{id}" aria-pressed="false" '
            'aria-label="Like">{svg}<span class="cnt"></span></button>'
            '<button type="button" class="skip" data-id="{id}" aria-pressed="false" '
            'aria-label="Not for me" title="Not for me">{skip}<span class="cnt"></span></button>'
            ).format(id=iid, svg=HEART_SVG, skip=SKIP_SVG)


def article(it, kind, photo_on=True, date="", iid=""):
    langs = "".join('<p class="tx %s">%s</p>' % (k, esc(it[k]))
                    for k in ("en", "zh", "ko") if it.get(k))
    return (
        '<article class="a-{k}" data-tag="{slug}" data-id="{id}">{ph}'
        '<span class="tagrow" style="--cat:{c}">'
        '<span class="tag">{tag}</span></span>'
        '<h3 class="hl">{t}</h3>{langs}'
        '<span class="acts"><a class="src" href="{url}" target="_blank" rel="noopener">{src} &rarr;</a>{vid}{heart}</span>'
        '<span class="adate">{date}</span></article>'
    ).format(k=kind, ph=photo(it, kind) if photo_on else "", c=cat_colour(it.get("tag")),
             date=date, id=iid, heart=heart(iid) if iid else "",
             vid=('<a class="src vlink" href="%s" target="_blank" rel="noopener">&#9654; Watch</a>' % esc(it["video"])) if it.get("video") else "",
             slug=slug(it.get("tag", "")),
             tag=esc(it.get("tag", "News")), t=esc(it["t"]),
             langs=langs, url=esc(it["url"]), src=esc(it["src"]))


def load_days():
    files = sorted(glob.glob(os.path.join(DATA, "*.json")), reverse=True)
    days = []
    for f in files:
        d = os.path.basename(f)[:-5]
        days.append((d, json.load(open(f))))
    return days


def items_index(days):
    """Flat index of every story — the My page and Weekly page render from this."""
    out = []
    for d, items in days:
        for i, it in enumerate(items):
            out.append({
                "id": item_id(d, i), "date": d, "tag": it.get("tag", "News"),
                "t": it["t"], "en": it.get("en", ""), "zh": it.get("zh", ""), "ko": it.get("ko", ""),
                "src": it["src"], "url": it["url"], "img": it.get("img", ""),
            })
    return out


def show_labels(it):
    """(group key, {en,zh,ko}) when the story belongs in the special section."""
    raw = it.get("show")
    if isinstance(raw, str) and raw.strip():
        name = raw.strip()
        return name, {"en": name, "zh": name, "ko": name}
    if isinstance(raw, dict):
        en = raw.get("en")
        if isinstance(en, str) and en.strip():
            en = en.strip()
            def pick(k):
                v = raw.get(k)
                return v.strip() if isinstance(v, str) and v.strip() else en
            return en, {"en": en, "zh": pick("zh"), "ko": pick("ko")}
    return None


def _lk(lang, text):
    return '<span class="lk %s">%s</span>' % (lang, esc(text))


def render_showband(d, labels, pairs):
    title = (
        '<h2 class="showtitle">'
        '<span class="showmark">\U0001f697 %s</span>'
        '<span class="showdot" aria-hidden="true">&middot;</span>'
        '<span class="showname">%s</span>'
        '</h2>'
    ) % (
        _lk("en", "Special") + _lk("zh", "特别策划") + _lk("ko", "스페셜"),
        "".join(_lk(k, labels[k]) for k in ("en", "zh", "ko")),
    )
    cards = "".join(
        article(it, "show", date=d, iid=item_id(d, i)) for i, it in pairs)
    return ('<section class="showband" aria-label="%s">%s<div class="showcards">%s</div></section>'
            % (esc(labels["en"]), title, cards))


def render_show_stack(d, items):
    """Group show stories in first-seen order. Ids stay the original array index."""
    groups, seen = [], {}
    for i, it in enumerate(items):
        parsed = show_labels(it)
        if not parsed:
            continue
        key, labels = parsed
        if key not in seen:
            seen[key] = {"labels": labels, "items": []}
            groups.append(seen[key])
        seen[key]["items"].append((i, it))
    return "".join(render_showband(d, g["labels"], g["items"]) for g in groups)


def render_newspaper(d, pairs):
    """The regular paper. `pairs` is (original index, story) so hearts keep their ids."""
    def A(n, kind, photo_on=True):
        if n >= len(pairs):
            return ""
        i, it = pairs[n]
        return article(it, kind, photo_on=photo_on, date=d, iid=item_id(d, i))
    if not pairs:
        return ""
    lead = A(0, "lead")
    duo = ""
    if len(pairs) > 2:
        duo = '<div class="duo">%s%s</div>' % (A(1, "duo"), A(2, "duotx", False))
    elif len(pairs) > 1:
        duo = '<div class="duo">%s</div>' % A(1, "duo")
    mid = "".join(A(i, "mid") for i in range(3, min(5, len(pairs))))
    side = "".join(A(i, "side") for i in range(5, min(8, len(pairs))))
    foot_html = "".join(A(i, "foot") for i in range(8, len(pairs)))
    foot = ('<div class="rest">%s</div>' % foot_html) if foot_html else ""
    band = ('<div class="band">'
            '<div class="col lead">{lead}{duo}</div>'
            '<div class="col mid">{mid}</div>'
            '<div class="col side">{side}</div>'
            '</div>').format(lead=lead, duo=duo, mid=mid, side=side)
    return band + foot


def render_days(days):
    body = []
    for d, items in days:
        show_html = render_show_stack(d, items)
        if not show_html:
            body.append(
                '<section class="day" id="d{d}">{paper}</section>'.format(
                    d=d, paper=render_newspaper(d, list(enumerate(items))))
            )
            continue
        regular = [(i, it) for i, it in enumerate(items) if not show_labels(it)]
        if not regular:
            body.append(
                '<section class="day has-show" id="d{d}"><div class="showstack">{shows}</div></section>'.format(
                    d=d, shows=show_html)
            )
            continue
        hero = article(regular[0][1], "lead", date=d, iid=item_id(d, regular[0][0]))
        companion = ""
        tail = regular[1:]
        if len(regular) > 1:
            i, it = regular[1]
            companion = article(it, "mid", date=d, iid=item_id(d, i))
            tail = regular[2:]
        solo = " solo" if not companion else ""
        top = (
            '<div class="daytop{solo}">'
            '<div class="col lead">{hero}</div>'
            '<div class="showstack">{shows}</div>'
            '<div class="col mid">{companion}</div>'
            '</div>'
        ).format(solo=solo, hero=hero, shows=show_html, companion=companion)
        body.append(
            '<section class="day has-show" id="d{d}">{top}{paper}</section>'.format(
                d=d, top=top, paper=render_newspaper(d, tail))
        )
    return "".join(body)


def datebar(d, dates):
    """Prev / current / next edition controls plus the calendar popover."""
    idx = dates.index(d)
    older = dates[idx + 1] if idx + 1 < len(dates) else None   # dates is newest-first
    newer = dates[idx - 1] if idx > 0 else None
    y, m, dd = (int(x) for x in d.split("-"))
    label = _date(y, m, dd).strftime("%a %d %b %Y")
    def arrow(target, glyph, lbl):
        if target:
            return '<a class="arrow" href="%s.html" aria-label="%s">%s</a>' % (target.replace("-", ""), lbl, glyph)
        return '<a class="arrow" aria-disabled="true">%s</a>' % glyph
    return ('<div class="datebar">{older}'
            '<button type="button" class="cur" id="calbtn" aria-expanded="false" aria-haspopup="dialog">'
            '<svg viewBox="0 0 16 16"><rect x="2" y="3" width="12" height="11" rx="1.5"/><path d="M2 7h12M5 1.5v3M11 1.5v3"/></svg>{label}</button>'
            '{newer}<div class="cal" id="cal" hidden role="dialog" aria-label="Pick an edition"></div></div>'
            ).format(older=arrow(older, "&larr;", "Previous edition"), newer=arrow(newer, "&rarr;", "Next edition"), label=esc(label))


CAL_JS = r"""<script>
(function(){
  var btn=document.getElementById('calbtn'), cal=document.getElementById('cal'); if(!btn||!cal) return;
  var dates=window.ADUX_DATES||[], cur=window.ADUX_CUR||'', latest=dates[0]||'';
  var has={}; dates.forEach(function(d){ has[d]=1; });
  var y=parseInt(cur.slice(0,4),10), m=parseInt(cur.slice(5,7),10)-1;
  var MON=['January','February','March','April','May','June','July','August','September','October','November','December'];
  function pad(n){ return (n<10?'0':'')+n; }
  function draw(){
    var first=new Date(y,m,1), start=(first.getDay()+6)%7, days=new Date(y,m+1,0).getDate();
    var h='<div class="calhead"><button type="button" data-go="-1" aria-label="Previous month">&lsaquo;</button>'+
      '<span class="mon">'+MON[m]+' '+y+'</span><button type="button" data-go="1" aria-label="Next month">&rsaquo;</button></div>'+
      '<div class="calgrid">'+['Mo','Tu','We','Th','Fr','Sa','Su'].map(function(w){ return '<span class="wd">'+w+'</span>'; }).join('');
    for(var i=0;i<start;i++) h+='<span class="d off"></span>';
    for(var d=1;d<=days;d++){
      var iso=y+'-'+pad(m+1)+'-'+pad(d);
      if(has[iso]) h+='<a class="d has'+(iso===cur?' now':'')+'" href="'+iso.replace(/-/g,'')+'.html">'+d+'</a>';
      else h+='<span class="d">'+d+'</span>';
    }
    h+='</div><div class="calfoot"><span>'+dates.length+' editions</span><a href="'+latest.replace(/-/g,'')+'.html">Latest &rarr;</a></div>';
    cal.innerHTML=h;
    [].forEach.call(cal.querySelectorAll('[data-go]'),function(b){
      b.addEventListener('click',function(e){ e.stopPropagation(); m+=parseInt(b.dataset.go,10); if(m<0){m=11;y--;} if(m>11){m=0;y++;} draw(); });
    });
  }
  function open(o){ cal.hidden=!o; btn.setAttribute('aria-expanded',String(o)); if(o){ y=parseInt(cur.slice(0,4),10); m=parseInt(cur.slice(5,7),10)-1; draw(); } }
  btn.addEventListener('click',function(e){ e.stopPropagation(); open(cal.hidden); });
  document.addEventListener('click',function(e){ if(!cal.hidden&&!cal.contains(e.target)) open(false); });
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape') open(false);
    if(e.target&&/input|textarea/i.test(e.target.tagName)) return;
    var i=dates.indexOf(cur);
    if(e.key==='ArrowLeft'&&i+1<dates.length) location.href=dates[i+1].replace(/-/g,'')+'.html';
    if(e.key==='ArrowRight'&&i>0) location.href=dates[i-1].replace(/-/g,'')+'.html';
  });
})();
</script>"""


# ---------------------------------------------------------------- weekly
WEEKLY = os.path.join(HERE, "weekly")


def load_weeks():
    files = sorted(glob.glob(os.path.join(WEEKLY, "*.json")), reverse=True)
    return [json.load(open(f)) for f in files]


def week_stats(w, index, counts, skips):
    """Per-category / per-source reaction stats for one week, computed from the snapshot."""
    frm, to = w.get("from", ""), w.get("to", "9999")
    items = [it for it in index if frm <= it["date"] <= to]
    cats, srcs = {}, {}
    for it in items:
        for key, bucket in ((it["tag"], cats), (it["src"], srcs)):
            b = bucket.setdefault(key, {"n": 0, "l": 0, "s": 0})
            b["n"] += 1; b["l"] += counts.get(it["id"], 0); b["s"] += skips.get(it["id"], 0)
    tl = sum(counts.get(it["id"], 0) for it in items)
    ts = sum(skips.get(it["id"], 0) for it in items)
    return {"items": len(items), "likes": tl, "skips": ts, "cats": cats, "srcs": srcs}


def render_feedback(w, index, counts, skips):
    st = week_stats(w, index, counts, skips)
    if not st["items"]:
        return ""
    order = ["Cockpit", "Interaction", "AI", "Micromobility", "Visual", "Motion", "Realtime", "Design", "Industrial"]
    mx = max([1] + [max(b["l"], b["s"]) for b in st["cats"].values()])
    def row(name, b):
        return ('<tr><td>%s</td><td class="num">%d</td>'
                '<td class="num"><span class="bar l" style="width:%dpx"></span>%d</td>'
                '<td class="num"><span class="bar s" style="width:%dpx"></span>%d</td></tr>') % (
            esc(name), b["n"], int(60 * b["l"] / mx), b["l"], int(60 * b["s"] / mx), b["s"])
    crows = "".join(row(t, st["cats"][t]) for t in order if t in st["cats"])
    crows += "".join(row(t, b) for t, b in sorted(st["cats"].items()) if t not in order)
    srcs = sorted(st["srcs"].items(), key=lambda kv: (-(kv[1]["l"] + kv[1]["s"]), -kv[1]["n"], kv[0]))
    srows = "".join(row(t, b) for t, b in [x for x in srcs if x[1]["l"] or x[1]["s"]][:10])
    if not srows:
        srows = '<tr><td colspan="4" class="fbnote">No reactions from the team yet</td></tr>'
    hdr = '<tr><th>%s</th><th class="num">Stories</th><th class="num">&#9829; Loved</th><th class="num">&#10005; Not for me</th></tr>'
    body = ('<div class="wfb"><h3>Reactions this week &middot; %d stories &middot; %d &#9829; &middot; %d &#10005;</h3>'
            '<div class="fbgrid"><table>%s%s</table><table>%s%s</table></div>'
            '<p class="fbnote tx en">Hearts and "not for me" are counted across the whole team (one vote per device). They steer next week: see below.</p>'
            '<p class="fbnote tx zh">红心与"不想看"按全团队统计（每台设备一票），并用于调整下周选题，见下文。</p>'
            '<p class="fbnote tx ko">하트와 "보고 싶지 않음"은 팀 전체 기준(기기당 1표)으로 집계되며, 다음 주 선정에 반영됩니다. 아래 참고.</p>'
            '</div>') % (st["items"], st["likes"], st["skips"], hdr % "Category", crows, hdr % "Source", srows)
    fb = w.get("feedback") or {}
    acts = fb.get("actions") or {}
    if any(acts.get(k) for k in ("en", "zh", "ko")):
        body += ('<div class="wact"><h3>What changes next week</h3>%s</div>' %
                 "".join('<p class="tx %s">%s</p>' % (k, esc(acts[k])) for k in ("en", "zh", "ko") if acts.get(k)))
    return body


def render_weeks(weeks, index, counts, skips=None):
    skips = skips or {}
    byid = {it["id"]: it for it in index}
    out = []
    for w in weeks:
        wid = w.get("week", "")
        title = w.get("title", {})
        intro = w.get("intro", {})
        tl = "".join('<p class="tx %s">%s</p>' % (k, esc(title[k])) for k in ("en", "zh", "ko") if title.get(k))
        il = "".join('<p class="tx %s">%s</p>' % (k, esc(intro[k])) for k in ("en", "zh", "ko") if intro.get(k))
        cats, tabs = [], []
        for c in w.get("cats", []):
            tag = c.get("tag", "")
            cid = "%s-%s" % (wid, slug(tag))
            tabs.append('<a href="#%s" data-cat="%s" style="--cat:%s">%s</a>' % (cid, cid, cat_colour(tag), esc(tag)))
            txt = "".join('<p class="tx %s">%s</p>' % (k, esc(c[k])) for k in ("en", "zh", "ko") if c.get(k))
            lis = []
            for iid in c.get("items", []):
                it = byid.get(iid)
                if not it:
                    continue
                lis.append('<li><a href="%s.html" data-id="%s">%s</a><span class="who">%s</span></li>' % (
                    it["date"].replace("-", ""), iid, esc(it["t"]), esc(it["src"])))
            cats.append('<div class="wcat" id="%s"><span class="tagrow" style="--cat:%s"><span class="tag">%s</span></span>%s<ul>%s</ul></div>' % (
                cid, cat_colour(tag), esc(tag), txt, "".join(lis)))
        # most loved: explicit list in the file, else computed from the like snapshot
        top = w.get("top") or []
        if not top:
            wk_ids = [it["id"] for it in index if w.get("from", "") <= it["date"] <= w.get("to", "9999")]
            ranked = sorted(((counts.get(i, 0), i) for i in wk_ids), reverse=True)
            top = [{"id": i, "n": n} for n, i in ranked[:5] if n > 0]
        tops = []
        for t in top:
            it = byid.get(t["id"]) if isinstance(t, dict) else byid.get(t)
            if not it:
                continue
            n = t.get("n", counts.get(it["id"], 0)) if isinstance(t, dict) else counts.get(it["id"], 0)
            tops.append('<li><a href="%s" target="_blank" rel="noopener">%s</a><span class="n">%s</span></li>' % (
                esc(it["url"]), esc(it["t"]), ("&#9829; %d" % n) if n else ""))
        topblock = ('<div class="wtop"><h3>%s Most loved this week</h3><ol>%s</ol></div>' % (HEART_SVG, "".join(tops))) if tops else ""
        # least wanted: computed from the skip snapshot
        wk_ids = [it["id"] for it in index if w.get("from", "") <= it["date"] <= w.get("to", "9999")]
        worst = sorted(((skips.get(i, 0), i) for i in wk_ids), reverse=True)
        skl = []
        for n, i in worst[:5]:
            if n <= 0 or i not in byid:
                continue
            it = byid[i]
            skl.append('<li><a href="%s" target="_blank" rel="noopener">%s</a><span class="n">&#10005; %d</span></li>' % (
                esc(it["url"]), esc(it["t"]), n))
        if skl:
            topblock += '<div class="wtop wskip"><h3>%s Not for us this week</h3><ol>%s</ol></div>' % (SKIP_SVG, "".join(skl))
        topblock += render_feedback(w, index, counts, skips)
        out.append(
            '<section class="week" id="{wid}"><div class="dayhead"><h2>{wid}</h2><span class="rule"></span>'
            '<span class="meta">{frm} &ndash; {to}</span></div>'
            '<div class="wtitle">{tl}</div><div class="wintro">{il}</div>'
            '<div class="wtabs"><nav class="filters" aria-label="Categories this week">{tabs}</nav></div>'
            '<div class="wcats">{cats}</div>{top}</section>'.format(
                wid=esc(wid), frm=esc(w.get("from", "")), to=esc(w.get("to", "")),
                tl=tl, il=il, tabs="".join(tabs), cats="".join(cats), top=topblock))
    if not out:
        out.append('<div class="empty"><div class="big">Coming Monday</div>'
                   '<p class="tx en">The first weekly roundup lands next Monday at 10:00.</p>'
                   '<p class="tx zh">首期周报将于下周一 10:00 发布。</p>'
                   '<p class="tx ko">첫 위클리 요약은 다음 주 월요일 10:00에 나옵니다.</p></div>')
    return "".join(out)


# ---------------------------------------------------------------- page shell
HEAD = """<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Noto+Serif+Display:wdth,wght@62.5..100,400..700&display=swap">
<style>{css}</style>
<div class="sheet" id="top">
<div class="shell">
  <div class="top">
    <span class="wordmark">ADUX&nbsp;DAILY</span>
    <nav class="topnav" aria-label="Sections">
      <a href="index.html"{c_daily}>Daily</a>
      <a href="weekly.html"{c_weekly}>Weekly</a>
      <a href="my.html"{c_my}>My &#9829;<span class="badge" id="mybadge"></span></a>
    </nav>
    <span class="ctrls">
      <button type="button" class="menubtn" id="menubtn" aria-expanded="false" aria-label="Settings">
        <svg viewBox="0 0 16 16" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M2 4h12M2 8h12M2 12h12"/></svg>
      </button>
      <div class="menu" id="menu" hidden>
        <div><span class="mlabel">Language</span>
          <span class="langsw" role="group" aria-label="Language">
            <button type="button" data-set="en" aria-pressed="false">EN</button>
            <button type="button" data-set="zh" aria-pressed="false">中文</button>
            <button type="button" data-set="ko" aria-pressed="false">한국어</button>
          </span>
        </div>
        <div><span class="mlabel">Theme</span>
          <button type="button" class="themesw" id="themesw" aria-label="Toggle colour theme">Dark</button>
        </div>
        <div class="menu-team">
          <span class="dedication">for DC Advanced UX Team.</span>
          <span class="team-names">Vivi &middot; Yohan &middot; Libby &middot; Lim<br>Jisu &middot; Katey &middot; Anna</span>
        </div>
      </div>
    </span>
  </div>
  <header class="masthead">
    <h1>{h1}</h1>{kicker}
  </header>
"""

FOOT = """
  <a class="morebar" href="#top">Back to top &uarr;</a>
</div>
</div>
<footer class="foot"><div class="shell foot-grid">
  <span class="wordmark">ADUX Daily</span>
  <span class="note">Curated by Claude</span>
</div></footer>
"""

JS = r"""<script>
(function(){
  var root=document.documentElement;
  var btns=[].slice.call(document.querySelectorAll('.langsw button'));
  var sw=document.getElementById('themesw');
  var mb=document.getElementById('menubtn'), menu=document.getElementById('menu');

  /* ---- language: stored choice, else the device language ---- */
  function applyLang(l,store){
    root.setAttribute('data-lang',l);
    btns.forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.set===l));});
    if(store){try{localStorage.setItem('hmi-lang',l);}catch(e){}}
  }
  var lang=null;
  try{lang=localStorage.getItem('hmi-lang');}catch(e){}
  if(['en','zh','ko'].indexOf(lang)<0){
    var nav=(navigator.language||'en').toLowerCase();
    lang=nav.indexOf('ko')===0?'ko':nav.indexOf('zh')===0?'zh':'en';
  }
  applyLang(lang,false);
  btns.forEach(function(b){b.addEventListener('click',function(){applyLang(b.dataset.set,true);});});

  /* ---- theme ---- */
  function systemDark(){
    try{return window.matchMedia('(prefers-color-scheme: dark)').matches;}catch(e){return false;}
  }
  function label(){
    var cur=root.getAttribute('data-theme');
    var dark=cur? cur==='dark' : systemDark();
    if(sw) sw.textContent=dark?'Light':'Dark';
  }
  var th=null;
  try{th=localStorage.getItem('hmi-theme');}catch(e){}
  if(th==='dark'||th==='light'){ root.setAttribute('data-theme',th); }
  label();
  if(sw) sw.addEventListener('click',function(){
    var cur=root.getAttribute('data-theme');
    var dark=cur? cur==='dark' : systemDark();
    var next=dark?'light':'dark';
    root.setAttribute('data-theme',next);
    try{localStorage.setItem('hmi-theme',next);}catch(e){}
    label();
  });

  /* ---- hamburger ---- */
  function setMenu(open){
    if(!menu||!mb) return;
    menu.hidden=!open;
    mb.setAttribute('aria-expanded',String(open));
  }
  if(mb) mb.addEventListener('click',function(e){e.stopPropagation(); setMenu(menu.hidden);});
  document.addEventListener('click',function(e){
    if(menu&&!menu.hidden&&!menu.contains(e.target)) setMenu(false);
  });
  document.addEventListener('keydown',function(e){ if(e.key==='Escape') setMenu(false); });

  /* ---- category filter ---- */
  var fbtns=[].slice.call(document.querySelectorAll('.filters button'));
  fbtns.forEach(function(b){
    b.addEventListener('click',function(){
      if(b.dataset.f){ root.setAttribute('data-filter',b.dataset.f); }
      else{ root.removeAttribute('data-filter'); }
      fbtns.forEach(function(x){ x.setAttribute('aria-pressed',String(x===b)); });
    });
  });

  /* ---- reactions: hearts + "not for me" — local lists (My page) + shared counts (Worker API) ---- */
  var API=(window.ADUX_LIKE_API||'').replace(/\/+$/,'');
  function loadJ(k){ try{ return JSON.parse(localStorage.getItem(k)||'{}')||{}; }catch(e){ return {}; } }
  function saveJ(k,o){ try{ localStorage.setItem(k,JSON.stringify(o)); }catch(e){} }
  function loadLikes(){ return loadJ('adux-likes'); }
  function saveLikes(o){ saveJ('adux-likes',o); }
  function loadSkips(){ return loadJ('adux-skips'); }
  function saveSkips(o){ saveJ('adux-skips',o); }
  function cid(){
    try{
      var c=localStorage.getItem('adux-cid');
      if(!c){ c=Math.random().toString(36).slice(2,10)+Date.now().toString(36); localStorage.setItem('adux-cid',c); }
      return c;
    }catch(e){ return 'anon'; }
  }
  function post(path,body){
    if(!API||!window.fetch) return Promise.reject(new Error('no api'));
    return fetch(API+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
      .then(function(r){ return r.json(); });
  }
  function badge(){
    var b=document.getElementById('mybadge'); if(!b) return;
    var n=Object.keys(loadLikes()).length; b.textContent=n?String(n):'';
  }
  function setCount(sel,id,n){
    [].forEach.call(document.querySelectorAll(sel+'[data-id="'+id+'"] .cnt'),function(c){ c.textContent=n>0?String(n):''; });
  }
  function setPressed(sel,id,on){
    [].forEach.call(document.querySelectorAll(sel+'[data-id="'+id+'"]'),function(x){ x.setAttribute('aria-pressed',String(on)); });
  }
  function setHidden(id,on){
    [].forEach.call(document.querySelectorAll('article[data-id="'+id+'"]'),function(a){ a.classList.toggle('skipped',!!on); });
  }
  function bump(btn,d){
    var c=btn.querySelector('.cnt'); var n=parseInt(c&&c.textContent||'0',10)||0; return Math.max(0,n+d);
  }
  function toggleLike(h){
    var id=h.dataset.id, cur=loadLikes(), on=!cur[id];
    if(on) cur[id]=Date.now(); else delete cur[id];
    saveLikes(cur); badge(); setPressed('.heart',id,on);
    if(on){ var sk=loadSkips(); if(sk[id]){ delete sk[id]; saveSkips(sk); setPressed('.skip',id,false); setHidden(id,false);
      var sb=document.querySelector('.skip[data-id="'+id+'"]'); if(sb) setCount('.skip',id,bump(sb,-1)); } }
    h.classList.add('pop'); setTimeout(function(){ h.classList.remove('pop'); },160);
    setCount('.heart',id,bump(h,on?1:-1));
    post('/like',{id:id,on:on,cid:cid()}).then(function(r){ if(r&&typeof r.count==='number') setCount('.heart',id,r.count); }).catch(function(){});
    document.dispatchEvent(new CustomEvent('adux:like',{detail:{id:id,on:on}}));
  }
  function toggleSkip(b){
    var id=b.dataset.id, cur=loadSkips(), on=!cur[id];
    if(on) cur[id]=Date.now(); else delete cur[id];
    saveSkips(cur); setPressed('.skip',id,on); setHidden(id,on);
    if(on){ var lk=loadLikes(); if(lk[id]){ delete lk[id]; saveLikes(lk); badge(); setPressed('.heart',id,false);
      var hb=document.querySelector('.heart[data-id="'+id+'"]'); if(hb) setCount('.heart',id,bump(hb,-1)); } }
    b.classList.add('pop'); setTimeout(function(){ b.classList.remove('pop'); },160);
    setCount('.skip',id,bump(b,on?1:-1));
    post('/skip',{id:id,on:on,cid:cid()}).then(function(r){ if(r&&typeof r.count==='number') setCount('.skip',id,r.count); }).catch(function(){});
    document.dispatchEvent(new CustomEvent('adux:skip',{detail:{id:id,on:on}}));
  }
  function wire(scope){
    var likes=loadLikes(), skips=loadSkips();
    var hearts=[].slice.call((scope||document).querySelectorAll('.heart[data-id]'));
    var sks=[].slice.call((scope||document).querySelectorAll('.skip[data-id]'));
    hearts.forEach(function(h){
      if(h.dataset.wired) return; h.dataset.wired='1';
      h.setAttribute('aria-pressed',String(!!likes[h.dataset.id]));
      h.addEventListener('click',function(){ toggleLike(h); });
    });
    sks.forEach(function(b){
      if(b.dataset.wired) return; b.dataset.wired='1';
      b.setAttribute('aria-pressed',String(!!skips[b.dataset.id]));
      if(skips[b.dataset.id]) setHidden(b.dataset.id,true);
      b.addEventListener('click',function(){ toggleSkip(b); });
    });
    var ids=[]; hearts.concat(sks).forEach(function(h){ if(ids.indexOf(h.dataset.id)<0) ids.push(h.dataset.id); });
    for(var i=0;i<ids.length;i+=150){
      post('/counts',{ids:ids.slice(i,i+150)}).then(function(r){
        var c=(r&&r.counts)||{}; Object.keys(c).forEach(function(k){ setCount('.heart',k,c[k]); });
        var sk=(r&&r.skips)||{}; Object.keys(sk).forEach(function(k){ setCount('.skip',k,sk[k]); });
      }).catch(function(){});
    }
  }
  window.ADUX={wire:wire,likes:loadLikes,save:saveLikes,skips:loadSkips,saveSkips:saveSkips,badge:badge,heartSvg:'%HEART%',skipSvg:'%SKIP%'};
  badge(); wire(document);
})();
</script>"""


def page(title, h1, active, body, kicker="", extra_js="", bottom=""):
    api = site_cfg().get("like_api", "")
    cur = lambda k: ' aria-current="page"' if k == active else ""
    return (HEAD.format(title=esc(title), css=CSS, h1=h1, kicker=kicker,
                        c_daily=cur("daily"), c_weekly=cur("weekly"), c_my=cur("my"))
            + body + bottom + FOOT
            + '<script>window.ADUX_LIKE_API=%s;</script>' % json.dumps(api)
            + JS.replace("%HEART%", HEART_SVG.replace("'", "\\'")).replace("%SKIP%", SKIP_SVG.replace("'", "\\'"))
            + extra_js)


FILTERS = """  <div class="fwrap"><nav class="filters" aria-label="Category filter">
    <button type="button" data-f="" aria-pressed="true">All</button>
    <button type="button" data-f="micromobility" style="--cat:#E5342A" aria-pressed="false">Micromobility</button>
    <button type="button" data-f="cockpit" style="--cat:#7B5CF0" aria-pressed="false">Cockpit</button>
    <button type="button" data-f="interaction" style="--cat:#17A472" aria-pressed="false">Interaction</button>
    <button type="button" data-f="ai" style="--cat:#DB3A9C" aria-pressed="false">AI</button>
    <button type="button" data-f="design" style="--cat:#E07A18" aria-pressed="false">Design</button>
    <button type="button" data-f="visual" style="--cat:#2E6BE6" aria-pressed="false">Visual</button>
    <button type="button" data-f="industrial" style="--cat:#B08900" aria-pressed="false">Industrial</button>
    <button type="button" data-f="motion" style="--cat:#0FA3B1" aria-pressed="false">Motion</button>
    <button type="button" data-f="realtime" style="--cat:#8A2BE2" aria-pressed="false">Realtime</button>
  </nav></div>
"""

MY_JS = r"""<script>
(function(){
  var host=document.getElementById('mylist'); if(!host) return;
  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  var COL={micromobility:'#E5342A',cockpit:'#7B5CF0',interaction:'#17A472',ai:'#DB3A9C',design:'#E07A18',visual:'#2E6BE6',industrial:'#B08900',motion:'#0FA3B1',realtime:'#8A2BE2'};
  function card(it){
    var s=(it.tag||'').toLowerCase().replace(/[^a-z]/g,''), c=COL[s]||'#5B5750';
    var ph=it.img?'<figure class="ph ph-foot"><img src="'+esc(it.img)+'" alt="" loading="lazy"></figure>'
                 :'<figure class="ph ph-foot fb" style="background:'+c+';color:#fff"><span>'+esc(it.tag)+'</span></figure>';
    var tx=['en','zh','ko'].map(function(k){ return it[k]?'<p class="tx '+k+'">'+esc(it[k])+'</p>':''; }).join('');
    return '<article class="a-foot" data-tag="'+s+'" data-id="'+esc(it.id)+'">'+ph+
      '<span class="tagrow" style="--cat:'+c+'"><span class="tag">'+esc(it.tag)+'</span></span>'+
      '<h3 class="hl">'+esc(it.t)+'</h3>'+tx+
      '<span class="acts"><a class="src" href="'+esc(it.url)+'" target="_blank" rel="noopener">'+esc(it.src)+' &rarr;</a>'+
      '<button type="button" class="heart" data-id="'+esc(it.id)+'" aria-pressed="true" aria-label="Unlike">'+window.ADUX.heartSvg+'<span class="cnt"></span></button>'+
      '<button type="button" class="skip" data-id="'+esc(it.id)+'" aria-pressed="false" aria-label="Not for me" title="Not for me">'+window.ADUX.skipSvg+'<span class="cnt"></span></button></span>'+
      '<span class="adate">'+esc(it.date)+'</span></article>';
  }
  function empty(){
    if(!items&&Object.keys(window.ADUX.likes()).length){
      return '<div class="empty"><div class="big">Archive index unavailable</div>'+
        '<p class="tx en">Your hearts are safe on this device — reload to try again.</p>'+
        '<p class="tx zh">你的收藏仍保存在本设备上——请刷新重试。</p>'+
        '<p class="tx ko">하트는 이 기기에 그대로 저장돼 있어요. 새로고침해서 다시 시도해 주세요.</p></div>';
    }
    return '<div class="empty"><div class="big">Nothing here yet</div>'+
      '<p class="tx en">Tap the heart on any story and it will be kept here — on this device, no login needed.</p>'+
      '<p class="tx zh">点一下任意文章的心形，它就会保存在这里——仅在本设备上，无需登录。</p>'+
      '<p class="tx ko">기사 옆 하트를 누르면 여기에 모입니다. 이 기기에만 저장되고 로그인은 필요 없어요.</p></div>';
  }
  var items=null;
  function draw(){
    var likes=window.ADUX.likes();
    var ids=Object.keys(likes).sort(function(a,b){ return likes[b]-likes[a]; });
    var clr=document.getElementById('clearall'); if(clr) clr.hidden=!ids.length;
    if(!items||!ids.length){ host.innerHTML=empty(); host.className=''; return; }
    var by={}; items.forEach(function(it){ by[it.id]=it; });
    var html=ids.map(function(id){ return by[id]?card(by[id]):''; }).join('');
    host.className='grid'; host.innerHTML=html||empty();
    window.ADUX.wire(host);
  }
  var hh=document.getElementById('hidhead'), hl=document.getElementById('hidlist');
  function drawHidden(){
    if(!hh||!hl) return;
    var sk=window.ADUX.skips(); var ids=Object.keys(sk).sort(function(a,b){ return sk[b]-sk[a]; });
    hh.hidden=!ids.length; if(!ids.length){ hl.innerHTML=''; return; }
    var by={}; (items||[]).forEach(function(it){ by[it.id]=it; });
    hl.innerHTML=ids.map(function(id){ var it=by[id]; if(!it) return '';
      return '<li><button type="button" class="skip" data-id="'+esc(id)+'" aria-pressed="true" aria-label="Restore" title="Restore">'+window.ADUX.skipSvg+'<span class="cnt"></span></button>'+
        '<a href="'+esc(it.date.replace(/-/g,''))+'.html">'+esc(it.t)+'</a><span class="who">'+esc(it.src)+'</span></li>'; }).join('');
    window.ADUX.wire(hl);
  }
  fetch('items.json',{cache:'no-cache'}).then(function(r){ return r.json(); }).then(function(j){ items=j; draw(); drawHidden(); }).catch(function(){ draw(); drawHidden(); });
  document.addEventListener('adux:like',function(e){ if(!e.detail.on){ var a=host.querySelector('article[data-id="'+e.detail.id+'"]'); if(a){ a.remove(); } if(!host.querySelector('article')) draw(); } });
  document.addEventListener('adux:skip',function(e){ var a=host.querySelector('article[data-id="'+e.detail.id+'"]'); if(a&&e.detail.on){ a.remove(); if(!host.querySelector('article')) draw(); } drawHidden(); });
  var clr=document.getElementById('clearall');
  if(clr) clr.addEventListener('click',function(){ window.ADUX.save({}); window.ADUX.badge(); draw(); });
  var ch=document.getElementById('clearhid');
  if(ch) ch.addEventListener('click',function(){ window.ADUX.saveSkips({}); drawHidden(); });
})();
</script>"""


WEEK_JS = r"""<script>
(function(){
  var tabs=[].slice.call(document.querySelectorAll('.wtabs a[data-cat]')); if(!tabs.length) return;
  var lock=0;
  function mark(id){ tabs.forEach(function(a){ a.setAttribute('aria-current',String(a.dataset.cat===id)); }); }
  tabs.forEach(function(a){
    a.addEventListener('click',function(e){
      var el=document.getElementById(a.dataset.cat); if(!el) return;
      e.preventDefault(); mark(a.dataset.cat); lock=Date.now()+1500;
      try{ el.scrollIntoView({behavior:'smooth',block:'start'}); }catch(x){ el.scrollIntoView(); }
      [].forEach.call(document.querySelectorAll('.wcat.hit'),function(c){ c.classList.remove('hit'); });
      el.classList.add('hit'); setTimeout(function(){ el.classList.remove('hit'); },1600);
      try{ history.replaceState(null,'','#'+a.dataset.cat); }catch(x){}
    });
  });
  if('IntersectionObserver' in window){
    var cats=[].slice.call(document.querySelectorAll('.wcat[id]'));
    var io=new IntersectionObserver(function(es){
      if(Date.now()<lock) return;
      es.forEach(function(en){ if(en.isIntersecting) mark(en.target.id); });
    },{rootMargin:'-64px 0px -70% 0px',threshold:0});
    cats.forEach(function(c){ io.observe(c); });
  }
})();
</script>"""


def render_all():
    days = load_days()
    index = items_index(days)
    counts, skips = load_likes()
    dates = [d for d, _ in days]
    daily = {}
    for d, items in days:
        latest = d == dates[0]
        h1 = "Latest News" if latest else "Back Issue"
        daily[d] = page("ADUX Daily" if latest else "ADUX Daily · " + d, h1, "daily",
                        FILTERS + render_days([(d, items)]),
                        bottom=datebar(d, dates),
                        extra_js='<script>window.ADUX_DATES=%s;window.ADUX_CUR=%s;</script>' % (
                            json.dumps(dates), json.dumps(d)) + CAL_JS)
    my = page("ADUX Daily · My", "My &#9829;", "my",
              '<div class="dayhead" style="margin-top:22px"><h2>Saved on this device</h2><span class="rule"></span>'
              '<button type="button" class="clearbtn" id="clearall" hidden>Clear all</button></div>'
              '<div id="mylist"></div>'
              '<div class="dayhead myhead" id="hidhead" hidden><h2>Not for me</h2><span class="rule"></span>'
              '<button type="button" class="clearbtn" id="clearhid">Restore all</button></div>'
              '<ul class="hidlist" id="hidlist"></ul>',
              kicker='<div class="kicker">No login &middot; kept in this browser</div>', extra_js=MY_JS)
    weekly = page("ADUX Daily · Weekly", "This Week", "weekly", render_weeks(load_weeks(), index, counts, skips),
                  kicker='<div class="kicker">What moved the room &middot; every Monday</div>', extra_js=WEEK_JS)
    return daily, my, weekly, index


def standalone(frag, lang="en"):
    return ('<!doctype html><html lang="%s"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">' % lang
            + frag.replace("<style>", "</head><body><style>", 1) + "</body></html>")


def refresh_likes():
    """Pull the shared heart counts into likes.json (runner only — needs network)."""
    api = site_cfg().get("like_api", "")
    if not api:
        print("likes: no like_api configured"); return
    import urllib.request
    path = os.path.join(HERE, "likes.json")
    try:
        req = urllib.request.Request(api.rstrip("/") + "/top?n=1000", headers={
            "User-Agent": "Mozilla/5.0 (ADUX Daily build)", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
        json.dump({"updated": _date.today().isoformat(), "counts": data.get("counts", {}),
                   "skips": data.get("skips", {})}, open(path, "w"), indent=0)
        print("likes: %d hearted ids, %d skipped ids" % (len(data.get("counts", {})), len(data.get("skips", {}))))
    except Exception as e:
        print("likes: fetch failed, keeping old snapshot:", e)
        if not os.path.exists(path):
            json.dump({"updated": _date.today().isoformat(), "counts": {}, "skips": {}, "error": str(e)},
                      open(path, "w"), indent=0)


if __name__ == "__main__":
    args = sys.argv[1:]
    # the runner refreshes the shared-count snapshot on every rebuild
    if "--likes" in args or os.environ.get("GITHUB_ACTIONS"):
        refresh_likes()
    _files = sorted(glob.glob(os.path.join(DATA, "*.json")), reverse=True)
    latest = os.path.basename(_files[0])[:-5] if _files else ""
    daily, my, weekly, index = render_all()
    if "standalone" in args:
        # one page per edition (YYYYMMDD.html); index.html is the latest one.
        # a dated path per edition means webview caches can never serve yesterday's page
        for d, doc in daily.items():
            open(os.path.join(HERE, d.replace("-", "") + ".html"), "w").write(standalone(doc))
        if latest:
            open(os.path.join(HERE, "index.html"), "w").write(standalone(daily[latest]))
        print("wrote index.html + %d dated pages" % len(daily))
        open(os.path.join(HERE, "my.html"), "w").write(standalone(my))
        open(os.path.join(HERE, "weekly.html"), "w").write(standalone(weekly))
        json.dump(index, open(os.path.join(HERE, "items.json"), "w"), ensure_ascii=False, separators=(",", ":"))
        print("wrote my.html, weekly.html, items.json (%d items)" % len(index))
    else:
        open(os.path.join(HERE, "artifact.html"), "w").write(daily[latest] if latest else "")
        print("wrote artifact.html")
