import streamlit as st
from backend import service as s
from backend.auth import AppError
from .views import club_detail

def render(me):
    clubs=s.clubs(me['id']);club=next((u for u in clubs if u['id']==me['ukm_id']),None)
    if not club:st.info('UKM belum aktif atau belum ditugaskan. Hubungi admin.');return
    st.subheader('Profil UKM yang dikelola')
    club_detail(me,club)
    from .feature_views import schedule_editor
    schedule_editor(me,club)
    with st.expander('Edit Informasi',expanded=False):
        with st.form('manager_club_info'):
            fields={}
            for key,label in [('deskripsi','Deskripsi dan kegiatan'),('syarat','Persyaratan'),('seleksi','Tahapan seleksi'),('jadwal','Jadwal kegiatan'),('tempat','Tempat kegiatan'),('kontak','Kontak UKM')]:fields[key]=st.text_area(label,club.get(key,''))
            if st.form_submit_button('Simpan Perubahan',type='primary'):
                try:
                    s.update_club_info(me['id'],club['id'],fields);st.session_state['flash']='Informasi UKM berhasil diperbarui.';st.rerun()
                except AppError as exc:st.error(str(exc))
