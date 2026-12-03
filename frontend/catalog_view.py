"""Six cards per page; all details remain accessible in a dialog."""
import html,base64,math
import streamlit as st
from backend import service as s

def page_slice(rows,page):
    pages=max(1,math.ceil(len(rows)/6));page=max(1,min(page,pages))
    return rows[(page-1)*6:page*6],page,pages

@st.dialog('Profil UKM',width='large')
def detail(me,club):
    from .views import club_detail
    club_detail(me,club)
    if me['role']=='mahasiswa':
        st.caption('Pendaftaran dilakukan melalui menu Rekomendasi setelah mengisi kuesioner; maksimal dua UKM per periode.')
        if st.button('Buka Rekomendasi',type='primary'):
            st.session_state['navigation_mahasiswa']='Rekomendasi';st.rerun()

def render_catalog(me):
    st.subheader('Jelajahi UKM')
    st.caption('Temukan komunitas yang sesuai dengan minatmu.')
    clubs=s.clubs(me['id'])
    a,b=st.columns([2,1])
    with a:query=st.text_input('Cari nama, kegiatan, atau minat',key='catalog_query',placeholder='Cari UKM…')
    with b:category=st.selectbox('Kategori',['Semua kategori']+sorted({u['kategori'] for u in clubs}),key='catalog_category')
    beginner=st.checkbox('Hanya yang menerima pemula',key='catalog_beginner')
    sig=(query,category,beginner)
    if st.session_state.get('catalog_filter')!=sig:
        st.session_state['catalog_filter']=sig;st.session_state['catalog_page']=1
    rows=[u for u in clubs if (category=='Semua kategori' or u['kategori']==category) and (not beginner or u.get('pemula')) and query.casefold() in (u['nama']+' '+u['deskripsi']+' '+','.join(u['minat'])).casefold()]
    visible,page,pages=page_slice(rows,st.session_state.get('catalog_page',1))
    if not rows:
        from .ui import empty_state
        empty_state('UKM belum ditemukan','Ubah kata pencarian atau kategori untuk melihat pilihan lain.');return
    st.caption(f'Menampilkan {(page-1)*6+1}–{min(page*6,len(rows))} dari {len(rows)} UKM')
    for start in range(0,len(visible),3):
        columns=st.columns(3)
        for col,u in zip(columns,visible[start:start+3]):
            with col,st.container(border=True):
                data=s.asset(me['id'],'ukm:'+str(u['id']))
                if data:
                    cover='<img src="data:image/png;base64,'+base64.b64encode(data).decode()+'" alt="Logo UKM">'
                else:
                    symbols={'olahraga':'⚽','seni':'♫','alam':'⛰'}
                    symbol=next((v for k,v in symbols.items() if k in u['kategori'].lower()),'✦')
                    cover='<span>'+symbol+'</span>'
                st.markdown('<div class="catalog-cover">'+cover+'</div><div class="catalog-title">'+html.escape(u['nama'])+'</div><div class="catalog-tag">'+html.escape(u['kategori'])+'</div><div class="catalog-description">'+html.escape(u['deskripsi'])+'</div>',unsafe_allow_html=True)
                if st.button('Lihat Detail',key='club_detail_'+str(u['id']),type='primary',use_container_width=True):detail(me,u)
    left,center,right=st.columns([1,2,1])
    with left:
        if st.button('← Sebelumnya',disabled=page<=1,use_container_width=True):st.session_state['catalog_page']=page-1;st.rerun()
    with center:
        slots=st.columns(pages)
        for i,col in enumerate(slots,1):
            with col:
                if st.button(str(i),key='catalog_page_'+str(i),type='primary' if page==i else 'secondary',use_container_width=True):st.session_state['catalog_page']=i;st.rerun()
    with right:
        if st.button('Berikutnya →',disabled=page>=pages,use_container_width=True):st.session_state['catalog_page']=page+1;st.rerun()
