"""Entry point NEMU: python -m streamlit run app.py"""
import os,time,sqlite3
import streamlit as st
from backend.db import CONFIG_KEYS,identity,ROOT,mode
from backend import auth
from backend.request_cache import request_scope
from backend.pool import runtime_key
from frontend import views as v
from frontend.theme import setup
from frontend.theme_modes import clear_session
from frontend.runtime import prepare_database
from frontend.backup_view import render_backup
from backend.backup import is_frozen
from frontend.user_guide import render_guide

def main():
    st.set_page_config(page_title='NEMU · Minat UKM ITSB',page_icon=str(ROOT/'assets/logo_nemu.png'),layout='wide',initial_sidebar_state='expanded')
    try:
        for key in ['NEMU_ADMIN_USERNAME','NEMU_ADMIN_PASSWORD','NEMU_DEMO_USERNAME','NEMU_HELP_CONTACT']+CONFIG_KEYS:
            if key in st.secrets:os.environ[key]=str(st.secrets[key])
    except (FileNotFoundError,st.errors.StreamlitSecretNotFoundError):pass
    try:prepare_database(runtime_key())
    except (RuntimeError,auth.AppError,sqlite3.DatabaseError):
        st.error('NEMU belum dapat memuat data. Silakan coba lagi atau hubungi admin.');st.stop()
    if st.session_state.get('database_identity')!=identity():
        clear_session();st.session_state['database_identity']=identity()
    if st.session_state.get('uid') and time.time()-st.session_state.get('login_at',0)>8*3600:
        clear_session();st.session_state['database_identity']=identity();st.info('Sesi berakhir. Silakan masuk kembali.')
    try:me=auth.current(st.session_state.get('uid')) if st.session_state.get('uid') else None
    except RuntimeError:
        st.error('Data belum dapat dimuat. Silakan coba lagi.');st.stop()
    if st.session_state.pop('clear_login_password',False):st.session_state.pop('login_password',None)
    setup(me)
    if not me:
        if is_frozen():st.warning('NEMU sedang dalam pemeliharaan. Silakan masuk sebagai admin atau coba lagi nanti.')
        st.session_state.pop('uid',None);v.auth_page();st.stop()
    if is_frozen():
        if me['role']=='admin':render_backup(me)
        else:st.warning('NEMU sedang dalam pemeliharaan. Silakan coba lagi nanti.')
        st.stop()
    from backend.assessment import allowed
    if allowed(me):teacher_page(me)
    else:render_workspace(me)

def render_workspace(me,assessment=False):
    menus={'mahasiswa':{'Dashboard':v.dashboard,'Analisis':v.render_analytics,'Panduan Penggunaan':render_guide,'Profil':v.profile,'Kuesioner':v.questionnaire,'Katalog UKM':v.catalog,'Rekomendasi':v.recommendations,'Pendaftaran':v.registrations,'Keamanan akun':v.account},
           'admin':{'Dashboard':v.dashboard,'Analisis':v.render_analytics,'Panduan Penggunaan':render_guide,'Kelola UKM':v.admin_clubs,'Logo dan aset':v.admin_assets,'Kelola akun':v.admin_users,'Pendaftaran':v.registrations,'Riwayat rekomendasi':v.admin_recommendations,'Pengaturan':v.settings,'Keamanan akun':v.account},
           'pengurus':{'Dashboard':v.dashboard,'Analisis':v.render_analytics,'Panduan Penggunaan':render_guide,'Pendaftar UKM':v.registrations,'Katalog UKM':v.catalog,'Keamanan akun':v.account}}
    if assessment:menus[me['role']].pop('Keamanan akun',None)
    from frontend.manager_profile import render as manager_profile
    menus['pengurus']={'Dashboard':v.dashboard,'Profil UKM':manager_profile,'Pendaftar UKM':v.registrations,'Analisis':v.render_analytics,'Katalog UKM':v.catalog,'Panduan Penggunaan':render_guide,**({'Keamanan akun':v.account} if not assessment else {})}
    order=['Dashboard','Katalog UKM','Kuesioner','Rekomendasi','Pendaftaran','Analisis','Profil','Panduan Penggunaan','Keamanan akun']
    menus['mahasiswa']={k:menus['mahasiswa'][k] for k in order if k in menus['mahasiswa']}
    order=['Dashboard','Kelola UKM','Pendaftaran','Analisis','Kelola akun','Riwayat rekomendasi','Logo dan aset','Pengaturan','Panduan Penggunaan','Keamanan akun']
    menus['admin']={k:menus['admin'][k] for k in order if k in menus['admin']}
    from frontend import feature_views as features
    for role in menus:menus[role].update({'Jadwal UKM':features.schedules,'Pengumuman':features.announcements,'Notifikasi':features.notifications})
    menus['mahasiswa']['UKM Favorit']=features.favorite_page
    menus['admin']['Pusat Admin']=features.admin_center
    from frontend.navigation import render_navigation
    menu=render_navigation(me,menus)
    from frontend.ui import page_intro
    descriptions={'Dashboard':'Ringkasan aktivitas dan pilihan kegiatanmu.','Analisis':'Baca pola minat, pendaftaran dan perkembangan seleksi.','Panduan Penggunaan':'Petunjuk lengkap yang dapat dibuka sesuai kebutuhan.','Profil':'Pastikan identitas mahasiswa sudah sesuai.','Kuesioner':'Kenali minat, potensi dan preferensi kegiatanmu.','Katalog UKM':'Jelajahi komunitas, kegiatan dan persyaratan UKM.','Rekomendasi':'Bandingkan pilihan UKM berdasarkan kecocokan profil.','Pendaftaran':'Pantau pengajuan, hasil seleksi dan konfirmasi pilihan.','Pendaftar UKM':'Tinjau pendaftar serta kelola keputusan seleksi.','Kelola UKM':'Perbarui informasi dan kriteria komunitas.','Logo dan aset':'Atur identitas visual aplikasi dan UKM.','Kelola akun':'Kelola akses pengguna sesuai tanggung jawabnya.','Riwayat rekomendasi':'Telusuri hasil pencocokan yang telah tersimpan.','Pengaturan':'Atur periode dan ketentuan rekomendasi.','Keamanan akun':'Kelola password akunmu.'}
    page_intro(menu,descriptions.get(menu,''),me['role'])
    st.button('Muat ulang data',icon=':material/refresh:',key='refresh_workspace')
    if st.session_state.get('flash'):st.success(st.session_state.pop('flash'))
    try:menus[me['role']][menu](me)
    except auth.AppError as e:st.error(str(e))
    except RuntimeError:st.error('Data belum dapat dimuat. Silakan coba lagi atau hubungi admin.')
    except sqlite3.IntegrityError:st.error('Data bertabrakan dengan perubahan terbaru. Muat ulang halaman lalu coba lagi.')
    from frontend.dates import today_label
    st.caption('NEMU · Institut Teknologi Sains Bandung · '+today_label()+' · WIB')


def switch_teacher():
    keep={'uid','login_at','database_identity','teacher_role','sidebar_compact','theme_choice'}
    for key in list(st.session_state):
        if key not in keep:del st.session_state[key]

def teacher_page(source):
    from backend.assessment import prepare,workspace
    try:actors=prepare(source['id'])
    except (auth.AppError,RuntimeError) as exc:st.error(str(exc));return
    roles={'mahasiswa':'Mahasiswa','pengurus':'Pengurus UKM','admin':'Admin'}
    with st.sidebar:
        controls=st.popover('POV',icon=':material/school:') if st.session_state.get('sidebar_compact') else st.container()
    with controls:
        st.markdown('**Ruang Penilaian Dosen**')
        role=st.selectbox('Lihat sebagai',list(roles),format_func=roles.get,key='teacher_role',on_change=switch_teacher)
        st.caption('Tiga POV terhubung · data penilaian tersimpan.')
    with workspace(source['id']):
        from frontend.runtime import prepare_trials
        from backend.db import identity
        prepare_trials(identity())
        me=auth.current(actors[role])
        if not me:st.warning('Akun pada POV ini tidak aktif. Pengelola dapat mereset ruang penilaian.');return
        if role=='pengurus':
            cs=v.s.clubs(me['id'],True);opts={u['id']:u['nama'] for u in cs}
            if not opts:st.info('Belum ada UKM.');return
            with controls:club=st.selectbox('UKM yang dikelola',list(opts),format_func=opts.get,key='teacher_club')
            from backend.db import connect
            if club!=me['ukm_id']:
                with connect(True) as c:c.execute('UPDATE users SET ukm_id=? WHERE id=?',(club,me['id']))
                me=auth.current(me['id'])
        render_workspace(me,assessment=True)

with request_scope():main()
