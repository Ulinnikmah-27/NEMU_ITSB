"""Role-scoped dashboard: shared layout, real data, no invented totals."""
import html
from collections import Counter
import pandas as pd
import plotly.express as px
import streamlit as st
from backend import service as s, features as f
from .ui import metrics
from .dates import today_label
from .theme_modes import chart, table

def go(role,destination):
    st.session_state.pop('catalog_dialog_uid',None)
    st.session_state['navigation_'+role]=destination

def link(me,label,destination,key):
    st.button(label+' →',key='dash_'+key,use_container_width=True,on_click=go,args=(me['role'],destination))

def opening_clubs(clubs,cfg):
    return sorted([u for u in clubs if f.schedule_status(u,cfg['pendaftaran_buka'])=='Dibuka'],key=lambda u:(u.get('pendaftaran',{}).get('tutup') or '9999',u['nama']))

def open_cards(me,opened):
    st.subheader('UKM yang sedang dibuka')
    st.caption('Pilih UKM untuk membaca persyaratan dan melanjutkan pendaftaran.')
    if not opened:
        st.info('Belum ada pendaftaran UKM yang dibuka.')
        link(me,'Lihat jadwal UKM','Jadwal UKM','empty_schedule');return
    pages=(len(opened)+5)//6
    page=st.selectbox('Halaman UKM dibuka',range(1,pages+1),key='dashboard_open_page') if pages>1 else 1
    visible=opened[(page-1)*6:page*6]
    for start in range(0,len(visible),3):
        for col,u in zip(st.columns(3),visible[start:start+3]):
            with col,st.container(border=True):
                from .views import logo
                logo(me,'ukm:'+str(u['id']),56)
                st.markdown('**'+html.escape(u['nama'])+'**');st.caption(u['kategori'])
                st.markdown('🟢 **Dibuka**')
                w=u.get('pendaftaran',{})
                st.caption('Tutup: '+(w.get('tutup') or 'Belum ditentukan'))
                if w.get('uji_coba'):st.caption('Jadwal uji coba')
                st.button('Detail & Daftar',key='dash_detail_'+str(u['id']),use_container_width=True,type='primary',on_click=lambda uid=u['id']:st.session_state.update(catalog_dialog_uid=uid))
    link(me,'Lihat semua jadwal','Jadwal UKM','all_schedule')

def student(me,clubs,opened,cfg,rows):
    rec=s.recommendations(me['id']);favorites=f.favorite_ids(me['id'])
    metrics([('UKM dibuka',len(opened),'◉'),('Favorit',len(favorites),'♡'),('Pendaftaran saya',len(rows),'▤'),('Menunggu',sum(r['status']=='Menunggu' for r in rows),'◷')])
    open_cards(me,opened)
    left,right=st.columns([1,1])
    with left,st.container(border=True):
        st.subheader('Rekomendasi untukmu')
        if rec:
            active={u['id'] for u in clubs}
            for r in [r for r in rec['hasil'] if r['ukm_id'] in active][:3]:st.write(r['nama']+' · '+str(r['skor'])+'% kecocokan')
            st.caption('Skor kecocokan, bukan peluang diterima.')
        else:st.info('Isi kuesioner untuk mendapatkan rekomendasi UKM.')
        link(me,'Lihat rekomendasi' if rec else 'Isi kuesioner','Rekomendasi' if rec else 'Kuesioner','recommendation')
    with right,st.container(border=True):
        st.subheader('Pendaftaran saya')
        if rows:
            for r in rows[:3]:st.write(r['ukm']+' · '+r['status'])
        else:st.caption('Belum ada pendaftaran pada periode ini.')
        link(me,'Pantau pendaftaran','Pendaftaran','my_registrations')
    done=int(bool(rec))+int(bool(rows))+int(bool(rows) and all(r['status']!='Menunggu' for r in rows))
    st.progress(done/3,text='Kuesioner & rekomendasi → Pendaftaran → Hasil seleksi')
    choices=[('Katalog UKM','groups','Jelajahi UKM'),('Kuesioner','quiz','Isi Kuesioner'),('Rekomendasi','explore','Rekomendasi UKM'),('Pendaftaran','assignment','Pendaftaran Saya')]
    for col,(destination,icon,label) in zip(st.columns(4),choices):
        with col:st.button(label+' →',icon=':material/'+icon+':',key='shortcut_'+destination,use_container_width=True,on_click=go,args=(me['role'],destination))
    selected=next((u for u in clubs if u['id']==st.session_state.get('catalog_dialog_uid')),None)
    if selected:
        from .catalog_view import detail
        detail(me,selected)

def manager(me,clubs,cfg,rows):
    u=next((u for u in clubs if u['id']==me['ukm_id']),None)
    if not u:st.info('UKM belum ditetapkan atau tidak aktif. Hubungi admin.');return
    quota=u.get('kuota');used=sum(r['status']=='Diterima' and r['konfirmasi']!='Dilepas' for r in rows)
    metrics([('Kuota',quota if quota is not None else '—','◉'),('Pendaftar',len(rows),'♙'),('Menunggu',sum(r['status']=='Menunggu' for r in rows),'◷'),('Diterima',sum(r['status']=='Diterima' for r in rows),'✓')])
    w=u.get('pendaftaran',{})
    with st.container(border=True):
        st.markdown('**'+html.escape(u['nama'])+' · '+f.schedule_status(u,cfg['pendaftaran_buka'])+'**')
        st.caption('Buka: '+(w.get('buka') or 'Belum ditentukan')+' · Tutup: '+(w.get('tutup') or 'Belum ditentukan')+' · Seleksi: '+(w.get('seleksi') or 'Belum ditentukan'))
        if w.get('uji_coba'):st.caption('Jadwal uji coba — bukan jadwal resmi UKM')
        link(me,'Perbarui jadwal','Jadwal UKM','manager_schedule')
    left,right=st.columns([1.65,1])
    with left,st.container(border=True):
        st.subheader('Pendaftar yang perlu ditinjau')
        pending=[r for r in rows if r['status']=='Menunggu']
        if pending:table(pd.DataFrame([{'Nama':r['mahasiswa'],'NIM':r['nim'],'Status':r['status']} for r in pending[:5]]),hide_index=True,use_container_width=True)
        else:st.info('Tidak ada pendaftar yang menunggu keputusan.')
        link(me,'Tinjau pendaftar','Pendaftar UKM','review')
    with right,st.container(border=True):
        st.subheader('Ringkasan seleksi');status_chart(rows)
        if quota is not None:
            st.caption(f'Kursi terpakai {used} / {quota}')
            if quota>0:st.progress(min(used/quota,1.0))
        else:st.caption('Kuota belum ditentukan.')
    for col,(label,dest) in zip(st.columns(3),[('Edit informasi UKM','Profil UKM'),('Kelola pendaftar','Pendaftar UKM'),('Buat pengumuman','Pengumuman')]):
        with col:link(me,label,dest,'manager_'+dest)

def status_chart(rows):
    if not rows:st.caption('Grafik muncul setelah ada pendaftaran.');return
    counts=Counter(r['status'] for r in rows)
    fig=px.pie(names=list(counts),values=list(counts.values()),hole=.68,color_discrete_sequence=['#5b74e8','#5aab94','#e8aa62'])
    fig.update_layout(height=230,margin=dict(t=10,b=10,l=0,r=0),legend=dict(orientation='h'))
    chart(fig,use_container_width=True)

def admin(me,clubs,opened,cfg,rows):
    metrics([('UKM aktif',len(clubs),'◉'),('UKM dibuka',len(opened),'◉'),('Pendaftar unik',len({r['user_id'] for r in rows}),'♙'),('Pendaftaran',len(rows),'▤')])
    left,right=st.columns([1.65,1])
    with left,st.container(border=True):
        st.subheader('UKM yang sedang dibuka')
        if opened:table(pd.DataFrame([{'UKM':u['nama'],'Status':'Dibuka','Tutup':u.get('pendaftaran',{}).get('tutup') or 'Belum ditentukan','Jadwal':'Uji coba' if u.get('pendaftaran',{}).get('uji_coba') else 'Pengelola'} for u in opened]),hide_index=True,height=240,use_container_width=True)
        else:st.info('Belum ada pendaftaran UKM yang dibuka.')
        link(me,'Kelola jadwal UKM','Jadwal UKM','admin_schedule')
    with right,st.container(border=True):
        st.subheader('Perlu ditindaklanjuti')
        incomplete=sum(any(not u.get(k) for k in ['deskripsi','jadwal','tempat','kontak']) or not u.get('terverifikasi') or u.get('jadwal_contoh',False) for u in clubs)
        requests=sum(r['status']=='Menunggu' for r in f.password_queue(me['id']))
        st.write(str(incomplete)+' profil UKM perlu ditinjau');st.write(str(requests)+' permintaan lupa password');st.write(str(sum(r['status']=='Menunggu' for r in rows))+' pendaftaran menunggu')
        link(me,'Buka pusat admin','Pusat Admin','center')
    left,right=st.columns([1.65,1])
    with left,st.container(border=True):
        st.subheader('Pendaftaran per UKM')
        counts=Counter(r['ukm'] for r in rows)
        if counts:
            data=pd.DataFrame([{'UKM':k,'Pendaftaran':v} for k,v in counts.most_common()])
            fig=px.bar(data,x='Pendaftaran',y='UKM',orientation='h',color_discrete_sequence=['#7568c7']);fig.update_layout(height=280,margin=dict(t=5,b=5,l=0,r=0));chart(fig,use_container_width=True)
        else:st.info('Grafik muncul setelah ada pendaftaran pada periode ini.')
        link(me,'Analisis lengkap','Analisis','analytics')
    with right,st.container(border=True):
        st.subheader('Aktivitas terbaru')
        logs=f.audits(me['id'])
        for row in logs[:4]:st.write(row['pelaku']+' · '+row['action']);st.caption(row['created_at']+' UTC')
        if not logs:st.caption('Belum ada aktivitas yang tercatat.')
        link(me,'Lihat riwayat','Pusat Admin','audit')

def render(me):
    cfg=s.config(me['id']);clubs=s.clubs(me['id']);opened=opening_clubs(clubs,cfg)
    rows=[r for r in s.registrations(me['id']) if r['periode']==cfg['periode'] and r['status']!='Dibatalkan']
    st.subheader('Halo, '+me['nama']+' 👋')
    st.caption(today_label()+' · WIB · Periode '+cfg['periode'])
    {'mahasiswa':lambda:student(me,clubs,opened,cfg,rows),'pengurus':lambda:manager(me,clubs,cfg,rows),'admin':lambda:admin(me,clubs,opened,cfg,rows)}[me['role']]()
    if me['role']=='mahasiswa':
        with st.container(border=True):
            st.subheader('Pengumuman terbaru')
            notices=f.announcements(me['id'])
            for n in notices[:2]:st.write(n['title']+' · '+n['ukm'])
            if not notices:st.caption('Belum ada pengumuman UKM.')
            link(me,'Semua pengumuman','Pengumuman','news')
