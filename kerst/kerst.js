{
const v=document.getElementById('film'),b=document.getElementById('geluid'),o=document.getElementById('open');
const toon=()=>{b.textContent=v.ended?'Speel opnieuw af':v.muted||v.paused?'Speel af met geluid':'Geluid uit'};
const start=()=>{v.muted=false;v.volume=1;v.currentTime=0;return v.play()};
const scherm=()=>{o.hidden=false;o.focus({preventScroll:true});toon()};
// Eerst direct met geluid proberen; houdt de browser dat tegen, dan het openingsscherm.
if(matchMedia('(prefers-reduced-motion:reduce)').matches)scherm();
else start().catch(scherm);
o.addEventListener('click',()=>{o.hidden=true;start().catch(()=>{})});
b.addEventListener('click',()=>{
  if(v.muted||v.paused)start().catch(()=>{});else v.muted=true;
  toon();
});
for(const e of['volumechange','play','pause','ended'])v.addEventListener(e,toon);
}
