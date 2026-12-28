export const THEMES = {
  cyberpunk: {
    bg: '#040610',
    fog: '#060a1a',
    gridPrimary: '#00f0ff',
    gridSecondary: '#161b36',
    ambient: '#3b4d8a',
    keyLight: '#00f0ff',
    rimLight: '#ff2a85',
    accent: '#00f0ff',
    accentAlt: '#ff2a85'
  },
  studio: {
    bg: '#0d1118',
    fog: '#111622',
    gridPrimary: '#60a5fa',
    gridSecondary: '#1f2937',
    ambient: '#94a3b8',
    keyLight: '#ffffff',
    rimLight: '#38bdf8',
    accent: '#60a5fa',
    accentAlt: '#34d399'
  },
  noir: {
    bg: '#060608',
    fog: '#0b0b0e',
    gridPrimary: '#e5e7eb',
    gridSecondary: '#1f2024',
    ambient: '#52525b',
    keyLight: '#f4f4f5',
    rimLight: '#f59e0b',
    accent: '#f4f4f5',
    accentAlt: '#f59e0b'
  },
  matrix: {
    bg: '#020804',
    fog: '#041207',
    gridPrimary: '#00ff66',
    gridSecondary: '#0a2914',
    ambient: '#166534',
    keyLight: '#22c55e',
    rimLight: '#4ade80',
    accent: '#00ff66',
    accentAlt: '#86efac'
  },
  sunset: {
    bg: '#100612',
    fog: '#1b0b20',
    gridPrimary: '#fb923c',
    gridSecondary: '#3b1c40',
    ambient: '#9d4edd',
    keyLight: '#ff9e00',
    rimLight: '#ff006e',
    accent: '#fb923c',
    accentAlt: '#f472b6'
  }
};

export function resolveTheme(name) {
  return THEMES[name] || THEMES.cyberpunk;
}

/**
 * Generates a studio-grade Three.js WebGL 3D Cinema HTML file with:
 * - EffectComposer + UnrealBloomPass (authentic neon halation)
 * - Procedural glowing skyscraper window-grid CanvasTexture
 * - Floating ambient particle field + volumetric glow halo
 * - Native GLTFLoader (.glb) + graceful architectural fallback
 * - Deterministic `window.__renderFrame(timeSec)` capture hook
 */
export function buildCinemaHtml(scene) {
  const safeJson = JSON.stringify(scene).replace(/<\/script>/gi, '<\\/script>');
  const theme = resolveTheme(scene.theme);

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${escapeHtml(scene.title || 'HyperForge 3D Studio')}</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 100%; height: 100%; overflow: hidden; background: ${theme.bg}; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color: #e2e8f0; }
    #viewport { width: 100%; height: 100%; display: block; }
    .hud-top {
      position: fixed; top: 16px; left: 16px; right: 16px;
      display: flex; justify-content: space-between; align-items: flex-start;
      pointer-events: none; z-index: 10;
    }
    .badge {
      background: rgba(4, 6, 16, 0.74); border: 1px solid ${theme.accent}55;
      backdrop-filter: blur(10px); padding: 10px 16px; border-radius: 10px;
      box-shadow: 0 10px 35px rgba(0, 0, 0, 0.55);
    }
    .badge h1 { font-size: 13px; letter-spacing: 0.1em; color: ${theme.accent}; text-transform: uppercase; }
    .badge p { font-size: 12px; color: #cbd5e1; margin-top: 4px; max-width: 520px; }
    .hud-bottom {
      position: fixed; bottom: 16px; left: 16px; right: 16px;
      display: flex; align-items: center; gap: 12px;
      background: rgba(4, 6, 16, 0.8); border: 1px solid ${theme.accent}44;
      backdrop-filter: blur(10px); padding: 10px 14px; border-radius: 10px; z-index: 10;
    }
    .hud-bottom button {
      background: ${theme.accent}22; color: ${theme.accent}; border: 1px solid ${theme.accent}66;
      padding: 6px 12px; border-radius: 6px; cursor: pointer; font-family: inherit; font-size: 12px;
    }
    .hud-bottom input[type="range"] { flex: 1; accent-color: ${theme.accent}; }
    .caption {
      position: fixed; bottom: 72px; left: 50%; transform: translateX(-50%);
      background: rgba(4, 6, 16, 0.86); border: 1px solid ${theme.accentAlt}88;
      padding: 8px 20px; border-radius: 999px; font-size: 13px; color: #f8fafc;
      z-index: 10; pointer-events: none; white-space: nowrap;
      box-shadow: 0 0 24px ${theme.accentAlt}33;
    }
  </style>
  <script type="importmap">
  {
    "imports": {
      "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
      "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
    }
  }
  </script>
</head>
<body>
  <canvas id="viewport"></canvas>
  <div class="hud-top">
    <div class="badge">
      <h1>HYPERFORGE 3D STUDIO // ${escapeHtml(scene.mode.toUpperCase())}</h1>
      <p>${escapeHtml(scene.title)} — ${escapeHtml(scene.subtitle || '')}</p>
    </div>
    <div class="badge" id="telemetry">
      <h1>UNREALBLOOM + PBR</h1>
      <p id="stats-line">Entities: ${scene.entities.length} | Links: ${(scene.links || []).length} | Duration: ${scene.durationSec}s</p>
    </div>
  </div>
  <div class="caption" id="caption-box">Initializing HyperForge 3D Studio...</div>
  <div class="hud-bottom">
    <button id="toggle-play">Pause</button>
    <button id="toggle-cam">Auto Cam: ON</button>
    <input id="scrubber" type="range" min="0" max="${scene.durationSec}" step="0.01" value="0" />
    <span id="time-label">0.00s / ${scene.durationSec.toFixed(2)}s</span>
  </div>

  <script id="scene-data" type="application/json">${safeJson}</script>
  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
    import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
    import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
    import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
    import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

    const SCENE_DATA = JSON.parse(document.getElementById('scene-data').textContent);
    const THEME = ${JSON.stringify(theme)};

    const canvas = document.getElementById('viewport');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(THEME.bg);
    scene.fog = new THREE.FogExp2(THEME.fog, 0.015);

    const camera = new THREE.PerspectiveCamera(48, window.innerWidth / window.innerHeight, 0.1, 450);
    camera.position.set(24, 16, 26);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;

    // UnrealBloom Post-Processing Pipeline
    const composer = new EffectComposer(renderer);
    composer.addPass(new RenderPass(scene, camera));
    const bloomPass = new UnrealBloomPass(
      new THREE.Vector2(window.innerWidth, window.innerHeight),
      0.95, // strength
      0.55, // radius
      0.22  // threshold
    );
    composer.addPass(bloomPass);

    // 3-Point Cinema Lighting
    scene.add(new THREE.AmbientLight(THEME.ambient, 0.9));
    const keyLight = new THREE.DirectionalLight(THEME.keyLight, 2.4);
    keyLight.position.set(24, 38, 22);
    scene.add(keyLight);

    const rimLight = new THREE.PointLight(THEME.rimLight, 120, 140);
    rimLight.position.set(-24, 20, -20);
    scene.add(rimLight);

    // Procedural Skyscraper Illuminated Window Texture Generator
    const texCache = new Map();
    function getWindowTexture(hexColor) {
      if (texCache.has(hexColor)) return texCache.get(hexColor);
      const c = document.createElement('canvas');
      c.width = 256;
      c.height = 512;
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#070a14';
      ctx.fillRect(0, 0, 256, 512);
      for (let y = 12; y < 500; y += 22) {
        for (let x = 12; x < 244; x += 28) {
          const lit = ((x * 13 + y * 7) % 11) > 3;
          ctx.fillStyle = lit ? hexColor : '#0f172a';
          ctx.globalAlpha = lit ? (0.45 + ((x + y) % 5) * 0.11) : 0.4;
          ctx.fillRect(x, y, 18, 10);
        }
      }
      ctx.globalAlpha = 1;
      const tex = new THREE.CanvasTexture(c);
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      texCache.set(hexColor, tex);
      return tex;
    }

    // Reflective Cyber Ground + Neon Grid
    const grid = new THREE.GridHelper(140, 70, THEME.gridPrimary, THEME.gridSecondary);
    grid.position.y = 0.02;
    scene.add(grid);

    const groundPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(180, 180),
      new THREE.MeshStandardMaterial({ color: THEME.bg, roughness: 0.18, metalness: 0.85 })
    );
    groundPlane.rotation.x = -Math.PI / 2;
    scene.add(groundPlane);

    // Ambient Floating Cyberpunk Particle Field
    const pCount = 900;
    const pPos = new Float32Array(pCount * 3);
    for (let i = 0; i < pCount; i++) {
      pPos[i * 3] = (Math.random() - 0.5) * 90;
      pPos[i * 3 + 1] = Math.random() * 28 + 0.5;
      pPos[i * 3 + 2] = (Math.random() - 0.5) * 90;
    }
    const pGeom = new THREE.BufferGeometry();
    pGeom.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
    const particles = new THREE.Points(
      pGeom,
      new THREE.PointsMaterial({ color: THEME.accent, size: 0.14, transparent: true, opacity: 0.65 })
    );
    scene.add(particles);

    const gltfLoader = new GLTFLoader();
    const entityMeshes = new Map();

    function createGeometry(shape, size) {
      const [w, h, d] = size || [1.2, 2.0, 1.2];
      switch (shape) {
        case 'cylinder': return new THREE.CylinderGeometry(w * 0.5, w * 0.5, h, 24);
        case 'sphere': return new THREE.SphereGeometry(w * 0.55, 24, 24);
        case 'cone': return new THREE.ConeGeometry(w * 0.55, h, 6);
        case 'torus': return new THREE.TorusGeometry(w * 0.6, Math.max(0.14, h * 0.12), 14, 32);
        case 'octahedron': return new THREE.OctahedronGeometry(w * 0.65);
        default: return new THREE.BoxGeometry(w, h, d);
      }
    }

    for (const ent of SCENE_DATA.entities) {
      const group = new THREE.Group();
      const [px, py, pz] = ent.position || [0, 0, 0];
      group.position.set(px, py, pz);
      const col = ent.color || THEME.accent;
      const [w, h, d] = ent.size || [1.3, 2.5, 1.3];

      if (ent.glbUrl) {
        gltfLoader.load(ent.glbUrl, (gltf) => {
          const model = gltf.scene;
          model.scale.setScalar(ent.scale || 1);
          group.add(model);
        }, undefined, () => {
          const fb = new THREE.Mesh(
            createGeometry(ent.shape || 'box', ent.size),
            new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 0.5 })
          );
          group.add(fb);
        });
      } else {
        const isTower = (ent.shape || 'box') === 'box';
        const mat = new THREE.MeshStandardMaterial({
          color: '#0c1222',
          emissive: new THREE.Color(col),
          emissiveMap: isTower ? getWindowTexture(col) : null,
          emissiveIntensity: isTower ? 1.55 : (ent.emissiveIntensity ?? 1.25),
          roughness: 0.22,
          metalness: 0.85
        });
        const mesh = new THREE.Mesh(createGeometry(ent.shape || 'box', ent.size), mat);
        if (ent.grounded !== false) mesh.position.y = h / 2;
        group.add(mesh);

        // Glowing neon rooftop crown + spire for skyscrapers
        if (isTower) {
          const crown = new THREE.Mesh(
            new THREE.BoxGeometry(w * 0.94, 0.12, d * 0.94),
            new THREE.MeshBasicMaterial({ color: col })
          );
          crown.position.y = h + 0.08;
          group.add(crown);
        }
      }

      scene.add(group);
      entityMeshes.set(ent.id, { group, spec: ent });
    }

    // Glowing 3D Bezier Data Tubes + Pulses
    const linkPulses = [];
    for (const link of (SCENE_DATA.links || [])) {
      const from = entityMeshes.get(link.from);
      const to = entityMeshes.get(link.to);
      if (!from || !to) continue;
      const p0 = from.group.position.clone().add(new THREE.Vector3(0, 1.8, 0));
      const p2 = to.group.position.clone().add(new THREE.Vector3(0, 1.8, 0));
      const mid = p0.clone().add(p2).multiplyScalar(0.5);
      mid.y += Math.max(3.0, p0.distanceTo(p2) * 0.32);

      const curve = new THREE.QuadraticBezierCurve3(p0, mid, p2);
      const tube = new THREE.Mesh(
        new THREE.TubeGeometry(curve, 28, 0.045, 6, false),
        new THREE.MeshBasicMaterial({ color: link.color || THEME.accent, transparent: true, opacity: 0.55 })
      );
      scene.add(tube);

      const pulse = new THREE.Mesh(
        new THREE.SphereGeometry(0.24, 12, 12),
        new THREE.MeshBasicMaterial({ color: link.color || THEME.accentAlt })
      );
      scene.add(pulse);
      linkPulses.push({ curve, pulse, startTime: link.startTime ?? 0, speed: link.speed ?? 0.45 });
    }

    const camWaypoints = (SCENE_DATA.cameraPath && SCENE_DATA.cameraPath.length >= 2)
      ? SCENE_DATA.cameraPath.map((p) => new THREE.Vector3(p[0], p[1], p[2]))
      : [
          new THREE.Vector3(24, 16, 24),
          new THREE.Vector3(0, 12, 28),
          new THREE.Vector3(-24, 18, 12),
          new THREE.Vector3(-12, 14, -24),
          new THREE.Vector3(24, 16, 24)
        ];
    const camCurve = new THREE.CatmullRomCurve3(camWaypoints, true);
    const lookTarget = new THREE.Vector3(...(SCENE_DATA.lookAt || [0, 3, 0]));

    const captionEl = document.getElementById('caption-box');
    const scrubber = document.getElementById('scrubber');
    const timeLabel = document.getElementById('time-label');
    const togglePlayBtn = document.getElementById('toggle-play');
    const toggleCamBtn = document.getElementById('toggle-cam');

    let playing = true;
    let autoCam = true;
    let simTime = 0;

    function lerp(a, b, t) { return a + (b - a) * t; }

    function evaluateAt(t) {
      const dur = SCENE_DATA.durationSec || 12;
      const norm = ((t % dur) + dur) % dur;
      const u = norm / dur;

      particles.rotation.y = norm * 0.06;

      for (const { group, spec } of entityMeshes.values()) {
        const appearAt = spec.appearAt ?? 0;
        const growProgress = Math.max(0.001, Math.min(1, (norm - appearAt) / 0.8));
        const eased = 1 - Math.pow(1 - growProgress, 3);
        group.scale.y = eased;

        if (spec.keyframes && spec.keyframes.length >= 2) {
          let k0 = spec.keyframes[0];
          let k1 = spec.keyframes[spec.keyframes.length - 1];
          for (let i = 0; i < spec.keyframes.length - 1; i++) {
            if (norm >= spec.keyframes[i].t && norm <= spec.keyframes[i + 1].t) {
              k0 = spec.keyframes[i];
              k1 = spec.keyframes[i + 1];
              break;
            }
          }
          const span = Math.max(0.001, k1.t - k0.t);
          const alpha = Math.max(0, Math.min(1, (norm - k0.t) / span));
          group.position.set(
            lerp(k0.pos[0], k1.pos[0], alpha),
            lerp(k0.pos[1], k1.pos[1], alpha),
            lerp(k0.pos[2], k1.pos[2], alpha)
          );
        }

        if (spec.spinSpeed) group.rotation.y = norm * spec.spinSpeed;
      }

      for (const item of linkPulses) {
        const p = ((norm - item.startTime) * item.speed) % 1;
        const clamped = p < 0 ? p + 1 : p;
        item.pulse.position.copy(item.curve.getPoint(clamped));
      }

      const beats = SCENE_DATA.captions || [];
      let activeCaption = SCENE_DATA.subtitle || SCENE_DATA.title;
      for (const beat of beats) {
        if (norm >= beat.t) activeCaption = beat.text;
      }
      captionEl.textContent = activeCaption;

      if (autoCam) {
        camera.position.copy(camCurve.getPointAt(u));
        camera.lookAt(lookTarget);
      } else {
        controls.update();
      }

      scrubber.value = norm.toFixed(2);
      timeLabel.textContent = norm.toFixed(2) + 's / ' + dur.toFixed(2) + 's';
      composer.render();
    }

    window.__renderFrame = (timeSec) => {
      playing = false;
      autoCam = true;
      evaluateAt(timeSec);
    };

    togglePlayBtn.addEventListener('click', () => {
      playing = !playing;
      togglePlayBtn.textContent = playing ? 'Pause' : 'Play';
    });
    toggleCamBtn.addEventListener('click', () => {
      autoCam = !autoCam;
      toggleCamBtn.textContent = 'Auto Cam: ' + (autoCam ? 'ON' : 'OFF');
    });
    scrubber.addEventListener('input', (e) => {
      simTime = Number(e.target.value);
      evaluateAt(simTime);
    });

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
      composer.setSize(window.innerWidth, window.innerHeight);
    });

    let last = performance.now();
    function tick(now) {
      const dt = (now - last) / 1000;
      last = now;
      if (playing) simTime += dt;
      evaluateAt(simTime);
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  </script>
</body>
</html>`;
}

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
