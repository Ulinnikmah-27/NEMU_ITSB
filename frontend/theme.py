import streamlit as st
import base64
from backend.db import ROOT
CSS='''
<style>
.stApp{background:radial-gradient(ellipse at 90% 0%,#eeecff 0,transparent 42%),#f5f7fc;color:#172244;}
.block-container{max-width:1240px;padding-top:3.8rem;padding-bottom:2rem;}
h1,h2,h3{letter-spacing:-.035em;color:#172244!important;}h1{font-size:2.1rem!important;}h2{font-size:1.65rem!important;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#19264b,#121d37)!important;}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3{color:#eef3ff!important;}
[data-testid="stMetric"]{background:#fff;padding:18px 20px;border-radius:17px;border:1px solid #e3e7f2;border-top:3px solid #8070cb;box-shadow:0 5px 20px #17224405;}
[data-testid="stMetricLabel"] p{color:#61708a!important;font-weight:500;}[data-testid="stMetricValue"]{color:#1a2b58!important;font-weight:650;}
[data-testid="stForm"]{background:#fff;border:1px solid #e4e8f2;border-radius:17px;padding:20px;}
[data-testid="stExpander"]{border:1px solid #e3e7f1;border-radius:13px;background:#ffffffbb;}
[data-testid="stAlert"]{border-radius:13px;}[data-testid="stDataFrame"]{border:1px solid #e3e7f1;border-radius:14px;overflow:hidden;}
[data-testid="stButton"] button,[data-testid="stFormSubmitButton"] button{border-radius:10px;font-weight:600;}
button[kind="primary"]{background:linear-gradient(110deg,#6c55c7,#5142a6);border-color:transparent;}button[kind="primary"] p{color:white!important;}
.hero{background:linear-gradient(110deg,#213f7c,#6350b6);padding:24px 28px;border-radius:22px;margin-bottom:20px;color:white;box-shadow:0 8px 28px #233c7810;}
.hero h1{color:white!important;font-size:2rem!important;margin:0}.hero p{margin:8px 0 0;color:#e2e8ff}
/* Explicit white foreground on dark menu. Do not inherit form-button colors. */
[data-testid="stSidebar"] [data-testid="stButton"] button{background:transparent!important;color:#eef3ff!important;border:1px solid transparent!important;box-shadow:none;}
[data-testid="stSidebar"] [data-testid="stButton"] button p,[data-testid="stSidebar"] [data-testid="stButton"] button span{color:#eef3ff!important;opacity:1!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{background:#2b3c65!important;border-color:#465980!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{background:linear-gradient(100deg,#3b5db1,#6b52b9)!important;border-color:#8672cf!important;box-shadow:inset 3px 0 #ffcf5a,0 5px 13px #090f2730!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] p{font-weight:700!important;}
[data-testid="stSidebar"] button:focus-visible{outline:2px solid #ffcf5a!important;outline-offset:2px;}
[data-testid="stSidebar"] [data-testid="stSelectbox"] label{color:#eef3ff!important;}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"]{color:#182446!important;}

[data-testid="stSidebar"] [data-testid="stButton"] button{transition:background .18s ease,box-shadow .18s ease;min-height:43px!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button p{color:#f0f4ff!important;opacity:1!important;font-size:14px!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button [data-testid="stIconMaterial"]{color:#f0f4ff!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{box-shadow:inset 4px 0 #ffd15a,0 5px 16px #060d2638!important;border:1px solid #7868c6!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="secondary"]{border:1px solid transparent!important;background:transparent!important;}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="secondary"]:hover{background:#2d406b!important;border-color:#4b6091!important;}
[data-testid="stSidebar"] [data-testid="stPopover"] button{background:#26385f!important;color:#f0f4ff!important;border:1px solid #6178a2!important;}
[data-testid="stSidebar"] [data-testid="stPopover"] button p{color:#f0f4ff!important;}
.workspace-heading{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;margin:0 0 22px;padding:18px 0 20px;border-bottom:1px solid #e2e7f2;}
.workspace-eyebrow{font-size:11px;letter-spacing:1.7px;font-weight:650;color:#7464ac;margin-bottom:8px;}.workspace-heading h2{margin:0;font-size:27px!important;}.workspace-heading p{margin:8px 0 0;color:#748199;font-size:13px;}
.workspace-badge{white-space:nowrap;background:#ece8fb;color:#5e46ab;border:1px solid #ded6f6;border-radius:20px;padding:7px 13px;font-size:12px;font-weight:650;}
.summary-card{display:flex;gap:15px;align-items:center;background:white;border:1px solid #e3e7f3;border-radius:18px;padding:21px 18px;min-height:112px;box-shadow:0 5px 19px #1e335809;box-sizing:border-box;}
.summary-icon{width:43px;height:43px;border-radius:13px;display:flex;align-items:center;justify-content:center;background:#eee8ff;color:#7253c9;font-size:24px;flex-shrink:0;}
.summary-card.blue .summary-icon{background:#e7f1ff;color:#4e85bf}.summary-card.gold .summary-icon{background:#fff4d9;color:#bc8a22}.summary-card.green .summary-icon{background:#e4f4ed;color:#408b6d}
.summary-label{font-size:12px;color:#6f7c93;line-height:1.5}.summary-value{font-size:29px;font-weight:650;color:#1e2c52;line-height:1.35;margin-top:4px;}
.nemu-empty{text-align:center;background:linear-gradient(135deg,#f0edff,#f2f6ff);border:1px solid #e2dcf8;border-radius:20px;padding:40px 24px;margin:20px 0;}.nemu-empty>span{font-size:42px;color:#9a8bc5}.nemu-empty h3{font-size:19px!important;margin:12px 0 8px}.nemu-empty p{color:#77849a;font-size:14px;max-width:540px;margin:auto;line-height:1.7;}
[data-testid="stPlotlyChart"]{background:#fff;border:1px solid #e3e7f2;border-radius:18px;padding:8px;box-shadow:0 4px 16px #1f305005;}
@media(max-width:900px){.summary-card{padding:16px 12px;gap:9px;flex-wrap:wrap}.summary-icon{width:34px;height:34px}.summary-label{font-size:11px}.workspace-heading h2{font-size:23px!important}}

/* Fixed readable light surfaces even if a browser previously selected a dark theme. */
.stApp{color-scheme:light;}
[data-testid="stMain"] p,[data-testid="stMain"] label{color:#253455;}
[data-testid="stMain"] input,[data-testid="stMain"] textarea,[data-baseweb="select"]>div{background:#fff!important;color:#172244!important;}
[data-testid="stMain"] button[kind="secondary"]{background:white;color:#26365c;border-color:#cad3e5;}
[data-testid="stMain"] button[kind="secondary"] p{color:#26365c!important;}
[data-testid="stMain"] button[kind="primary"] p{color:white!important;}
[data-testid="stSidebar"] [data-baseweb="select"] *{color:#182446!important;}
.catalog-cover{height:72px;background:linear-gradient(120deg,#dfeaff,#eee5ff);border-radius:12px;display:flex;align-items:center;justify-content:center;margin-bottom:9px;overflow:hidden;border-bottom:3px solid #f7cb56;}
.catalog-cover img{height:62px;max-width:90%;object-fit:contain}.catalog-cover span{font-size:38px;color:#5c4cb6}
.catalog-title{font-size:18px;font-weight:750;color:#182446;line-height:1.3;height:47px;overflow:hidden;}
.catalog-tag{font-size:11px;color:#5b47a0;background:#f0eaff;border-radius:15px;display:inline-block;padding:3px 9px;margin:3px 0 6px;}
.catalog-description{font-size:12px;line-height:1.5;color:#50617c;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:36px;max-height:36px;margin-bottom:9px;}
@media(max-width:640px){.catalog-title{height:auto}.catalog-description{-webkit-line-clamp:3;max-height:54px}.catalog-cover{height:90px}}

</style>'''

def setup(me=None):
    from .theme_modes import select_theme,is_dark
    select_theme()
    st.markdown(CSS,unsafe_allow_html=True)
    from .club_art import stylesheet
    st.markdown(stylesheet(),unsafe_allow_html=True)
    st.markdown(visual_styles(is_dark()),unsafe_allow_html=True)

def hero(me=None):
    logo=ROOT/'assets/logo_nemu.png'
    data=logo.read_bytes() if logo.is_file() else None
    if me:
        from backend.service import asset
        data=asset(me['id'],'nemu') or data
    emblem=('data:image/png;base64,'+base64.b64encode(data).decode()) if data else ''
    image=f'<img src="{emblem}" alt="Logo NEMU" style="width:140px;height:140px;object-fit:contain;border-radius:16px;flex-shrink:0">' if emblem else ''
    st.markdown(f'<div class="hero" style="display:flex;align-items:center;gap:24px;flex-wrap:wrap">{image}<div><h1>NEMU</h1><p>Navigasi Eksplorasi Minat UKM · Institut Teknologi Sains Bandung</p><p>Temukan minat, kenali potensi, dan pilih komunitasmu.</p></div></div>',unsafe_allow_html=True)

from functools import lru_cache
@lru_cache(maxsize=2)
def visual_styles(dark=False):
    fonts=[]
    for name,family,weight in [('Inter-Regular','Inter','400'),('Inter-SemiBold','Inter','600'),('PlusJakartaSans-Bold','Plus Jakarta Sans','700')]:
        encoded=base64.b64encode((ROOT/'assets/fonts'/(name+'.woff2')).read_bytes()).decode()
        fonts.append('@font-face{font-family:"'+family+'";font-style:normal;font-weight:'+weight+';font-display:swap;src:url(data:font/woff2;base64,'+encoded+') format("woff2");}')
    background=base64.b64encode((ROOT/'assets/background.webp').read_bytes()).decode()
    from .theme_modes import DARK_CSS
    overlay='linear-gradient(135deg,#071024ed,#152444e3)' if dark else 'linear-gradient(120deg,#f5f8fb88,#e3f3f066)'
    return '<style>'+''.join(fonts)+'.stApp{background:'+overlay+',url(data:image/webp;base64,'+background+') center/cover fixed!important;}'+GLASS_CSS+(DARK_CSS if dark else '')+'</style>'
GLASS_CSS="""
html,body,.stApp,input,textarea,button,[data-baseweb="select"]{font-family:'Inter',system-ui,sans-serif!important;}
h1,h2,h3,h4,.catalog-title,.summary-value{font-family:'Plus Jakarta Sans','Inter',system-ui,sans-serif!important;letter-spacing:-.025em!important;color:#172b49;}
[data-testid="stMain"] p,[data-testid="stMain"] label{color:#20364d!important;line-height:1.65;}
[data-testid="stMain"] [data-testid="stCaptionContainer"] p{color:#465d70!important;}
[data-testid="stMain"] [data-testid="stForm"],[data-testid="stMain"] [data-testid="stExpander"],[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]>div,.summary-card,[data-testid="stMetric"],[data-testid="stPlotlyChart"],.st-key-auth_form{background:rgba(255,255,255,.9)!important;border:1px solid #ffffffee!important;border-radius:18px;box-shadow:0 7px 24px #153e5520;backdrop-filter:blur(12px);}
[data-testid="stSidebar"]{background:linear-gradient(170deg,#153e57f5,#254064f5,#126470ee)!important;}
[data-testid="stTextInput"] [data-baseweb="input"],[data-testid="stNumberInput"] [data-baseweb="input"],[data-testid="stTextArea"] [data-baseweb="textarea"],[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div{border:1.5px solid #70869e!important;border-radius:10px!important;background:#fffffff5!important;box-shadow:0 1px 3px #18324b10!important;opacity:1!important;}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,[data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within,[data-baseweb="select"]:focus-within{outline:2px solid #7568c7!important;outline-offset:1px;}
input,textarea{color:#172b49!important;}input::placeholder,textarea::placeholder{color:#62768b!important;opacity:1!important;}
button:focus-visible,a:focus-visible{outline:3px solid #e9aa2c!important;outline-offset:3px!important;}
[data-testid="stMain"] [data-testid="stButton"] button[kind="secondary"]{background:#ffffffe8!important;border:1px solid #9aaec2!important;color:#26365c!important;transition:transform .15s,box-shadow .15s;}
[data-testid="stMain"] [data-testid="stButton"] button:hover{transform:translateY(-2px);box-shadow:0 4px 12px #24485f24;}
[data-testid="stMain"] button[kind="primary"] p,[data-testid="stMain"] button[kind="primary"] span{color:#fff!important;}
.workspace-heading{padding:20px;background:#ffffffba;border:1px solid white;border-radius:18px;backdrop-filter:blur(8px);}
.st-key-auth_form{border-radius:24px!important;}.catalog-cover{background:#ffffffcb!important;}
@media(max-width:700px){.block-container{padding-left:1rem!important;padding-right:1rem!important}.workspace-heading{padding:15px}.workspace-badge{font-size:11px}input,textarea{font-size:16px!important;}.stApp{background-attachment:scroll!important;}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important;scroll-behavior:auto!important;}}
"""
