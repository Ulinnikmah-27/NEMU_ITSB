"""Local lightweight cursor-responsive NEMU explorer. Never reads login fields."""
import streamlit.components.v1 as components
HTML='''<!doctype html><html lang="id"><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:#fff}main{min-height:565px;border-radius:25px;padding:28px;background:radial-gradient(circle at 20% 0,#a7ddda77,transparent 60%),linear-gradient(145deg,#173c60,#4f4898);overflow:hidden;text-align:center}h1{font-size:30px;line-height:1.2;margin:4px 0 12px}p{font-size:14px;line-height:1.6;color:#e9f3ff;margin:8px 0}svg{max-width:100%;height:300px}small{display:block;margin-top:10px;color:#e9edf9}.eyes{transition:transform .1s ease-out}.plane{animation:float 4s ease-in-out infinite}@keyframes float{50%{transform:translate(0,-9px)}}@media(prefers-reduced-motion:reduce){.eyes{transition:none}.plane{animation:none}}</style>
<main><p>NEMU · NAVIGASI EKSPLORASI MINAT UKM</p><svg viewBox="0 0 360 300" role="img" aria-label="Maskot penjelajah NEMU dengan kompas dan pesawat kertas">
<defs><linearGradient id="fur" x2="1" y2="1"><stop stop-color="#a4dff7"/><stop offset="1" stop-color="#4e8bce"/></linearGradient></defs>
<circle cx="180" cy="145" r="116" fill="#ffffff12"/><ellipse cx="180" cy="276" rx="97" ry="10" fill="#0c224b55"/>
<rect x="102" y="165" width="154" height="108" rx="53" fill="url(#fur)"/><ellipse cx="98" cy="202" rx="23" ry="49" fill="#72b1e3" transform="rotate(25 98 202)"/><ellipse cx="263" cy="194" rx="24" ry="51" fill="#72b1e3" transform="rotate(-30 263 194)"/>
<circle cx="180" cy="116" r="85" fill="url(#fur)"/><path d="M122 55l9-29 20 18 24-22 16 25 28-17 4 30" fill="#c7eefa"/><ellipse cx="180" cy="128" rx="65" ry="50" fill="#d5f5fc"/>
<ellipse cx="153" cy="118" rx="18" ry="22" fill="#fff"/><ellipse cx="207" cy="118" rx="18" ry="22" fill="#fff"/>
<g class="eyes"><circle cx="155" cy="120" r="12" fill="#172849"/><circle cx="205" cy="120" r="12" fill="#172849"/><circle cx="159" cy="115" r="4" fill="white"/><circle cx="209" cy="115" r="4" fill="white"/></g>
<path d="M168 151q12 11 24 0" fill="none" stroke="#283c65" stroke-width="4" stroke-linecap="round"/><path d="M133 184q48 25 94 0l-9 30-47-10-26 27z" fill="#7462d0"/>
<circle cx="185" cy="237" r="24" fill="#ffcd5a"/><circle cx="185" cy="237" r="17" fill="#fff4d7"/><path d="m185 221 6 16-6 16-6-16z" fill="#5b51a4"/>
<g class="plane"><path d="m270 64 65-26-25 66-12-29z" fill="#ffd564"/><path d="m298 75 37-37-25 66z" fill="#eaaa30"/></g></svg>
<h1>Temukan minatmu.<br>Kenali komunitasmu.</h1><p>Jelajahi UKM, isi kuesioner, dan mulai perjalananmu bersama NEMU.</p><small>Arahkan kursor untuk menyapa penjelajah NEMU ✦</small></main>
<script>(()=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches||matchMedia('(pointer: coarse)').matches)return;const eyes=document.querySelector('.eyes');let frame=0;function move(e){if(frame)return;frame=requestAnimationFrame(()=>{frame=0;let w=innerWidth,h=innerHeight;try{w=parent.innerWidth;h=parent.innerHeight}catch(_){}let x=Math.max(-7,Math.min(7,(e.clientX/w-.5)*16));let y=Math.max(-5,Math.min(5,(e.clientY/h-.5)*12));eyes.style.transform=`translate(${x}px,${y}px)`})}addEventListener('pointermove',move,{passive:true});let linked=false;try{parent.addEventListener('pointermove',move,{passive:true});linked=true}catch(_){}addEventListener('pagehide',()=>{cancelAnimationFrame(frame);if(linked)try{parent.removeEventListener('pointermove',move)}catch(_){}})})();</script></html>'''
def render():
    from .theme_modes import is_dark
    markup=HTML
    if is_dark():markup=markup.replace('linear-gradient(145deg,#173c60,#4f4898)','linear-gradient(145deg,#0b1531,#293e75)')
    components.html(markup,height=580,scrolling=False)
