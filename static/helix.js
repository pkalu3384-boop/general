// Perspective projection with a depth-sorted, faceted ball-and-stick model.
function helix(canvas,reset){
 const ctx=canvas.getContext('2d'),tau=2*Math.PI;
 let yaw=.48,roll=-.41,pitch=.16,drag=null;
 function draw(){
  const w=canvas.width,h=canvas.height,k=Math.min(w/466,h/289);
  ctx.clearRect(0,0,w,h);
  let shapes=[],prev=[];
  function project(x,y,z){
   let a=x*Math.cos(pitch)-z*Math.sin(pitch),d=x*Math.sin(pitch)+z*Math.cos(pitch),scale=960/(960-d);
   return {x:w/2+k*scale*(a*Math.cos(roll)-y*Math.sin(roll)),y:h/2+k*scale*(a*Math.sin(roll)+y*Math.cos(roll)),z:d,s:k*scale}
  }
  function rod(a,b,r,c){
   shapes.push({z:(a.z+b.z)/2-1,paint(){
    ctx.strokeStyle=c;ctx.lineCap='round';ctx.lineWidth=r*(a.s+b.s)/2;
    ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke()
   }})
  }
  function sphere(p,r,light){
   shapes.push({z:p.z,paint(){
    const n=16,R=p.s*r;
    for(let j=0;j<n;j++){
     const f=j/n;ctx.fillStyle=light?'rgb('+(120+100*f)+','+(158+82*f)+','+(155+80*f)+')':'rgb('+(9+56*f)+','+(45+90*f)+','+(43+88*f)+')';
     ctx.beginPath();ctx.arc(p.x-R*.31*f,p.y-R*.42*f,R*(1-.79*f),0,tau);ctx.fill()
    }
   }})
  }
  for(let i=0;i<=36;i++){
   const t=i/36,angle=yaw+t*tau*1.64,x=(t-.5)*362;
   let pair=[1,-1].map((side,j)=>{
    let y=side*57*Math.cos(angle),z=side*57*Math.sin(angle),p=project(x,y,z);
    if(i)rod(prev[j],p,9,j?'#719d99':'#123c3a');
    sphere(p,i%2?6:8,j);return p
   });
   if(i%2===0){
    for(let b=0;b<10;b++){
     let at=f=>project(x,(1-f/5)*57*Math.cos(angle),(1-f/5)*57*Math.sin(angle));
     rod(at(b),at(b+1),4,b<5?'#547c79':'#a7c5c2')
    }
   }
   prev=pair;
  }
  shapes.sort((a,b)=>a.z-b.z).forEach(s=>s.paint())
 }
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,pitch]};
 canvas.onpointermove=e=>{if(!drag)return;yaw=drag[2]+(e.clientX-drag[0])/65;pitch=Math.max(-1,Math.min(1,drag[3]+(e.clientY-drag[1])/100));draw()};
 canvas.onlostpointercapture=canvas.onpointercancel=canvas.onpointerup=()=>drag=null;
 canvas.onkeydown=e=>{if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home'].includes(e.key))return;e.preventDefault();if(e.key==='Home')return reset.click();if(e.key==='ArrowLeft'||e.key==='ArrowRight')yaw+=e.key==='ArrowRight'?.25:-.25;else pitch=Math.max(-1,Math.min(1,pitch+(e.key==='ArrowUp'?-.12:.12)));draw()};
 reset.onclick=()=>{yaw=.48;pitch=.16;draw()};draw()
}
