from .theme_modes import chart as themed_chart, table as themed_table
import streamlit as st
import pandas as pd
from datetime import date,datetime,timedelta
from backend import features as f,service as s
from backend.auth import AppError
from .views import csv_data

def perform(fn,*args,message='Berhasil disimpan.'):
    try:
        with st.spinner('Menyimpan…'):fn(*args)
        st.session_state['flash']=message;st.rerun()
    except AppError as exc:st.error(str(exc))

def schedule_editor(me,club):
    current=club.get('pendaftaran',{})
    with st.expander('Atur jadwal pendaftaran · '+club['nama']):
        with st.form('schedule_'+str(club['id'])):
            options=['Terjadwal','Buka manual','Tutup manual'];mode=st.selectbox('Pengaturan status',options,index=options.index(current.get('mode','Terjadwal')))
            def parse(k):return date.fromisoformat(current[k]) if current.get(k) else None
            start=st.date_input('Tanggal buka',value=parse('buka'),format='DD/MM/YYYY')
            end=st.date_input('Tanggal tutup (sampai 23.59 WIB)',value=parse('tutup'),format='DD/MM/YYYY')
            selection=st.date_input('Tanggal seleksi',value=parse('seleksi'),format='DD/MM/YYYY')
            trial=st.checkbox('Jadwal uji coba, bukan jadwal resmi',value=current.get('uji_coba',True))
            confirm=st.checkbox('Saya sudah memeriksa jadwal dan dampaknya pada tombol pendaftaran.')
            if st.form_submit_button('Simpan jadwal',type='primary'):
                if not confirm:st.error('Periksa dan konfirmasikan jadwal terlebih dahulu.')
                else:perform(f.save_schedule,me['id'],club['id'],dict(mode=mode,buka=start.isoformat() if start else None,tutup=end.isoformat() if end else None,seleksi=selection.isoformat() if selection else None,uji_coba=trial))

def schedules(me):
    cfg=s.config(me['id']);clubs=s.clubs(me['id'],me['role']=='admin')
    st.subheader('Jadwal dan status pendaftaran UKM')
    st.caption('Status dihitung berdasarkan tanggal WIB. Buka manual tersedia untuk uji coba yang memang disetujui pengelola.')
    q=st.text_input('Cari UKM',key='schedule_search');status=st.selectbox('Status pendaftaran',['Semua','Dibuka','Belum Dibuka','Ditutup'])
    for club in clubs:
        value=f.schedule_status(club,cfg['pendaftaran_buka'])
        if q.casefold() not in club['nama'].casefold() or (status!='Semua' and status!=value):continue
        w=club.get('pendaftaran',{})
        with st.container(border=True):
            st.markdown('**'+club['nama']+' · '+value+'**')
            st.write('Buka:',w.get('buka') or 'Belum ditentukan',' · Tutup:',w.get('tutup') or 'Belum ditentukan')
            st.write('Seleksi:',w.get('seleksi') or 'Belum ditentukan')
            if w.get('uji_coba'):st.caption('Jadwal uji coba — bukan jadwal resmi UKM')
            st.write('Kegiatan:',club.get('jadwal') or 'Belum dikonfirmasi')
            if club.get('jadwal_contoh'):st.caption('Contoh jadwal kegiatan — belum dikonfirmasi')
            if me['role']=='admin' or (me['role']=='pengurus' and me['ukm_id']==club['id']):schedule_editor(me,club)

def favorite_page(me):
    from .catalog_view import render_catalog
    st.subheader('UKM favoritmu');st.caption('Gunakan Simpan favorit pada katalog. Favorit tidak otomatis mendaftarkanmu.')
    render_catalog(me,only_favorites=True)

def notifications(me):
    rows=f.inbox(me['id']);unread=sum(not r['is_read'] for r in rows)
    st.subheader(f'Notifikasi · {unread} belum dibaca')
    if not rows:st.info('Belum ada notifikasi. Perubahan pendaftaran dan pengumuman UKM akan muncul di sini.')
    for row in rows:
        with st.container(border=True):
            st.markdown(('🔔 ' if not row['is_read'] else '')+'**'+row['title']+'**');st.write(row['body']);st.caption(row['created_at']+' UTC')
            if not row['is_read'] and st.button('Tandai sudah dibaca',key='read_'+row['id']):perform(f.read_notice,me['id'],row['id'])

def announcements(me):
    st.subheader('Pengumuman UKM')
    clubs=s.clubs(me['id'],me['role']=='admin')
    if me['role'] in ['admin','pengurus']:
        owned={c['id']:c['nama'] for c in clubs if me['role']=='admin' or c['id']==me['ukm_id']}
        if owned:
            with st.expander('Buat pengumuman'):
                with st.form('publish_announcement',clear_on_submit=True):
                    uid=st.selectbox('UKM pengumuman',list(owned),format_func=owned.get)
                    title=st.text_input('Judul pengumuman',max_chars=120);body=st.text_area('Isi pengumuman',max_chars=3000)
                    yes=st.checkbox('Informasi sudah benar dan boleh ditampilkan kepada pengguna.')
                    if st.form_submit_button('Terbitkan pengumuman',type='primary'):
                        if yes:perform(f.announce,me['id'],uid,title,body)
                        else:st.error('Konfirmasikan isi sebelum menerbitkan.')
    query=st.text_input('Cari pengumuman')
    rows=[r for r in f.announcements(me['id']) if query.casefold() in (r['title']+' '+r['ukm']).casefold()]
    if not rows:st.info('Belum ada pengumuman yang sesuai.')
    for row in rows:
        with st.container(border=True):st.markdown('**'+row['title']+'**');st.caption(row['ukm']+' · '+row['created_at']+' UTC');st.write(row['body'])

def admin_center(me):
    st.subheader('Pusat pengelolaan')
    a,b,c=st.tabs(['Informasi UKM belum lengkap','Permintaan lupa password','Riwayat perubahan'])
    with a:
        issues=[]
        for club in s.clubs(me['id'],True):
            missing=[k for k in ['deskripsi','jadwal','tempat','kontak'] if not club.get(k)]
            if club.get('jadwal_contoh'):missing.append('jadwal kegiatan masih contoh')
            w=club.get('pendaftaran',{})
            if not w.get('buka') or not w.get('tutup'):missing.append('tanggal pendaftaran')
            if w.get('uji_coba'):missing.append('jadwal pendaftaran masih uji coba')
            if not club.get('terverifikasi'):missing.append('verifikasi profil')
            if missing:issues.append({'UKM':club['nama'],'Perlu dilengkapi':', '.join(missing)})
        if issues:themed_table(pd.DataFrame(issues),hide_index=True)
        else:st.success('Informasi utama sudah lengkap.')
    with b:
        st.info('Hubungi pemilik akun melalui kontak yang sudah dikenal. Keterangan permintaan saja bukan bukti kepemilikan. Tidak ada tautan email otomatis.')
        rows=f.password_queue(me['id'])
        for row in rows:
            with st.expander(row['username']+' · '+row['status']+' · '+row['created_at']):
                st.write('Kontak:',row['contact']);st.write('Keterangan:',row['reason'])
                if row['status']=='Menunggu':
                    with st.form('reset_request_'+row['id']):
                        pw=st.text_input('Password pengganti',type='password')
                        verify=st.checkbox('Kepemilikan akun sudah saya verifikasi melalui kontak terpisah.')
                        if st.form_submit_button('Reset setelah verifikasi'):perform(f.finish_password,me['id'],row['id'],pw,verify)
                    if st.button('Tutup permintaan',key='close_reset_'+row['id']):perform(f.close_password,me['id'],row['id'])
        if not rows:st.caption('Belum ada permintaan.')
    with c:
        logs=f.audits(me['id']);query=st.text_input('Cari pelaku atau perubahan')
        logs=[r for r in logs if query.casefold() in (r['pelaku']+' '+r['action']+' '+r['target']).casefold()]
        themed_table(pd.DataFrame(logs),hide_index=True);st.caption('Riwayat tersedia untuk tindakan sejak pembaruan ini, bukan rekonstruksi perubahan lama.')

def receipt(row):
    return ('BUKTI / RIWAYAT PENDAFTARAN NEMU\nNomor: NEMU-'+str(row['id'])+'\nNama: '+row['mahasiswa']+'\nNIM: '+str(row['nim'])+'\nUKM: '+row['ukm']+'\nPeriode: '+row['periode']+'\nWaktu daftar (UTC): '+row['created_at']+'\nStatus saat diunduh: '+row['status']+'\nCatatan: '+row['catatan']+'\nDicetak: '+datetime.now(f.WIB).isoformat(timespec='seconds')+'\nStatus dapat berubah. Lihat Pendaftaran pada web untuk informasi terkini.\n').encode('utf-8')
