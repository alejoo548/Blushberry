// Initialize Lucide Icons
lucide.createIcons();

// Background Animation (Same as Index)
const canvas = document.getElementById('bg-canvas');
const ctx = canvas.getContext('2d');
let w, h, p = [];
const colors = [{r:48,g:43,b:99}, {r:216,g:164,b:143}, {r:116,g:235,b:213}];

function resize() { 
    w = canvas.width = window.innerWidth; 
    h = canvas.height = window.innerHeight; 
}

class P { 
    constructor() { 
        this.reset(); 
    } 
    
    reset() { 
        this.x = Math.random() * w; 
        this.y = Math.random() * h; 
        this.r = Math.random() * 150 + 50; // Orbes grandes
        this.vx = (Math.random() - 0.5) * 0.2; // Movimiento muy lento
        this.vy = (Math.random() - 0.5) * 0.2; 
        this.c = colors[Math.floor(Math.random() * colors.length)];
        this.a = Math.random() * 0.15 + 0.05; // Muy sutil
    }
    
    up() { 
        this.x += this.vx; 
        this.y += this.vy; 
        if(this.x < -this.r || this.x > w + this.r || this.y < -this.r || this.y > h + this.r) {
            this.reset(); 
        }
    }
    
    draw() { 
        const g = ctx.createRadialGradient(this.x, this.y, 0, this.x, this.y, this.r);
        g.addColorStop(0, `rgba(${this.c.r},${this.c.g},${this.c.b},${this.a})`); 
        g.addColorStop(1, `rgba(${this.c.r},${this.c.g},${this.c.b},0)`); 
        ctx.fillStyle = g; 
        ctx.beginPath(); 
        ctx.arc(this.x, this.y, this.r, 0, Math.PI * 2); 
        ctx.fill(); 
    }
}

function init() { 
    p = []; 
    for(let i = 0; i < 8; i++) {
        p.push(new P()); 
    }
}

function anim() { 
    ctx.clearRect(0, 0, w, h); 
    ctx.globalCompositeOperation = 'screen'; 
    p.forEach(x => {
        x.up();
        x.draw();
    }); 
    requestAnimationFrame(anim); 
}

window.addEventListener('resize', () => { 
    resize(); 
    init(); 
});

resize(); 
init(); 
anim();
