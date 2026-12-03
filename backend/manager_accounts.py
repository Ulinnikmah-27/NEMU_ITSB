"""Create only missing real manager accounts; never reset existing credentials."""
import secrets,re
from .db import connect
from .auth import require,create_user,AppError

def create_missing(actor):
    created=[]
    with connect(True) as c:
        require(c,actor,['admin'])
        clubs=c.execute('SELECT id,nama,slug FROM ukm WHERE aktif=1 ORDER BY id').fetchall()
        for club in clubs:
            if c.execute("SELECT 1 FROM users WHERE role='pengurus' AND ukm_id=?",(club['id'],)).fetchone():continue
            base=('ukm_'+re.sub('[^a-z0-9_]','_',club['slug'].lower()))[:24]+'_'+str(club['id'])
            username=base[:32]
            if c.execute('SELECT 1 FROM users WHERE username=?',(username,)).fetchone():raise AppError('Username '+username+' sudah digunakan. Buat akun UKM tersebut secara manual.')
            password=secrets.token_urlsafe(15)
            create_user(c,username,password,('Pengurus '+club['nama'])[:100],'pengurus',ukm_id=club['id'])
            created.append({'UKM':club['nama'],'Username':username,'Password sementara':password})
    return created
