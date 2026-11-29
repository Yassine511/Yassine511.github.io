/*
 * ModelViewer: an interactive 3D viewer for a board (or any GLB), mounted on every [data-model] element.
 *
 * Markup comes from model_viewer() in tools/build.py. The poster image shows first; the 3D scene
 * loads when the viewer is near the screen (or on idle for the hero), then fades in over the poster.
 * If WebGL is missing or the file fails, the poster stays and the status line says why.
 *
 * Build:  cd tools/js && npm install && npm run build   ->  assets/js/model-viewer.js
 */
// three.js arrives as a separate chunk, fetched only when a viewer is about to show.
let T;
const loadThree = () => import('./three-deps.js').then((m) => { T = m; return m; });

const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const coarse = matchMedia('(pointer: coarse)');

// Checked once per page, and the test context is released at once: browsers allow only a few live
// WebGL contexts, and the page can hold several viewers.
let webgl;
function hasWebGL() {
  if (webgl !== undefined) return webgl;
  try {
    const c = document.createElement('canvas');
    const gl = window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl'));
    webgl = !!gl;
    if (gl) { const lose = gl.getExtension('WEBGL_lose_context'); if (lose) lose.loseContext(); }
  } catch { webgl = false; }
  return webgl;
}

// Camera directions (from the board centre) for the preset views.
const VIEWS = {
  iso: [0.18, 0.78, 0.62],
  top: [0, 1, 0.0001],
  bottom: [0, -1, 0.0001],
};

class ModelViewer {
  constructor(root) {
    this.root = root;
    this.mode = root.dataset.mode || 'full';
    this.src = root.dataset.model;
    this.stage = root.querySelector('.mv__stage');
    this.status = root.querySelector('.mv__status');
    this.pinsEl = root.querySelector('.mv__pins');
    this.select = root.querySelector('.mv__select');
    this.detail = root.querySelector('.mv__detail');
    const data = root.querySelector('script.mv__data');
    this.hotspots = data ? JSON.parse(data.textContent) : [];
    this.surface = Number(root.dataset.surface || 0.0016); // board top, metres, model space
    this.loaded = false;
    this.visible = false;
    this.running = false;
    this.paused = reduce.matches;
    this.motionUntil = 0;
    this.parallax = { x: 0, y: 0, tx: 0, ty: 0 };
    this.anim = null;
    this.bindButtons();
    this.syncPause();
    this.schedule();
  }

  // ---------------------------------------------------------------- loading
  schedule() {
    if (!hasWebGL()) { this.fail('3D view needs WebGL, so a still render is shown.'); return; }
    const saveData = navigator.connection && navigator.connection.saveData;
    const loadBtn = this.root.querySelector('[data-mv="load"]');
    if (saveData && loadBtn) { loadBtn.hidden = false; this.setStatus('3D model paused to save data.'); return; }
    if (this.mode === 'poster') { this.visible = true; this.paused = true; this.load(); return; }
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) {
        this.visible = e.isIntersecting;
        if (e.isIntersecting && !this.loaded && !this.loading) {
          if (this.mode === 'hero') this.loadOnIntent();
          else this.load();
        }
        if (this.loaded) this.kick();
      }
    }, { rootMargin: '240px 0px' });
    io.observe(this.root);
    document.addEventListener('visibilitychange', () => this.kick());
  }

  // The hero keeps its poster (the LCP image) until the reader shows intent: a pointer move, a touch,
  // a key or a scroll. Booting WebGL during page load would block the main thread on slow phones.
  loadOnIntent() {
    if (this.intentArmed) return;
    this.intentArmed = true;
    const events = ['pointermove', 'pointerdown', 'keydown', 'scroll', 'touchstart', 'wheel'];
    const go = () => {
      events.forEach((ev) => removeEventListener(ev, go, true));
      clearTimeout(timer);
      if (!this.loaded && !this.loading) this.load();
    };
    events.forEach((ev) => addEventListener(ev, go, { capture: true, passive: true, once: true }));
    const timer = setTimeout(() => ('requestIdleCallback' in window ? requestIdleCallback(go, { timeout: 2000 }) : go()), 9000);
  }

  async load() {
    this.loading = true;
    this.root.dataset.state = 'loading';
    this.setStatus('Loading the 3D model…');
    try {
      const { WebGLRenderer, Scene, PerspectiveCamera, PMREMGenerator, DirectionalLight, Box3, Vector3, Group,
        NeutralToneMapping, SRGBColorSpace, MathUtils, GLTFLoader, OrbitControls, RoomEnvironment, MeshoptDecoder } = await loadThree();
      const renderer = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power', preserveDrawingBuffer: this.mode === 'poster' });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.outputColorSpace = SRGBColorSpace;
      renderer.toneMapping = NeutralToneMapping;
      renderer.toneMappingExposure = 1.0;
      // A GPU that rejects a shader leaves an empty canvas: fall back to the poster instead.
      renderer.debug.onShaderError = () => { this.shaderFailed = true; };
      renderer.domElement.className = 'mv__canvas';
      renderer.domElement.setAttribute('aria-hidden', 'true');
      this.renderer = renderer;

      const scene = new Scene();
      const pmrem = new PMREMGenerator(renderer);
      const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
      scene.environment = envRT.texture;
      scene.environmentIntensity = 0.9;
      pmrem.dispose();
      this.envRT = envRT;
      const key = new DirectionalLight(0xffffff, 1.4);
      key.position.set(0.6, 1.2, 0.8);
      scene.add(key);
      const rim = new DirectionalLight(0xffd9a8, 0.6);
      rim.position.set(-1, 0.4, -0.8);
      scene.add(rim);
      this.scene = scene;

      const loader = new GLTFLoader();
      loader.setMeshoptDecoder(MeshoptDecoder);
      const gltf = await loader.loadAsync(this.src);
      const model = gltf.scene;
      const box = new Box3().setFromObject(model);
      const size = box.getSize(new Vector3());
      const center = box.getCenter(new Vector3());
      model.position.sub(center);
      this.pivot = new Group();
      this.pivot.add(model);
      scene.add(this.pivot);
      this.model = model;
      this.radius = size.length() / 2;

      const camera = new PerspectiveCamera(32, 1, this.radius / 50, this.radius * 40);
      this.camera = camera;
      this.fitDistance = this.radius / Math.sin(MathUtils.degToRad(camera.fov / 2)) * (Number(this.root.dataset.fit) || (this.mode === 'hero' ? 0.68 : 0.78));

      const controls = new OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.dampingFactor = 0.08;
      controls.rotateSpeed = 0.8;
      controls.minDistance = this.fitDistance * 0.35;
      controls.maxDistance = this.fitDistance * 2.2;
      controls.autoRotateSpeed = 0.6;
      controls.enablePan = this.mode !== 'hero';
      // Wheel zoom only after the reader engages with the viewer (click or keyboard focus), so scrolling
      // the page past it never gets trapped. Pinch, the +/- keys and the buttons always work.
      controls.enableZoom = false;
      if (this.mode !== 'hero') {
        const on = () => { controls.enableZoom = true; };
        const off = () => { controls.enableZoom = false; };
        this.stage.addEventListener('pointerdown', on);
        this.stage.addEventListener('focus', on);
        this.stage.addEventListener('pointerleave', off);
        this.stage.addEventListener('blur', off);
      }
      controls.screenSpacePanning = true;
      if (this.mode === 'hero' && coarse.matches) controls.enabled = false;
      controls.addEventListener('start', () => { this.userActed(); });
      controls.addEventListener('change', () => { this.motionUntil = performance.now() + 400; this.kick(); });
      this.controls = controls;

      this.setView('iso', true);
      this.stage.prepend(renderer.domElement);
      this.buildPins();
      this.resize();
      new ResizeObserver(() => this.resize()).observe(this.stage);
      this.stage.addEventListener('dblclick', () => this.setView('iso'));
      this.stage.addEventListener('keydown', (e) => this.onKey(e));
      if (this.mode === 'hero') this.bindParallax();
      // Free the GPU only when the page is really unloaded. A page that goes into the back/forward cache
      // (e.persisted) comes back as it was, so its viewer must still be intact.
      window.addEventListener('pagehide', (e) => { if (!e.persisted) this.dispose(); });

      this.loaded = true;
      this.loading = false;
      this.renderer.render(scene, camera);
      if (this.shaderFailed) throw new Error('shader rejected by this GPU');
      this.root.dataset.state = 'live';
      this.setStatus('');
      this.syncPause();
      this.kick();
      if (this.mode === 'poster') requestAnimationFrame(() => { this.frame(); document.title = 'poster-ready'; });
    } catch (err) {
      console.warn('[model-viewer]', err);
      this.fail('The 3D model could not load, so a still render is shown.');
    }
  }

  fail(msg) {
    this.root.dataset.state = 'fallback';
    this.loading = false;
    this.setStatus(msg);
    this.root.querySelectorAll('.mv__bar [data-mv]').forEach((b) => { if (b.dataset.mv !== 'load') b.disabled = true; });
  }

  setStatus(text) { if (this.status) this.status.textContent = text; }

  // ---------------------------------------------------------------- render loop (runs only while needed)
  needsFrames() {
    if (!this.loaded || !this.visible || document.hidden) return false;
    return !this.paused || this.anim || performance.now() < this.motionUntil || this.parallaxMoving();
  }

  kick() {
    if (this.running || !this.needsFrames()) return;
    this.running = true;
    const tick = () => {
      if (!this.needsFrames()) { this.running = false; this.frame(); return; }
      this.frame();
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  frame() {
    if (!this.loaded) return;
    const now = performance.now();
    if (this.anim) {
      const t = Math.min(1, (now - this.anim.t0) / this.anim.dur);
      const k = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      this.camera.position.lerpVectors(this.anim.from, this.anim.to, k);
      this.controls.target.lerpVectors(this.anim.tFrom, this.anim.tTo, k);
      if (t >= 1) this.anim = null;
    }
    this.controls.autoRotate = !this.paused && !this.anim;
    this.controls.update();
    if (this.mode === 'hero') {
      const p = this.parallax;
      p.x += (p.tx - p.x) * 0.06;
      p.y += (p.ty - p.y) * 0.06;
      this.pivot.rotation.set(p.y * 0.12, p.x * 0.22, 0);
    }
    this.renderer.render(this.scene, this.camera);
    this.placePins();
  }

  resize() {
    if (!this.renderer) return;
    const w = this.stage.clientWidth, h = this.stage.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    // Keep the whole board in frame on narrow (portrait) stages.
    this.camera.zoom = Math.min(1, (w / h) / 1.15);
    this.camera.updateProjectionMatrix();
    this.frame();
  }

  // ---------------------------------------------------------------- views and input
  setView(name, instant = false) {
    const dir = new T.Vector3(...VIEWS[name]).normalize();
    const to = dir.multiplyScalar(this.fitDistance);
    const tTo = new T.Vector3(0, 0, 0);
    if (instant || reduce.matches) {
      this.camera.position.copy(to);
      this.controls.target.copy(tTo);
      this.controls.update();
      this.frame();
      return;
    }
    this.anim = { from: this.camera.position.clone(), to, tFrom: this.controls.target.clone(), tTo, t0: performance.now(), dur: 700 };
    this.kick();
  }

  userActed() {
    // Any drag, zoom or key stops the idle rotation for good: the reader is looking at something.
    if (!this.paused) { this.paused = true; this.syncPause(); }
    this.anim = null;
    this.motionUntil = performance.now() + 1200;
    this.kick();
  }

  onKey(e) {
    if (!this.loaded) return;
    const step = T.MathUtils.degToRad(12);
    const offset = this.camera.position.clone().sub(this.controls.target);
    const s = new T.Spherical().setFromVector3(offset);
    let handled = true;
    switch (e.key) {
      case 'ArrowLeft': s.theta -= step; break;
      case 'ArrowRight': s.theta += step; break;
      case 'ArrowUp': s.phi = Math.max(0.05, s.phi - step); break;
      case 'ArrowDown': s.phi = Math.min(Math.PI - 0.05, s.phi + step); break;
      case '+': case '=': s.radius = Math.max(this.controls.minDistance, s.radius * 0.85); break;
      case '-': case '_': s.radius = Math.min(this.controls.maxDistance, s.radius * 1.15); break;
      case '0': case 'Home': this.userActed(); this.setView('iso'); e.preventDefault(); return;
      default: handled = false;
    }
    if (!handled) return;
    e.preventDefault();
    this.userActed();
    offset.setFromSpherical(s);
    this.camera.position.copy(this.controls.target).add(offset);
    this.controls.update();
    this.motionUntil = performance.now() + 400;
    this.kick();
  }

  bindParallax() {
    const zone = this.root.closest('[data-parallax-zone]') || this.root;
    if (coarse.matches || reduce.matches) return;
    zone.addEventListener('pointermove', (e) => {
      const r = zone.getBoundingClientRect();
      this.parallax.tx = ((e.clientX - r.left) / r.width - 0.5) * 2;
      this.parallax.ty = ((e.clientY - r.top) / r.height - 0.5) * 2;
      this.kick();
    });
    zone.addEventListener('pointerleave', () => { this.parallax.tx = 0; this.parallax.ty = 0; this.kick(); });
  }

  parallaxMoving() {
    const p = this.parallax;
    return Math.abs(p.tx - p.x) > 0.002 || Math.abs(p.ty - p.y) > 0.002;
  }

  bindButtons() {
    this.root.querySelectorAll('[data-mv]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const act = btn.dataset.mv;
        if (act === 'load') { btn.hidden = true; this.visible = true; this.load(); return; }
        if (!this.loaded) return;
        if (act === 'pause') { this.paused = !this.paused; this.syncPause(); this.kick(); return; }
        if (act === 'wire') {
          const on = btn.getAttribute('aria-pressed') !== 'true';
          btn.setAttribute('aria-pressed', String(on));
          this.model.traverse((o) => { if (o.isMesh) [].concat(o.material).forEach((m) => { m.wireframe = on; }); });
          this.frame();
          return;
        }
        if (act === 'labels') {
          const on = btn.getAttribute('aria-pressed') !== 'true';
          btn.setAttribute('aria-pressed', String(on));
          this.root.classList.toggle('mv--nolabels', !on);
          return;
        }
        if (VIEWS[act]) {
          this.userActed();
          this.setView(act);
          this.root.querySelectorAll('[data-mv-view]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.mv === act)));
        }
      });
    });
    if (this.select) this.select.addEventListener('change', () => this.focusPart(Number(this.select.value)));
  }

  syncPause() {
    const btn = this.root.querySelector('[data-mv="pause"]');
    if (!btn) return;
    btn.setAttribute('aria-pressed', String(this.paused));
    btn.setAttribute('aria-label', this.paused ? 'Start the slow rotation' : 'Stop the slow rotation');
    const label = btn.querySelector('.mv__btn-text');
    if (label) label.textContent = this.paused ? 'Rotate' : 'Pause';
  }

  // ---------------------------------------------------------------- hotspots
  buildPins() {
    if (!this.pinsEl || !this.hotspots.length) return;
    this.pins = this.hotspots.map((h, i) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'mv__pin';
      b.textContent = String(i + 1);
      b.tabIndex = -1; // keyboard users pick parts from the list below the viewer
      b.setAttribute('aria-hidden', 'true');
      b.addEventListener('click', (e) => { e.stopPropagation(); this.focusPart(i); });
      this.pinsEl.appendChild(b);
      // h.x / h.y / h.z: the part's position in the GLB's own coordinates (metres, as KiCad exports).
      const local = new T.Vector3(h.x, h.y ?? this.surface + 0.002, h.z);
      return { el: b, local, side: h.side || 'top' };
    });
  }

  placePins() {
    if (!this.pins) return;
    const w = this.stage.clientWidth, hgt = this.stage.clientHeight;
    const camLocal = this.model.worldToLocal(this.camera.position.clone());
    const v = new T.Vector3();
    for (const p of this.pins) {
      v.copy(p.local);
      this.model.localToWorld(v);
      v.project(this.camera);
      const facing = p.side === 'top' ? camLocal.y > 0 : camLocal.y < 0;
      const show = facing && v.z < 1 && Math.abs(v.x) < 1.05 && Math.abs(v.y) < 1.05;
      p.el.style.transform = `translate(${((v.x + 1) / 2) * w}px, ${((1 - v.y) / 2) * hgt}px)`;
      p.el.classList.toggle('is-hidden', !show);
    }
  }

  focusPart(i) {
    const h = this.hotspots[i];
    if (!h) return;
    if (this.select) this.select.value = String(i);
    if (this.pins) this.pins.forEach((p, j) => p.el.classList.toggle('is-active', j === i));
    if (this.detail) {
      this.detail.querySelector('.mv__detail-ref').textContent = h.ref;
      this.detail.querySelector('.mv__detail-name').textContent = `${i + 1}. ${h.name}`;
      this.detail.querySelector('.mv__detail-text').textContent = h.text;
    }
  }

  dispose() {
    if (!this.renderer) return;
    this.scene.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) [].concat(o.material).forEach((m) => {
        for (const k in m) if (m[k] && m[k].isTexture) m[k].dispose();
        m.dispose();
      });
    });
    this.envRT && this.envRT.dispose();
    this.controls && this.controls.dispose();
    this.renderer.dispose();
  }
}

document.querySelectorAll('[data-model]').forEach((el) => { el.__mv = new ModelViewer(el); });
