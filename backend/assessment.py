"""Persistent shared assessment data, isolated from real student data."""
import os,secrets,json
from pathlib import Path
from contextlib import contextmanager
from .auth import AppError
from .assessment_context import _schema,current_schema
from .storage_context import _demo_path,demo_path
_ready=set()

def allowed(user):
    return bool(user and user.get('aktif') and user.get('role')=='mahasiswa' and user.get('username')==os.environ.get('NEMU_DEMO_USERNAME','dosen_nemu') and user.get('nim')=='UJI-DOSEN')
def _authorize(uid):
    if current_schema()!='nemu' or demo_path():raise AppError('Masuk dari akun dosen asli terlebih dahulu.')
    from .auth import current
    user=current(uid)
    if not allowed(user):raise AppError('Akun ini tidak memiliki ruang penilaian.')
    return user

@contextmanager
def workspace(uid):
    _authorize(uid)
    from .db import mode,path
    local=mode()=='sqlite'
    target=path().parent/'penilaian'/('dosen_'+str(int(uid))+'.db') if local else None
    token=_schema.set('nemu_penilaian_'+str(int(uid)))
    local_token=_demo_path.set(target) if local else None
    from .request_cache import request_scope
    try:
        with request_scope():yield
    finally:
        if local_token is not None:_demo_path.reset(local_token)
        _schema.reset(token)

def prepare(uid):
    # CREATE IF NOT EXISTS and seeding are serialized by the database transaction.
    from .db import identity
    key=(identity(),uid)
    with workspace(uid):
        from .db import init_db,connect,now
        from .auth import create_user
        if key in _ready:
            with connect() as c:
                actors={r['role']:r['id'] for r in c.execute("SELECT id,role FROM users WHERE username IN ('penilai_admin','penilai_mahasiswa','penilai_pengurus')")}
            if set(actors)=={'admin','mahasiswa','pengurus'}:return actors
        else:init_db()
        with connect(True) as c:
            if getattr(c,'is_postgres',False):c.execute('SELECT pg_advisory_xact_lock(782670044)')
            if not c.execute('SELECT 1 FROM users LIMIT 1').fetchone():
                password=secrets.token_urlsafe(24)
                create_user(c,'penilai_admin',password,'Admin Penilaian','admin')
                create_user(c,'penilai_mahasiswa',password,'Mahasiswa Penilaian','mahasiswa',nim='PENILAI001',prodi='Sains Data',angkatan='2026')
                club=c.execute('SELECT id FROM ukm ORDER BY id LIMIT 1').fetchone()['id']
                create_user(c,'penilai_pengurus',password,'Pengurus Penilaian','pengurus',ukm_id=club)
                c.execute("UPDATE settings SET value=? WHERE key='periode'",(json.dumps('PENILAIAN-2026'),))
            actors={r['role']:r['id'] for r in c.execute("SELECT id,role FROM users WHERE username IN ('penilai_admin','penilai_mahasiswa','penilai_pengurus')")}
            if set(actors)!={'admin','mahasiswa','pengurus'}:raise AppError('Akun ruang penilaian belum lengkap. Hubungi pengelola untuk membersihkan ruang ini.')
        _ready.add(key)
        return actors

def reset(admin,uid):
    _authorize(uid)
    from .auth import require
    from .db import connect
    with connect() as c:require(c,admin,['admin'])
    # Only data inside the authenticated target's private assessment scope is deleted.
    with workspace(uid):
        with connect(True) as c:
            for table in ['notifications','favorites','announcements','audit_log','password_requests','hasil_seleksi','pendaftaran','rekomendasi','kuesioner','login_attempts','assets','users','ukm','settings']:
                c.execute('DELETE FROM '+table)
    from .db import identity
    _ready.discard((identity(),uid))
    return prepare(uid)
