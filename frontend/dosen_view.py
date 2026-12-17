import streamlit as st
from backend.auth import AppError
from backend.dosen import create_dosen
from backend.assessment import allowed,reset
from backend.db import connect

def render_dosen_form(me):
    # This management form is only for a real administrator, outside assessment storage.
    from backend.assessment_context import current_schema
    if current_schema()!='nemu':
        st.caption('Akun dosen dan pembersihan ruang penilaian dikelola melalui admin aplikasi asli.');return
    with st.expander('Akun untuk dosen dan data penilaian'):
        st.write('Akun dosen_nemu tetap memakai password yang sudah ada. Tiga POV otomatis tersedia setelah login. Tidak perlu mengaktifkan akses data asli.')
        with st.form('create_dosen_account',clear_on_submit=True):
            pw=st.text_input('Password akun dosen baru (minimal 8 karakter)',type='password')
            repeat=st.text_input('Ulangi password akun dosen',type='password')
            if st.form_submit_button('Buat akun dosen'):
                if pw!=repeat:st.error('Password tidak sama.')
                else:
                    try:create_dosen(me['id'],pw);st.success('Akun dosen dibuat. Isi NEMU_DEMO_PASSWORD di Secrets dengan password yang sama agar kotak awal menampilkannya.')
                    except AppError as exc:st.error(str(exc))
        with connect() as c:users=[dict(r) for r in c.execute('SELECT * FROM users')]
        teachers=[u for u in users if allowed(u)]
        if teachers:
            opts={u['id']:u['username'] for u in teachers}
            uid=st.selectbox('Ruang penilaian yang dibersihkan',list(opts),format_func=opts.get)
            with st.form('clear_assessment'):
                yes=st.checkbox('Hapus seluruh aktivitas pada ruang penilaian ini dan mulai dari awal. Data pengguna asli tidak dihapus.')
                if st.form_submit_button('Bersihkan data penilaian'):
                    if not yes:st.error('Centang konfirmasi pembersihan terlebih dahulu.')
                    else:
                        try:
                            reset(me['id'],uid)
                            from frontend.runtime import prepare_trials
                            prepare_trials.clear()
                            st.success('Data penilaian dibersihkan. Akun login dosen dan data asli tetap ada.')
                        except AppError as exc:st.error(str(exc))
        st.caption('Setelah penilaian selesai, nonaktifkan akun dosen di daftar akun dan hapus NEMU_DEMO_PASSWORD dari Secrets agar password tidak ditampilkan lagi.')
