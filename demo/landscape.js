// Cache each illustration once. Camera movement only translates the layers.
function landscape(ctx) {
  const width = 1440, height = 600;
  let c, seed = 155;
  const rand = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  function layer(paint) {
    const sheet = document.createElement("canvas");
    sheet.width = width; sheet.height = height;
    c = sheet.getContext("2d");
    paint();
    return sheet;
  }
  function gradient(y, end, ...colors) {
    const g = c.createLinearGradient(0,y,0,end);
    colors.forEach((v,i) => g.addColorStop(i/(colors.length-1),v));
    return g;
  }
  function polygon(color, points) {
    c.fillStyle = color;
    c.beginPath();
    for (const [x,y] of points) c.lineTo(x,y);
    c.closePath(); c.fill();
  }
  function oval(color,x,y,w,h) {
    c.fillStyle = color; c.beginPath(); c.ellipse(x,y,w,h,0,0,Math.PI*2); c.fill();
  }
  function pine(x,y,h,tint,shade) {
    c.fillStyle = shade; c.fillRect(x-h*.018,y-h,h*.036,h);
    for(let i=0;i<5;i++){
      const w = h*(.09+.028*i), a=y-h+i*h*.144;
      polygon(tint,[[x,a],[x+w,a+.3*h],[x+w*.43,a+.27*h],[x+.6*w,a+.32*h],[x-w,a+.3*h]]);
      polygon(shade,[[x,a],[x+.23*w,a+.25*h],[x-.2*w,a+.22*h],[x+.23*w,a+.3*h],[x-w,a+.3*h]]);
    }
  }
  const sky = layer(() => {
    c.fillStyle = gradient(0,420,"#468cad","#98c5c6","#ffcf95","#ffad73");
    c.fillRect(0,0,width,height);
    const halo = c.createRadialGradient(978,172,54,978,172,340);
    halo.addColorStop(0,"#fff2bda0"); halo.addColorStop(1,"#ffdfaa00");
    oval(halo,978,172,340,340);
    oval("#fff6c1",978,172,69,69);
    for(let i=0;i<16;i++){
      const x=rand()*width,y=40+rand()*190,w=50+rand()*160;
      oval("#fff2cb70",x,y,w,3+rand()*4);
      oval("#fff8d942",x+w*.12,y-8,w*.56,5+rand()*5);
    }
    for (const [x,y,s] of [[789,97,11],[831,72,8],[866,92,6],[776,122,5]]) {
      c.strokeStyle="#39536b"; c.lineWidth=2; c.beginPath(); c.moveTo(x-s,y-3);
      c.quadraticCurveTo(x-3,y-3,x,y+2); c.quadraticCurveTo(x+2,y-4,x+s,y-5); c.stroke();
    }
  });
  const peaks = layer(() => {
    for(const [x,y,w] of [[120,170,290],[470,120,350],[755,223,230],[1175,143,336],[1440,192,276]]) {
      const m = 424-y;
      polygon(gradient(y,410,"#617697","#d8ac9d"),[[x-w,424],[x-w*.44,y+m*.33],[x-w*.3,y+m*.35],[x,y],[x+w*.3,y+m*.38],[x+w*.4,y+m*.35],[x+w,424]]);
      polygon("#ffd2a47a",[[x,y],[x+w*.3,y+m*.38],[x+w*.4,y+m*.35],[x+w,424],[x+w*.4,y+m*.56],[x+w*.23,y+m*.55]]);
      polygon("#ffe9cf",[[x-w*.3,y+m*.35],[x,y],[x+w*.24,y+m*.31],[x+w*.054,y+m*.16],[x-w*.02,y+m*.25],[x-w*.06,y+m*.17]]);
    }
  });
  function forest(y,amp,h,tint,shade) {
    return layer(() => {
      for(let x=-25;x<1480;x+=5+rand()*10){
        const base = y-amp*Math.cos(x*Math.PI/720)+20*Math.sin(x*Math.PI/240);
        c.fillStyle=shade; c.fillRect(x-9,base-10,19,600-base+10);
        pine(x,base,15+rand()*h,tint,shade);
      }
    });
  }
  const ridge = forest(368,39,58,"#628394","#57758a");
  const woods = forest(443,68,124,"#346976","#29576a");
  const near = layer(() => {
    for(const [x,h] of [[90,470],[232,330],[314,229],[376,142],[1162,216],[1292,354],[1418,510]]) {
      pine(x,468,h,"#184856","#123748");
    }
    c.fillStyle=gradient(397,490,"#578775","#173f46");
    c.beginPath(); c.moveTo(0,390); c.bezierCurveTo(440,505,940,380,1440,431);
    c.lineTo(1440,600); c.lineTo(0,600);c.fill();
  });
  const path = layer(() => {
    c.fillStyle=gradient(436,600,"#ffc479","#d6854c","#774d45");
    c.fillRect(0,448,width,156);
    for(let i=0;i<400;i++){
      const x=rand()*width;
      oval(i%3?"#ffda89":"#dc8b51",x,448+rand()*5,10+rand()*45,rand()*4);
      oval(i%3?"#ffdd9c80":"#803e3255",x,461+rand()*100,1+rand()*13,1+rand()*2);
    }
  });
  const grass = layer(() => {
    for(let i=0;i<500;i++){
      const x=rand()*width,y=558+rand()*40-26*Math.cos(x*Math.PI/720);
      const color=["#14444b","#102c39","#20565a"][i%3];
      oval(color,x,y+50,40,58);
      polygon(color,[[x-9,y+20],[x+rand()*40-20,y-rand()*45],[x+9,y+20]]);
      if(i%9===1)oval("#ffbc50",x,y-10,4,4);
    }
  });
  return function paint(camera,depth,foreground=false) {
    const draw = (sheet,factor) => {
      for (const x of TurntableLayers.origins(camera,factor,sheet.width,width,depth)) {
        ctx.drawImage(sheet,x,0);
      }
    };
    if(foreground) return draw(grass,1.4);
    ctx.drawImage(sky,0,0);
    draw(peaks,.1); draw(ridge,.3); draw(woods,.55); draw(near,.77); draw(path,1);
  };
}
