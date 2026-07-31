// ===== 导航栏滚动效果 =====
const navbar = document.querySelector('.navbar');
const navToggle = document.querySelector('.nav-toggle');
const navLinks = document.querySelector('.nav-links');

window.addEventListener('scroll', () => {
    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
    } else {
        navbar.classList.remove('scrolled');
    }
});

// ===== 移动端菜单 =====
navToggle.addEventListener('click', () => {
    navLinks.classList.toggle('active');
});

// 点击菜单项后关闭
navLinks.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', () => {
        navLinks.classList.remove('active');
    });
});

// ===== 滚动渐入动画 =====
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -40px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
        }
    });
}, observerOptions);

// 需要动画的元素
document.querySelectorAll(
    '.about-card, .timeline-content, .skill-category, ' +
    '.portfolio-card, .honor-item, .block-title, ' +
    '.project-showcase, .screenshot-card, .video-wrapper, .gallery-item, ' +
    '.self-eval-card'
).forEach(el => {
    el.classList.add('fade-in');
    observer.observe(el);
});

// ===== 平滑滚动（Safari 兼容） =====
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// ===== Hero 动态粒子背景 =====
const canvas = document.getElementById('heroCanvas');
if (canvas) {
    const ctx = canvas.getContext('2d');
    let particles = [];
    let mouse = { x: null, y: null, radius: 120 };

    function resizeCanvas() {
        const hero = document.getElementById('hero');
        canvas.width = hero.offsetWidth;
        canvas.height = hero.offsetHeight;
    }

    // 暖色调色板
    const colors = [
        'rgba(198, 117, 77, 0.25)',   // terracotta
        'rgba(232, 168, 124, 0.22)',  // peach
        'rgba(240, 201, 160, 0.2)',   // peach-light
        'rgba(212, 149, 107, 0.18)',  // warm brown
        'rgba(61, 44, 42, 0.1)',      // dark brown (subtle)
    ];

    class Particle {
        constructor() {
            this.reset();
            this.y = Math.random() * canvas.height; // 初始随机分布
        }

        reset() {
            this.x = Math.random() * canvas.width;
            this.y = -20;
            this.size = Math.random() * 3 + 1.5;
            this.speedX = (Math.random() - 0.5) * 0.3;
            this.speedY = Math.random() * 0.4 + 0.15;
            this.color = colors[Math.floor(Math.random() * colors.length)];
            this.opacity = Math.random() * 0.5 + 0.3;
            this.wobble = Math.random() * Math.PI * 2;
            this.wobbleSpeed = (Math.random() - 0.5) * 0.008;
        }

        update() {
            this.wobble += this.wobbleSpeed;
            this.x += this.speedX + Math.sin(this.wobble) * 0.3;
            this.y += this.speedY;

            // 鼠标排斥
            if (mouse.x !== null) {
                const dx = this.x - mouse.x;
                const dy = this.y - mouse.y;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < mouse.radius) {
                    const force = (mouse.radius - dist) / mouse.radius;
                    const angle = Math.atan2(dy, dx);
                    this.x += Math.cos(angle) * force * 0.8;
                    this.y += Math.sin(angle) * force * 0.8;
                }
            }

            // 边界检测
            if (this.y > canvas.height + 20) this.reset();
            if (this.x < -20) this.x = canvas.width + 20;
            if (this.x > canvas.width + 20) this.x = -20;
        }

        draw() {
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
            ctx.fillStyle = this.color;
            ctx.fill();
        }
    }

    // 创建粒子
    const particleCount = Math.min(70, Math.floor(window.innerWidth / 15));
    for (let i = 0; i < particleCount; i++) {
        particles.push(new Particle());
    }

    // 绘制连线
    function drawConnections() {
        const maxDist = 130;
        for (let i = 0; i < particles.length; i++) {
            for (let j = i + 1; j < particles.length; j++) {
                const dx = particles[i].x - particles[j].x;
                const dy = particles[i].y - particles[j].y;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < maxDist) {
                    const opacity = (1 - dist / maxDist) * 0.12;
                    ctx.beginPath();
                    ctx.moveTo(particles[i].x, particles[i].y);
                    ctx.lineTo(particles[j].x, particles[j].y);
                    ctx.strokeStyle = `rgba(198, 117, 77, ${opacity})`;
                    ctx.lineWidth = 0.5;
                    ctx.stroke();
                }
            }
        }
    }

    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        particles.forEach(p => {
            p.update();
            p.draw();
        });

        drawConnections();
        requestAnimationFrame(animate);
    }

    // 鼠标交互
    const hero = document.getElementById('hero');
    hero.addEventListener('mousemove', (e) => {
        const rect = hero.getBoundingClientRect();
        mouse.x = e.clientX - rect.left;
        mouse.y = e.clientY - rect.top;
    });
    hero.addEventListener('mouseleave', () => {
        mouse.x = null;
        mouse.y = null;
    });

    window.addEventListener('resize', () => {
        resizeCanvas();
        particles.forEach(p => p.reset());
    });

    resizeCanvas();
    animate();
}

// ===== 打字机效果（Hero 标题） =====
const heroTagline = document.querySelector('.hero-tagline');
if (heroTagline) {
    const originalText = heroTagline.textContent;
    heroTagline.textContent = '';
    heroTagline.style.borderRight = '2px solid var(--terracotta)';

    let i = 0;
    function typeWriter() {
        if (i < originalText.length) {
            heroTagline.textContent += originalText.charAt(i);
            i++;
            setTimeout(typeWriter, 80);
        } else {
            heroTagline.style.borderRight = 'none';
        }
    }

    // 页面加载后延迟开始
    setTimeout(typeWriter, 600);
}

console.log('🦊 王晗鹭的个人网站已就绪 — 感谢你的访问！');

// ===== 图片灯箱 =====
function openLightbox(src) {
    // 移除已有灯箱
    const existing = document.querySelector('.lightbox');
    if (existing) existing.remove();

    const lightbox = document.createElement('div');
    lightbox.className = 'lightbox active';
    lightbox.innerHTML = `
        <span class="lightbox-close">&times;</span>
        <img src="${src}" alt="放大查看">
    `;

    lightbox.addEventListener('click', function(e) {
        if (e.target !== e.currentTarget.querySelector('img')) {
            lightbox.remove();
        }
    });

    document.addEventListener('keydown', function escHandler(e) {
        if (e.key === 'Escape') {
            lightbox.remove();
            document.removeEventListener('keydown', escHandler);
        }
    });

    document.body.appendChild(lightbox);
}
