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

// ===== Motion.dev 人物淡入上浮动画 =====
const avatarEl = document.getElementById('heroAvatar');
const MotionLib = window.Motion || window.motion;

if (MotionLib && MotionLib.animate) {
    MotionLib.animate(
        avatarEl,
        { opacity: 1, y: [40, 0] },
        { duration: 0.8, easing: [0.25, 0.46, 0.45, 0.94] }
    );
} else {
    // 降级 CSS 动画
    avatarEl.style.transition = 'opacity 0.8s ease, transform 0.8s ease';
    requestAnimationFrame(() => {
        avatarEl.style.opacity = '1';
        avatarEl.style.transform = 'translateY(0)';
    });
}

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
