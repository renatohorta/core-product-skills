(function(){
  const s=[...document.querySelectorAll('.slide')]; let i=0;
  const all=location.search.includes('todos');
  s.forEach((el,k)=>{const n=document.createElement('div');n.className='num';n.textContent=(k+1)+' / '+s.length;el.appendChild(n);});
  function fit(){const sc=Math.min(innerWidth/1280,innerHeight/720);s.forEach(e=>e.style.transform='scale('+sc+')');}
  function show(k){i=Math.max(0,Math.min(s.length-1,k));s.forEach((e,j)=>e.classList.toggle('on',all||j===i));history.replaceState(null,'','#'+(i+1));}
  addEventListener('resize',fit);
  addEventListener('keydown',e=>{
    if(['ArrowRight','PageDown',' ','Enter'].includes(e.key)){e.preventDefault();show(i+1);}
    if(['ArrowLeft','PageUp','Backspace'].includes(e.key)){e.preventDefault();show(i-1);}
    if(e.key==='Home')show(0); if(e.key==='End')show(s.length-1);
    if(e.key==='f'||e.key==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();}
    if(e.key==='p'||e.key==='P')print();
  });
  addEventListener('click',e=>{if(e.clientX>innerWidth/2)show(i+1);else show(i-1);});
  fit();show((parseInt(location.hash.slice(1))||1)-1);
})();
