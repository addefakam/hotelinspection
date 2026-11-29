#!/usr/bin/env python3
"""
Build public/index.html — z.ai aesthetic + auth + admin system.

Architecture (localStorage-first, works on Vercel immediately):
  - Users in ethiostar_users, session in ethiostar_session
  - Default admin seeded on first load (admin@ethiostar.gov.et / admin123)
  - Roles: admin (full) + inspector (workspace only)
  - Criteria override in ethiostar_criteria_override (admin edits)
  - Inspections filtered by user; admin sees all

NOTE: password storage is demo-grade (base64 obfuscation). Real auth
needs server-side hashing (bcrypt) + httpOnly cookies. This is a
prototype layer matching the existing localStorage architecture.
"""
from pathlib import Path

CRITERIA_LINE = Path('/tmp/criteria_data_line.txt').read_text()

# ============================================================
# CSS — z.ai aesthetic + auth + admin styles
# ============================================================
CSS = r"""
  :root{
    --bg:#ffffff; --surface:#fafafa; --surface-2:#f5f5f4;
    --ink:#0d0d0d; --ink-2:#1a1a1a; --ink-mute:#5c5c5c; --ink-dim:#9b9b9b;
    --line:rgba(13,13,13,0.08); --line-strong:rgba(13,13,13,0.14);
    --accent:#80beff; --accent-deep:#4a9ae8;
    --gold:#b8860b; --gold-soft:#d4a93a;
    --ok:#16a34a; --warn:#d97706; --bad:#dc2626;
    --radius:16px; --radius-sm:10px; --radius-xs:8px;
    --shadow-sm:0 1px 2px rgba(0,0,0,0.04);
    --shadow:0 4px 16px rgba(0,0,0,0.06);
    --serif:'Noto Serif Variable','Noto Serif SC',Georgia,serif;
    --sans:'Geist Variable',Geist,ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;
    --mono:'Geist Mono',ui-monospace,'SF Mono',Consolas,monospace;
    --sidebar-w:240px;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{height:100%}
  body{font-family:var(--sans); background:var(--bg); color:var(--ink); line-height:1.6; -webkit-font-smoothing:antialiased; overflow-x:hidden; font-size:15px}

  /* SIDEBAR */
  .sidebar{position:fixed; top:0; left:0; bottom:0; width:var(--sidebar-w); background:var(--surface); border-right:1px solid var(--line); display:flex; flex-direction:column; padding:18px 14px; z-index:100}
  .brand{display:flex; align-items:center; gap:11px; cursor:pointer; padding:8px 10px; margin-bottom:18px}
  .brand-mark{width:34px; height:34px; position:relative; flex-shrink:0; background:linear-gradient(135deg,var(--gold) 0%,var(--gold-soft) 100%); border-radius:10px; display:flex; align-items:center; justify-content:center; color:#fff; font-size:18px; box-shadow:var(--shadow-sm)}
  .brand-text h1{font-family:var(--serif); font-size:16px; font-weight:700; letter-spacing:-.2px; color:var(--ink)}
  .brand-text p{font-size:10.5px; color:var(--ink-mute); letter-spacing:.3px}
  .nav-section-label{font-size:10px; letter-spacing:1.5px; text-transform:uppercase; color:var(--ink-dim); padding:14px 12px 6px; font-weight:600}
  .nav-btns{display:flex; flex-direction:column; gap:2px; flex:1; overflow-y:auto}
  .nav-btns .btn{width:100%; justify-content:flex-start; gap:10px; padding:9px 12px; border-radius:var(--radius-xs); font-size:14px; font-weight:500; background:transparent; border:1px solid transparent; color:var(--ink-mute); text-align:left; transition:all .12s}
  .nav-btns .btn:hover{background:var(--surface-2); color:var(--ink); transform:none; border-color:transparent}
  .nav-btns .btn.active{background:var(--surface-2); color:var(--ink); font-weight:600}
  .nav-btns .btn .ic{font-size:16px; width:18px; text-align:center; opacity:.7}
  .nav-btns .btn-primary{background:var(--ink); color:#fff; border-color:var(--ink); margin-top:8px; justify-content:center; font-weight:600}
  .nav-btns .btn-primary:hover{background:var(--ink-2); color:#fff}
  .nav-btns .btn-admin .ic{color:var(--gold)}
  .sidebar-foot{padding-top:12px; border-top:1px solid var(--line); margin-top:8px}
  .user-chip{display:flex; align-items:center; gap:10px; padding:8px 10px; border-radius:var(--radius-xs); margin-bottom:8px}
  .user-avatar{width:32px; height:32px; border-radius:50%; background:var(--surface-2); border:1px solid var(--line); display:flex; align-items:center; justify-content:center; font-weight:600; font-size:13px; color:var(--ink); flex-shrink:0}
  .user-chip .info{flex:1; min-width:0}
  .user-chip .info .nm{font-size:13px; font-weight:600; color:var(--ink); white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
  .user-chip .info .rl{font-size:11px; color:var(--ink-dim); text-transform:capitalize}
  .db-badge{display:flex; align-items:center; gap:8px; padding:8px 12px; border-radius:var(--radius-xs); font-size:12px; font-weight:500; background:var(--surface-2); color:var(--ink-mute); border:1px solid var(--line); cursor:default; user-select:none; transition:all .2s}
  .db-badge .db-dot{width:7px; height:7px; border-radius:50%; background:var(--ink-dim); flex-shrink:0}
  .db-badge.db-unknown .db-dot{background:var(--warn); animation:pulse 1.4s infinite}
  .db-badge.db-ok{color:var(--ok); background:rgba(22,163,74,.06); border-color:rgba(22,163,74,.2)}
  .db-badge.db-ok .db-dot{background:var(--ok)}
  .db-badge.db-warn{color:var(--warn); background:rgba(217,119,6,.06); border-color:rgba(217,119,6,.2)}
  .db-badge.db-warn .db-dot{background:var(--warn)}
  .db-badge.db-off .db-dot{background:var(--ink-dim)}
  @keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}

  /* BUTTONS */
  .btn{font-family:var(--sans); font-size:14px; font-weight:500; padding:8px 14px; border-radius:var(--radius-xs); cursor:pointer; border:1px solid var(--line-strong); background:var(--surface); color:var(--ink); transition:all .15s ease; white-space:nowrap; display:inline-flex; align-items:center; gap:6px}
  .btn:hover{background:var(--surface-2); border-color:var(--ink-dim); transform:none}
  .btn-primary{background:var(--ink); border-color:var(--ink); color:#fff; font-weight:600}
  .btn-primary:hover{background:var(--ink-2); color:#fff; box-shadow:var(--shadow)}
  .btn-ghost{background:transparent; border-color:transparent}
  .btn-ghost:hover{background:var(--surface-2)}
  .btn-danger{border-color:rgba(220,38,38,.3); color:var(--bad); background:transparent}
  .btn-danger:hover{background:var(--bad); color:#fff; border-color:var(--bad)}
  .btn-sm{padding:6px 11px; font-size:13px}
  .btn:disabled{opacity:.5; cursor:not-allowed}

  /* MAIN */
  .main{margin-left:var(--sidebar-w); min-height:100vh; display:flex; flex-direction:column}
  .topbar{position:sticky; top:0; z-index:50; background:rgba(255,255,255,.82); backdrop-filter:blur(18px); border-bottom:1px solid var(--line); padding:14px 32px; display:flex; align-items:center; gap:14px}
  .topbar .page-title{font-family:var(--serif); font-size:18px; font-weight:600; color:var(--ink)}
  .topbar .page-sub{font-size:12.5px; color:var(--ink-mute)}
  .topbar-spacer{flex:1}
  .wrap{max-width:880px; margin:0 auto; padding:32px 28px 100px; width:100%; flex:1}
  .view{display:none; animation:fade .3s ease}
  .view.active{display:block}
  @keyframes fade{from{opacity:0; transform:translateY(6px)}to{opacity:1; transform:translateY(0)}}
  .menu-toggle{display:none; background:transparent; border:none; font-size:20px; cursor:pointer; padding:4px 8px; color:var(--ink)}
  @media(max-width:900px){.sidebar{transform:translateX(-100%); transition:transform .25s ease; box-shadow:var(--shadow)} .sidebar.open{transform:translateX(0)} .main{margin-left:0} .menu-toggle{display:block} .wrap{padding:20px 16px 80px}}

  /* AUTH VIEW */
  .auth-screen{min-height:100vh; display:flex; align-items:center; justify-content:center; padding:24px; background:var(--surface)}
  .auth-card{background:var(--bg); border:1px solid var(--line); border-radius:var(--radius); padding:40px 36px; max-width:440px; width:100%; box-shadow:var(--shadow)}
  .auth-brand{display:flex; align-items:center; gap:12px; justify-content:center; margin-bottom:8px}
  .auth-brand .brand-mark{width:40px; height:40px; font-size:20px}
  .auth-brand h1{font-family:var(--serif); font-size:20px; font-weight:700; color:var(--ink)}
  .auth-sub{text-align:center; color:var(--ink-mute); font-size:13px; margin-bottom:24px}
  .auth-tabs{display:flex; gap:4px; background:var(--surface-2); border-radius:var(--radius-xs); padding:4px; margin-bottom:22px}
  .auth-tab{flex:1; padding:8px; border:none; background:transparent; cursor:pointer; border-radius:6px; font-size:14px; font-weight:500; color:var(--ink-mute); transition:all .15s; font-family:var(--sans)}
  .auth-tab.active{background:var(--bg); color:var(--ink); box-shadow:var(--shadow-sm)}
  .auth-note{background:var(--surface-2); border:1px solid var(--line); border-radius:var(--radius-xs); padding:10px 12px; font-size:12px; color:var(--ink-mute); margin-top:16px; line-height:1.5}
  .auth-note code{font-family:var(--mono); background:var(--bg); padding:1px 5px; border-radius:4px; font-size:11px; color:var(--ink)}

  /* FORM FIELDS */
  .field-grid{display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px}
  .field{display:flex; flex-direction:column; gap:5px}
  .field.full{grid-column:1/-1}
  .field label{font-size:11px; letter-spacing:.5px; text-transform:uppercase; color:var(--ink-dim); font-weight:600}
  .field input, .field select, .field textarea{background:var(--bg); border:1px solid var(--line-strong); border-radius:var(--radius-xs); padding:9px 12px; color:var(--ink); font-family:var(--sans); font-size:14px; transition:border-color .15s; width:100%}
  .field input:focus, .field select:focus, .field textarea:focus{outline:none; border-color:var(--accent-deep); box-shadow:0 0 0 3px rgba(128,190,255,.15)}
  .field input::placeholder{color:var(--ink-dim)}
  .field .hint{font-size:11px; color:var(--ink-dim); margin-top:2px}

  /* HERO */
  .hero{border-radius:var(--radius); padding:44px 38px; margin-bottom:28px; background:var(--surface); border:1px solid var(--line)}
  .hero-eyebrow{font-size:11px; letter-spacing:2px; text-transform:uppercase; color:var(--ink-dim); margin-bottom:14px; font-weight:600}
  .hero h2{font-family:var(--serif); font-size:clamp(26px,4vw,40px); font-weight:700; line-height:1.15; margin-bottom:14px; color:var(--ink); letter-spacing:-.5px}
  .hero h2 em{font-style:normal; color:var(--gold)}
  .hero p{font-size:15px; color:var(--ink-mute); max-width:600px; margin-bottom:26px}
  .hero-stats{display:grid; grid-template-columns:repeat(auto-fit,minmax(130px,1fr)); gap:12px; max-width:640px}
  .stat{background:var(--bg); border:1px solid var(--line); border-radius:var(--radius-sm); padding:14px 16px}
  .stat-num{font-family:var(--serif); font-size:28px; font-weight:700; color:var(--ink); line-height:1; letter-spacing:-.5px}
  .stat-lbl{font-size:11px; color:var(--ink-mute); letter-spacing:.5px; text-transform:uppercase; margin-top:5px; font-weight:500}

  /* CARDS */
  .grid{display:grid; gap:16px}
  .grid-2{grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
  .grid-3{grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}
  .card{background:var(--bg); border:1px solid var(--line); border-radius:var(--radius); padding:24px; transition:all .18s ease}
  .card:hover{border-color:var(--line-strong); box-shadow:var(--shadow)}
  .card-ic{width:40px; height:40px; border-radius:10px; display:flex; align-items:center; justify-content:center; background:var(--surface-2); border:1px solid var(--line); font-size:20px; margin-bottom:14px; color:var(--gold)}
  .card h3{font-family:var(--serif); font-size:18px; font-weight:700; margin-bottom:7px; color:var(--ink); letter-spacing:-.2px}
  .card p{font-size:13.5px; color:var(--ink-mute); margin-bottom:14px}
  .card-meta{font-size:11px; color:var(--ink-dim); letter-spacing:.8px; text-transform:uppercase; font-weight:600}

  /* SECTION HEAD */
  .section-head{display:flex; align-items:baseline; justify-content:space-between; margin-bottom:22px; gap:16px; flex-wrap:wrap}
  .section-head h2{font-family:var(--serif); font-size:24px; color:var(--ink); font-weight:700; letter-spacing:-.3px}
  .section-head .sub{color:var(--ink-mute); font-size:13px; margin-top:2px}
  .pill{display:inline-block; padding:3px 9px; border-radius:12px; font-size:10.5px; font-weight:600; letter-spacing:.3px; text-transform:uppercase; border:1px solid var(--line); color:var(--ink-mute)}
  .pill-mand{background:rgba(220,38,38,.06); border-color:rgba(220,38,38,.2); color:var(--bad)}
  .pill-ok{background:rgba(22,163,74,.06); border-color:rgba(22,163,74,.2); color:var(--ok)}
  .pill-admin{background:rgba(184,134,11,.08); border-color:rgba(184,134,11,.25); color:var(--gold)}
  .pill-active{background:rgba(22,163,74,.08); border-color:rgba(22,163,74,.2); color:var(--ok)}
  .pill-disabled{background:var(--surface-2); border-color:var(--line); color:var(--ink-dim)}

  /* SEC GRID + CARDS */
  .sec-grid{display:grid; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); gap:12px}
  .sec-card{background:var(--bg); border:1px solid var(--line); border-radius:var(--radius-sm); padding:18px; cursor:pointer; transition:all .18s ease; position:relative; overflow:hidden}
  .sec-card::before{content:''; position:absolute; left:0; top:0; bottom:0; width:2px; background:var(--gold); opacity:0; transition:opacity .18s}
  .sec-card:hover{border-color:var(--line-strong); box-shadow:var(--shadow)}
  .sec-card:hover::before{opacity:1}
  .sec-code{font-family:var(--mono); font-size:12px; color:var(--ink-dim); font-weight:600; letter-spacing:.5px}
  .sec-name{font-family:var(--serif); font-size:16px; color:var(--ink); margin:5px 0 3px; font-weight:600}
  .sec-name-or{font-size:12px; color:var(--ink-mute); margin-bottom:10px}
  .sec-foot{display:flex; gap:8px; align-items:center; font-size:11px; color:var(--ink-dim); flex-wrap:wrap}
  .sec-foot span b{color:var(--ink); font-weight:600}

  /* INSPECTION FORM */
  .form-head{background:var(--surface); border:1px solid var(--line); border-radius:var(--radius); padding:26px; margin-bottom:22px}
  .form-head h2{font-family:var(--serif); font-size:22px; color:var(--ink); margin-bottom:5px; font-weight:700; letter-spacing:-.3px}
  .form-head .meta{color:var(--ink-mute); font-size:13px}
  .progress-wrap{position:sticky; top:72px; z-index:40; background:rgba(255,255,255,.92); backdrop-filter:blur(14px); border:1px solid var(--line); border-radius:var(--radius); padding:16px 22px; margin-bottom:22px; display:grid; grid-template-columns:1fr auto; gap:18px; align-items:center}
  .progress-info{display:flex; gap:20px; flex-wrap:wrap; font-size:13px; align-items:baseline}
  .progress-info b{font-family:var(--serif); font-size:18px; color:var(--ink); margin-right:4px; font-weight:700}
  .progress-info span{color:var(--ink-mute)}
  .progress-bar{height:6px; background:var(--surface-2); border-radius:3px; overflow:hidden; margin-top:9px}
  .progress-fill{height:100%; background:var(--ink); transition:width .4s ease; width:0%}

  /* CRITERION ROWS */
  .crit-section{margin-bottom:30px}
  .crit-section-h{display:flex; align-items:center; gap:14px; padding:13px 16px; background:var(--surface); border-radius:var(--radius-sm); border:1px solid var(--line); margin-bottom:4px}
  .crit-section-h .code{font-family:var(--mono); color:var(--gold); font-weight:600; font-size:13px}
  .crit-section-h .name{font-family:var(--serif); color:var(--ink); font-size:15px; font-weight:600; flex:1}
  .crit-section-h .name small{display:block; font-family:var(--sans); font-size:11px; color:var(--ink-mute); font-weight:400; margin-top:1px}
  .crit-section-h .cnt{font-size:11px; color:var(--ink-dim); text-align:right}
  .crit-row{display:grid; grid-template-columns:36px 1fr auto; gap:14px; align-items:start; padding:14px 16px; border-bottom:1px solid var(--line); transition:background .12s}
  .crit-row:hover{background:var(--surface)}
  .crit-row.answered-yes{background:rgba(22,163,74,.03)}
  .crit-row.answered-no{background:rgba(220,38,38,.03)}
  .crit-num{font-family:var(--mono); color:var(--ink-dim); font-size:12px; padding-top:2px; text-align:right}
  .crit-text{font-size:14px; line-height:1.55}
  .crit-text .or{color:var(--ink); display:block; margin-bottom:2px}
  .crit-text .en{color:var(--ink-mute); font-size:12.5px; font-style:italic}
  .crit-text .badge{display:inline-block; margin-left:8px; padding:1px 7px; border-radius:8px; font-size:9.5px; font-weight:700; letter-spacing:.5px; text-transform:uppercase; vertical-align:middle}
  .badge-mand{background:rgba(220,38,38,.08); color:var(--bad); border:1px solid rgba(220,38,38,.2)}
  .crit-actions{display:flex; gap:6px; flex-wrap:wrap; justify-content:flex-end}
  .rbtn{width:38px; height:38px; border-radius:var(--radius-xs); border:1px solid var(--line-strong); cursor:pointer; background:var(--bg); color:var(--ink-mute); font-size:14px; font-weight:600; transition:all .12s; display:flex; align-items:center; justify-content:center}
  .rbtn:hover{border-color:var(--ink-dim); background:var(--surface-2)}
  .rbtn[data-r="yes"].sel{background:var(--ok); color:#fff; border-color:var(--ok)}
  .rbtn[data-r="no"].sel{background:var(--bad); color:#fff; border-color:var(--bad)}
  .rbtn[data-r="na"].sel{background:var(--ink-mute); color:#fff; border-color:var(--ink-mute)}
  .crit-note{grid-column:2 / 4; margin-top:8px; background:var(--surface); border:1px solid var(--line); border-radius:var(--radius-xs); padding:8px 12px; color:var(--ink); font-size:13px; width:100%; font-family:var(--sans); resize:vertical}
  .crit-note:focus{outline:none; border-color:var(--accent-deep); box-shadow:0 0 0 3px rgba(128,190,255,.15)}

  /* FINDINGS */
  .findings{display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-top:18px}
  @media(max-width:700px){.findings{grid-template-columns:1fr}}
  .finding-box{background:var(--bg); border:1px solid var(--line); border-radius:var(--radius); padding:20px}
  .finding-box h4{font-family:var(--serif); font-size:15px; margin-bottom:10px; display:flex; align-items:center; gap:8px; color:var(--ink); font-weight:600}
  .finding-box h4 .dot{width:9px; height:9px; border-radius:50%}
  .finding-box.strength h4 .dot{background:var(--ok)}
  .finding-box.correction h4 .dot{background:var(--warn)}
  .finding-box textarea{width:100%; min-height:110px; background:var(--surface); border:1px solid var(--line); border-radius:var(--radius-xs); padding:11px; color:var(--ink); font-family:var(--sans); font-size:14px; resize:vertical}
  .finding-box textarea:focus{outline:none; border-color:var(--accent-deep); box-shadow:0 0 0 3px rgba(128,190,255,.15)}

  /* SCORE PANEL */
  .score-panel{background:var(--surface); border:1px solid var(--line); border-radius:var(--radius); padding:32px; margin-top:24px; text-align:center}
  .score-panel .ring{width:150px; height:150px; margin:0 auto 16px; position:relative; border-radius:50%; display:flex; align-items:center; justify-content:center; background:conic-gradient(var(--gold) calc(var(--p,0)*1%), var(--surface-2) 0)}
  .score-panel .ring::before{content:''; position:absolute; inset:12px; border-radius:50%; background:var(--bg)}
  .score-panel .ring .val{position:relative; font-family:var(--serif); font-size:38px; font-weight:700; color:var(--ink); letter-spacing:-1px}
  .score-panel .ring .val small{font-size:15px; color:var(--ink-mute)}
  .score-panel h3{font-family:var(--serif); font-size:21px; color:var(--ink); margin-bottom:5px; font-weight:700}
  .score-panel .verdict{font-size:14px; color:var(--ink-mute); margin-bottom:16px}
  .score-stars{font-size:28px; color:var(--gold); letter-spacing:4px; margin-bottom:5px}
  .score-stars .off{color:var(--line-strong)}
  .score-breakdown{display:grid; grid-template-columns:repeat(auto-fit,minmax(110px,1fr)); gap:12px; margin-top:22px; max-width:520px; margin-inline:auto}
  .score-breakdown .b{background:var(--bg); padding:12px; border-radius:var(--radius-xs); border:1px solid var(--line)}
  .score-breakdown .b .n{font-family:var(--serif); font-size:20px; color:var(--ink); font-weight:700}
  .score-breakdown .b .l{font-size:10.5px; color:var(--ink-mute); letter-spacing:.5px; text-transform:uppercase; margin-top:2px; font-weight:500}

  /* INSPECTIONS LIST */
  .insp-list{display:grid; gap:10px}
  .insp-item{background:var(--bg); border:1px solid var(--line); border-radius:var(--radius-sm); padding:16px 20px; display:grid; grid-template-columns:1fr auto auto; gap:14px; align-items:center; cursor:pointer; transition:all .15s}
  .insp-item:hover{border-color:var(--line-strong); box-shadow:var(--shadow); transform:translateX(2px)}
  .insp-item .h{font-family:var(--serif); font-size:16px; color:var(--ink); font-weight:600}
  .insp-item .m{font-size:12px; color:var(--ink-mute); margin-top:2px}
  .insp-status{padding:4px 11px; border-radius:12px; font-size:11px; font-weight:600; letter-spacing:.3px; text-transform:uppercase}
  .st-draft{background:var(--surface-2); color:var(--ink-mute)}
  .st-submitted{background:rgba(217,119,6,.1); color:var(--warn)}
  .st-approved{background:rgba(22,163,74,.1); color:var(--ok)}
  .st-rejected{background:rgba(220,38,38,.1); color:var(--bad)}
  .insp-score{font-family:var(--serif); font-size:22px; color:var(--ink); font-weight:700}

  .empty{text-align:center; padding:56px 20px; color:var(--ink-mute)}
  .empty .ic{font-size:42px; margin-bottom:12px; opacity:.3}
  .empty h3{font-family:var(--serif); color:var(--ink); font-size:18px; font-weight:600}

  /* MODAL */
  .modal-bg{position:fixed; inset:0; background:rgba(13,13,13,.4); backdrop-filter:blur(4px); z-index:200; display:none; align-items:center; justify-content:center; padding:20px}
  .modal-bg.show{display:flex}
  .modal{background:var(--bg); border:1px solid var(--line); border-radius:var(--radius); max-width:560px; width:100%; padding:28px; box-shadow:var(--shadow); max-height:90vh; overflow-y:auto}
  .modal h3{font-family:var(--serif); font-size:20px; margin-bottom:8px; color:var(--ink); font-weight:700}
  .modal p{color:var(--ink-mute); font-size:14px; margin-bottom:20px; line-height:1.6}
  .modal-actions{display:flex; gap:10px; justify-content:flex-end; flex-wrap:wrap; margin-top:20px}

  /* TOAST */
  .toast{position:fixed; bottom:24px; right:24px; z-index:300; background:var(--ink); border:1px solid var(--ink-2); border-radius:var(--radius-xs); padding:13px 18px; color:#fff; font-size:14px; box-shadow:var(--shadow); transform:translateY(120%); transition:transform .35s cubic-bezier(.4,1.4,.5,1); max-width:340px}
  .toast.show{transform:translateY(0)}
  .toast.ok{border-color:var(--ok)} .toast.bad{border-color:var(--bad)}

  /* ADMIN TABLE */
  .admin-table{width:100%; border-collapse:collapse; font-size:13.5px}
  .admin-table th{text-align:left; padding:10px 12px; border-bottom:1px solid var(--line-strong); font-size:11px; letter-spacing:.5px; text-transform:uppercase; color:var(--ink-dim); font-weight:600; white-space:nowrap}
  .admin-table td{padding:11px 12px; border-bottom:1px solid var(--line); color:var(--ink); vertical-align:middle}
  .admin-table tr:hover td{background:var(--surface)}
  .admin-table .nm{font-weight:600}
  .admin-table .em{color:var(--ink-mute); font-size:12.5px}
  .admin-table .actions{display:flex; gap:6px; flex-wrap:wrap; justify-content:flex-end}
  .table-wrap{overflow-x:auto; border:1px solid var(--line); border-radius:var(--radius); background:var(--bg)}

  /* CRITERIA EDITOR */
  .editor-section{background:var(--bg); border:1px solid var(--line); border-radius:var(--radius-sm); margin-bottom:14px; overflow:hidden}
  .editor-section-h{display:flex; align-items:center; gap:10px; padding:12px 16px; background:var(--surface); border-bottom:1px solid var(--line); cursor:pointer}
  .editor-section-h .code{font-family:var(--mono); font-size:12px; color:var(--gold); font-weight:600; width:60px}
  .editor-section-h .name{font-family:var(--serif); font-size:15px; font-weight:600; color:var(--ink); flex:1}
  .editor-section-h .cnt{font-size:11px; color:var(--ink-dim)}
  .editor-section-h .chev{color:var(--ink-dim); transition:transform .2s}
  .editor-section.open .editor-section-h .chev{transform:rotate(90deg)}
  .editor-section-body{display:none; padding:8px 0}
  .editor-section.open .editor-section-body{display:block}
  .editor-section-meta{padding:10px 16px; display:grid; grid-template-columns:1fr 1fr 80px; gap:10px; background:var(--surface-2); border-bottom:1px solid var(--line)}
  .editor-section-meta .field{gap:3px}
  .editor-section-meta .field label{font-size:10px}
  .editor-section-meta .field input{padding:6px 10px; font-size:13px}
  .editor-crit{display:grid; grid-template-columns:1fr 70px 70px 32px; gap:10px; padding:10px 16px; border-bottom:1px solid var(--line); align-items:start}
  .editor-crit:last-child{border-bottom:none}
  .editor-crit .txt{display:flex; flex-direction:column; gap:4px}
  .editor-crit .txt textarea{width:100%; border:1px solid var(--line); border-radius:6px; padding:6px 8px; font-size:12.5px; font-family:var(--sans); resize:vertical; min-height:36px; background:var(--bg)}
  .editor-crit .txt textarea:focus{outline:none; border-color:var(--accent-deep)}
  .editor-crit .txt .en{font-size:11px; color:var(--ink-dim)}
  .editor-crit .num-input{width:100%; border:1px solid var(--line); border-radius:6px; padding:6px 8px; font-size:13px; text-align:center; font-family:var(--mono)}
  .editor-crit .num-input:focus{outline:none; border-color:var(--accent-deep)}
  .editor-crit .mand-check{display:flex; align-items:center; justify-content:center; height:32px}
  .editor-crit .mand-check input{width:18px; height:18px; cursor:pointer; accent-color:var(--bad)}
  .editor-crit .del-btn{width:32px; height:32px; border:1px solid var(--line); background:var(--bg); border-radius:6px; cursor:pointer; color:var(--ink-dim); font-size:14px; display:flex; align-items:center; justify-content:center}
  .editor-crit .del-btn:hover{background:rgba(220,38,38,.08); color:var(--bad); border-color:rgba(220,38,38,.3)}
  .editor-crit-label{padding:0 16px 6px; font-size:10px; text-transform:uppercase; letter-spacing:.5px; color:var(--ink-dim); font-weight:600; display:grid; grid-template-columns:1fr 70px 70px 32px; gap:10px}
  .editor-toolbar{display:flex; gap:10px; flex-wrap:wrap; justify-content:space-between; align-items:center; margin-bottom:16px; padding:14px 16px; background:var(--surface); border:1px solid var(--line); border-radius:var(--radius-sm)}
  .editor-toolbar .info{font-size:12px; color:var(--ink-mute)}
  .editor-toolbar .info b{color:var(--ink); font-weight:600}

  /* RESPONSIVE */
  @media(max-width:640px){
    .wrap{padding:18px 14px 70px}
    .hero{padding:32px 22px}
    .crit-row{grid-template-columns:28px 1fr; gap:10px}
    .crit-actions{grid-column:2; justify-content:flex-start; margin-top:8px}
    .crit-note{grid-column:2}
    .progress-wrap{grid-template-columns:1fr}
    .insp-item{grid-template-columns:1fr; gap:10px}
    .topbar{padding:12px 18px}
    .editor-crit{grid-template-columns:1fr; gap:6px}
    .editor-crit-label{display:none}
    .editor-section-meta{grid-template-columns:1fr}
  }
  .hidden{display:none !important}
  .muted{color:var(--ink-mute)}
  .gold{color:var(--gold)}
  a{color:var(--accent-deep)}
"""

# ============================================================
# BODY
# ============================================================
BODY = """<body>

<!-- ===================== AUTH SCREEN ===================== -->
<div id="authScreen" class="auth-screen hidden">
  <div class="auth-card">
    <div class="auth-brand">
      <div class="brand-mark">★</div>
      <h1>Ethio Star</h1>
    </div>
    <div class="auth-sub">Hotel Inspection System · Ministry of Tourism</div>
    <div class="auth-tabs">
      <button class="auth-tab active" data-tab="login" onclick="switchAuthTab('login')">Sign in</button>
      <button class="auth-tab" data-tab="register" onclick="switchAuthTab('register')">Register</button>
    </div>

    <!-- LOGIN -->
    <form id="loginForm" class="field-grid" style="grid-template-columns:1fr" onsubmit="return doLogin(event)">
      <div class="field full"><label>Email</label><input type="email" id="loginEmail" required placeholder="you@example.com"></div>
      <div class="field full"><label>Password</label><input type="password" id="loginPwd" required placeholder="••••••••"></div>
      <button class="btn btn-primary" type="submit" style="width:100%; justify-content:center; margin-top:4px">Sign in</button>
    </form>

    <!-- REGISTER -->
    <form id="registerForm" class="field-grid hidden" style="grid-template-columns:1fr" onsubmit="return doRegister(event)">
      <div class="field full"><label>Full name</label><input type="text" id="regName" required placeholder="Abebe Bekele"></div>
      <div class="field full"><label>Email</label><input type="email" id="regEmail" required placeholder="you@example.com"></div>
      <div class="field full"><label>Phone</label><input type="tel" id="regPhone" placeholder="+251 9xx xxx xxx"></div>
      <div class="field full"><label>Region</label>
        <select id="regRegion" required>
          <option value="">Select region…</option>
          <option>Addis Ababa</option><option>Oromia</option><option>Amhara</option>
          <option>Tigray</option><option>SNNPR</option><option>Somali</option>
          <option>Afar</option><option>Benishangul-Gumuz</option><option>Gambela</option>
          <option>Harari</option><option>Dire Dawa</option><option>Sidama</option>
          <option>South West Ethiopia</option>
        </select>
      </div>
      <div class="field full"><label>Position / title</label><input type="text" id="regTitle" placeholder="Senior Hotel Inspector"></div>
      <div class="field full"><label>Password</label><input type="password" id="regPwd" required minlength="6" placeholder="Min 6 characters"></div>
      <div class="field full"><label>Confirm password</label><input type="password" id="regPwd2" required minlength="6" placeholder="Re-enter password"></div>
      <button class="btn btn-primary" type="submit" style="width:100%; justify-content:center; margin-top:4px">Create account</button>
    </form>

    <div class="auth-note">
      <b>Default admin:</b> <code>admin@ethiostar.gov.et</code> / <code>admin123</code><br>
      New registrations get the <b>inspector</b> role. An admin can promote users or create accounts from the Admin panel.
    </div>
  </div>
</div>

<!-- ===================== APP (sidebar + main) ===================== -->
<div id="appShell" class="hidden">

<aside class="sidebar" id="sidebar">
  <div class="brand" onclick="show('dashboard')">
    <div class="brand-mark">★</div>
    <div class="brand-text">
      <h1>Ethio Star</h1>
      <p>Hotel Inspection</p>
    </div>
  </div>
  <div class="nav-section-label">Workspace</div>
  <nav class="nav-btns" id="navBtns">
    <button class="btn btn-ghost" data-nav="dashboard" onclick="show('dashboard')"><span class="ic">◷</span> Dashboard</button>
    <button class="btn btn-ghost" data-nav="inspections" onclick="show('inspections')"><span class="ic">≣</span> Inspections</button>
    <button class="btn btn-ghost" data-nav="criteria" onclick="show('criteria')"><span class="ic">⚖</span> Criteria</button>
    <button class="btn btn-primary" onclick="newInspection()"><span class="ic">+</span> New Inspection</button>
    <div class="nav-section-label" id="adminNavLabel" style="display:none">Administration</div>
    <button class="btn btn-ghost btn-admin" data-nav="admin-overview" onclick="show('admin-overview')" id="navAdminOverview" style="display:none"><span class="ic">◆</span> Overview</button>
    <button class="btn btn-ghost btn-admin" data-nav="admin-users" onclick="show('admin-users')" id="navAdminUsers" style="display:none"><span class="ic">◔</span> Users</button>
    <button class="btn btn-ghost btn-admin" data-nav="admin-criteria" onclick="show('admin-criteria')" id="navAdminCriteria" style="display:none"><span class="ic">✎</span> Criteria Editor</button>
  </nav>
  <div class="sidebar-foot">
    <div class="user-chip" id="userChip">
      <div class="user-avatar" id="userAvatar">A</div>
      <div class="info"><div class="nm" id="userName">—</div><div class="rl" id="userRole">—</div></div>
      <button class="btn btn-ghost btn-sm" onclick="logout()" title="Sign out" style="padding:5px 8px">⏻</button>
    </div>
    <span id="dbBadge" class="db-badge db-unknown" title="Checking database connection…">
      <span class="db-dot"></span><span class="db-text">DB…</span>
    </span>
  </div>
</aside>

<div class="main">
  <header class="topbar">
    <button class="menu-toggle" onclick="toggleSidebar()">☰</button>
    <div>
      <div class="page-title" id="pageTitle">Dashboard</div>
      <div class="page-sub" id="pageSub">Ethio Star Hotel Inspection System</div>
    </div>
    <div class="topbar-spacer"></div>
  </header>

  <div class="wrap">

    <!-- DASHBOARD -->
    <section id="dashboard" class="view active">
      <div class="hero">
        <div class="hero-eyebrow">Ministry of Tourism · Directorate of Quality Assurance</div>
        <h2>Digital inspection for <em>1 &amp; 2-star</em> hotels</h2>
        <p>A versioned, bilingual (Afaan Oromoo / English) criteria engine with weighted scoring, mandatory gates, and an immutable audit trail. Built to replace the paper checklist with a defensible, data-driven rating process.</p>
        <div class="hero-stats">
          <div class="stat"><div class="stat-num" id="hStatCrit">187</div><div class="stat-lbl">Criteria</div></div>
          <div class="stat"><div class="stat-num" id="hStatSec">24</div><div class="stat-lbl">Sections</div></div>
          <div class="stat"><div class="stat-num" id="hStatMand">54</div><div class="stat-lbl">Mandatory</div></div>
          <div class="stat"><div class="stat-num" id="hStatInsp">0</div><div class="stat-lbl">My Inspections</div></div>
        </div>
      </div>
      <div class="grid grid-2" style="margin-top:24px">
        <div class="card"><div class="card-ic">★</div><h3>Start an inspection</h3><p>Open a fresh checklist against the active criteria set. Answers autosave to local storage; sync to PostgreSQL on submit.</p><button class="btn btn-primary" onclick="newInspection()">Begin inspection →</button></div>
        <div class="card"><div class="card-ic">≣</div><h3>Review saved inspections</h3><p>Pick up a draft, view a submitted score, or reopen a completed record. Every inspection is frozen once approved.</p><button class="btn" onclick="show('inspections')">Open list →</button></div>
        <div class="card"><div class="card-ic">⚖</div><h3>Browse the criteria</h3><p>All criteria across sections, bilingual with weights and mandatory flags. The single source of truth.</p><button class="btn" onclick="show('criteria')">View criteria →</button></div>
      </div>
      <div class="card" style="margin-top:20px">
        <h3 style="margin-bottom:14px">How scoring works</h3>
        <div class="grid grid-3">
          <div><div class="card-meta" style="color:var(--gold);margin-bottom:6px">01 · Mandatory gate</div><p style="font-size:13px">Any mandatory criterion marked <b style="color:var(--bad)">No</b> disqualifies the hotel, regardless of total score.</p></div>
          <div><div class="card-meta" style="color:var(--gold);margin-bottom:6px">02 · Weighted score</div><p style="font-size:13px">Σ(yes weights) ÷ Σ(yes+no weights) × 100. N/A items are excluded from the denominator.</p></div>
          <div><div class="card-meta" style="color:var(--gold);margin-bottom:6px">03 · Star thresholds</div><p style="font-size:13px">1-star requires ≥ 60% and all mandatory pass. 2-star requires ≥ 75% and all mandatory pass.</p></div>
        </div>
      </div>
    </section>

    <!-- INSPECTIONS LIST -->
    <section id="inspections" class="view">
      <div class="section-head">
        <div><h2>Inspections</h2><div class="sub" id="inspSub">Drafts, submissions, and certified records</div></div>
        <button class="btn btn-primary" onclick="newInspection()">+ New Inspection</button>
      </div>
      <div id="inspList" class="insp-list"></div>
    </section>

    <!-- INSPECTION FORM -->
    <section id="form" class="view">
      <button class="btn btn-ghost btn-sm" onclick="show('inspections')" style="margin-bottom:12px">← Back to list</button>
      <div class="form-head">
        <h2 id="formTitle">New Inspection</h2>
        <div class="meta" id="formMeta">Criteria set v2.0 · 187 criteria</div>
        <div class="field-grid" id="hotelFields"></div>
      </div>
      <div class="progress-wrap">
        <div>
          <div class="progress-info">
            <div><b id="pAns">0</b><span>answered</span></div>
            <div><b id="pYes">0</b><span>yes</span></div>
            <div><b id="pNo">0</b><span>no</span></div>
            <div><b id="pNa">0</b><span>n/a</span></div>
            <div><b id="pPct">0%</b><span>complete</span></div>
          </div>
          <div class="progress-bar"><div class="progress-fill" id="pFill"></div></div>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap">
          <button class="btn btn-sm" onclick="saveInspection(true)">Save draft</button>
          <button class="btn btn-primary btn-sm" onclick="submitInspection()">Submit</button>
        </div>
      </div>
      <div id="criteriaForm"></div>
      <div class="findings">
        <div class="finding-box strength"><h4><span class="dot"></span>Strong points observed</h4><textarea id="fStrength" placeholder="Section 20 — record the hotel's notable strengths..."></textarea></div>
        <div class="finding-box correction"><h4><span class="dot"></span>Points needing correction</h4><textarea id="fCorrection" placeholder="Section 21 — record what must be fixed before certification..."></textarea></div>
      </div>
      <div class="score-panel" id="scorePanel">
        <div class="ring" id="scoreRing"><div class="val"><span id="scoreVal">0</span><small>%</small></div></div>
        <div class="score-stars" id="scoreStars"></div>
        <h3 id="scoreVerdict">Not yet scored</h3>
        <div class="verdict" id="scoreVerdictSub">Answer criteria to compute a recommendation.</div>
        <div class="score-breakdown" id="scoreBreakdown"></div>
      </div>
      <div style="margin-top:22px; display:flex; gap:10px; flex-wrap:wrap; justify-content:flex-end">
        <button class="btn btn-danger btn-sm" onclick="deleteInspection()">Delete inspection</button>
        <button class="btn btn-primary" onclick="submitInspection()">Submit for review</button>
      </div>
    </section>

    <!-- CRITERIA BROWSE -->
    <section id="criteria" class="view">
      <div class="section-head">
        <div><h2>Inspection Criteria</h2><div class="sub" id="critSub">Version 2.0 · 24 sections · 187 items · 54 mandatory</div></div>
        <input class="btn btn-ghost" id="critFilter" placeholder="Filter..." oninput="renderCriteria()" style="min-width:180px; text-align:left">
      </div>
      <div class="sec-grid" id="secGrid"></div>
    </section>

    <!-- ADMIN: OVERVIEW -->
    <section id="admin-overview" class="view">
      <div class="section-head"><div><h2>System Overview</h2><div class="sub">Admin dashboard · users, inspections, criteria health</div></div></div>
      <div class="grid grid-3" id="adminStats"></div>
      <div class="grid grid-2" style="margin-top:20px">
        <div class="card"><h3>Recent users</h3><div id="adminRecentUsers" style="margin-top:12px"></div><button class="btn btn-sm" style="margin-top:14px" onclick="show('admin-users')">Manage users →</button></div>
        <div class="card"><h3>Recent inspections</h3><div id="adminRecentInsp" style="margin-top:12px"></div><button class="btn btn-sm" style="margin-top:14px" onclick="show('inspections')">All inspections →</button></div>
      </div>
      <div class="card" style="margin-top:20px">
        <h3>Criteria set</h3>
        <p id="adminCriteriaInfo" style="margin-bottom:14px">—</p>
        <div style="display:flex; gap:10px; flex-wrap:wrap">
          <button class="btn btn-primary btn-sm" onclick="show('admin-criteria')">Open criteria editor →</button>
          <button class="btn btn-sm" onclick="exportCriteria()">Export criteria (JSON)</button>
        </div>
      </div>
    </section>

    <!-- ADMIN: USERS -->
    <section id="admin-users" class="view">
      <div class="section-head">
        <div><h2>User Management</h2><div class="sub" id="usersSub">All registered users</div></div>
        <button class="btn btn-primary" onclick="openUserModal()">+ Add user</button>
      </div>
      <div class="table-wrap">
        <table class="admin-table">
          <thead><tr><th>Name</th><th>Email / Phone</th><th>Region</th><th>Role</th><th>Status</th><th>Created</th><th style="text-align:right">Actions</th></tr></thead>
          <tbody id="usersTableBody"></tbody>
        </table>
      </div>
    </section>

    <!-- ADMIN: CRITERIA EDITOR -->
    <section id="admin-criteria" class="view">
      <div class="section-head">
        <div><h2>Criteria Editor</h2><div class="sub">Edit sections, questions, weights, and mandatory flags</div></div>
      </div>
      <div class="editor-toolbar">
        <div class="info" id="editorInfo">—</div>
        <div style="display:flex; gap:8px; flex-wrap:wrap">
          <button class="btn btn-sm" onclick="addEditorSection()">+ Add section</button>
          <button class="btn btn-danger btn-sm" onclick="resetCriteria()">Reset to v2.0</button>
          <button class="btn btn-primary btn-sm" onclick="saveCriteriaEdits()">Save changes</button>
        </div>
      </div>
      <div id="criteriaEditor"></div>
      <div style="margin-top:16px; display:flex; gap:10px; justify-content:flex-end">
        <button class="btn btn-primary" onclick="saveCriteriaEdits()">Save changes</button>
      </div>
    </section>

  </div>
</div>

</div>

<!-- USER MODAL -->
<div class="modal-bg" id="userModal">
  <div class="modal">
    <h3 id="userModalTitle">Add user</h3>
    <div class="field-grid">
      <div class="field full"><label>Full name</label><input type="text" id="umName" required></div>
      <div class="field full"><label>Email</label><input type="email" id="umEmail" required></div>
      <div class="field full"><label>Phone</label><input type="tel" id="umPhone"></div>
      <div class="field"><label>Region</label><select id="umRegion"><option>Addis Ababa</option><option>Oromia</option><option>Amhara</option><option>Tigray</option><option>SNNPR</option><option>Somali</option><option>Afar</option><option>Benishangul-Gumuz</option><option>Gambela</option><option>Harari</option><option>Dire Dawa</option><option>Sidama</option><option>South West Ethiopia</option></select></div>
      <div class="field"><label>Position / title</label><input type="text" id="umTitle"></div>
      <div class="field"><label>Role</label><select id="umRole"><option value="inspector">Inspector</option><option value="admin">Admin</option></select></div>
      <div class="field"><label>Status</label><select id="umStatus"><option value="active">Active</option><option value="disabled">Disabled</option></select></div>
      <div class="field full"><label>Password <span id="umPwdHint" style="font-weight:400; text-transform:none; letter-spacing:0"></span></label><input type="password" id="umPwd" placeholder="Set a password"></div>
    </div>
    <div class="modal-actions">
      <button class="btn btn-ghost" onclick="closeUserModal()">Cancel</button>
      <button class="btn btn-primary" onclick="saveUserModal()">Save</button>
    </div>
  </div>
</div>

<!-- CONFIRM MODAL -->
<div class="modal-bg" id="modal">
  <div class="modal">
    <h3 id="modalTitle">Confirm</h3>
    <p id="modalBody"></p>
    <div class="modal-actions">
      <button class="btn btn-ghost" onclick="closeModal()">Cancel</button>
      <button class="btn btn-primary" id="modalConfirm">Confirm</button>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
"""

# ============================================================
# JS
# ============================================================
JS = r"""
// ====================================================================
//  CRITERIA DATA — embedded defaults (v2.0, 187 items)
// ====================================================================
__CRITERIA_LINE__


// ====================================================================
//  AUTH & USER MANAGEMENT (localStorage-first, demo-grade)
//  NOTE: password storage is base64 obfuscation, NOT secure hashing.
//  Production must move auth server-side (bcrypt + httpOnly cookies).
// ====================================================================
const USERS_KEY = 'ethiostar_users';
const SESSION_KEY = 'ethiostar_session';
const CRIT_OVERRIDE_KEY = 'ethiostar_criteria_override';
const CRIT_VERSION_KEY = 'ethiostar_criteria_version';

function hashPwd(p){ return btoa('es_'+String(p)+'_v2'); }
function verifyPwd(p, h){ return hashPwd(p) === h; }

function getUsers(){ return JSON.parse(localStorage.getItem(USERS_KEY) || '[]'); }
function saveUsers(u){ localStorage.setItem(USERS_KEY, JSON.stringify(u)); }
function getSession(){ return JSON.parse(localStorage.getItem(SESSION_KEY) || 'null'); }
function saveSession(s){ localStorage.setItem(SESSION_KEY, JSON.stringify(s)); }

function seedDefaultAdmin(){
  const users = getUsers();
  if (users.length === 0){
    users.push({
      id: 'usr-admin', name: 'System Administrator', email: 'admin@ethiostar.gov.et',
      phone: '', region: 'Addis Ababa', title: 'Directorate of Quality Assurance',
      pwd: hashPwd('admin123'), role: 'admin', status: 'active',
      createdAt: new Date().toISOString()
    });
    saveUsers(users);
  }
}

function currentUser(){
  const s = getSession();
  if (!s) return null;
  return getUsers().find(u => u.id === s.userId) || null;
}

function login(email, pwd){
  const u = getUsers().find(x => x.email.toLowerCase() === email.toLowerCase().trim());
  if (!u) return {ok:false, msg:'No account with that email.'};
  if (!verifyPwd(pwd, u.pwd)) return {ok:false, msg:'Incorrect password.'};
  if (u.status === 'disabled') return {ok:false, msg:'Account disabled. Contact an administrator.'};
  saveSession({userId: u.id, ts: Date.now()});
  return {ok:true, user: u};
}

function register(data){
  const users = getUsers();
  if (users.find(u => u.email.toLowerCase() === data.email.toLowerCase().trim()))
    return {ok:false, msg:'An account with that email already exists.'};
  const u = {
    id: 'usr-' + Date.now() + '-' + Math.random().toString(36).slice(2,6),
    name: data.name, email: data.email.trim(), phone: data.phone||'', region: data.region,
    title: data.title||'', pwd: hashPwd(data.pwd), role: 'inspector', status: 'active',
    createdAt: new Date().toISOString()
  };
  users.push(u);
  saveUsers(users);
  saveSession({userId: u.id, ts: Date.now()});
  return {ok:true, user: u};
}

function logout(){
  localStorage.removeItem(SESSION_KEY);
  showAuthScreen();
}

// ====================================================================
//  AUTH UI
// ====================================================================
function showAuthScreen(){
  document.getElementById('authScreen').classList.remove('hidden');
  document.getElementById('appShell').classList.add('hidden');
}
function showAppShell(){
  document.getElementById('authScreen').classList.add('hidden');
  document.getElementById('appShell').classList.remove('hidden');
  const u = currentUser();
  if (!u){ showAuthScreen(); return; }
  // user chip
  document.getElementById('userName').textContent = u.name;
  document.getElementById('userRole').textContent = u.role + (u.title ? ' · ' + u.title : '');
  document.getElementById('userAvatar').textContent = (u.name||'?').trim().charAt(0).toUpperCase();
  // admin nav
  const isAdmin = u.role === 'admin';
  document.getElementById('adminNavLabel').style.display = isAdmin ? '' : 'none';
  ['navAdminOverview','navAdminUsers','navAdminCriteria'].forEach(id => {
    document.getElementById(id).style.display = isAdmin ? '' : 'none';
  });
  show('dashboard');
}

function switchAuthTab(tab){
  document.querySelectorAll('.auth-tab').forEach(t => t.classList.toggle('active', t.dataset.tab === tab));
  document.getElementById('loginForm').classList.toggle('hidden', tab !== 'login');
  document.getElementById('registerForm').classList.toggle('hidden', tab !== 'register');
}

function doLogin(e){
  e.preventDefault();
  const email = document.getElementById('loginEmail').value;
  const pwd = document.getElementById('loginPwd').value;
  const r = login(email, pwd);
  if (!r.ok){ toast(r.msg, 'bad'); return false; }
  toast('Welcome back, ' + r.user.name.split(' ')[0], 'ok');
  showAppShell();
  return false;
}

function doRegister(e){
  e.preventDefault();
  const pwd = document.getElementById('regPwd').value;
  const pwd2 = document.getElementById('regPwd2').value;
  if (pwd !== pwd2){ toast('Passwords do not match', 'bad'); return false; }
  const r = register({
    name: document.getElementById('regName').value,
    email: document.getElementById('regEmail').value,
    phone: document.getElementById('regPhone').value,
    region: document.getElementById('regRegion').value,
    title: document.getElementById('regTitle').value,
    pwd: pwd
  });
  if (!r.ok){ toast(r.msg, 'bad'); return false; }
  toast('Account created · welcome, ' + r.user.name.split(' ')[0], 'ok');
  showAppShell();
  return false;
}

// ====================================================================
//  CRITERIA — override system (admin edits live here)
// ====================================================================
function getActiveCriteria(){
  const ov = JSON.parse(localStorage.getItem(CRIT_OVERRIDE_KEY) || 'null');
  return ov || window.CRITERIA_DATA;
}
function getCriteriaVersion(){
  return localStorage.getItem(CRIT_VERSION_KEY) || window.CRITERIA_DATA.version;
}
function computeStats(data){
  let total=0, mand=0, weight=0;
  data.sections.forEach(s => s.c.forEach(c => { total++; if(c.m) mand++; weight += c.w; }));
  return {sections: data.sections.length, criteria_total: total, criteria_mandatory: mand, criteria_optional: total-mand, total_weight: weight};
}

let DATA = getActiveCriteria();
let ALL_CRIT = [];
function refreshCriteriaGlobals(){
  DATA = getActiveCriteria();
  ALL_CRIT = [];
  DATA.sections.forEach(s => {
    s.c.forEach((c, i) => ALL_CRIT.push({sid: s.code, sname_or: s.or, sname_en: s.en, idx: i, o: c.o, e: c.e, m: c.m, w: c.w}));
  });
}
refreshCriteriaGlobals();

// ====================================================================
//  STATE & PERSISTENCE (inspections)
// ====================================================================
const STORE_KEY = 'ethiostar_inspections_v2';
let inspections = JSON.parse(localStorage.getItem(STORE_KEY) || '[]');
let currentId = null;

function persist(){ localStorage.setItem(STORE_KEY, JSON.stringify(inspections)); }
function uid(){ return 'insp-' + Date.now() + '-' + Math.random().toString(36).slice(2,8); }
function now(){ return new Date().toISOString(); }

// ====================================================================
//  NAVIGATION
// ====================================================================
const PAGE_TITLES = {
  dashboard: ['Dashboard', 'Ethio Star Hotel Inspection System'],
  inspections: ['Inspections', 'Drafts, submissions, and certified records'],
  form: ['Inspection form', 'Answer criteria to compute the rating'],
  criteria: ['Criteria', 'Browse the active criteria set'],
  'admin-overview': ['System Overview', 'Admin dashboard'],
  'admin-users': ['User Management', 'Create, edit, and manage user accounts'],
  'admin-criteria': ['Criteria Editor', 'Edit questions, weights, and mandatory flags']
};
function show(view){
  const u = currentUser();
  if (!u){ showAuthScreen(); return; }
  // gate admin views
  if (view.startsWith('admin-') && u.role !== 'admin'){
    toast('Admin access required', 'bad');
    view = 'dashboard';
  }
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.getElementById(view).classList.add('active');
  document.querySelectorAll('.nav-btns .btn[data-nav]').forEach(b => {
    b.classList.toggle('active', b.dataset.nav === view);
  });
  const t = PAGE_TITLES[view] || ['Ethio Star', ''];
  document.getElementById('pageTitle').textContent = t[0];
  document.getElementById('pageSub').textContent = t[1];
  window.scrollTo(0,0);
  document.getElementById('sidebar').classList.remove('open');
  if (view === 'inspections') renderInspList();
  if (view === 'criteria') renderCriteria();
  if (view === 'dashboard') renderDashboard();
  if (view === 'admin-overview') renderAdminOverview();
  if (view === 'admin-users') renderUsersTable();
  if (view === 'admin-criteria') renderCriteriaEditor();
}
function toggleSidebar(){ document.getElementById('sidebar').classList.toggle('open'); }

function renderDashboard(){
  const stats = computeStats(DATA);
  const u = currentUser();
  const myInspections = u && u.role === 'admin' ? inspections : inspections.filter(i => i.userId === (u&&u.id));
  document.getElementById('hStatCrit').textContent = stats.criteria_total;
  document.getElementById('hStatSec').textContent = stats.sections;
  document.getElementById('hStatMand').textContent = stats.criteria_mandatory;
  document.getElementById('hStatInsp').textContent = myInspections.length;
}

// ====================================================================
//  INSPECTION CRUD
// ====================================================================
function newInspection(){
  const u = currentUser();
  const insp = {
    id: uid(), userId: u ? u.id : null, inspectorName: u ? u.name : '',
    hotel: { name:'', star:1, owner:'', city:'', region:'', license:'', date:new Date().toISOString().slice(0,10), inspector: u?u.name:'' },
    answers: {}, findings: { strength:'', correction:'' },
    status: 'draft', createdAt: now(), updatedAt: now(), submittedAt: null, score: null
  };
  inspections.unshift(insp);
  persist();
  openInspection(insp.id);
}

function openInspection(id){
  currentId = id;
  const insp = inspections.find(i => i.id === id);
  if (!insp){ toast('Inspection not found', 'bad'); return; }
  show('form');
  document.getElementById('formTitle').textContent = insp.hotel.name || 'New Inspection';
  document.getElementById('formMeta').textContent = `Criteria set v${getCriteriaVersion()} · ${computeStats(DATA).criteria_total} criteria · status: ${insp.status}`;
  renderHotelFields(insp);
  renderCriteriaForm(insp);
  document.getElementById('fStrength').value = insp.findings.strength || '';
  document.getElementById('fCorrection').value = insp.findings.correction || '';
  updateProgress(insp);
  updateScore(insp);
}

function renderHotelFields(insp){
  const f = [
    ['name','Hotel name', 'text'], ['star','Star applied', 'select'],
    ['owner','Owner / manager', 'text'], ['license','License no.', 'text'],
    ['city','City', 'text'], ['region','Region', 'text'],
    ['inspector','Inspector name', 'text'], ['date','Inspection date', 'date']
  ];
  const html = f.map(([k,l,t]) => {
    if (t === 'select'){
      return `<div class="field"><label>${l}</label><select data-h="${k}">
        <option value="1" ${insp.hotel.star==1?'selected':''}>1 star</option>
        <option value="2" ${insp.hotel.star==2?'selected':''}>2 star</option></select></div>`;
    }
    return `<div class="field"><label>${l}</label><input data-h="${k}" type="${t}" value="${insp.hotel[k]||''}" placeholder="${l}"></div>`;
  }).join('');
  document.getElementById('hotelFields').innerHTML = html;
  document.querySelectorAll('[data-h]').forEach(el => {
    el.oninput = () => {
      insp.hotel[el.dataset.h] = el.type === 'number' ? +el.value : el.value;
      if (el.dataset.h === 'name') document.getElementById('formTitle').textContent = el.value || 'New Inspection';
      insp.updatedAt = now(); persist();
    };
  });
}

function renderCriteriaForm(insp){
  let html = '';
  DATA.sections.forEach(s => {
    const mandCount = s.c.filter(c => c.m).length;
    html += `<div class="crit-section">
      <div class="crit-section-h">
        <span class="code">${s.code}</span>
        <span class="name">${s.en}<small>${s.or}</small></span>
        <span class="cnt">${s.c.length} items${mandCount?` · ${mandCount} mandatory`:''}</span>
      </div>`;
    s.c.forEach((c, i) => {
      const key = `${s.code}:${i}`;
      const ans = insp.answers[key] || {};
      const cls = ans.result ? `answered-${ans.result}` : '';
      const badge = c.m ? `<span class="badge badge-mand">mandatory</span>` : '';
      html += `<div class="crit-row ${cls}" data-key="${key}" data-mand="${c.m?1:0}" data-w="${c.w}">
        <div class="crit-num">${i+1}</div>
        <div class="crit-text"><span class="or">${c.o}${badge}</span><span class="en">${c.e}</span></div>
        <div class="crit-actions">
          <button class="rbtn ${ans.result==='yes'?'sel':''}" data-r="yes" title="Yes">✓</button>
          <button class="rbtn ${ans.result==='no'?'sel':''}" data-r="no" title="No">✕</button>
          <button class="rbtn ${ans.result==='na'?'sel':''}" data-r="na" title="N/A">—</button>
        </div>
        ${ans.result ? `<textarea class="crit-note" placeholder="Inspector note (optional)...">${ans.note||''}</textarea>` : ''}
      </div>`;
    });
    html += `</div>`;
  });
  document.getElementById('criteriaForm').innerHTML = html;

  document.querySelectorAll('.crit-row').forEach(row => {
    const key = row.dataset.key;
    row.querySelectorAll('.rbtn').forEach(btn => {
      btn.onclick = () => {
        if (insp.status !== 'draft'){ toast('Locked: inspection submitted','bad'); return; }
        const r = btn.dataset.r;
        const cur = insp.answers[key] || {};
        insp.answers[key] = { result: cur.result === r ? null : r, note: cur.note || '' };
        insp.updatedAt = now(); persist();
        renderCriteriaForm(insp); updateProgress(insp); updateScore(insp);
      };
    });
    const note = row.querySelector('.crit-note');
    if (note){
      note.oninput = () => { insp.answers[key].note = note.value; insp.updatedAt = now(); persist(); };
    }
  });

  ['fStrength','fCorrection'].forEach((id, idx) => {
    const k = idx === 0 ? 'strength' : 'correction';
    document.getElementById(id).oninput = e => { insp.findings[k] = e.target.value; insp.updatedAt = now(); persist(); };
  });
}

function updateProgress(insp){
  let ans=0, yes=0, no=0, na=0;
  Object.values(insp.answers).forEach(a => { if (a.result){ ans++; if(a.result==='yes')yes++; else if(a.result==='no')no++; else na++; } });
  const total = computeStats(DATA).criteria_total;
  const pct = Math.round(ans/total*100);
  document.getElementById('pAns').textContent = ans;
  document.getElementById('pYes').textContent = yes;
  document.getElementById('pNo').textContent = no;
  document.getElementById('pNa').textContent = na;
  document.getElementById('pPct').textContent = pct + '%';
  document.getElementById('pFill').style.width = pct + '%';
}

function computeScore(insp){
  let yesW=0, noW=0, mandFail=false, yesCnt=0, noCnt=0, naCnt=0;
  ALL_CRIT.forEach(c => {
    const a = insp.answers[`${c.sid}:${c.idx}`];
    if (!a || !a.result) return;
    if (a.result === 'yes'){ yesW += c.w; yesCnt++; }
    else if (a.result === 'no'){ noW += c.w; noCnt++; if (c.m) mandFail = true; }
    else { naCnt++; }
  });
  const denom = yesW + noW;
  const score = denom ? Math.round(yesW/denom*10000)/100 : 0;
  const eligible = !mandFail && score >= 60;
  let star = null;
  if (!mandFail && score >= 75) star = 2;
  else if (!mandFail && score >= 60) star = 1;
  return { score, mandFail, eligible, star, yesCnt, noCnt, naCnt, yesW, noW };
}

function updateScore(insp){
  const s = computeScore(insp);
  insp.score = s; persist();
  document.getElementById('scoreVal').textContent = Math.round(s.score);
  document.getElementById('scoreRing').style.setProperty('--p', s.score);
  let stars = '';
  for (let i=0;i<2;i++) stars += i < (s.star||0) ? '★' : '<span class="off">★</span>';
  document.getElementById('scoreStars').innerHTML = stars || '<span class="off">★★</span>';
  const v = document.getElementById('scoreVerdict');
  const vs = document.getElementById('scoreVerdictSub');
  if (s.mandFail){ v.textContent = 'Not eligible — mandatory gate failed'; vs.textContent = 'One or more mandatory criteria were marked No. The hotel cannot be rated until these are resolved.'; }
  else if (s.score === 0){ v.textContent = 'Not yet scored'; vs.textContent = 'Answer criteria to compute a recommendation.'; }
  else if (s.star === 2){ v.textContent = 'Recommended for 2-star certification'; vs.textContent = 'Meets the 75% threshold with all mandatory criteria passed.'; }
  else if (s.star === 1){ v.textContent = 'Recommended for 1-star certification'; vs.textContent = 'Meets the 60% threshold with all mandatory criteria passed.'; }
  else { v.textContent = 'Below threshold'; vs.textContent = 'Score is below 60%. The hotel does not currently qualify for a star rating.'; }
  document.getElementById('scoreBreakdown').innerHTML = `
    <div class="b"><div class="n">${s.yesCnt}</div><div class="l">Yes</div></div>
    <div class="b"><div class="n">${s.noCnt}</div><div class="l">No</div></div>
    <div class="b"><div class="n">${s.naCnt}</div><div class="l">N/A</div></div>
    <div class="b"><div class="n" style="color:${s.mandFail?'var(--bad)':'var(--ok)'}">${s.mandFail?'FAIL':'PASS'}</div><div class="l">Mandatory</div></div>`;
}

function saveInspection(silent){
  const insp = inspections.find(i => i.id === currentId);
  if (!insp) return;
  insp.findings.strength = document.getElementById('fStrength').value;
  insp.findings.correction = document.getElementById('fCorrection').value;
  insp.updatedAt = now(); persist();
  if (!silent) toast('Draft saved', 'ok');
}

function submitInspection(){
  const insp = inspections.find(i => i.id === currentId);
  if (!insp) return;
  const s = computeScore(insp);
  const ansCount = Object.values(insp.answers).filter(a=>a.result).length;
  const total = computeStats(DATA).criteria_total;
  if (ansCount < total * 0.5){
    openModal('Submit incomplete inspection?',
      `Only ${ansCount} of ${total} criteria answered. Submit anyway? The score will be computed from answered items only.`,
      () => doSubmit(insp, s));
    return;
  }
  doSubmit(insp, s);
}

function doSubmit(insp, s){
  insp.status = 'submitted'; insp.submittedAt = now(); insp.score = s; insp.updatedAt = now(); persist();
  toast(`Submitted · score ${Math.round(s.score)}% · ${s.star?s.star+'-star':'not eligible'}`, s.eligible?'ok':'bad');
  show('inspections');
}

function deleteInspection(){
  openModal('Delete this inspection?',
    'This cannot be undone. The draft and all answers will be permanently removed.',
    () => { inspections = inspections.filter(i => i.id !== currentId); persist(); toast('Inspection deleted', 'ok'); show('inspections'); });
}

function renderInspList(){
  const u = currentUser();
  const list = u && u.role === 'admin' ? inspections : inspections.filter(i => i.userId === (u && u.id));
  document.getElementById('inspSub').textContent = u && u.role === 'admin' ? 'All inspections (admin view)' : 'Your drafts, submissions, and certified records';
  const el = document.getElementById('inspList');
  if (!list.length){
    el.innerHTML = `<div class="empty"><div class="ic">★</div><h3>No inspections yet</h3><p style="margin-top:8px">Click "New Inspection" to begin.</p></div>`;
    return;
  }
  el.innerHTML = list.map(i => {
    const s = i.score || computeScore(i);
    const sc = i.status === 'draft' ? 'st-draft' : i.status === 'submitted' ? 'st-submitted' : i.status === 'approved' ? 'st-approved' : 'st-rejected';
    const st = i.status.charAt(0).toUpperCase() + i.status.slice(1);
    const by = u && u.role === 'admin' && i.inspectorName ? ` · ${i.inspectorName}` : '';
    return `<div class="insp-item" onclick="openInspection('${i.id}')">
      <div>
        <div class="h">${i.hotel.name || 'Untitled inspection'}</div>
        <div class="m">${i.hotel.city || '—'} · ${i.hotel.star||1}★ applied · ${i.hotel.date||'no date'}${by}</div>
      </div>
      <div class="insp-score">${i.status==='draft'?'—':Math.round(s.score)+'%'}</div>
      <div class="insp-status ${sc}">${st}</div>
    </div>`;
  }).join('');
}

function renderCriteria(){
  const stats = computeStats(DATA);
  document.getElementById('critSub').textContent = `Version ${getCriteriaVersion()} · ${stats.sections} sections · ${stats.criteria_total} items · ${stats.criteria_mandatory} mandatory`;
  const filter = (document.getElementById('critFilter').value || '').toLowerCase();
  const el = document.getElementById('secGrid');
  el.innerHTML = DATA.sections.filter(s => {
    if (!filter) return true;
    return s.en.toLowerCase().includes(filter) || s.or.toLowerCase().includes(filter) ||
           s.c.some(c => c.o.toLowerCase().includes(filter) || c.e.toLowerCase().includes(filter));
  }).map(s => {
    const mand = s.c.filter(c=>c.m).length;
    const w = s.c.reduce((a,c)=>a+c.w,0);
    return `<div class="sec-card" onclick="filterTo('${s.code}')">
      <div class="sec-code">${s.code}</div>
      <div class="sec-name">${s.en}</div>
      <div class="sec-name-or">${s.or}</div>
      <div class="sec-foot">
        <span><b>${s.c.length}</b> items</span>
        ${mand?`<span class="pill pill-mand">${mand} mandatory</span>`:''}
        <span><b>${w}</b> weight</span>
      </div>
    </div>`;
  }).join('');
}

function filterTo(code){
  document.getElementById('critFilter').value = '';
  show('criteria');
  const el = document.getElementById('secGrid');
  const s = DATA.sections.find(x => x.code === code);
  if (!s) return;
  el.innerHTML = `<div style="grid-column:1/-1" class="crit-section">
    <div class="crit-section-h">
      <span class="code">${s.code}</span>
      <span class="name">${s.en}<small>${s.or}</small></span>
      <button class="btn btn-sm" onclick="renderCriteria()">← Back to all</button>
    </div>
    ${s.c.map((c,i) => `
      <div class="crit-row">
        <div class="crit-num">${i+1}</div>
        <div class="crit-text"><span class="or">${c.o}${c.m?'<span class="badge badge-mand">mandatory</span>':''}</span><span class="en">${c.e}</span></div>
        <div class="crit-actions"><span class="pill">weight ${c.w}</span></div>
      </div>`).join('')}
  </div>`;
}

// ====================================================================
//  ADMIN: OVERVIEW
// ====================================================================
function renderAdminOverview(){
  const stats = computeStats(DATA);
  const users = getUsers();
  const activeUsers = users.filter(u => u.status === 'active').length;
  const adminCount = users.filter(u => u.role === 'admin').length;
  document.getElementById('adminStats').innerHTML = `
    <div class="card"><div class="card-meta" style="color:var(--gold);margin-bottom:6px">Users</div><div class="stat-num">${users.length}</div><div class="stat-lbl">${activeUsers} active · ${adminCount} admin</div></div>
    <div class="card"><div class="card-meta" style="color:var(--gold);margin-bottom:6px">Inspections</div><div class="stat-num">${inspections.length}</div><div class="stat-lbl">${inspections.filter(i=>i.status==='draft').length} drafts · ${inspections.filter(i=>i.status==='submitted').length} submitted</div></div>
    <div class="card"><div class="card-meta" style="color:var(--gold);margin-bottom:6px">Criteria</div><div class="stat-num">${stats.criteria_total}</div><div class="stat-lbl">${stats.sections} sections · ${stats.criteria_mandatory} mandatory</div></div>`;
  // recent users
  const recent = [...users].sort((a,b)=>b.createdAt.localeCompare(a.createdAt)).slice(0,5);
  document.getElementById('adminRecentUsers').innerHTML = recent.length ? recent.map(u =>
    `<div style="display:flex; align-items:center; gap:10px; padding:7px 0; border-bottom:1px solid var(--line)"><div class="user-avatar" style="width:28px;height:28px;font-size:12px">${u.name.charAt(0).toUpperCase()}</div><div style="flex:1;min-width:0"><div style="font-size:13px;font-weight:600">${u.name}</div><div style="font-size:11px;color:var(--ink-mute)">${u.email}</div></div><span class="pill ${u.role==='admin'?'pill-admin':''}">${u.role}</span></div>`).join('') :
    '<div class="muted" style="font-size:13px">No users yet.</div>';
  // recent inspections
  const recentInsp = inspections.slice(0,5);
  document.getElementById('adminRecentInsp').innerHTML = recentInsp.length ? recentInsp.map(i =>
    `<div style="display:flex; align-items:center; gap:10px; padding:7px 0; border-bottom:1px solid var(--line)"><div style="flex:1;min-width:0"><div style="font-size:13px;font-weight:600">${i.hotel.name||'Untitled'}</div><div style="font-size:11px;color:var(--ink-mute)">${i.hotel.date||'—'} · ${i.inspectorName||'—'}</div></div><span class="insp-status ${i.status==='draft'?'st-draft':i.status==='submitted'?'st-submitted':'st-approved'}">${i.status}</span></div>`).join('') :
    '<div class="muted" style="font-size:13px">No inspections yet.</div>';
  // criteria info
  const isEdited = localStorage.getItem(CRIT_OVERRIDE_KEY) !== null;
  document.getElementById('adminCriteriaInfo').textContent = `Active version: v${getCriteriaVersion()} · ${stats.sections} sections · ${stats.criteria_total} criteria · ${stats.criteria_mandatory} mandatory · ${isEdited ? 'customised (overriding embedded v2.0)' : 'embedded defaults'}`;
}

// ====================================================================
//  ADMIN: USERS
// ====================================================================
let editingUserId = null;
function renderUsersTable(){
  const users = getUsers();
  document.getElementById('usersSub').textContent = `${users.length} users · ${users.filter(u=>u.role==='admin').length} admin`;
  const me = currentUser();
  document.getElementById('usersTableBody').innerHTML = users.map(u => {
    const created = new Date(u.createdAt).toLocaleDateString();
    const rolePill = u.role === 'admin' ? `<span class="pill pill-admin">${u.role}</span>` : `<span class="pill">${u.role}</span>`;
    const statusPill = u.status === 'active' ? `<span class="pill pill-active">active</span>` : `<span class="pill pill-disabled">disabled</span>`;
    const isMe = me && me.id === u.id;
    return `<tr>
      <td class="nm">${u.name}${isMe?' <span style="color:var(--ink-dim);font-weight:400">(you)</span>':''}<div style="font-size:11px;color:var(--ink-dim)">${u.title||''}</div></td>
      <td><div>${u.email}</div><div class="em">${u.phone||'—'}</div></td>
      <td>${u.region||'—'}</td>
      <td>${rolePill}</td>
      <td>${statusPill}</td>
      <td style="color:var(--ink-mute);font-size:12px">${created}</td>
      <td><div class="actions">
        <button class="btn btn-sm" onclick="openUserModal('${u.id}')">Edit</button>
        ${u.role==='inspector'?`<button class="btn btn-sm" onclick="promoteUser('${u.id}')" title="Promote to admin">↧ admin</button>`:`<button class="btn btn-sm" onclick="demoteUser('${u.id}')" title="Demote to inspector">↥ inspector</button>`}
        ${u.status==='active'?`<button class="btn btn-sm" onclick="toggleUserStatus('${u.id}')" title="Disable">Disable</button>`:`<button class="btn btn-sm" onclick="toggleUserStatus('${u.id}')" title="Enable">Enable</button>`}
        ${isMe?'':`<button class="btn btn-danger btn-sm" onclick="deleteUser('${u.id}')">Delete</button>`}
      </div></td>
    </tr>`;
  }).join('') || '<tr><td colspan="7" style="text-align:center;padding:30px;color:var(--ink-mute)">No users.</td></tr>';
}

function openUserModal(id){
  editingUserId = id || null;
  const m = document.getElementById('userModal');
  if (id){
    const u = getUsers().find(x => x.id === id);
    if (!u) return;
    document.getElementById('userModalTitle').textContent = 'Edit user';
    document.getElementById('umName').value = u.name;
    document.getElementById('umEmail').value = u.email;
    document.getElementById('umPhone').value = u.phone||'';
    document.getElementById('umRegion').value = u.region||'Addis Ababa';
    document.getElementById('umTitle').value = u.title||'';
    document.getElementById('umRole').value = u.role;
    document.getElementById('umStatus').value = u.status;
    document.getElementById('umPwd').value = '';
    document.getElementById('umPwd').placeholder = 'Leave blank to keep current';
    document.getElementById('umPwdHint').textContent = '(leave blank to keep current password)';
  } else {
    document.getElementById('userModalTitle').textContent = 'Add user';
    ['umName','umEmail','umPhone','umTitle','umPwd'].forEach(id => document.getElementById(id).value = '');
    document.getElementById('umRegion').value = 'Addis Ababa';
    document.getElementById('umRole').value = 'inspector';
    document.getElementById('umStatus').value = 'active';
    document.getElementById('umPwd').placeholder = 'Set a password';
    document.getElementById('umPwdHint').textContent = '';
  }
  m.classList.add('show');
}
function closeUserModal(){ document.getElementById('userModal').classList.remove('show'); editingUserId = null; }

function saveUserModal(){
  const name = document.getElementById('umName').value.trim();
  const email = document.getElementById('umEmail').value.trim();
  const pwd = document.getElementById('umPwd').value;
  if (!name || !email){ toast('Name and email are required', 'bad'); return; }
  const users = getUsers();
  if (editingUserId){
    const u = users.find(x => x.id === editingUserId);
    if (!u) return;
    if (users.find(x => x.email.toLowerCase() === email.toLowerCase() && x.id !== editingUserId)){ toast('Email already in use', 'bad'); return; }
    u.name = name; u.email = email; u.phone = document.getElementById('umPhone').value;
    u.region = document.getElementById('umRegion').value; u.title = document.getElementById('umTitle').value;
    u.role = document.getElementById('umRole').value; u.status = document.getElementById('umStatus').value;
    if (pwd) u.pwd = hashPwd(pwd);
    saveUsers(users);
    toast('User updated', 'ok');
  } else {
    if (users.find(x => x.email.toLowerCase() === email.toLowerCase())){ toast('Email already in use', 'bad'); return; }
    if (!pwd){ toast('Password is required for new users', 'bad'); return; }
    users.push({
      id: 'usr-' + Date.now() + '-' + Math.random().toString(36).slice(2,6),
      name, email, phone: document.getElementById('umPhone').value, region: document.getElementById('umRegion').value,
      title: document.getElementById('umTitle').value, pwd: hashPwd(pwd),
      role: document.getElementById('umRole').value, status: document.getElementById('umStatus').value,
      createdAt: new Date().toISOString()
    });
    saveUsers(users);
    toast('User created', 'ok');
  }
  closeUserModal();
  renderUsersTable();
}

function promoteUser(id){
  const users = getUsers();
  const u = users.find(x => x.id === id);
  if (u){ u.role = 'admin'; saveUsers(users); toast(u.name + ' promoted to admin', 'ok'); renderUsersTable(); }
}
function demoteUser(id){
  const me = currentUser();
  if (me && me.id === id){ toast('Cannot demote yourself', 'bad'); return; }
  const users = getUsers();
  const u = users.find(x => x.id === id);
  if (u){ u.role = 'inspector'; saveUsers(users); toast(u.name + ' demoted to inspector', 'ok'); renderUsersTable(); }
}
function toggleUserStatus(id){
  const me = currentUser();
  if (me && me.id === id){ toast('Cannot disable your own account', 'bad'); return; }
  const users = getUsers();
  const u = users.find(x => x.id === id);
  if (u){ u.status = u.status === 'active' ? 'disabled' : 'active'; saveUsers(users); toast(u.name + ' ' + u.status, u.status==='active'?'ok':'bad'); renderUsersTable(); }
}
function deleteUser(id){
  const me = currentUser();
  if (me && me.id === id){ toast('Cannot delete your own account', 'bad'); return; }
  const u = getUsers().find(x => x.id === id);
  openModal('Delete user?', `Permanently delete ${u?u.name:'this user'}? Their inspections will be retained but unattributed.`,
    () => { saveUsers(getUsers().filter(x => x.id !== id)); toast('User deleted', 'ok'); renderUsersTable(); });
}

// ====================================================================
//  ADMIN: CRITERIA EDITOR
//  Edits a working copy; Save writes the override; Reset clears it.
// ====================================================================
let editorData = null;
function renderCriteriaEditor(){
  if (!editorData) editorData = JSON.parse(JSON.stringify(getActiveCriteria()));
  const stats = computeStats(editorData);
  const isEdited = localStorage.getItem(CRIT_OVERRIDE_KEY) !== null;
  document.getElementById('editorInfo').innerHTML = `Editing: v${getCriteriaVersion()} · <b>${stats.sections}</b> sections · <b>${stats.criteria_total}</b> criteria · <b>${stats.criteria_mandatory}</b> mandatory ${isEdited?'<span class="pill pill-admin" style="margin-left:6px">customised</span>':'<span class="pill" style="margin-left:6px">defaults</span>'}`;
  const el = document.getElementById('criteriaEditor');
  el.innerHTML = editorData.sections.map((s, si) => `
    <div class="editor-section" data-si="${si}">
      <div class="editor-section-h" onclick="toggleEditorSection(${si})">
        <span class="chev">▸</span>
        <span class="code">${s.code}</span>
        <span class="name">${s.en}</span>
        <span class="cnt">${s.c.length} items · ${s.c.filter(c=>c.m).length} mandatory</span>
      </div>
      <div class="editor-section-body">
        <div class="editor-section-meta">
          <div class="field"><label>Section code</label><input value="${s.code}" oninput="updateEditorSection(${si},'code',this.value)"></div>
          <div class="field"><label>Name (English)</label><input value="${s.en}" oninput="updateEditorSection(${si},'en',this.value)"></div>
          <div class="field"><label>Name (Afaan Oromoo)</label><input value="${s.or}" oninput="updateEditorSection(${si},'or',this.value)"></div>
        </div>
        <div class="editor-crit-label"><span>Question text (Oromoo / English) + weight + mandatory</span><span></span><span>Mand.</span><span></span></div>
        ${s.c.map((c, ci) => `
          <div class="editor-crit">
            <div class="txt">
              <textarea placeholder="Afaan Oromoo" oninput="updateEditorCrit(${si},${ci},'o',this.value)">${c.o||''}</textarea>
              <textarea placeholder="English" oninput="updateEditorCrit(${si},${ci},'e',this.value)">${c.e||''}</textarea>
            </div>
            <input type="number" class="num-input" min="1" max="10" value="${c.w}" oninput="updateEditorCrit(${si},${ci},'w',+this.value||1)" title="Weight">
            <div class="mand-check"><input type="checkbox" ${c.m?'checked':''} onchange="updateEditorCrit(${si},${ci},'m',this.checked)" title="Mandatory"></div>
            <button class="del-btn" onclick="deleteEditorCrit(${si},${ci})" title="Delete">✕</button>
          </div>`).join('')}
        <div style="padding:10px 16px"><button class="btn btn-sm" onclick="addEditorCrit(${si})">+ Add criterion</button></div>
      </div>
    </div>`).join('');
}

function toggleEditorSection(si){
  const sec = document.querySelector(`.editor-section[data-si="${si}"]`);
  if (sec) sec.classList.toggle('open');
}

function updateEditorSection(si, field, val){
  if (editorData && editorData.sections[si]) editorData.sections[si][field] = val;
}
function updateEditorCrit(si, ci, field, val){
  if (editorData && editorData.sections[si] && editorData.sections[si].c[ci]) editorData.sections[si].c[ci][field] = val;
}
function addEditorCrit(si){
  editorData.sections[si].c.push({o:'New criterion (Oromoo)', e:'New criterion (English)', m:false, w:1});
  renderCriteriaEditor();
  document.querySelector(`.editor-section[data-si="${si}"]`)?.classList.add('open');
}
function deleteEditorCrit(si, ci){
  openModal('Delete criterion?', 'Remove this criterion from the criteria set?',
    () => { editorData.sections[si].c.splice(ci,1); renderCriteriaEditor(); document.querySelector(`.editor-section[data-si="${si}"]`)?.classList.add('open'); });
}
function addEditorSection(){
  editorData.sections.push({code:String(editorData.sections.length+1), or:'Kutaa haaraa', en:'New section', c:[{o:'New criterion', e:'New criterion', m:false, w:1}]});
  renderCriteriaEditor();
  document.querySelector(`.editor-section[data-si="${editorData.sections.length-1}"]`)?.classList.add('open');
}

function saveCriteriaEdits(){
  // validate
  let errors = [];
  editorData.sections.forEach((s, si) => {
    if (!s.code) errors.push(`Section ${si+1}: missing code`);
    if (!s.en) errors.push(`Section ${s.code}: missing English name`);
    s.c.forEach((c, ci) => {
      if (!c.o && !c.e) errors.push(`${s.code}:${ci+1}: both texts empty`);
      if (!c.w || c.w < 1) c.w = 1;
    });
  });
  if (errors.length){ toast('Fix: ' + errors.slice(0,3).join('; '), 'bad'); return; }
  // recompute version
  const cur = getCriteriaVersion();
  const newVersion = cur === window.CRITERIA_DATA.version ? cur + '-edited' : cur;
  editorData.version = newVersion;
  editorData.stats = computeStats(editorData);
  localStorage.setItem(CRIT_OVERRIDE_KEY, JSON.stringify(editorData));
  localStorage.setItem(CRIT_VERSION_KEY, newVersion);
  refreshCriteriaGlobals();
  toast('Criteria saved · v' + newVersion, 'ok');
  renderCriteriaEditor();
}

function resetCriteria(){
  openModal('Reset criteria to v2.0?', 'This discards all edits and restores the original 187-criteria set. Existing inspections keep their stored answers (orphan answers are ignored in scoring).',
    () => {
      localStorage.removeItem(CRIT_OVERRIDE_KEY);
      localStorage.removeItem(CRIT_VERSION_KEY);
      editorData = null;
      refreshCriteriaGlobals();
      toast('Criteria reset to v2.0 defaults', 'ok');
      renderCriteriaEditor();
    });
}

function exportCriteria(){
  const data = getActiveCriteria();
  const blob = new Blob([JSON.stringify(data, null, 2)], {type:'application/json'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `criteria-v${getCriteriaVersion()}.json`;
  a.click();
  URL.revokeObjectURL(a.href);
  toast('Criteria exported', 'ok');
}

// ====================================================================
//  MODAL + TOAST
// ====================================================================
let modalCb = null;
function openModal(title, body, cb){
  document.getElementById('modalTitle').textContent = title;
  document.getElementById('modalBody').textContent = body;
  modalCb = cb;
  document.getElementById('modal').classList.add('show');
}
function closeModal(){ document.getElementById('modal').classList.remove('show'); modalCb = null; }
document.getElementById('modalConfirm').onclick = () => { if (modalCb) modalCb(); closeModal(); };
document.getElementById('modal').onclick = e => { if (e.target.id === 'modal') closeModal(); };
document.getElementById('userModal').onclick = e => { if (e.target.id === 'userModal') closeUserModal(); };

let toastT = null;
function toast(msg, kind){
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'toast show ' + (kind||'');
  clearTimeout(toastT);
  toastT = setTimeout(() => t.classList.remove('show'), 3200);
}

// ====================================================================
//  INIT
// ====================================================================
seedDefaultAdmin();
if (currentUser()){
  showAppShell();
} else {
  showAuthScreen();
}

// ====================================================================
// DATABASE STATUS BADGE (fails open, no console errors)
// ====================================================================
(function checkDbStatus(){
  const badge = document.getElementById('dbBadge');
  if (!badge) return;
  const setText = (cls, text, title) => {
    badge.className = 'db-badge ' + cls;
    badge.title = title;
    const t = badge.querySelector('.db-text');
    if (t) t.textContent = text;
  };
  const host = location.hostname;
  const isLocal = location.protocol === 'file:' || host === 'localhost' || host === '127.0.0.1' || host === '';
  if (isLocal) { setText('db-off', 'offline', 'Local/dev host. Deploy to Vercel to connect to Neon.'); return; }
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 6000);
  fetch('/api/health', { signal: ctrl.signal })
    .then(r => r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status)))
    .then(data => {
      if (data.ok && data.status === 'ready') setText('db-ok', 'DB live', `Neon · ${data.counts.criteria} criteria · ${data.counts.inspections} inspections`);
      else if (data.ok && data.status === 'schema_missing') setText('db-warn', 'DB empty', 'Neon reachable but schema not seeded. Run: npm run seed');
      else if (data.config_error) setText('db-warn', 'No DB', 'DATABASE_URL not set on Vercel.');
      else setText('db-warn', 'DB?', data.message || 'Unexpected health response');
    })
    .catch(() => setText('db-off', 'offline', 'API not reachable. Redeploy /api functions on Vercel.'))
    .finally(() => clearTimeout(timer));
})();
</script>
</body>
</html>
"""

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#ffffff">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath fill='%23b8860b' d='M12 2l2.9 6.3 6.9.7-5.1 4.7 1.4 6.8L12 17.8 5.9 20.5l1.4-6.8L2.2 9l6.9-.7z'/%3E%3C/svg%3E">
<title>Ethio Star · Hotel Inspection System</title>
<style>
"""

html = HEAD + CSS + "</style>\n</head>\n" + BODY + JS.replace("__CRITERIA_LINE__", CRITERIA_LINE)
Path("/home/z/my-project/public/index.html").write_text(html, encoding="utf-8")
print(f"wrote public/index.html ({len(html)} bytes)")
