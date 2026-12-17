"""Schedules, favorites, announcements, notifications, reset queue and audit records."""
import json,uuid
from datetime import datetime,date,time,timedelta,timezone
from .db import connect,now,setting,club
from .auth import AppError,require,clean_user
from .request_cache import cached_read
WIB=timezone(timedelta(hours=7))

def initialize():
    with connect(True) as c:
        if getattr(c,'is_postgres',False):c.execute('SELECT pg_advisory_xact_lock(782670046)')
        statements=[
          'CREATE TABLE IF NOT EXISTS favorites (user_id BIGINT NOT NULL REFERENCES users(id),ukm_id BIGINT NOT NULL REFERENCES ukm(id),created_at TEXT NOT NULL,PRIMARY KEY(user_id,ukm_id))',
          'CREATE TABLE IF NOT EXISTS notifications (id TEXT PRIMARY KEY,user_id BIGINT NOT NULL REFERENCES users(id),title TEXT NOT NULL,body TEXT NOT NULL,is_read INTEGER NOT NULL DEFAULT 0,created_at TEXT NOT NULL)',
          'CREATE TABLE IF NOT EXISTS announcements (id TEXT PRIMARY KEY,ukm_id BIGINT NOT NULL REFERENCES ukm(id),actor_id BIGINT NOT NULL REFERENCES users(id),title TEXT NOT NULL,body TEXT NOT NULL,created_at TEXT NOT NULL)',
          'CREATE TABLE IF NOT EXISTS audit_log (id TEXT PRIMARY KEY,actor_id BIGINT NOT NULL REFERENCES users(id),action TEXT NOT NULL,target TEXT NOT NULL,detail TEXT NOT NULL,created_at TEXT NOT NULL)',
          'CREATE TABLE IF NOT EXISTS password_requests (id TEXT PRIMARY KEY,username TEXT NOT NULL,contact TEXT NOT NULL,reason TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL)']
        for query in statements:c.execute(query)

def audit(c,actor,action,target,detail=''):
    c.execute('INSERT INTO audit_log VALUES(?,?,?,?,?,?)',(uuid.uuid4().hex,actor,action,str(target),str(detail)[:2000],now()))
def notify(c,user,title,body):
    c.execute('INSERT INTO notifications VALUES(?,?,?,?,?,?)',(uuid.uuid4().hex,user,title,body,0,now()))

def seed_trials():
    """Idempotent; preserves schedules entered by managers and all real activities."""
    trials={'futsal':('2026-12-18','2026-12-28','2026-12-30'),'warrior':('2026-12-18','2026-12-29','2026-12-31'),'emi':('2026-12-19','2026-12-30','2027-01-02'),'natarika':('2026-12-20','2026-12-31','2027-01-03'),'badminton':('2026-12-21','2027-01-02','2027-01-04')}
    with connect(True) as c:
        if getattr(c,'is_postgres',False):c.execute('SELECT pg_advisory_xact_lock(782670047)')
        if c.execute("SELECT 1 FROM settings WHERE key='trial_schedule_r6'").fetchone():return
        for i,row in enumerate(c.execute('SELECT * FROM ukm ORDER BY id').fetchall()):
            profile=json.loads(row['profil'])
            if 'pendaftaran' not in profile:
                start,end,selection=trials.get(row['slug'],(None,None,None))
                profile['pendaftaran']={'mode':'Terjadwal','buka':start,'tutup':end,'seleksi':selection,'uji_coba':True}
            if not profile.get('jadwal'):
                profile['jadwal']='Contoh: '+['Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu'][i%7]+' 16.00–18.00 WIB'
                profile['jadwal_contoh']=True
            c.execute('UPDATE ukm SET profil=? WHERE id=?',(json.dumps(profile,ensure_ascii=False),row['id']))
        c.execute('INSERT OR IGNORE INTO settings VALUES(?,?)',('trial_schedule_r6','true'))

def schedule_status(profile,global_open=True,at=None):
    if not global_open or not profile.get('aktif',True):return 'Ditutup'
    window=profile.get('pendaftaran')
    if not window:return 'Dibuka' # Legacy profiles: retain previous behavior before trial setup.
    mode=window.get('mode','Terjadwal')
    if mode=='Buka manual':return 'Dibuka'
    if mode=='Tutup manual':return 'Ditutup'
    today=(at or datetime.now(WIB)).astimezone(WIB).date()
    if not window.get('buka') or not window.get('tutup'):return 'Belum Dibuka'
    start=date.fromisoformat(window['buka']);end=date.fromisoformat(window['tutup'])
    return 'Belum Dibuka' if today<start else 'Ditutup' if today>end else 'Dibuka'

def managed(c,actor,uid):
    user=require(c,actor,['admin','pengurus'])
    if user['role']=='pengurus' and user['ukm_id']!=uid:raise AppError('UKM ini bukan kewenanganmu.')
    suffix=' FOR UPDATE' if getattr(c,'is_postgres',False) else ''
    row=c.execute('SELECT * FROM ukm WHERE id=?'+suffix,(uid,)).fetchone()
    if not row:raise AppError('UKM tidak ditemukan.')
    return row

def save_schedule(actor,uid,window):
    if set(window)!={'mode','buka','tutup','seleksi','uji_coba'} or window['mode'] not in ['Terjadwal','Buka manual','Tutup manual'] or type(window['uji_coba']) is not bool:raise AppError('Jadwal tidak valid.')
    try:
        dates={k:date.fromisoformat(window[k]) if window[k] else None for k in ['buka','tutup','seleksi']}
    except (ValueError,TypeError):raise AppError('Tanggal tidak valid.') from None
    if bool(dates['buka'])!=bool(dates['tutup']):raise AppError('Isi tanggal buka dan tutup bersamaan.')
    if dates['buka'] and dates['tutup']<dates['buka']:raise AppError('Tanggal tutup tidak boleh sebelum tanggal buka.')
    if dates['seleksi'] and dates['tutup'] and dates['seleksi']<dates['tutup']:raise AppError('Tanggal seleksi tidak boleh sebelum tanggal tutup.')
    with connect(True) as c:
        row=managed(c,actor,uid);profile=json.loads(row['profil']);profile['pendaftaran']=window
        c.execute('UPDATE ukm SET profil=?,updated_at=? WHERE id=?',(json.dumps(profile,ensure_ascii=False),now(),uid))
        audit(c,actor,'Jadwal pendaftaran',uid,json.dumps(window))

@cached_read
def favorite_ids(actor):
    with connect() as c:
        require(c,actor,['mahasiswa'])
        return {r['ukm_id'] for r in c.execute('SELECT ukm_id FROM favorites WHERE user_id=?',(actor,))}
def set_favorite(actor,uid,on):
    with connect(True) as c:
        require(c,actor,['mahasiswa'])
        if not c.execute('SELECT 1 FROM ukm WHERE id=?',(uid,)).fetchone():raise AppError('UKM tidak ditemukan.')
        if on:c.execute('INSERT INTO favorites VALUES(?,?,?) ON CONFLICT(user_id,ukm_id) DO NOTHING',(actor,uid,now()))
        else:c.execute('DELETE FROM favorites WHERE user_id=? AND ukm_id=?',(actor,uid))
@cached_read
def inbox(actor):
    with connect() as c:
        require(c,actor,['admin','pengurus','mahasiswa'])
        return [dict(r) for r in c.execute('SELECT * FROM notifications WHERE user_id=? ORDER BY created_at DESC LIMIT 100',(actor,))]
def read_notice(actor,nid):
    with connect(True) as c:
        require(c,actor,['admin','pengurus','mahasiswa'])
        c.execute('UPDATE notifications SET is_read=1 WHERE id=? AND user_id=?',(nid,actor))
@cached_read
def announcements(actor):
    with connect() as c:
        require(c,actor,['admin','pengurus','mahasiswa'])
        return [dict(r) for r in c.execute('SELECT a.*,k.nama ukm FROM announcements a JOIN ukm k ON a.ukm_id=k.id ORDER BY a.created_at DESC LIMIT 100')]
def announce(actor,uid,title,body):
    if not 3<=len(title.strip())<=120 or not 3<=len(body.strip())<=3000:raise AppError('Judul 3–120 karakter dan isi 3–3000 karakter.')
    with connect(True) as c:
        row=managed(c,actor,uid)
        cutoff=(datetime.now(timezone.utc)-timedelta(seconds=5)).isoformat(timespec='seconds')
        if c.execute('SELECT 1 FROM announcements WHERE ukm_id=? AND actor_id=? AND title=? AND body=? AND created_at>?',(uid,actor,title.strip(),body.strip(),cutoff)).fetchone():return
        c.execute('INSERT INTO announcements VALUES(?,?,?,?,?,?)',(uuid.uuid4().hex,uid,actor,title.strip(),body.strip(),now()))
        targets={r[0] for r in c.execute('SELECT user_id FROM favorites WHERE ukm_id=? UNION SELECT user_id FROM pendaftaran WHERE ukm_id=?',(uid,uid))}
        for who in targets:notify(c,who,'Pengumuman '+row['nama'],title.strip()+' — '+body.strip())
        audit(c,actor,'Pengumuman UKM',uid,title)

def request_password(username,contact,reason):
    username=clean_user(username)
    if not 5<=len(contact.strip())<=180 or not 10<=len(reason.strip())<=500:raise AppError('Isi kontak yang dapat dihubungi dan keterangan kepemilikan akun (10–500 karakter). Jangan tulis password.')
    cutoff=(datetime.now(timezone.utc)-timedelta(minutes=5)).isoformat(timespec='seconds')
    with connect(True) as c:
        if getattr(c,'is_postgres',False):c.execute('SELECT pg_advisory_xact_lock(hashtext(?))',('reset:'+username,))
        count=c.execute('SELECT count(*) FROM password_requests WHERE username=? AND created_at>?',(username,cutoff)).fetchone()[0]
        if count:return
        c.execute('INSERT INTO password_requests VALUES(?,?,?,?,?,?)',(uuid.uuid4().hex,username,contact.strip(),reason.strip(),'Menunggu',now()))

def password_queue(actor):
    with connect() as c:
        require(c,actor,['admin'])
        return [dict(r) for r in c.execute('SELECT * FROM password_requests ORDER BY created_at DESC LIMIT 100')]
def finish_password(actor,req,new,verified):
    if not verified:raise AppError('Verifikasi kepemilikan akun terlebih dahulu melalui kontak yang terpisah.')
    from .auth import hash_password
    from .service import _protect_admin_account
    with connect(True) as c:
        require(c,actor,['admin'])
        suffix=' FOR UPDATE' if getattr(c,'is_postgres',False) else ''
        r=c.execute("SELECT * FROM password_requests WHERE id=? AND status='Menunggu'"+suffix,(req,)).fetchone()
        if not r:raise AppError('Permintaan tidak tersedia.')
        target=c.execute('SELECT id FROM users WHERE username=?',(r['username'],)).fetchone()
        if not target:raise AppError('Akun tidak ditemukan. Tinjau permintaan secara manual.')
        _protect_admin_account(c,actor,target['id'])
        c.execute('UPDATE users SET password_hash=? WHERE id=?',(hash_password(new),target['id']))
        c.execute("UPDATE password_requests SET status='Selesai' WHERE id=?",(req,))
        audit(c,actor,'Reset password terverifikasi',target['id'],'Permintaan '+req)
        notify(c,target['id'],'Password diperbarui','Password akun diperbarui oleh admin setelah verifikasi kepemilikan.')
def close_password(actor,req):
    with connect(True) as c:
        require(c,actor,['admin']);c.execute("UPDATE password_requests SET status='Ditutup' WHERE id=?",(req,));audit(c,actor,'Tutup permintaan reset',req)
def audits(actor):
    with connect() as c:
        require(c,actor,['admin'])
        return [dict(r) for r in c.execute('SELECT a.*,u.nama pelaku FROM audit_log a JOIN users u ON a.actor_id=u.id ORDER BY a.created_at DESC LIMIT 300')]
