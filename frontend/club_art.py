"""Generated temporary emblems, no replacement of uploaded official assets."""
import base64
from functools import lru_cache
from backend.db import ROOT
SLUGS=['futsal','natarika','volley','badminton','sre','oikumene','emi','menwa','warrior','gammus','archery','psm','chinese_society','pmk','imaji','medic','aetl']
@lru_cache(maxsize=1)
def stylesheet():
    image=base64.b64encode((ROOT/'assets/ukm_ai_atlas.webp').read_bytes()).decode()
    return '<style>.ukm-ai{display:inline-block;width:76px;height:76px;background-image:url(data:image/webp;base64,'+image+');background-size:500% 400%;background-repeat:no-repeat;border-radius:12px;background-color:white;flex-shrink:0}</style>'
def emblem(slug):
    import html
    if slug=='aetl':return '<svg role="img" aria-label="Bendera Timor-Leste" viewBox="0 0 120 60" style="width:92px;height:46px"><path fill="#da291c" d="M0 0h120v60H0z"/><path fill="#ffc72c" d="M0 0l60 30L0 60z"/><path d="M0 0l40 30L0 60z"/><path fill="white" d="m17 20 2.5 7.5h8l-6.5 4.5 2.5 7.5-6.5-4.6-6.5 4.6 2.5-7.5L6 27.5h8z"/></svg>'
    if slug not in SLUGS:return '<span aria-label="Ilustrasi UKM">✦</span>'
    i=SLUGS.index(slug)
    return '<span class="ukm-ai" role="img" aria-label="Logo AI sementara" style="background-position:'+str((i%5)*25)+'% '+str((i//5)*100/3)+'%"></span>'
