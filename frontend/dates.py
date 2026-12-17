from datetime import datetime,timedelta,timezone
MONTHS=['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember']
def today_label(at=None):
    value=(at or datetime.now(timezone.utc)).astimezone(timezone(timedelta(hours=7)))
    return f'{value.day} {MONTHS[value.month-1]} {value.year}'
