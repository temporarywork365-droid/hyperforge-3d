export const THEMES = {
  cyberpunk: {
    bg: '#050814',
    fog: '#070b1e',
    gridPrimary: '#00f0ff',
    gridSecondary: '#1b1f3b',
    ambient: '#3b4d8a',
    keyLight: '#00f0ff',
    rimLight: '#ff2a85',
    accent: '#00f0ff',
    accentAlt: '#ff2a85'
  },
  studio: {
    bg: '#10141c',
    fog: '#141923',
    gridPrimary: '#60a5fa',
    gridSecondary: '#1f2937',
    ambient: '#94a3b8',
    keyLight: '#ffffff',
    rimLight: '#38bdf8',
    accent: '#60a5fa',
    accentAlt: '#34d399'
  },
  noir: {
    bg: '#08080a',
    fog: '#0d0d10',
    gridPrimary: '#e5e7eb',
    gridSecondary: '#1f2024',
    ambient: '#52525b',
    keyLight: '#f4f4f5',
    rimLight: '#a1a1aa',
    accent: '#f4f4f5',
    accentAlt: '#f59e0b'
  },
  matrix: {
    bg: '#020a04',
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
    bg: '#120814',
    fog: '#1e0e22',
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
 * Generates a self-contained, deterministic Three.js WebGL 3D Cinema HTML file
 * with GLTF (.glb) asset support, cinematic spline camera, HUD telemetry,
 * and `window.__renderFrame(timeSec)` for headless frame-accurate capture.
 */
export function buildCinemaHtml(scene) {
  const safeJson = JSON.stringify(scene).replace(/<\/script>/gi, '<\\/script>');
  const theme = resolveTheme(scene.theme);

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${escapeHtml(scene.title || 'HyperForge 3D Cinema')}</title>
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
      background: rgba(5, 8, 20, 0.72); border: 1px solid ${theme.accent}55;
      backdrop-filter: blur(8px); padding: 10px 14px; border-radius: 10px;
      box-shadow: 0 8px 30px rgba(0, 0, 0, 0.45);
    }
    .badge h1 { font-size: 14px; letter-spacing: 0.08em; color: ${theme.accent}; text-transform: uppercase; }
    .badge p { font-size: 12px; color: #cbd5e1; margin-top: 4px; max-width: 480px; }
    .hud-bottom {
      position: fixed; bottom: 16px; left: 16px; right: 16px;
      display: flex; align-items: center; gap: 12px;
      background: rgba(5, 8, 20, 0.78); border: 1px solid ${theme.accent}44;
      backdrop-filter: blur(8px); padding: 10px 14px; border-radius: 10px; z-index: 10;
    }
    .hud-bottom button {
      background: ${theme.accent}22; color: ${theme.accent}; border: 1px solid ${theme.accent}66;
      padding: 6px 12px; border-radius: 6px; cursor: pointer; font-family: inherit; font-size: 12px;
    }
    .hud-bottom input[type="range"] { flex: 1; accent-color: ${theme.accent}; }
    .caption {
      position: fixed; bottom: 72px; left: 50%; transform: translateX(-50%);
      background: rgba(5, 8, 20, 0.85); border: 1px solid ${theme.accentAlt}77;
      padding: 8px 18px; border-radius: 999px; font-size: 13px; color: #f8fafc;
      z-index: 10; pointer-events: none; white-space: nowrap;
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
      <h1>HYPERFORGE 3D // ${escapeHtml(scene.mode.toUpperCase())}</h1>
      <p>${escapeHtml(scene.title)} — ${escapeHtml(scene.subtitle || '')}</p>
    </div>
    <div class="badge" id="telemetry">
      <h1>TELEMETRY</h1>
      <p id="stats-line">Entities: ${scene.entities.length} | Links: ${(scene.links || []).length} | Duration: ${scene.durationSec}s</p>
    </div>
  </div>
  <div class="caption" id="caption-box">Initializing 3D engine...</div>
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

    const SCENE_DATA = JSON.parse(document.getElementById('scene-data').textContent);
    const THEME = ${JSON.stringify(theme)};

    const canvas = document.getElementById('viewport');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(THEME.bg);
    scene.fog = new THREE.FogExp2(THEME.fog, 0.014);

    const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.1, 400);
    camera.position.set(22, 16, 26);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;

    // Lighting rig
    scene.add(new THREE.AmbientLight(THEME.ambient, 1.1));
    const keyLight = new THREE.DirectionalLight(THEME.keyLight, 2.2);
    keyLight.position.set(20, 35, 20);
    scene.add(keyLight);

    const rimLight = new THREE.PointLight(THEME.rimLight, 80, 120);
    rimLight.position.set(-22, 18, -18);
    scene.add(rimLight);

    // Infinite neon grid floor
    const grid = new THREE.GridHelper(120, 60, THEME.gridPrimary, THEME.gridSecondary);
    grid.position.y = 0;
    scene.add(grid);

    const groundPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(140, 140),
      new THREE.MeshStandardMaterial({ color: THEME.bg, roughness: 0.85, metalness: 0.2 })
    );
    groundPlane.rotation.x = -Math.PI / 2;
    groundPlane.position.y = -0.02;
    scene.add(groundPlane);

    // Entity registry
    const gltfLoader = new GLTFLoader();
    const entityMeshes = new Map();

    function createGeometry(shape, size) {
      const [w, h, d] = size || [1.2, 2.0, 1.2];
      switch (shape) {
        case 'cylinder': return new THREE.CylinderGeometry(w * 0.5, w * 0.5, h, 20);
        case 'sphere': return new THREE.SphereGeometry(w * 0.55, 24, 24);
        case 'cone': return new THREE.ConeGeometry(w * 0.6, h, 16);
        case 'torus': return new THREE.TorusGeometry(w * 0.6, Math.max(0.15, h * 0.15), 14, 32);
        case 'octahedron': return new THREE.OctahedronGeometry(w * 0.65);
        default: return new THREE.BoxGeometry(w, h, d);
      }
    }

    for (const ent of SCENE_DATA.entities) {
      const group = new THREE.Group();
      const [px, py, pz] = ent.position || [0, 0, 0];
      group.position.set(px, py, pz);

      if (ent.glbUrl) {
        gltfLoader.load(ent.glbUrl, (gltf) => {
          const model = gltf.scene;
          const s = ent.scale || 1;
          model.scale.setScalar(s);
          group.add(model);
        }, undefined, () => {
          // Graceful procedural fallback if offline or model unavailable
          const fallback = new THREE.Mesh(
            createGeometry(ent.shape || 'box', ent.size),
            new THREE.MeshStandardMaterial({ color: ent.color || THEME.accent, emissive: ent.color || THEME.accent, emissiveIntensity: 0.35 })
          );
          group.add(fallback);
        });
      } else {
        const geom = createGeometry(ent.shape || 'box', ent.size);
        const mat = new THREE.MeshStandardMaterial({
          color: ent.color || THEME.accent,
          emissive: ent.emissive || ent.color || THEME.accent,
          emissiveIntensity: ent.emissiveIntensity ?? 0.32,
          roughness: 0.35,
          metalness: 0.65
        });
        const mesh = new THREE.Mesh(geom, mat);
        const h = (ent.size && ent.size[1]) || 1;
        if (ent.grounded !== false) {
          mesh.position.y = h / 2;
        }
        group.add(mesh);
      }

      scene.add(group);
      entityMeshes.set(ent.id, { group, spec: ent });
    }

    // Animated neon links / data arcs
    const linkPulses = [];
    for (const link of (SCENE_DATA.links || [])) {
      const from = entityMeshes.get(link.from);
      const to = entityMeshes.get(link.to);
      if (!from || !to) continue;
      const p0 = from.group.position.clone().add(new THREE.Vector3(0, 1.5, 0));
      const p2 = to.group.position.clone().add(new THREE.Vector3(0, 1.5, 0));
      const mid = p0.clone().add(p2).multiplyScalar(0.5);
      mid.y += Math.max(2.5, p0.distanceTo(p2) * 0.3);

      const curve = new THREE.QuadraticBezierCurve3(p0, mid, p2);
      const lineGeom = new THREE.BufferGeometry().setFromPoints(curve.getPoints(24));
      const lineMat = new THREE.LineBasicMaterial({ color: link.color || THEME.accent, transparent: true, opacity: 0.45 });
      scene.add(new THREE.Line(lineGeom, lineMat));

      const pulse = new THREE.Mesh(
        new THREE.SphereGeometry(0.22, 12, 12),
        new THREE.MeshBasicMaterial({ color: link.color || THEME.accentAlt })
      );
      scene.add(pulse);
      linkPulses.push({ curve, pulse, startTime: link.startTime ?? 0, speed: link.speed ?? 0.45 });
    }

    // Camera spline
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
    const lookTarget = new THREE.Vector3(...(SCENE_DATA.lookAt || [0, 2, 0]));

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

      // Animate entities (rise-in + keyframes + idle hover)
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

        if (spec.spinSpeed) {
          group.rotation.y = norm * spec.spinSpeed;
        }
      }

      // Animate data pulses
      for (const item of linkPulses) {
        const p = ((norm - item.startTime) * item.speed) % 1;
        const clamped = p < 0 ? p + 1 : p;
        item.pulse.position.copy(item.curve.getPoint(clamped));
      }

      // Update caption
      const beats = SCENE_DATA.captions || [];
      let activeCaption = SCENE_DATA.subtitle || SCENE_DATA.title;
      for (const beat of beats) {
        if (norm >= beat.t) activeCaption = beat.text;
      }
      captionEl.textContent = activeCaption;

      // Camera movement
      if (autoCam) {
        const camPos = camCurve.getPointAt(u);
        camera.position.copy(camPos);
        camera.lookAt(lookTarget);
      } else {
        controls.update();
      }

      scrubber.value = norm.toFixed(2);
      timeLabel.textContent = norm.toFixed(2) + 's / ' + dur.toFixed(2) + 's';
      renderer.render(scene, camera);
    }

    // Deterministic frame hook for Playwright / headless renderers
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
