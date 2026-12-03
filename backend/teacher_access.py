"""Explicit administrator grant; real identity preserved across effective POVs."""
from contextvars import ContextVar
from contextlib import contextmanager
from .db import connect,now
from .auth import AppError
_pov=ContextVar('nemu_teacher_pov',default=None)
def initialize():
    with connect(True) as c:
        if getattr(c,'is_postgres',False):c.execute('SELECT pg_advisory_xact_lock(782670042)')
        c.execute("CREATE TABLE IF NOT EXISTS teacher_access (user_id BIGINT PRIMARY KEY REFERENCES users(id), enabled INTEGER NOT NULL DEFAULT 0 CHECK(enabled IN (0,1)), granted_by BIGINT NOT NULL REFERENCES users(id), updated_at TEXT NOT NULL)")
def enabled(uid):
    with connect() as c:
        return bool(c.execute("SELECT 1 FROM teacher_access t JOIN users u ON u.id=t.user_id WHERE t.user_id=? AND t.enabled=1 AND u.aktif=1 AND u.role='mahasiswa'",(uid,)).fetchone())
def actual_admin(c,uid):
    row=c.execute("SELECT * FROM users WHERE id=? AND aktif=1 AND role='admin'",(uid,)).fetchone()
    if not row:raise AppError('Hanya akun admin asli yang dapat mengelola izin dosen.')
    return row
def grant(admin,uid,on):
    with connect(True) as c:
        actual_admin(c,admin)
        target=c.execute("SELECT * FROM users WHERE id=? AND role='mahasiswa'",(uid,)).fetchone()
        if not target:raise AppError('Pilih akun mahasiswa milik dosen.')
        c.execute("INSERT INTO teacher_access(user_id,enabled,granted_by,updated_at) VALUES(?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET enabled=excluded.enabled,granted_by=excluded.granted_by,updated_at=excluded.updated_at",(uid,int(on),admin,now()))
def effective(c,row):
    ctx=_pov.get()
    if not ctx or row['id']!=ctx[0]:return row
    grant_row=c.execute('SELECT enabled FROM teacher_access WHERE user_id=?',(row['id'],)).fetchone()
    if not grant_row or not grant_row['enabled'] or row['role']!='mahasiswa':raise AppError('Izin penilaian sudah dicabut. Masuk kembali.')
    result=dict(row);result['role']=ctx[1];result['ukm_id']=ctx[2] if ctx[1]=='pengurus' else row['ukm_id']
    return result
@contextmanager
def as_role(uid,role,ukm_id=None):
    if role not in ('mahasiswa','pengurus','admin') or not enabled(uid):raise AppError('Izin POV tidak tersedia.')
    if role=='pengurus':
        with connect() as c:
            if not c.execute('SELECT 1 FROM ukm WHERE id=?',(ukm_id,)).fetchone():raise AppError('Pilih UKM yang valid.')
    from .request_cache import request_scope
    token=_pov.set((uid,role,ukm_id))
    try:
        with request_scope():yield
    finally:_pov.reset(token)
