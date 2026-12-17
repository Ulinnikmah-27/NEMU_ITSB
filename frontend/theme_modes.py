"""Session-local appearance only: no server-global Streamlit config changes."""
import streamlit as st

def is_dark():return st.session_state.get('theme_choice','Terang')=='Gelap'
def clear_session():
    choice=st.session_state.get('theme_choice','Terang')
    st.session_state.clear();st.session_state['theme_choice']=choice

def select_theme():
    st.radio('Tema tampilan',['Terang','Gelap'],horizontal=True,key='theme_choice',help='Terang: pegunungan dan kartu kaca. Gelap: navy dengan aksen biru–ungu. Berlaku pada sesi browser ini.')

def chart(fig,**kwargs):
    # Figures are created per request. No shared figure object is cached or modified.
    dark=is_dark();text='#eef3ff' if dark else '#20364d';grid='#34415e' if dark else '#dbe4ed'
    fig.update_layout(template='plotly_dark' if dark else 'plotly_white',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='#16223b' if dark else 'rgba(255,255,255,0.94)',font=dict(color=text,family='Inter, sans-serif'),title_font_color=text,legend_font_color=text,hoverlabel=dict(bgcolor='#1b2948' if dark else '#fff',font_color=text))
    fig.update_xaxes(gridcolor=grid,tickfont_color=text,title_font_color=text,zerolinecolor=grid)
    fig.update_yaxes(gridcolor=grid,tickfont_color=text,title_font_color=text,zerolinecolor=grid)
    return st.plotly_chart(fig,**kwargs)

def table(data,**kwargs):
    if is_dark():
        import pandas as pd
        from pandas.io.formats.style import Styler
        if isinstance(data,Styler):data=data.set_properties(**{'background-color':'#17243d','color':'#eef3ff'})
        else:data=pd.DataFrame(data).style.set_properties(**{'background-color':'#17243d','color':'#eef3ff'})
    return st.dataframe(data,**kwargs)

DARK_CSS='''
.stApp{color-scheme:dark!important;color:#eef3ff!important;}
[data-testid="stHeader"]{background:#111b31d9!important;}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,[data-testid="stMain"] h4,[data-testid="stMain"] p,[data-testid="stMain"] label,[data-testid="stMain"] li,[data-testid="stMain"] summary,[data-testid="stMain"] [data-testid="stMarkdownContainer"]{color:#edf3ff!important;}
[data-testid="stMain"] [data-testid="stCaptionContainer"] p{color:#bccbe0!important;}
[data-testid="stMain"] [data-testid="stForm"],[data-testid="stMain"] [data-testid="stExpander"],[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]>div,[data-testid="stMain"] [data-testid="stMetric"],[data-testid="stMain"] [data-testid="stPlotlyChart"],.st-key-auth_form{background:#17243de8!important;border:1px solid #526487!important;box-shadow:0 8px 24px #02061450!important;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0c142af5,#172344f8)!important;border-right:1px solid #3a4d72;}
[data-testid="stMain"] .workspace-heading{background:#17243de8!important;border-color:#526487!important;}
[data-testid="stMain"] .workspace-eyebrow{color:#a8c6ff!important;}
[data-testid="stMain"] .workspace-badge{background:#32396a!important;color:#edf3ff!important;border-color:#7d8dde!important;}
[data-testid="stMain"] .summary-card{background:#182742ee!important;border-color:#526487!important;}
[data-testid="stMain"] .summary-label,[data-testid="stMain"] .catalog-description{color:#c8d5e8!important;}
[data-testid="stMain"] .summary-value,[data-testid="stMain"] .catalog-title{color:#f2f6ff!important;}
[data-testid="stMain"] .catalog-tag{background:#343e70!important;color:#edf1ff!important;}
[data-testid="stMain"] .catalog-cover{background:#eaf0fb!important;}
[data-testid="stMain"] .nemu-empty{background:linear-gradient(130deg,#233253,#292b56)!important;border-color:#6876ab!important;}
[data-testid="stMain"] .nemu-empty p{color:#cbd7ea!important;}
[data-testid="stMain"] [data-baseweb="input"],[data-testid="stMain"] [data-baseweb="textarea"],[data-testid="stMain"] [data-baseweb="select"]>div{border:1.5px solid #879dc4!important;background:#0e1a30!important;color:#f0f4ff!important;}
[data-testid="stMain"] input,[data-testid="stMain"] textarea{background:#0e1a30!important;color:#f0f4ff!important;caret-color:#f0f4ff!important;}
[data-testid="stMain"] input::placeholder,[data-testid="stMain"] textarea::placeholder{color:#b0c0d8!important;opacity:1!important;}
[data-testid="stMain"] [data-baseweb="select"] span,[data-testid="stMain"] [data-baseweb="select"] div{color:#f0f4ff!important;}
[data-testid="stMain"] [data-testid="stButton"] button[kind="secondary"],[data-testid="stMain"] [data-testid="stDownloadButton"] button{background:#25375a!important;border-color:#829bc5!important;color:#f0f4ff!important;}
[data-testid="stMain"] button[kind="secondary"] p,[data-testid="stMain"] [data-testid="stDownloadButton"] button p{color:#f0f4ff!important;}
[data-testid="stMain"] [data-testid="stFormSubmitButton"] button[kind="secondary"]{background:#25375a!important;border:1px solid #829bc5!important;}
[data-testid="stMain"] [data-testid="stAlert"]{background:#223454!important;border:1px solid #6685b1!important;}
[data-testid="stMain"] [data-testid="stJson"]{background:#152139!important;color:#edf3ff!important;}
[data-testid="stMain"] [data-testid="stCode"] pre{background:#102039!important;color:#f1f5ff!important;}
[data-testid="stMain"] [data-testid="stDataFrame"]{border-color:#677b9e!important;}
[data-testid="stMain"] [role="tab"]{color:#c9d8ee!important;}
[data-testid="stMain"] [role="tab"][aria-selected="true"]{color:#d4c4ff!important;border-bottom-color:#a98aff!important;}
[data-baseweb="popover"] [role="listbox"],[data-baseweb="popover"] [role="option"]{background:#17243d!important;color:#edf3ff!important;}
[role="dialog"]{background:#17243d!important;color:#edf3ff!important;border:1px solid #627ca5!important;}
[role="dialog"] h1,[role="dialog"] h2,[role="dialog"] h3,[role="dialog"] p,[role="dialog"] label,[role="dialog"] li{color:#edf3ff!important;}
[role="dialog"] [data-baseweb="input"],[role="dialog"] [data-baseweb="select"]>div{background:#0e1a30!important;border-color:#879dc4!important;color:#f0f4ff!important;}
[role="dialog"] button[kind="secondary"]{background:#25375a!important;border-color:#829bc5!important;color:#f0f4ff!important;}
[role="dialog"] button[kind="secondary"] p{color:#f0f4ff!important;}
[role="dialog"] input,[role="dialog"] textarea{background:#0e1a30!important;color:#f0f4ff!important;}
[role="dialog"] [data-testid="stForm"]{background:#1b2a47!important;border-color:#627ca5!important;}
[role="dialog"] [data-testid="stAlert"]{background:#223454!important;color:#edf3ff!important;}
[data-testid="stMain"] a{color:#b9d1ff!important;}
[data-testid="stMain"] [data-testid="stMetricValue"],[data-testid="stMain"] [data-testid="stMetricLabel"] p{color:#edf3ff!important;}
[data-testid="stMain"] [data-baseweb="tag"]{background:#354773!important;border:1px solid #7a92bc!important;}
[data-testid="stMain"] [data-testid="stSlider"]{color:#edf3ff!important;}
[data-testid="stMain"] button:disabled{opacity:.6!important;}
'''
