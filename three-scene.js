// ===== Three.js 3D 场景 =====
import * as THREE from 'three';

const container = document.getElementById('three-container');
const hero = document.getElementById('hero');

// --- 场景、相机、渲染器 ---
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, hero.offsetWidth / hero.offsetHeight, 0.1, 100);
camera.position.set(4.5, 0.0, 8.0);
camera.lookAt(4.0, -0.2, 0);

const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
renderer.setSize(hero.offsetWidth, hero.offsetHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setClearColor(0x000000, 0);
container.appendChild(renderer.domElement);

// --- 灯光 ---
const ambientLight = new THREE.AmbientLight(0xfff5ea, 2.5);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xffffff, 3);
keyLight.position.set(5, 5, 10);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xe8a87c, 2);
rimLight.position.set(-5, -2, -3);
scene.add(rimLight);

// --- 背景渐变（用一个大球体） ---
const bgGeom = new THREE.SphereGeometry(30, 32, 32);
const bgMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
        uTime: { value: 0 },
        uColor1: { value: new THREE.Color('#fdf8f0') },
        uColor2: { value: new THREE.Color('#f5ede3') },
        uColor3: { value: new THREE.Color('#e8d5c4') }
    },
    vertexShader: `
        varying vec3 vPosition;
        void main() {
            vPosition = position;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
    `,
    fragmentShader: `
        varying vec3 vPosition;
        uniform float uTime;
        uniform vec3 uColor1;
        uniform vec3 uColor2;
        uniform vec3 uColor3;
        void main() {
            float h = normalize(vPosition).y;
            float t = smoothstep(-1.0, 1.0, h + sin(uTime * 0.3) * 0.2);
            vec3 color = mix(uColor1, uColor2, t);
            color = mix(color, uColor3, t * 0.3);
            gl_FragColor = vec4(color, 1.0);
        }
    `
});
const bgSphere = new THREE.Mesh(bgGeom, bgMat);
scene.add(bgSphere);

// --- 角色卡片组 ---
const characterGroup = new THREE.Group();
characterGroup.position.set(4.0, -0.2, -0.5); // 占右侧半屏
scene.add(characterGroup);

// 卡片 - 用 ShaderMaterial 做椭圆软遮罩抠像
const cardW = 5.2;
const cardH = 6.6;
const cardGeom = new THREE.PlaneGeometry(cardW, cardH);

// 遮罩参数（椭圆形，聚焦人物）
const maskUniforms = {
    uTexture: { value: null },
    uAspect: { value: cardW / cardH },
    uCenterX: { value: 0.5 },   // 遮罩中心 X（0-1）
    uCenterY: { value: 0.45 },  // 遮罩中心 Y（0-1）
    uRadiusX: { value: 0.44 },  // 椭圆水平半径
    uRadiusY: { value: 0.48 },  // 椭圆垂直半径
    uFeather: { value: 0.15 },  // 羽化边缘
};

const cardMat = new THREE.ShaderMaterial({
    uniforms: maskUniforms,
    vertexShader: `
        varying vec2 vUv;
        void main() {
            vUv = uv;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
    `,
    fragmentShader: `
        varying vec2 vUv;
        uniform sampler2D uTexture;
        uniform float uCenterX;
        uniform float uCenterY;
        uniform float uRadiusX;
        uniform float uRadiusY;
        uniform float uFeather;
        void main() {
            vec4 texColor = texture2D(uTexture, vUv);
            // 椭圆距离
            float dx = (vUv.x - uCenterX) / uRadiusX;
            float dy = (vUv.y - uCenterY) / uRadiusY;
            float dist = sqrt(dx * dx + dy * dy);
            // 软遮罩
            float alpha = 1.0 - smoothstep(1.0 - uFeather, 1.0 + uFeather, dist);
            // 中心微微提亮
            float brightness = 1.0 + (1.0 - smoothstep(0.0, 0.7, dist)) * 0.08;
            gl_FragColor = vec4(texColor.rgb * brightness, alpha);
        }
    `,
    transparent: true,
    depthWrite: false,
});
const card = new THREE.Mesh(cardGeom, cardMat);
characterGroup.add(card);

// 加载角色纹理
const textureLoader = new THREE.TextureLoader();
textureLoader.load('assets/avatar_character.jpg', (texture) => {
    texture.colorSpace = THREE.SRGBColorSpace;
    maskUniforms.uTexture.value = texture;
    cardMat.needsUpdate = true;
});

// --- 浮动装饰元素 ---
const ornaments = [];

// 金色环
function createRing(radius, tubeRadius, color, opacity) {
    const geom = new THREE.TorusGeometry(radius, tubeRadius, 16, 64);
    const mat = new THREE.MeshStandardMaterial({
        color,
        roughness: 0.2,
        metalness: 0.8,
        transparent: true,
        opacity,
    });
    return new THREE.Mesh(geom, mat);
}

// 后方的环
const ring1 = createRing(3.4, 0.02, 0xd4a87c, 0.45);
ring1.position.z = -1.0;
ring1.rotation.x = Math.PI * 0.3;
characterGroup.add(ring1);
ornaments.push({ mesh: ring1, baseRotX: Math.PI * 0.3, speed: 0.3, offset: 0 });

const ring2 = createRing(3.7, 0.015, 0xe8a87c, 0.3);
ring2.position.z = -0.6;
ring2.rotation.x = Math.PI * 0.6;
ring2.rotation.y = Math.PI * 0.2;
characterGroup.add(ring2);
ornaments.push({ mesh: ring2, baseRotX: Math.PI * 0.6, speed: -0.4, offset: 1 });

// 前方的环
const ring3 = createRing(2.9, 0.018, 0xc6754d, 0.35);
ring3.position.z = 0.8;
ring3.rotation.x = Math.PI * 0.15;
characterGroup.add(ring3);
ornaments.push({ mesh: ring3, baseRotX: Math.PI * 0.15, speed: 0.5, offset: 2 });

// 发光底环
const glowRing = createRing(3.6, 0.06, 0xf0c9a0, 0.18);
glowRing.position.z = -0.1;
characterGroup.add(glowRing);
ornaments.push({ mesh: glowRing, baseRotX: 0, speed: -0.2, offset: 3 });

// --- 浮动粒子 ---
const particlesGroup = new THREE.Group();
scene.add(particlesGroup);

const particleGeom = new THREE.SphereGeometry(0.04, 8, 8);
const particleColors = [0xc6754d, 0xe8a87c, 0xf0c9a0, 0xd4a87c, 0xfdf8f0];
const particleData = [];

for (let i = 0; i < 40; i++) {
    const color = particleColors[Math.floor(Math.random() * particleColors.length)];
    const mat = new THREE.MeshStandardMaterial({
        color,
        roughness: 0.3,
        metalness: 0.2,
        transparent: true,
        opacity: 0.35 + Math.random() * 0.4,
    });
    const particle = new THREE.Mesh(particleGeom, mat);
    particle.position.set(
        (Math.random() - 0.5) * 6,
        (Math.random() - 0.5) * 6,
        (Math.random() - 0.5) * 4 - 1
    );
    particlesGroup.add(particle);
    particleData.push({
        mesh: particle,
        baseX: particle.position.x,
        baseY: particle.position.y,
        baseZ: particle.position.z,
        speed: 0.2 + Math.random() * 0.6,
        amplitude: 0.3 + Math.random() * 0.8,
        phase: Math.random() * Math.PI * 2,
    });
}

// --- 鼠标交互 ---
const mouse = { x: 0, y: 0 };
const targetMouse = { x: 0, y: 0 };

hero.addEventListener('mousemove', (e) => {
    const rect = hero.getBoundingClientRect();
    targetMouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    targetMouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
});

hero.addEventListener('mouseleave', () => {
    targetMouse.x = 0;
    targetMouse.y = 0;
});

// --- 滚动状态 ---
let scrollProgress = 0;
const heroHeight = () => hero.offsetHeight;

window.addEventListener('scroll', () => {
    const scrollY = window.scrollY;
    scrollProgress = Math.min(scrollY / heroHeight(), 1);
});

// --- 视差层 ---
const parallaxLayers = document.querySelectorAll('.parallax-layer');
const updateParallax = () => {
    const scrollY = window.scrollY;
    const h = heroHeight();
    const p = Math.min(scrollY / h, 1);

    if (parallaxLayers[0]) parallaxLayers[0].style.transform = `translateY(${scrollY * 0.15}px) scale(${1 + p * 0.05})`;
    if (parallaxLayers[1]) parallaxLayers[1].style.transform = `translateY(${scrollY * 0.25}px) rotate(${p * 15}deg)`;
    if (parallaxLayers[2]) parallaxLayers[2].style.transform = `translateY(${scrollY * 0.1}px) translateX(${-scrollY * 0.05}px)`;
};

// --- 动画循环 ---
const clock = new THREE.Clock();

function animate() {
    requestAnimationFrame(animate);

    const dt = Math.min(clock.getDelta(), 0.1);
    const time = performance.now() * 0.001;

    // 鼠标平滑跟随
    mouse.x += (targetMouse.x - mouse.x) * 0.05;
    mouse.y += (targetMouse.y - mouse.y) * 0.05;

    // 角色组旋转：鼠标 + 滚动
    const targetRotY = mouse.x * 0.5 + scrollProgress * 1.2;
    const targetRotX = mouse.y * 0.25;
    characterGroup.rotation.y += (targetRotY - characterGroup.rotation.y) * 0.04;
    characterGroup.rotation.x += (targetRotX - characterGroup.rotation.x) * 0.04;

    // 浮动环动画
    ornaments.forEach((o) => {
        o.mesh.rotation.z += dt * o.speed;
        o.mesh.rotation.x = o.baseRotX + Math.sin(time * 0.8 + o.offset) * 0.2;
    });

    // 粒子动画
    particleData.forEach((p) => {
        p.mesh.position.x = p.baseX + Math.sin(time * p.speed + p.phase) * p.amplitude;
        p.mesh.position.y = p.baseY + Math.cos(time * p.speed * 0.7 + p.phase) * p.amplitude;
        p.mesh.position.z = p.baseZ + Math.sin(time * p.speed * 0.5 + p.phase + 1) * p.amplitude * 0.5;
    });

    // 背景渐变
    bgMat.uniforms.uTime.value = time;

    // 相机微动
    camera.position.x += (mouse.x * 0.3 - camera.position.x + 4.5) * 0.02;
    camera.position.y += (-mouse.y * 0.2 - camera.position.y + scrollProgress * 0.3) * 0.02;
    camera.lookAt(4.0, -0.2, 0);

    // 滚动视差
    updateParallax();

    // 渲染
    renderer.render(scene, camera);
}

// --- 响应式 ---
function handleResize() {
    const w = hero.offsetWidth;
    const h = hero.offsetHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    // 小屏幕时缩小并居中
    const isMobile = w < 768;
    characterGroup.position.set(isMobile ? 0.5 : 4.0, isMobile ? 0 : -0.2, isMobile ? 0 : -0.5);
    characterGroup.scale.setScalar(isMobile ? 0.65 : 1);
}
window.addEventListener('resize', handleResize);
handleResize();

// 启动
animate();

// 滚动提示隐藏
window.addEventListener('scroll', () => {
    const hint = document.querySelector('.scroll-hint');
    if (hint && window.scrollY > 80) {
        hint.style.opacity = '0';
    } else if (hint) {
        hint.style.opacity = '1';
    }
});
