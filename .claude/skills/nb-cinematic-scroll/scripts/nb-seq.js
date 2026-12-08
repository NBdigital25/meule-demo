/* nb-seq.js — lecteur de séquence d'images piloté au scroll (NB Digital)
 * new NBSeq(canvas, {frames:[urls], fit:'cover'|'contain'|'width', zoom, focus:[x,y], bg, alpha, win})
 *  - téléchargement progressif : images clés d'abord (pas de 16, 8, 4, 2, 1), fichiers gardés COMPRESSÉS (Blob)
 *  - décodage seulement autour de la tête de lecture (fenêtre ±win), les bitmaps lointains sont libérés :
 *    ~60 images décodées max par séquence au lieu de toutes (évite de saturer la mémoire du téléphone)
 *  - si l'image demandée n'est pas prête : la plus proche déjà décodée (jamais de fondu = jamais d'image fantôme)
 *  - canvas en résolution native (devicePixelRatio plafonné à 2)
 */
(function(g){
class NBSeq{
  constructor(canvas,o){
    this.c=canvas;this.alpha=!!o.alpha;this.x=canvas.getContext('2d',{alpha:this.alpha});
    this.f=o.frames;this.n=this.f.length;this.fit=o.fit||'cover';this.focus=o.focus||[.5,.5];this.zoom=o.zoom||1;
    this.bg=o.bg||'#000';this.win=o.win||30;this.dprMax=o.dprMax||2;this.onprogress=o.onprogress||null;
    this.blob=new Array(this.n);this.bmp=new Array(this.n);this.dl=new Uint8Array(this.n);this.dec=new Uint8Array(this.n);
    this.cur=-1;this.want=0;this.loaded=0;this.resize();
    addEventListener('resize',()=>{this.resize();this.draw(this.want,true);},{passive:true});
    this.queue=this.order();this.inflight=0;this.pump();
  }
  order(){const seen=new Set(),q=[];const push=i=>{if(i<this.n&&!seen.has(i)){seen.add(i);q.push(i);}};
    push(0);push(this.n-1);for(const s of [16,8,4,2,1])for(let i=0;i<this.n;i+=s)push(i);return q;}
  pump(){while(this.inflight<6&&this.queue.length){const i=this.queue.shift();if(this.dl[i])continue;this.dl[i]=1;this.inflight++;
    this.fetchBlob(this.f[i]).then(b=>{this.blob[i]=b;this.dl[i]=2;this.loaded++;if(this.onprogress)this.onprogress(this.loaded/this.n);
      if(Math.abs(i-this.want)<=this.win)this.decode(i);}).catch(()=>{this.dl[i]=0;}).finally(()=>{this.inflight--;this.pump();});}}
  fetchBlob(u){const base=u.split('#')[0];NBSeq.cache=NBSeq.cache||{};if(!NBSeq.cache[base])NBSeq.cache[base]=fetch(base).then(r=>r.blob()).then(b=>createImageBitmap(b).then(bm=>{const o={b,w:bm.width,h:bm.height};bm.close();return o;}));return NBSeq.cache[base];}
  bitmap(i){const u=this.f[i],o=this.blob[i];if(!u.includes('#'))return createImageBitmap(o.b);const q=+u.split('#')[1],w=o.w/2,h=o.h/2;return createImageBitmap(o.b,(q%2)*w,Math.floor(q/2)*h,w,h);}
  decode(i){if(this.dec[i]||!this.blob[i])return;this.dec[i]=1;
    this.bitmap(i).then(bm=>{if(Math.abs(i-this.want)>this.win*1.6){bm.close();this.dec[i]=0;return;}
      this.bmp[i]=bm;this.dec[i]=2;if(this.cur<0||Math.abs(i-this.want)<Math.abs(this.cur-this.want))this.draw(this.want,true);}).catch(()=>{this.dec[i]=0;});}
  window(i){const w=this.win;for(let k=Math.max(0,i-w);k<=Math.min(this.n-1,i+w);k++){if(this.dl[k]===2)this.decode(k);else if(!this.dl[k]){this.queue.unshift(k);}}
    // libère les images loin de la tête de lecture
    for(let k=0;k<this.n;k++){if(this.dec[k]===2&&Math.abs(k-i)>w*1.6&&k!==this.cur){this.bmp[k].close();this.bmp[k]=null;this.dec[k]=0;}}
    this.pump();}
  resize(){const d=Math.min(devicePixelRatio||1,this.dprMax),r=this.c.getBoundingClientRect();this.c.width=Math.max(1,Math.round(r.width*d));this.c.height=Math.max(1,Math.round(r.height*d));}
  nearest(i){if(this.dec[i]===2)return i;for(let d=1;d<this.n;d++){if(this.dec[i-d]===2)return i-d;if(this.dec[i+d]===2)return i+d;}return -1;}
  set(p){const i=Math.max(0,Math.min(this.n-1,Math.round(p*(this.n-1))));if(i!==this.want){this.want=i;this.window(i);}else if(this.cur<0)this.window(i);this.draw(i);}
  draw(i,force){const k=this.nearest(i);if(k<0||(k===this.cur&&!force))return;this.cur=k;const b=this.bmp[k],W=this.c.width,H=this.c.height;
    const s=(this.fit==='width'?W/b.width*this.zoom:this.fit==='cover'?Math.max(W/b.width,H/b.height):Math.min(W/b.width,H/b.height));const w=b.width*s,h=b.height*s;
    const x=(W-w)*this.focus[0],y=(H-h)*this.focus[1];if(this.alpha)this.x.clearRect(0,0,W,H);else{this.x.fillStyle=this.bg;this.x.fillRect(0,0,W,H);}this.x.drawImage(b,x,y,w,h);
    if(this.fit==='width'){const f=h*.14,c=this.bg;for(const [y0,y1] of [[y,y+f],[y+h,y+h-f]]){const g=this.x.createLinearGradient(0,y0,0,y1);g.addColorStop(0,c);g.addColorStop(1,c+'00');this.x.fillStyle=g;this.x.fillRect(0,Math.min(y0,y1)-1,W,f+2);}}}
}
g.NBSeq=NBSeq;})(window);
