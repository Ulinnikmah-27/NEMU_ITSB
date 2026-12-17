"""Six cards per page; all details remain accessible in a dialog."""
import html,base64,math
import streamlit as st
from backend import service as s

def page_slice(rows,page):
    pages=max(1,math.ceil(len(rows)/6));page=max(1,min(page,pages))
    return rows[(page-1)*6:page*6],page,pages

def close_detail():st.session_state.pop('catalog_dialog_uid',None)

@st.dialog('Profil UKM',width='large',on_dismiss=close_detail)
def detail(me,club):
    from .views import club_detail
    club_detail(me,club)
    from backend.features import schedule_status
    cfg=s.config(me['id']);status=schedule_status(club,cfg['pendaftaran_buka'])
    if me['role']=='mahasiswa':
        rec=s.recommendations(me['id'])
        if not rec:
            st.info('Isi kuesioner dahulu sebelum mendaftar.')
            if st.button('Isi Kuesioner',type='primary'):
                close_detail();st.session_state['navigation_mahasiswa']='Kuesioner';st.rerun()
        else:
            with st.form('register_dialog_'+str(club['id'])):
                yes=st.checkbox('Saya sudah membaca persyaratan dan menyetujui pendaftaran ke UKM ini.')
                if st.form_submit_button('Daftar UKM',type='primary',disabled=status!='Dibuka'):
                    if not yes:st.error('Konfirmasikan pendaftaran terlebih dahulu.')
                    else:
                        from backend.auth import AppError
                        try:
                            with st.spinner('Mengirim pendaftaran…'):s.register_clubs(me['id'],[club['id']])
                            close_detail();st.session_state['navigation_mahasiswa']='Pendaftaran';st.session_state['flash']='Pendaftaran berhasil. Bukti tersedia di bawah.';st.rerun()
                        except AppError as exc:st.error(str(exc))
        if status!='Dibuka':st.caption('Pendaftaran belum dibuka atau sudah ditutup. Periksa jadwal UKM.')

def render_catalog(me,only_favorites=False):
    st.subheader('Jelajahi UKM')
    st.caption('Temukan komunitas yang sesuai dengan minatmu. Logo AI sementara ditampilkan jika logo resmi belum tersedia.')
    from backend.features import favorite_ids,schedule_status,set_favorite
    clubs=s.clubs(me['id']);cfg=s.config(me['id'])
    favorites=favorite_ids(me['id']) if me['role']=='mahasiswa' else set()
    if only_favorites:clubs=[u for u in clubs if u['id'] in favorites]
    a,b=st.columns([2,1])
    with a:query=st.text_input('Cari nama, kegiatan, atau minat',key='catalog_query',placeholder='Cari UKM…')
    with b:category=st.selectbox('Kategori',['Semua kategori']+sorted({u['kategori'] for u in clubs}),key='catalog_category')
    opening=st.selectbox('Status pendaftaran UKM',['Semua','Dibuka','Belum Dibuka','Ditutup'],key='catalog_open')
    beginner=st.checkbox('Hanya yang menerima pemula',key='catalog_beginner')
    sig=(query,category,beginner,opening,only_favorites)
    if st.session_state.get('catalog_filter')!=sig:
        st.session_state['catalog_filter']=sig;st.session_state['catalog_page']=1
    rows=[u for u in clubs if (opening=='Semua' or schedule_status(u,cfg['pendaftaran_buka'])==opening) and (category=='Semua kategori' or u['kategori']==category) and (not beginner or u.get('pemula')) and query.casefold() in (u['nama']+' '+u['deskripsi']+' '+','.join(u['minat'])).casefold()]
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
                if u['slug']=='aetl':
                    from .club_art import emblem
                    cover=emblem('aetl')
                elif data:
                    cover='<img src="data:image/png;base64,'+base64.b64encode(data).decode()+'" alt="Logo UKM">'
                else:
                    from .club_art import emblem
                    cover=emblem(u['slug'])
                st.markdown('<div class="catalog-cover">'+cover+'</div><div class="catalog-title">'+html.escape(u['nama'])+'</div><div class="catalog-tag">'+html.escape(u['kategori'])+'</div><div class="catalog-description">'+html.escape(u['deskripsi'])+'</div>',unsafe_allow_html=True)
                value=schedule_status(u,cfg['pendaftaran_buka'])
                st.caption(('🟢 ' if value=='Dibuka' else '🟡 ' if value=='Belum Dibuka' else '⚪ ')+value)
                if u.get('pendaftaran',{}).get('uji_coba'):st.caption('Jadwal uji coba')
                if me['role']=='mahasiswa':
                    st.button('★ Tersimpan' if u['id'] in favorites else '☆ Simpan favorit',key='favorite_'+str(u['id']),on_click=set_favorite,args=(me['id'],u['id'],u['id'] not in favorites),use_container_width=True)
                if st.button('Lihat Detail',key='club_detail_'+str(u['id']),type='primary',use_container_width=True):st.session_state['catalog_dialog_uid']=u['id']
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

    selected=next((u for u in clubs if u["id"]==st.session_state.get("catalog_dialog_uid")),None)
    if selected:detail(me,selected)
