// A sculpted key for any size and colour. One hidden WebGL canvas shades all keys and copies the picture into each button,
// so a page with many keys still has one renderer, and nothing runs unless a key is touched.
const FRAG = `precision highp float;
uniform vec2 S;uniform float D,PAD,LIFT,press,sweep,frame,beat,pass,glitch,print,hot,cap,mis,mac,lt,words,has;uniform sampler2D T;uniform vec3 C,INK;
float hash(float n){return fract(sin(n*127.1)*43758.5453);}float hash2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float box(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
vec2 B,F,FC;float R,H,RF;
float height(vec2 p){float a=max(-box(p,B,R),0.),d=box(p-FC,F,RF),t=a/(a+max(d,0.)+.001);float q=mix(t,smoothstep(0.,1.,t),mix(.85,.22,cap));float e=clamp(-d/min(F.x,F.y),0.,1.);return H*mix(.25,.15,cap)*q-H*mix(.035,.02,cap)*smoothstep(0.,1.,e);}
float dots(vec2 p,float cell,float amount){vec2 g=mat2(.7071,-.7071,.7071,.7071)*p/cell;return 1.-smoothstep(-.12,.12,length(fract(g)-.5)-.72*sqrt(clamp(amount,0.,1.))*.95);}
float over(float d){return 1.-smoothstep(-.5/D,.5/D,d);}
vec3 shine(vec3 k0,vec2 p,vec2 n){
   float row=floor((p.y+B.y)/max(3.,H/11.));float tear=step(.52,hash(row*3.1+frame*7.7))*(hash(row+frame*13.3)-.5)*glitch;
   float span=B.x*2.+H*1.3;float u=(p.x+p.y*.55+B.x+H*.5)/span+n.x*.10+n.y*.05+tear*.22*min(1.,H*2.2/B.x);
   float w=clamp(H*.25/span,.035,.16),x=u-sweep,s=.30*w*(1.+glitch*1.6);
   #define BAND(o) (1.-smoothstep(w*.55,w,abs(x+(o))))
   float core=BAND(0.),cy=BAND(s),mg=BAND(-s),ye=BAND(-s*2.1);float line=1.-smoothstep(w*.10,w*.16,abs(x+w*1.75));
   float q=dots(p,3.6,1.);
   vec3 hi=k0;hi=mix(hi,mix(vec3(1.,.85,.2),vec3(.56,.2,.95),lt),max(dots(p,4.2,ye*.75)*step(.02,ye),0.)*.85);hi=mix(hi,mix(vec3(1.,.2,.58),vec3(.88,.1,.5),lt),dots(p+1.2,4.2,mg*.85)*step(.02,mg)*.85);hi=mix(hi,mix(vec3(.1,.85,1.),vec3(0.,.48,.82),lt),dots(p-1.2,4.2,cy*.95)*step(.02,cy)*.9);
   vec3 W=mix(vec3(1.),mix(C,vec3(1.),.22),lt);hi=mix(hi,W,smoothstep(.25,.75,core)*.93);hi=mix(hi,W,line*.75);
   vec2 g=floor(p/7.);float tw=step(.93,hash2(g+frame*3.7))*(1.-smoothstep(w,w*4.,abs(x)));vec2 f=abs(fract(p/7.)-.5);hi=mix(hi,W,tw*(1.-smoothstep(.04,.12,min(f.x,f.y)))*(1.-smoothstep(.2,.5,max(f.x,f.y)))*.95);
   if(lt>.5){float l=dot(hi,vec3(.3,.59,.11));hi*=min(1.,.44/max(l,.001));}   // light words stay readable, so the shine behind them stays deep
   return hi;
}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),mix(hash2(i+vec2(0.,1.)),hash2(i+1.),f.x),f.y);}
#define BLUE vec3(.02,.72,1.)
#define PINK vec3(1.,.12,.50)
vec4 label(vec2 p){vec2 u=(p+B)/(2.*B);return texture2D(T,u)*step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);}
// the glitch: torn strips that run straight across the key from left to right, some thin and some thick. Each strip gets dragged behind the hit and leaves a smear; the smear breaks up into print dots
float pale;
vec4 smear(vec2 p){
 float c=clamp(H/12.,3.,6.),yq=(p.y+B.y)/c,row=floor(yq+.42*sin(yq*1.9+1.)+20.);                                     // which strip, from the top down, not all the same height
 float h1=hash(row*3.1+floor(beat*.01)*1.7),h2=hash(row*5.3+7.),h3=hash(row*2.3+floor(frame/2.)*1.9),px=c*.8;
 float weak=step(1.,pass),len=mix(H*(.55+1.9*h2*h2),H*(.3+.7*h2),weak),span=B.x*2.+H*4.2;
 float x=floor((p.x+B.x)/px)*px,lead=fract(pass)*span-(h1*1.25+.1)*H-(h3-.5)*H*.16,t=(lead-x)/len;     // how far behind the front, 0 at the front, 1 at the end of the smear
 if(t<0.||t>1.||pass<0.||weak*step(.42,h1)>.5)return vec4(0.);
 vec3 one=h2<.5?BLUE:PINK,two=h2<.5?PINK:BLUE;
 float cut=px*1.5/len;if(t<cut*2.+.10)return vec4(two,1.);                                                      // hard front in one colour, the other one behind it, then it thins out. No black, no white: the key keeps its own colour
 return vec4(one,t<.34?1.:dots(p,3.6,1.15*(1.-t)));}
vec3 shimmer(vec3 k,vec2 p,vec2 n,float d){
 vec4 q=smear(p);float clear=0.;if(has>.5)for(int i=0;i<8;i++){float a=float(i)*.785;clear=max(clear,label(p+vec2(cos(a),sin(a))*1.6).a);}
 float shade=smear(p-vec2(0.,1.6)).a*(1.-q.a);k*=1.-shade*.10;                                                   // the strips lie on the key and drop a hard little shadow
 return mix(k,q.rgb,q.a*(1.-clear));}                                                                          // words keep a thin clean edge
// one quick hit: whole strips of the words are pulled aside, some turn to pixels, with a blue and a pink print behind
vec3 letters(vec3 k,vec2 p){
 float c=clamp(H/22.,2.4,4.6),row=floor(p.y/(c*2.)),h1=hash(row*3.1+frame*7.7),x=(p.x+p.y*.4)/B.x-mix(-.9,.9,sweep);
 float hit=step(abs(x),.95)*step(.35,h1),pull=floor((hash(row+frame*13.3)-.5)*H*.5*hit/c*2.+.5)*c*.5,gc=c*.72;
 vec2 q=mix(p,(floor(p/gc)+.5)*gc,hit*step(.62,h1));q.x-=pull;float sp=step(abs(x),1.25)*c*.9;vec4 w=label(q),b=label(q+vec2(sp,0.)),m=label(q-vec2(sp,0.));
 k=mix(k,BLUE,b.a*step(.1,sp));k=mix(k,PINK,m.a*step(.1,sp));return w.rgb+k*(1.-w.a);}
vec3 macKey(vec2 p,float d){
 float y=p.y/B.y,x=p.x/B.x;vec3 deep=mix(C*C*.8+C*.08,C*vec3(.74,.57,.64),pale);
 vec2 n=vec2(box(p+vec2(.5,0.),B,R)-box(p-vec2(.5,0.),B,R),box(p+vec2(0.,.5),B,R)-box(p-vec2(0.,.5),B,R));
 vec3 k=C*(1.02-.05*(y*.5+.5));                                                                    // flat top, lit from above
 k=mix(k,vec3(1.),mix(.13,.5,pale)*(1.-smoothstep(-1.,.35,y+x*.25)));
 float g=smoothstep(-.3,1.5,x*.55+y*.9);k=mix(k,mix(deep*deep*.9,C*.6,pale),dots(p,3.6,g*.5)*print*mix(.42,.34,pale));
 float up=max(-n.y,0.),dn=max(n.y,0.);
 k=mix(k,INK,smoothstep(-2.6,-.2,d)*dn*.38);                                                       // the top rolls over at the bottom
 k=mix(k,vec3(1.),(1.-smoothstep(.45,.95,abs(d+1.15)))*smoothstep(.15,.9,up)*mix(.62,.95,pale));   // one crisp line of light on the top edge
 if(hot>.01)k=shimmer(k,p,n,d);
 if(words>.5)k=letters(k,p);
 return k;}
void main(){
 vec2 p=vec2(gl_FragCoord.x/D,S.y-gl_FragCoord.y/D)-vec2(PAD)-vec2((S.x-2.*PAD)*.5,(S.y-2.*PAD-LIFT)*.5);
 vec2 full=vec2(S.x-2.*PAD,S.y-2.*PAD-LIFT);H=full.y;B=full*.5;R=min(H*.3,B.x);
 float inset=min(H*.165,20.);F=B-vec2(inset*1.05,inset);FC=vec2(0.,-H*.04*(1.-press));RF=R*.74;
 if(cap>.5){R=H*.055;RF=H*.17;F=B-vec2(H*.135,H*.145);FC=vec2(0.,-H*.045*(1.-press*.5));}
 pale=smoothstep(.72,.92,min(C.r,min(C.g,C.b)));if(mac>.5){R=min(H*.17,16.);RF=R-2.5;F=B-2.5;FC=vec2(0.);}
 vec2 base=p;p.y-=LIFT*press;
 vec3 col=vec3(0.);float A=0.;
 if(mac>.5){
  float s=box(base-vec2(0.,LIFT+1.5),B-vec2(1.,0.),R);A=.30*(1.-smoothstep(-1.5,4.5,s));col=INK*.35;                     // tight shadow under the key
  float w=min(min(box(base-vec2(0.,LIFT),B,R),box(p,B,R)),max(abs(base.x)-B.x,max(-base.y,base.y-LIFT-B.y+R)));
  vec3 wall=mix(INK,INK*.72,smoothstep(B.y-1.,B.y+LIFT,base.y));   // side of the key
  if(hot>.01){vec4 q=smear(vec2(base.x,B.y-1.-max(base.y-B.y,0.)*.9));wall=mix(wall,q.rgb*.88,q.a);}   // the smear runs on down the side
  float e=over(w);col=mix(col,wall,e);A=max(A,e);float d=box(p,B,R);col=mix(col,clamp(macKey(p,d),0.,1.),over(d+.75));
  gl_FragColor=vec4(col*A,A);return;
 }
 // misprint: two colour plates that don't quite line up
 float off=print*(mis*1.3+glitch*3.);float m=over(box(p-vec2(-off,off*.4),B+1.2,R+1.2)),c=over(box(p-vec2(off,-off*.5),B+1.2,R+1.2));
 col=mix(col,vec3(1.,.18,.56),m);A=max(A,m);col=mix(col,vec3(.05,.8,.95),c*(1.-m*.5));A=max(A,c);
 // the ink edge below the key
 float e1=box(base-vec2(0.,LIFT),B+1.2,R+1.2),e2=box(p,B+1.2,R+1.2);float e=over(min(min(e1,e2),max(abs(base.x)-B.x-1.2,max(-(base.y),base.y-LIFT))));col=mix(col,INK,e);A=max(A,e);
 float d=box(p,B,R);float body=over(d+1.2);
 if(body>0.){
  float k=.75;float h=height(p);vec3 n=normalize(vec3(h-height(p+vec2(k,0.)),h-height(p+vec2(0.,k)),k));
  vec3 L=normalize(vec3(-.5,-.85,1.15));float flatL=L.z;float sh=dot(n,L)/flatL;
  float lightness=dot(C,vec3(.3,.59,.11));
  vec3 deep=mix(C*C*mix(.66,.98,lightness)+C*.08,C*vec3(.74,.57,.64),pale);                       // shadows get richer, not greyer
  vec3 k0=mix(deep,C,smoothstep(.3,.97,sh));k0=mix(k0,mix(C,vec3(1.),.72),smoothstep(1.03,1.38,sh)*.95);
  vec3 bounce=mix(C,vec3(1.,.62,.35),.45);float under=smoothstep(.25,.95,dot(n,normalize(vec3(.05,1.,.35))))*smoothstep(H*.30,H*.5,p.y);k0=mix(k0,mix(bounce,vec3(1.,.74,.62),pale),under*mix(.42,.30*smoothstep(.15,.6,max(C.r,max(C.g,C.b))-min(C.r,min(C.g,C.b))),cap)*smoothstep(B.x,B.x*.35,abs(p.x-B.x*.1)));   // light coming back from the table
  float spec=pow(max(dot(n,normalize(L+vec3(0.,0.,1.))),0.),70.);k0+=spec*.05;
  float fd=box(p-FC,F,RF);float lip=exp(-pow((fd+1.)/1.7,2.))*smoothstep(.2,1.,dot(normalize(p-FC+.001),normalize(vec2(-.5,-1.)))+.35);k0=mix(k0,vec3(1.),lip*.8);
  k0*=1.-.28*smoothstep(-5.,0.,d)*smoothstep(-.2*H,.5*H,p.y);
  // print: dots where it is dark, light dots where it is bright
  float dark=clamp((.9-sh)*1.3,0.,1.)*smoothstep(-.5,5.,fd)*(1.-under*.75);k0=mix(k0,mix(deep*deep*.75,INK,.18),dots(p,3.4,dark*.6)*print*mix(.85,.72,pale)*mix(1.,.6,cap));
  float lit=clamp((sh-1.1)*1.3,0.,1.);k0=mix(k0,vec3(1.),dots(p+1.8,3.4,lit*.5)*smoothstep(0.,4.,fd)*print*.9);
  if(cap>.5){k0*=1.05-.13*smoothstep(-.9,1.,(p.x/B.x+p.y/B.y)*.6);k0=mix(k0,vec3(1.),.10*exp(-pow((p.y+B.y*.42)/(B.y*.34),2.))*smoothstep(1.,-3.,fd));}
  k0+=(hash2(floor(p*D*.7))-.5)*mix(.022,.05,cap);
  // the shine: a band that bends over the shape, tears into strips and comes apart into colours
  if(sweep>-1.)k0=shine(k0,p,n.xy);
  k0=mix(k0,k0*1.05+.02,hot);col=mix(col,clamp(k0,0.,1.),body);
 }
 gl_FragColor=vec4(col*A,A);
}`;
const PAD = 8, FPS = 14, calm = matchMedia('(prefers-reduced-motion: reduce)');
let gl, U, cv, dead = false; const keys = new Set(), live = new Set();
function start() {
  if (gl || dead) return !dead; cv = document.createElement('canvas'); gl = cv.getContext('webgl', { premultipliedAlpha: true, preserveDrawingBuffer: true, antialias: false }); if (!gl) { dead = true; return false; }
  const P = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'], [gl.FRAGMENT_SHADER, FRAG]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(h)); gl.attachShader(P, h); } gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) { dead = true; gl = null; return false; }
  gl.useProgram(P); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(P, 0, 'a'); const at = gl.getAttribLocation(P, 'a'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  U = new Proxy({}, { get: (o, k) => o[k] ??= gl.getUniformLocation(P, k) }); cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); gl = null; }); cv.addEventListener('webglcontextrestored', () => { start(); keys.forEach((k) => { k.tex = null; k.fresh = true; draw(k); }); }); return true;
}
const probe = document.createElement('canvas').getContext('2d', { willReadFrequently: true }), rgb = (c) => { probe.fillStyle = c; probe.fillRect(0, 0, 1, 1); return [...probe.getImageData(0, 0, 1, 1).data].slice(0, 3).map((x) => x / 255); };
function draw(k) {
  if (!start() || !gl) return; const w = k.b.offsetWidth, h = k.b.offsetHeight; if (!w) return; const D = Math.min(3, Math.max(1, devicePixelRatio || 1)), W = Math.round((w + PAD * 2) * D), H = Math.round((h + PAD * 2 + k.lift) * D);
  if (cv.width < W || cv.height < H) { cv.width = Math.max(cv.width, W); cv.height = Math.max(cv.height, H); } gl.viewport(0, 0, W, H); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  const has = k.mac && k.hot > .01 && k.label, on = has && k.glitch > .5; if (k.mac) { k.b.classList.toggle('tearing', !!on); if (has) { k.tex ??= gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, k.tex); if (k.fresh) { gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, k.label); for (const [n, v] of [['MIN_FILTER', 'LINEAR'], ['MAG_FILTER', 'LINEAR'], ['WRAP_S', 'CLAMP_TO_EDGE'], ['WRAP_T', 'CLAMP_TO_EDGE']]) gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + n], gl[v]); k.fresh = false; } } }
  gl.uniform2f(U.S, W / D, H / D); for (const [n, v] of Object.entries({ D, PAD, LIFT: k.lift, press: k.press, sweep: k.sweep, frame: k.frame, beat: k.beat, pass: k.pass, glitch: k.glitch, print: k.print, hot: k.hot, cap: k.cap, mis: k.mis, mac: k.mac, lt: k.lt, words: on ? 1 : 0, has: has ? 1 : 0 })) gl.uniform1f(U[n], v); gl.uniform3fv(U.C, k.C); gl.uniform3fv(U.INK, k.INK); gl.drawArrays(gl.TRIANGLES, 0, 3);
  if (k.c.width !== W || k.c.height !== H) { k.c.width = W; k.c.height = H; k.c.style.cssText = `width:${W / D}px;height:${H / D}px;left:${-PAD - (k.mac ? k.b.clientLeft : 0)}px;top:${-PAD - (k.mac ? k.b.clientTop : 0)}px`; } k.x.globalCompositeOperation = 'copy'; k.x.drawImage(cv, 0, cv.height - H, W, H, 0, 0, W, H);
  if (k.ghost) k.c.style.opacity = Math.min(1, k.hot * 1.15).toFixed(2);   // a ghost lies in the page and comes up as a key
  k.b.style.setProperty('--down', (k.lift * k.press - (k.mac ? 0 : h * .04 * (1 - k.press))).toFixed(2) + 'px'); const torn = !k.mac && k.glitch > .5 && k.sweep > .15 && k.sweep < .85; k.b.classList.toggle('torn', torn); k.b.classList.toggle('shine', !k.mac && k.sweep > -1); if (torn) k.b.style.setProperty('--split', (k.frame % 2 ? 1.6 : -1.6) + 'px');
}
const read = (k) => { const s = getComputedStyle(k.b); k.C = rgb(s.getPropertyValue('--key').trim() || '#fff'); k.INK = rgb(s.getPropertyValue('--key-ink').trim() || '#120a16'); k.lift = parseFloat(s.getPropertyValue('--key-lift')) || 6; k.print = parseFloat(s.getPropertyValue('--key-print') || 1); k.cap = parseFloat(s.getPropertyValue('--key-cap') || 0); k.mac = parseFloat(s.getPropertyValue('--key-mac') || 0); k.lt = k.mac && rgb(s.color).reduce((a, c) => a + c) > 1.8 ? 1 : 0; k.mis = parseFloat(s.getPropertyValue('--key-mis') || 1); draw(k); };
// a picture of the words and icons as they stand on the key, taken when a glitch starts. Until every part has loaded the real words simply stay
const pics = new Map(), pic = (u) => { if (!pics.has(u)) { const i = new Image(); i.src = u; pics.set(u, i); } const i = pics.get(u); return i.complete && i.naturalWidth ? i : null; };
const drawing = (v) => { const c = v.cloneNode(true), A = [v, ...v.querySelectorAll('*')], Z = [c, ...c.querySelectorAll('*')], [, , w, h] = v.getAttribute('viewBox').split(/[ ,]+/); A.forEach((e, i) => { const s = getComputedStyle(e); Z[i].setAttribute('style', ['fill', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin'].map((n) => `${n}:${s.getPropertyValue(n)}`).join(';')); }); c.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); c.setAttribute('width', w * 6); c.setAttribute('height', h * 6); return 'data:image/svg+xml,' + encodeURIComponent(new XMLSerializer().serializeToString(c)); };
const mask = (e) => { const s = getComputedStyle(e), m = (s.maskImage || s.webkitMaskImage || '').match(/url\("?(.*?)"?\)/); return m && m[1]; };
function snap(k) {
  const box = k.b.querySelector(':scope > span'); if (!box || calm.matches) return; const D = Math.min(3, Math.max(1, devicePixelRatio || 1)), R = k.b.getBoundingClientRect(), down = parseFloat(k.b.style.getPropertyValue('--down')) || 0, L = document.createElement('canvas'), x = L.getContext('2d'); let all = true;
  L.width = Math.round(k.b.offsetWidth * D); L.height = Math.round(k.b.offsetHeight * D); x.scale(D, D); const at = (r) => [r.left - R.left, r.top - R.top - down, r.width, r.height];
  const fit = (i, r, left) => { const [X, Y, w, h] = at(r), f = Math.min(w / i.naturalWidth, h / i.naturalHeight), a = i.naturalWidth * f, b = i.naturalHeight * f; return [X + (left ? 0 : (w - a) / 2), Y + (h - b) / 2, a, b]; };
  for (const e of box.querySelectorAll('.sp')) { if (!e.offsetWidth) continue; const u = mask(e), i = u && pic(u); if (!i) { all = false; continue; } const c = document.createElement('canvas'), q = c.getContext('2d'); c.width = L.width; c.height = L.height; q.scale(D, D); q.imageSmoothingQuality = 'high'; q.drawImage(i, ...fit(i, e.getBoundingClientRect(), /left|^0/.test(getComputedStyle(e).maskPosition || getComputedStyle(e).webkitMaskPosition))); q.globalCompositeOperation = 'source-in'; q.fillStyle = getComputedStyle(e).backgroundColor; q.fillRect(0, 0, L.width, L.height); x.drawImage(c, 0, 0, L.width / D, L.height / D); }
  for (const v of box.querySelectorAll('svg')) { const i = pic(drawing(v)), r = v.getBoundingClientRect(); if (!r.width) continue; if (!i) { all = false; continue; } x.drawImage(i, ...fit(i, r)); }
  const W = document.createTreeWalker(box, NodeFilter.SHOW_TEXT); for (let n; (n = W.nextNode());) { const s = n.data.replace(/\s+/g, ' ').trim(); if (!s || n.parentElement.closest('svg')) continue; const g = document.createRange(), cs = getComputedStyle(n.parentElement); g.selectNodeContents(n); const r = g.getClientRects()[0]; if (!r) continue; x.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`; x.letterSpacing = cs.letterSpacing === 'normal' ? '0px' : cs.letterSpacing; x.fillStyle = cs.color; const m = x.measureText(s), [X, Y, , h] = at(r), A = m.fontBoundingBoxAscent, Q = m.fontBoundingBoxDescent; x.fillText(s, X, Y + (h - A - Q) / 2 + A); }
  k.label = all ? L : null; k.fresh = true;
}
let last = 0;
function tick(now) {
  const dt = Math.min(50, now - (last || now)); last = now;
  for (const k of live) {
    // press: a quick spring. It always runs smoothly, only the light moves in steps, like our drawn frames
    const a = (k.want - k.press) * 900 - k.v * 38, was = k.press, lit = k.hot, f0 = k.frame, b0 = k.beat, on = (k.over || now < k.until) && !(k.mac && calm.matches); k.v += a * dt / 1000; k.press = Math.max(-.12, Math.min(1.08, k.press + k.v * dt / 1000)); k.hot += ((on ? 1 : 0) - k.hot) * Math.min(1, dt / 90);
    if (k.mac) { if (k.hot > .01) { k.t += dt; k.frame = Math.floor(k.t / (1000 / FPS)) + k.seed; const g = (k.frame - k.seed) % 36; k.glitch = g >= 1 && g <= 4 && !k.b.matches('.quiet') ? 1 : 0; k.sweep = (g - 1) / 3; k.was = k.pass; k.beat = Math.floor(k.t / 1000 * 24); const u = k.beat / 24 % (36 / FPS); k.pass = u < .62 ? u / .62 : u > 1.3 && u < 1.85 ? 1 + (u - 1.3) / .55 : -1; } }
    else {
      if (calm.matches) { k.run = false; k.sweep = -2; k.glitch = 0; }
      if (k.run) { k.t += dt; const f = Math.floor(k.t / (1000 / FPS)); if (f !== k.frame) { k.frame = f; const u = k.t / k.long; k.sweep = -.2 + u * 1.45; k.glitch = Math.abs(Math.sin(f * 2.4)) > .45 ? 1 : .15; if (u >= 1) { k.sweep = -2; k.glitch = 0; if (k.t > k.long + 1100 || !k.over) { k.t = 0; k.frame = 0; k.run = k.over; } } } }
    }
    if (!k.mac || k.frame !== f0 || k.beat !== b0 && k.pass > -1 || b0 !== k.beat && k.was > -1 || Math.abs(k.press - was) > .001 || Math.abs(k.hot - lit) > .01) draw(k);
    if (!k.run && Math.abs(k.want - k.press) < .002 && Math.abs(k.v) < .02 && (k.mac ? !on && k.hot < .01 : k.over ? k.hot > .99 : k.hot < .01)) { k.press = k.want; k.hot = on && !k.mac ? 1 : 0; k.sweep = -2; k.glitch = 0; k.t = 0; draw(k); live.delete(k); }
  }
  live.size ? requestAnimationFrame(tick) : last = 0;
}
const wake = (k) => { if (!live.size) { last = 0; requestAnimationFrame(tick); } live.add(k); };
export function key(b) {
  const c = document.createElement('canvas'); c.setAttribute('aria-hidden', 'true'); b.prepend(c); const k = { b, c, x: c.getContext('2d'), press: 0, v: 0, want: 0, rest: 0, hot: 0, sweep: -2, frame: 0, beat: 0, pass: -1, glitch: 0, t: 0, until: 0, seed: keys.size * 23, long: 760, run: false, over: false }; keys.add(k);
  // a chosen key (tabs, switches) stays down
  const rest = () => { k.ghost = b.matches('.ghost'); k.rest = k.ghost ? 1 : b.matches('[aria-selected=true],[aria-pressed=true]') ? .8 : 0; k.want = k.rest; }; rest(); k.press = k.rest; read(k); if (!dead) b.classList.add('lit');
  const go = () => { if (b.disabled) return; k.over = true; if (k.ghost) k.want = 0; if (k.mac) { if (k.hot < .01) { k.t = 0; snap(k); } } else if (!k.run) { k.run = true; k.t = 0; } wake(k); }, out = () => { k.over = false; k.want = k.rest; wake(k); }, down = () => { if (b.disabled) return; k.want = 1; wake(k); }, up = () => { k.want = k.ghost && k.over ? 0 : k.rest; wake(k); };
  b.addEventListener('pointerenter', (e) => e.pointerType === 'mouse' && go()); b.addEventListener('pointerleave', out); b.addEventListener('pointercancel', out); b.addEventListener('pointerdown', (e) => { down(); if (e.pointerType !== 'mouse') { go(); k.over = false; k.until = performance.now() + 650; } }); b.addEventListener('pointerup', up);
  b.addEventListener('focus', () => b.matches(':focus-visible') && go()); b.addEventListener('blur', out); b.addEventListener('keydown', (e) => (e.key === ' ' || e.key === 'Enter') && down()); b.addEventListener('keyup', up); new ResizeObserver(() => { if (k.mac) snap(k); draw(k); }).observe(b);
  if (k.mac) { snap(k); b.addEventListener('click', () => requestAnimationFrame(() => snap(k))); new MutationObserver(() => { rest(); read(k); snap(k); wake(k); }).observe(b, { attributes: true, attributeFilter: ['aria-selected', 'aria-pressed'] }); }
  Object.assign(k, { go, out, down, up, snap: () => snap(k), refresh: () => { rest(); read(k); if (k.mac) snap(k); wake(k); } }); b.key = k; return k;
}
// the drawn words need the real font: take them again once it is there
document.fonts?.ready.then(() => keys.forEach((k) => k.mac && snap(k)));
export const repaint = () => keys.forEach((k) => { if (k.mac && !k.label) snap(k); read(k); });
