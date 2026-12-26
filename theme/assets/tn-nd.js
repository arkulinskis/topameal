/* The frying pan (New Dawn 3D, on nd-stage.js). Two places use it:
     TNPan.landing(root)              the landing's first screen: tap things into the pan, tip it over rice, pasta or potatoes, Mom names it.
                                      root holds [data-pan] (the stage) and plain buttons (data-put, data-base, data-tip, data-no) that do all of it too.
     TNPan.tonight(el, put, base)     This week: tonight's own ingredients sizzling. Tap the pan and they jump.
   The words never wait for the picture: without WebGL, or with reduced motion, everything still works.
   The dinners come from server_code/Recipes.py (python tools/pan_data.py refreshes the line below; the server tests check it). */
(function () {
  'use strict';
  /* DINNERS:start */
  var DINNERS = [["Creamy Tuscan chicken",["pasta","rice"],25,["chicken","tomatoes","spinach","cream"]],["Honey garlic chicken",["rice","pasta"],25,["chicken","broccoli","glaze","herbs"]],["Easy butter chicken",["rice"],30,["chicken","onion","curry","cream"]],["Chicken paprikash",["potatoes","pasta"],30,["chicken","onion","peppers","sauce","cream"]],["Pesto chicken",["pasta","potatoes"],20,["chicken","pesto","tomatoes","spinach"]],["Saucy BBQ chicken",["potatoes","rice"],25,["chicken","onion","glaze","herbs"]],["Lemon chicken & peas",["rice","potatoes"],25,["chicken","peas","lemon","herbs"]],["Quick bolognese",["pasta","potatoes"],30,["mince","onion","carrots","sauce"]],["Taco beef & beans",["rice","potatoes"],20,["mince","onion","beans","sauce"]],["Beef & broccoli",["rice"],20,["steak","broccoli","glaze","herbs"]],["Weeknight stroganoff",["potatoes","pasta"],25,["mince","mushrooms","onion","cream"]],["Garlic butter steak bites",["potatoes","rice"],20,["steak","mushrooms","herbs"]],["Sausage & peppers",["pasta","potatoes"],25,["sausage","onion","peppers","sauce"]],["Creamy sausage & mushroom",["pasta","rice"],25,["sausage","mushrooms","cream","spinach"]],["Chorizo & chickpeas",["rice","potatoes"],20,["sausage","beans","onion","sauce","spinach"]],["Smoky sausage skillet",["potatoes","rice"],20,["sausage","onion","peppers","zucchini"]],["Bacon, peas & parmesan",["pasta"],15,["bacon","peas","egg"]],["Peanut pork",["rice"],20,["mince","glaze","carrots","herbs"]],["Garlic butter shrimp",["pasta","rice"],15,["shrimp","tomatoes"]],["Coconut curry shrimp",["rice"],20,["shrimp","cream","curry","peppers","lemon","herbs"]],["Creamy lemon salmon",["potatoes","pasta"],20,["salmon","cream","spinach","lemon"]],["Tuna, tomato & olive",["pasta"],15,["tuna","sauce","olives"]],["Sticky teriyaki salmon",["rice"],20,["salmon","broccoli","glaze","herbs"]],["Halloumi & veg",["rice","potatoes"],25,["cubes","zucchini","peppers","tomatoes","beans"]],["Red lentil dal",["rice"],30,["beans","onion","curry","cream","spinach"]],["Shakshuka",["potatoes"],25,["egg","sauce","peppers","onion"]],["Mushroom stroganoff",["pasta","potatoes"],20,["mushrooms","onion","cream"]],["Black bean chili",["rice","potatoes"],25,["beans","onion","peppers","sauce"]],["Lentil bolognese",["pasta","rice"],30,["beans","onion","carrots","sauce"]],["Egg-fried rice with veg",["rice"],20,["egg","peas","carrots","herbs","glaze"]],["Sticky tofu & broccoli",["rice"],25,["cubes","broccoli","glaze","herbs"]],["Lemony white beans & spinach",["potatoes","pasta"],20,["beans","tomatoes","spinach","lemon"]],["Chickpea ratatouille",["pasta","rice","potatoes"],30,["zucchini","peppers","onion","sauce","beans"]],["Mild coconut chickpea curry",["rice"],25,["beans","cream","onion","curry","spinach","lemon"]]], KIND = {"chicken_thighs":"chicken","chicken_breast":"chicken","ground_beef":"mince","ground_pork":"mince","sausages":"sausage","kielbasa":"sausage","chorizo":"sausage","beef_strips":"steak","steak":"steak","salmon":"salmon","shrimp":"shrimp","tuna":"tuna","tofu":"cubes","halloumi":"cubes","bacon":"bacon","eggs":"egg","bell_pepper":"peppers","mushrooms":"mushrooms","broccoli":"broccoli","spinach":"spinach","cherry_tomatoes":"tomatoes","onion":"onion","carrots":"carrots","zucchini":"zucchini","eggplant":"zucchini","peas":"peas","chickpeas":"beans","black_beans":"beans","white_beans":"beans","red_lentils":"beans","cream":"cream","sour_cream":"cream","coconut_milk":"cream","crushed_tomatoes":"sauce","salsa":"sauce","soy_sauce":"glaze","bbq_sauce":"glaze","pesto":"pesto","curry_powder":"curry","curry_paste":"curry","parsley":"herbs","green_onion":"herbs","cilantro":"herbs","lemon":"lemon","lime":"lemon","olives":"olives"};
  /* DINNERS:end */

  // what each thing looks like: raw colour, cooked colour, browned colour, how many pieces, size
  var LOOK = {
    chicken: ['#efbfa6', '#d99a52', '#8a4a1c', 8, .46], mince: ['#c4585a', '#8a5636', '#4e2c19', 14, .25], sausage: ['#d08474', '#a95a34', '#5a2a14', 7, .32],
    steak: ['#a8353a', '#7a4a34', '#3a2016', 9, .4], salmon: ['#f0764c', '#ef9a72', '#b0602f', 6, .46], shrimp: ['#98a5a2', '#f07b48', '#cf5428', 7, .4],
    tuna: ['#d9a58f', '#d3aa86', '#a5764e', 8, .22], cubes: ['#fbf3dc', '#e9b765', '#a9682a', 8, .24], bacon: ['#d9787a', '#a8402e', '#5e2015', 6, .36], egg: ['#fffdf4', '#fffaf0', '#e6c58a', 2, .46],
    peppers: ['#dd2f24', '#c93a20', '#7a2512', 9, .48], mushrooms: ['#eadcc4', '#b98c58', '#6e4522', 8, .42], broccoli: ['#4f8a35', '#3d8a26', '#2c5a1c', 6, .48],
    spinach: ['#3f8a35', '#2c6124', '#1e4218', 12, .46], tomatoes: ['#e02f22', '#cf3a1f', '#8e2412', 9, .28], onion: ['#f1e6dc', '#deb06c', '#a0692e', 11, .4], carrots: ['#f0862a', '#e67a1e', '#a8500f', 10, .26],
    zucchini: ['#a9c46a', '#b9b65a', '#7d6a2a', 9, .34], peas: ['#68ad3c', '#5ba02f', '#3f6e20', 16, .15], beans: ['#dcbf88', '#cda566', '#8e6632', 14, .19], olives: ['#3c3038', '#33282f', '#1c1519', 8, .16],
    lemon: ['#f6d648', '#efc83c', '#b98a20', 3, .26]
  };
  var WET = { cream: '#ecd3a4', sauce: '#c23c20', glaze: '#6a3114', pesto: '#6f8f35', curry: '#e0a02c' };
  var WORD = { chicken: 'the chicken', mince: 'the mince', sausage: 'the sausage', shrimp: 'the shrimp', peppers: 'peppers', mushrooms: 'mushrooms', broccoli: 'broccoli', cream: 'something creamy', steak: 'the steak',
    salmon: 'the salmon', tuna: 'tuna', cubes: 'tofu or halloumi', bacon: 'bacon', egg: 'eggs', spinach: 'spinach', tomatoes: 'little tomatoes', onion: 'an onion', carrots: 'carrots', zucchini: 'zucchini', peas: 'peas',
    beans: 'beans', olives: 'olives', lemon: 'lemon', sauce: 'tomatoes from a tin', glaze: 'a sticky sauce', pesto: 'pesto', curry: 'curry' };

  /* ------------------------------------------------------------------ the scene */
  function scene(ctx, o) {
    var T = ctx.THREE, S = ctx.scene, R = ctx.renderer, still = ctx.still, now = 0, runs = [], pieces = [], wet = null, plateWet = null, api = {};
    R.outputColorSpace = T.SRGBColorSpace; R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = .98;
    R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
    var rnd = (function (s) { return function () { s = (s * 16807) % 2147483647; return s / 2147483647; }; })(48271);
    function V(x, y, z) { return new T.Vector3(x, y, z); }
    function ease(t) { return 1 - Math.pow(1 - t, 3); }
    function inout(t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
    /* run(seconds, fn(0..1), done, delay): with reduced motion it lands at once */
    function run(d, fn, done, delay) {
      if (still) { fn(1); if (done) done(); return; }
      runs.push({ a: now + (delay || 0), d: d, fn: fn, done: done });
    }

    // light: a warm kitchen, and something for the metal and the oil to reflect
    var env = new T.Scene(); env.background = new T.Color('#3a2e22');
    [[0, 6, 0, 9, 9, '#fff0d8', 1.7], [-7, 3, 2, 5, 6, '#ffdcae', 2.6], [6, 4, -5, 5, 4, '#ffffff', 2.4], [0, 2, 8, 9, 3, '#c9b592', .7]].forEach(function (p) {
      var m = new T.Mesh(new T.PlaneGeometry(p[3], p[4]), new T.MeshBasicMaterial({ color: new T.Color(p[5]).multiplyScalar(p[6]), side: T.DoubleSide }));
      m.position.set(p[0], p[1], p[2]); m.lookAt(0, 0, 0); env.add(m);
    });
    var pm = new T.PMREMGenerator(R), envRT = pm.fromScene(env, .03); S.environment = envRT.texture; pm.dispose();
    var key = new T.DirectionalLight('#ffe6c0', 2.1); key.position.set(-3.4, 7, 4.2); key.castShadow = true;
    key.shadow.mapSize.set(ctx.small ? 1024 : 2048, ctx.small ? 1024 : 2048); key.shadow.radius = 5; key.shadow.bias = -.0006; key.shadow.normalBias = .02;
    var sc = key.shadow.camera; sc.left = -5; sc.right = 5; sc.top = 5; sc.bottom = -5; sc.near = 1; sc.far = 18; S.add(key);
    var ground = new T.Mesh(new T.PlaneGeometry(40, 40), new T.ShadowMaterial({ opacity: .2 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; S.add(ground);

    // food skin: raw -> cooked -> browned in patches
    function food(l, wetness) {
      var u = { uRaw: { value: new T.Color(l[0]) }, uCook: { value: new T.Color(l[1]) }, uChar: { value: new T.Color(l[2]) }, uT: { value: 0 }, uS: { value: 7 } };
      var m = new T.MeshPhysicalMaterial({ roughness: .5, clearcoat: wetness == null ? .5 : wetness, clearcoatRoughness: .32, envMapIntensity: .75, side: T.DoubleSide });
      m.onBeforeCompile = function (s) {
        for (var k in u) s.uniforms[k] = u[k];
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vFp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFp = position;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vFp; uniform vec3 uRaw, uCook, uChar; uniform float uT, uS;\n' +
          'float fh(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }\n' +
          'float fn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(fh(i),fh(i+vec3(1,0,0)),f.x),mix(fh(i+vec3(0,1,0)),fh(i+vec3(1,1,0)),f.x),f.y),' +
          'mix(mix(fh(i+vec3(0,0,1)),fh(i+vec3(1,0,1)),f.x),mix(fh(i+vec3(0,1,1)),fh(i+vec3(1,1,1)),f.x),f.y),f.z); }')
          .replace('#include <color_fragment>', '#include <color_fragment>\nfloat fz = fn(vFp*uS)*.62 + fn(vFp*uS*2.9)*.38;\n' +
          'diffuseColor.rgb = mix(uRaw*(.9+.2*fz), mix(uCook*(.88+.24*fz), uChar, smoothstep(.5,.78,fz)*.85), uT);');
      };
      m.customProgramCacheKey = function () { return 'tn-food'; };
      m.userData.u = u; return m;
    }
    function lump(g, amt, seed) {
      var p = g.attributes.position, v = V(0, 0, 0);
      for (var i = 0; i < p.count; i++) {
        v.fromBufferAttribute(p, i); var n = Math.sin(v.x * 5.1 + seed) * Math.cos(v.z * 4.3 + seed * 2) * .5 + Math.sin(v.y * 6.7 + v.x * 3 + seed) * .5;
        v.multiplyScalar(1 + n * amt); p.setXYZ(i, v.x, v.y, v.z);
      }
      g.computeVertexNormals(); return g;
    }
    function rounded(w, h, r, depth, bevel) {
      var s = new T.Shape(), x = -w / 2, y = -h / 2;
      s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
      s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
      var g = new T.ExtrudeGeometry(s, { depth: depth, bevelEnabled: true, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 3, curveSegments: 8 });
      g.translate(0, 0, -depth / 2); g.rotateX(-Math.PI / 2); return g;
    }
    // several simple parts as one mesh
    function join(list) {
      var pos = [], nor = [];
      list.forEach(function (g) { g = g.index ? g.toNonIndexed() : g; pos.push.apply(pos, g.attributes.position.array); nor.push.apply(nor, g.attributes.normal.array); });
      var out = new T.BufferGeometry(); out.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); out.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); return out;
    }
    var shapes = {};
    function shape(kind, i) {
      var k = kind + (i % 3); if (shapes[k]) return shapes[k];
      var s = 1 + i * .7, g, parts, a;
      if (kind === 'chicken' || kind === 'steak') { g = lump(new T.SphereGeometry(.5, 20, 14), .2, s); g.scale(1.15, .55, .8); }
      else if (kind === 'mince' || kind === 'tuna') { g = lump(new T.SphereGeometry(.5, 10, 8), .42, s * 3); g.scale(1, .8, .9); }
      else if (kind === 'sausage') { g = new T.CapsuleGeometry(.5, .14, 6, 22); g.scale(1, .62, 1); }
      else if (kind === 'carrots') { g = new T.CylinderGeometry(.5, .5, .26, 20); }
      else if (kind === 'zucchini' || kind === 'lemon') { g = new T.CylinderGeometry(.5, .5, .2, 24); }
      else if (kind === 'salmon') { g = rounded(1, .62, .16, .3, .08); }
      else if (kind === 'cubes') { g = rounded(.66, .66, .06, .5, .06); }
      else if (kind === 'bacon') { g = new T.PlaneGeometry(1.2, .36, 22, 3); g.rotateX(-Math.PI / 2); wave(g, .12, 9); }
      else if (kind === 'shrimp') {
        parts = []; for (a = 0; a < 9; a++) { var th = a / 8 * 4.1, b = new T.SphereGeometry(.2 - a * .014, 10, 8); b.scale(1, .9, .8); b.translate(Math.cos(th) * .34, 0, Math.sin(th) * .34); parts.push(b); }
        var tail = new T.ConeGeometry(.14, .26, 8); tail.rotateZ(1.2); tail.scale(1, .4, 1); tail.translate(Math.cos(4.5) * .4, 0, Math.sin(4.5) * .4); parts.push(tail); g = join(parts);
      } else if (kind === 'peppers' || kind === 'onion') {
        var on = kind === 'onion', pts = []; for (a = 0; a <= 12; a++) { var q = (a / 12 - .5) * (on ? 2.7 : 1.7); pts.push(V(Math.sin(q) * .5, on ? 0 : Math.sin(a * .6) * .04, Math.cos(q) * .5 - .3)); }
        g = new T.TubeGeometry(new T.CatmullRomCurve3(pts), 18, on ? .07 : .1, 7, false); g.scale(1, on ? 1.5 : 1.15, 1);
      } else if (kind === 'mushrooms') {
        var sh = new T.Shape(); sh.moveTo(-.12, -.42); sh.lineTo(.12, -.42); sh.lineTo(.1, -.02); sh.lineTo(.46, .02); sh.quadraticCurveTo(.44, .46, 0, .46); sh.quadraticCurveTo(-.44, .46, -.46, .02); sh.lineTo(-.1, -.02); sh.closePath();
        g = new T.ExtrudeGeometry(sh, { depth: .1, bevelEnabled: true, bevelSize: .035, bevelThickness: .035, bevelSegments: 2 }); g.rotateX(-Math.PI / 2);
      } else if (kind === 'broccoli') {
        var stem = new T.CylinderGeometry(.11, .15, .42, 10); stem.translate(0, -.16, 0); parts = [stem];
        for (a = 0; a < 13; a++) { var y = 1 - a / 12 * 1.05, r = Math.sqrt(Math.max(0, 1 - y * y)), f = a * 2.4, m = lump(new T.SphereGeometry(.17, 8, 7), .3, a); m.translate(Math.cos(f) * r * .3, .1 + y * .22, Math.sin(f) * r * .3); parts.push(m); }
        g = join(parts);
      } else if (kind === 'spinach') { g = new T.CircleGeometry(.5, 18); g.scale(.66, 1, 1); g.rotateX(-Math.PI / 2); wave(g, .13, 6); }
      else if (kind === 'egg') { g = lump(new T.SphereGeometry(.5, 24, 10, 0, 6.29, 0, 1.6), .1, s); g.scale(1.5, .18, 1.3); }
      else g = new T.SphereGeometry(.5, 16, 12);
      return (shapes[k] = g);
    }
    function wave(g, amt, f) { var p = g.attributes.position; for (var i = 0; i < p.count; i++) p.setY(i, Math.sin(p.getX(i) * f) * amt + p.getZ(i) * p.getZ(i) * .5); g.computeVertexNormals(); }
    var BELL = ['#dd2f24', '#f0b01e', '#dd2f24'];

    /* --- things on the counter */
    var HOB = V(-1.35, 0, -.62), PLATE = V(2.05, 0, -.18), PANY = .3, solo = o.solo;
    if (solo) HOB.set(0, 0, 0);
    var glass = new T.MeshPhysicalMaterial({ color: '#1d1f20', roughness: .22, clearcoat: 1, clearcoatRoughness: .12, envMapIntensity: .55 });
    var hob = new T.Mesh(rounded(3.7, 3.5, .34, .1, .05), glass); hob.position.copy(HOB).setY(.1); hob.receiveShadow = hob.castShadow = true; S.add(hob);
    var glow = new T.MeshBasicMaterial({ color: new T.Color('#ff6a1e').multiplyScalar(1.6), toneMapped: true });
    [1.62, 1.74].forEach(function (r) { var ring = new T.Mesh(new T.TorusGeometry(r, .022, 8, 80), glow); ring.rotation.x = Math.PI / 2; ring.position.copy(HOB).setY(.2); S.add(ring); });

    var pan = new T.Group(), iron = new T.MeshPhysicalMaterial({ color: '#3a3e3f', metalness: .5, roughness: .42, clearcoat: .35, clearcoatRoughness: .35, side: T.DoubleSide });
    var prof = [[0, 0], [1.28, 0], [1.36, .03], [1.62, .44], [1.68, .46], [1.7, .43], [1.44, -.03], [1.34, -.08], [0, -.08]].map(function (p) { return new T.Vector2(p[0], p[1]); });
    var body = new T.Mesh(new T.LatheGeometry(prof, 72), iron); body.castShadow = body.receiveShadow = true; pan.add(body);
    var arm = new T.Mesh(rounded(1.75, .3, .14, .1, .05), new T.MeshStandardMaterial({ color: '#7b4f2f', roughness: .55 })); arm.position.set(2.62, .56, 0); arm.rotation.z = .12; arm.castShadow = true;
    var neck = new T.Mesh(rounded(.42, .2, .06, .05, .03), iron); neck.position.set(1.72, .42, 0); neck.rotation.z = .25;
    var grip = new T.Group(); grip.add(arm, neck); grip.rotation.y = solo ? 2.45 : 2.2; pan.add(grip);
    var oil = new T.Mesh(new T.CircleGeometry(1.27, 48), new T.MeshPhysicalMaterial({ color: '#5a4322', roughness: .12, metalness: .2, clearcoat: 1, transparent: true, opacity: .55 })); oil.rotation.x = -Math.PI / 2; oil.position.y = .008; pan.add(oil);
    pan.position.copy(HOB).setY(PANY); S.add(pan); body.userData.what = 'pan'; ctx.pickables.push(body);

    // oil that jumps
    var DN = ctx.small ? 16 : 26, drops = new T.InstancedMesh(new T.SphereGeometry(.022, 6, 5), new T.MeshPhysicalMaterial({ color: '#f3c66a', roughness: .1, clearcoat: 1 }), DN), dro = [], M4 = new T.Matrix4();
    for (var i = 0; i < DN; i++) dro.push({ t: rnd() * 1.2, x: 0, z: 0, h: 0, d: 1 });
    pan.add(drops); drops.frustumCulled = false;

    /* --- the plate with rice, pasta or potatoes */
    var plate = new T.Group(), china = new T.MeshPhysicalMaterial({ color: '#ffffff', emissive: '#8a867c', emissiveIntensity: .6, roughness: .28, clearcoat: .7, clearcoatRoughness: .2, side: T.DoubleSide }), mound = null;
    if (!solo) {
      var pp = [[0, 0], [.92, 0], [1.02, .03], [1.5, .17], [1.53, .19], [1.52, .15], [1, -.03], [.9, -.06], [0, -.06]].map(function (p) { return new T.Vector2(p[0], p[1]); });
      var dish = new T.Mesh(new T.LatheGeometry(pp, 72), china); dish.castShadow = dish.receiveShadow = true; plate.add(dish);
      plate.position.copy(PLATE).setY(.07); S.add(plate); dish.userData.what = 'plate'; ctx.pickables.push(dish);
    }
    function dome(r) { return Math.max(0, .62 * (1 - Math.pow(r / 1.06, 2.1))); }
    function makeBase(b) {
      var g = new T.Group(), m, n, mat, q = new T.Quaternion(), e = new T.Euler(), c = new T.Color(), k, r, a;
      if (b === 'rice') {
        n = ctx.small ? 900 : 1500; mat = new T.MeshPhysicalMaterial({ color: '#fffdf6', roughness: .45, clearcoat: .3 });
        m = new T.InstancedMesh(new T.CapsuleGeometry(.021, .058, 3, 6), mat, n);
        for (k = 0; k < n; k++) { r = Math.sqrt(k / n) * 1.0; a = k * 2.39996; e.set(rnd() * 6, rnd() * 6, rnd() * 6); q.setFromEuler(e); M4.compose(V(Math.cos(a) * r + (rnd() - .5) * .06, dome(r) + .02 + rnd() * .035, Math.sin(a) * r + (rnd() - .5) * .06), q, V(1, 1, 1)); m.setMatrixAt(k, M4); }
        var under = new T.Mesh(new T.SphereGeometry(1, 40, 12, 0, 6.29, 0, 1.57), new T.MeshStandardMaterial({ color: '#efe6d3', roughness: .9 })); under.scale.set(1, .58, 1); g.add(under);
      } else if (b === 'pasta') {
        n = 58; mat = new T.MeshPhysicalMaterial({ color: '#f2cf7a', roughness: .4, clearcoat: .45, clearcoatRoughness: .3 });
        var pts = []; for (k = 0; k <= 26; k++) { a = k / 26 * 7.6; r = .58 + Math.sin(k * .8) * .1; pts.push(V(Math.cos(a) * r, Math.sin(k * 1.1) * .035, Math.sin(a) * r)); }
        m = new T.InstancedMesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 90, .026, 6, false), mat, n);
        for (k = 0; k < n; k++) { var l = k / n; e.set((rnd() - .5) * .5, rnd() * 6.3, (rnd() - .5) * .5); q.setFromEuler(e); r = 1.3 - l * .85; M4.compose(V((rnd() - .5) * .34, .06 + l * .4, (rnd() - .5) * .34), q, V(r, 1, r * (.8 + rnd() * .35))); m.setMatrixAt(k, M4); }
      } else {
        n = 17; mat = new T.MeshPhysicalMaterial({ color: '#ffffff', roughness: .5, clearcoat: .4, clearcoatRoughness: .4 });
        m = new T.InstancedMesh(lump(new T.SphereGeometry(.27, 22, 16), .08, 2), mat, n);
        for (k = 0; k < n; k++) { r = k < 9 ? .72 : k < 15 ? .4 : .1; a = k * 2.39996; e.set(rnd() * 6, rnd() * 6, rnd() * 6); q.setFromEuler(e); M4.compose(V(Math.cos(a) * r, k < 9 ? .16 : k < 15 ? .3 : .44, Math.sin(a) * r), q, V(1.15, .82, .9)); m.setMatrixAt(k, M4); m.setColorAt(k, c.set(['#e9bd62', '#f0cd7c', '#d9a448'][k % 3])); }
      }
      m.castShadow = b === 'potatoes'; m.receiveShadow = b !== 'rice'; g.add(m); return g;
    }
    function setBase(b, quick) {
      if (solo || (mound && mound.userData.b === b)) return;
      var old = mound, g = mound = makeBase(b); g.userData.b = b; plate.add(g);
      if (old) run(.22, function (t) { old.scale.setScalar(1 - .98 * t); }, function () { plate.remove(old); trash(old); });
      if (!quick) { g.scale.setScalar(.01); run(.5, function (t) { var e = ease(t); g.scale.set(e, e * (1 + Math.sin(t * 3.14) * .25), e); }, null, .12); }
    }
    function trash(g) { g.traverse(function (m) { if (m.isInstancedMesh) m.dispose(); if (m.geometry && !m.userData.shared) m.geometry.dispose(); if (m.material) m.material.dispose(); }); }

    /* --- wet things: cream, tomato, glaze */
    function puddle(color, r, h) {
      var g = new T.CircleGeometry(1, 64, 0), n = 64, pos = [0, h, 0], idx = [], ri, a, w;
      for (ri = 1; ri <= 6; ri++) for (a = 0; a < n; a++) { w = 1 + Math.sin(a / n * 6.283 * 3 + 1) * .05 + Math.sin(a / n * 6.283 * 7) * .035; var q = ri / 6; pos.push(Math.cos(a / n * 6.283) * r * q * w, h * (1 - Math.pow(q, 3)) + (ri === 6 ? -.03 : 0), Math.sin(a / n * 6.283) * r * q * w); }
      for (a = 0; a < n; a++) { idx.push(0, 1 + (a + 1) % n, 1 + a); for (ri = 0; ri < 5; ri++) { var p = 1 + ri * n + a, p2 = 1 + ri * n + (a + 1) % n; idx.push(p, p2, p + n, p2, p2 + n, p + n); } }
      g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
      var m = new T.Mesh(g, new T.MeshPhysicalMaterial({ color: color, roughness: .26, clearcoat: .8, clearcoatRoughness: .2, envMapIntensity: .8 })); m.receiveShadow = true; return m;
    }
    function wetColor(kinds) {
      var c = null; ['sauce', 'curry', 'glaze', 'pesto', 'cream'].forEach(function (k) { if (kinds.indexOf(k) >= 0) { var x = new T.Color(WET[k]); c = c ? c.lerp(x, k === 'cream' ? .55 : .4) : x; } }); return c;
    }
    function setWet(kinds) {
      var c = wetColor(kinds), old = wet;
      if (old && c) { var from = old.material.color.clone(); run(.6, function (t) { old.material.color.copy(from).lerp(c, t); }); return; }
      if (old) { wet = null; run(.3, function (t) { old.scale.set(1 - t * .99, 1, 1 - t * .99); }, function () { pan.remove(old); trash(old); }); return; }
      if (c) { var w = wet = puddle(c, 1.2, .07); w.position.y = .02; pan.add(w); w.scale.set(.01, 1, .01); run(.9, function (t) { var e = ease(t); w.scale.set(e, 1, e); }, null, .25); }
    }

    /* --- the board with raw things on it */
    var SLOT = {}, jug = null;
    if (!solo) {
      var board = new T.Mesh(rounded(6.7, 1.42, .2, .1, .045), new T.MeshStandardMaterial({ color: '#c08a55', roughness: .62 })); board.position.set(.28, .1, 2.3); board.castShadow = board.receiveShadow = true; S.add(board);
      o.kinds.forEach(function (k, n) { SLOT[k] = V(.28 + (n - (o.kinds.length - 1) / 2) * (6.2 / o.kinds.length), .2, 2.3); });
      if (SLOT.cream) {
        jug = new T.Group(); var jp = [[0, 0], [.2, 0], [.25, .06], [.24, .3], [.17, .42], [.21, .52], [.18, .5], [.14, .42], [.2, .28], [.2, .3], [0, .3]].map(function (p) { return new T.Vector2(p[0], p[1]); });
        var jm = new T.Mesh(new T.LatheGeometry(jp, 36), china); jm.castShadow = true; var h = new T.Mesh(new T.TorusGeometry(.13, .03, 8, 20, 3.6), china); h.position.set(.24, .26, 0); h.rotation.z = -1.8;
        var milk = new T.Mesh(new T.CircleGeometry(.19, 24), new T.MeshStandardMaterial({ color: '#fff4dc', roughness: .3 })); milk.rotation.x = -Math.PI / 2; milk.position.y = .33;
        jug.add(jm, h, milk); jug.position.copy(SLOT.cream); jug.traverse(function (m) { if (m.isMesh) { m.userData.what = 'cream'; ctx.pickables.push(m); } }); S.add(jug);
      }
    }
    function boardSpot(k, n) { var s = SLOT[k], c = LOOK[k][3], z = LOOK[k][4], a = n * 2.4, r = Math.sqrt(n / c) * .36; return V(s.x + Math.cos(a) * r, s.y + z * .22 + (n < 2 && c > 5 ? z * .4 : 0), s.z + Math.sin(a) * r * 1.25); }

    /* --- pieces */
    function add(kind, from) {
      var l = LOOK[kind], out = [];
      for (var n = 0; n < l[3]; n++) {
        var look = l; if (kind === 'peppers') look = [BELL[n % 3], BELL[n % 3], '#8a3a14'];
        var mat = food(look, kind === 'spinach' ? .15 : null), m = new T.Mesh(shape(kind, n), mat); m.userData.shared = true; m.userData.what = kind; m.castShadow = n % 2 === 0; m.receiveShadow = true;
        var z = l[4] * (.88 + rnd() * .28); m.scale.setScalar(z);
        if (kind === 'egg') { var y = new T.Mesh(shape('yolk', 0), new T.MeshPhysicalMaterial({ color: '#ffb21c', roughness: .2, clearcoat: 1 })); y.scale.set(.44, .26, .44); y.position.y = .06; y.userData.shared = true; m.add(y); }
        var p = { m: m, kind: kind, n: n, size: z, mode: 'board', cook: 0, a: rnd() * 6.3, rest: new T.Euler((rnd() - .5) * .5, rnd() * 6.3, (rnd() - .5) * .5), at: null, hop: rnd() * 6 };
        m.position.copy(from ? from(n) : boardSpot(kind, n)); m.rotation.copy(p.rest); S.add(m); ctx.pickables.push(m); pieces.push(p); out.push(p);
      }
      return out;
    }
    function drop(list) {
      list.forEach(function (p) { S.remove(p.m); p.m.material.dispose(); if (p.m.children[0]) p.m.children[0].material.dispose(); ctx.pickables.splice(ctx.pickables.indexOf(p.m), 1); });
      pieces = pieces.filter(function (p) { return list.indexOf(p) < 0; });
    }
    function of(kind) { return pieces.filter(function (p) { return p.kind === kind; }); }
    // everything in the pan gets a place: a sunflower pattern, the big things first
    function settle() {
      var inn = pieces.filter(function (p) { return p.mode === 'pan'; }).sort(function (a, b) { return b.size - a.size || a.hop - b.hop; }), c = inn.length;
      inn.forEach(function (p, n) {
        var j = (n * 7) % c, r = Math.sqrt((j + .5) / c) * 1.12, a = j * 2.39996, crowd = Math.max(0, c - 22) / 40;
        p.goal = V(Math.cos(a) * r, .05 + p.size * .25 + (n % 3 === 0 ? crowd * .4 : 0), Math.sin(a) * r);
        if (!p.at) p.at = p.goal.clone();
      });
    }
    function cook(p, d) { run(d, function (t) { p.cook = t; p.m.material.userData.u.uT.value = t; if (p.kind === 'spinach' || p.kind === 'onion' || p.kind === 'mushrooms') p.m.scale.setScalar(p.size * (1 - .24 * t)); }); }
    function throwIn(list, quick) {
      list.forEach(function (p) { p.mode = 'pan'; p.at = null; }); settle();
      list.forEach(function (p, n) {
        p.at = p.goal.clone(); p.fly = true; var a = p.m.position.clone(), r0 = p.m.rotation.clone(), spin = 5 + rnd() * 5, w = V(0, 0, 0);
        run(quick ? .5 : .72, function (t) {
          w.copy(p.at).add(pan.position); var u = t; p.m.position.lerpVectors(a, w, u); p.m.position.y += Math.sin(u * Math.PI) * (1.5 + (n % 4) * .16);
          p.m.rotation.set(r0.x + (1 - u) * spin * u, r0.y + u * spin, r0.z + Math.sin(u * 3.14) * 2);
          if (u >= 1) p.m.rotation.copy(p.rest);
        }, function () {
          p.fly = false; run(.34, function (t) { p.bounce = Math.abs(Math.sin(t * 6.28)) * (1 - t) * .22; }); cook(p, quick ? .9 : 2.6 + rnd());
        }, n * (quick ? .02 : .035));
      });
    }
    function takeOut(list) {
      list.forEach(function (p, n) {
        p.mode = 'fly'; var a = p.m.position.clone(), b = boardSpot(p.kind, p.n), u0 = p.cook;
        run(.55, function (t) { p.m.position.lerpVectors(a, b, ease(t)); p.m.position.y += Math.sin(t * Math.PI) * 1.1; p.cook = u0 * (1 - t); p.m.material.userData.u.uT.value = p.cook; }, function () { p.mode = 'board'; p.m.rotation.copy(p.rest); p.m.scale.setScalar(p.size); }, n * .02);
      });
      settle();
    }
    var jump = 0;
    function toss() { pieces.forEach(function (p) { if (p.mode === 'pan' && !p.fly) { var h = .5 + rnd() * .7, s = rnd() < .5 ? -6.28 : 6.28; run(.62, function (t) { p.bounce = Math.sin(t * Math.PI) * h; p.m.rotation.x = p.rest.x + s * inout(t); }, null, rnd() * .08); } }); run(.4, function (t) { jump = Math.sin(t * Math.PI); }); }

    /* the pan tips and everything slides onto the plate, one piece after the other */
    function moundSpot(n, c, p) { var r = Math.sqrt((n + .5) / c) * .82, a = n * 2.39996 + 1; return V(Math.cos(a) * r, (mound ? dome(r) : 0) + .1 + p.size * .2 + (n < c * .3 ? .09 : 0), Math.sin(a) * r); }
    function tip(kinds, then) {
      var list = pieces.filter(function (p) { return p.mode === 'pan'; }), c = list.length, home = HOB.clone().setY(PANY), over = V(PLATE.x - 1.62, 1.5, PLATE.z - .25), color = wetColor(kinds);
      list.forEach(function (p, n) { p.to = moundSpot((n * 5) % c, c, p); });
      run(.75, function (t) { var e = inout(t); pan.position.lerpVectors(home, over, e); pan.rotation.z = -.12 * e; grip.rotation.y = 2.2 - .72 * e; });
      run(.9, function (t) { pan.rotation.z = -.12 - 1.02 * inout(t); }, function () { if (then) then(); }, .7);
      if (color) {
        var w = plateWet = puddle(color, .93, .1); w.position.y = .6; w.scale.set(.01, 1, .01); plate.add(w); bend(w); var pw = wet; wet = null;
        run(.9, function (t) { var e = ease(t); w.scale.set(Math.max(.01, e), 1, Math.max(.01, e)); if (pw) pw.scale.set(1 - .99 * e, 1, 1 - .99 * e); }, function () { if (pw) { pan.remove(pw); trash(pw); } }, 1.05);
      }
      list.forEach(function (p, n) {
        var a = V(0, 0, 0), b = V(0, 0, 0);
        run(.55, function (t) {
          if (p.mode === 'pan') { p.mode = 'fly'; a.copy(p.m.position); }
          b.copy(p.to).add(plate.position); p.m.position.lerpVectors(a, b, t); p.m.position.y += Math.sin(t * Math.PI) * .32; p.m.rotation.x = p.rest.x + (1 - t) * 3; p.m.rotation.z = p.rest.z + (1 - t) * 2;
        }, function () { p.mode = 'plate'; p.m.rotation.copy(p.rest); if (p.kind === 'spinach') p.m.rotation.x = p.rest.x; }, 1.05 + n / c * .6);
      });
      run(.8, function (t) { var e = inout(t); pan.position.lerpVectors(over, home, e); pan.rotation.z = -1.14 * (1 - e); grip.rotation.y = 1.48 + .72 * e; }, null, 2.35);
    }
    function bend(w) { var p = w.geometry.attributes.position; for (var i = 0; i < p.count; i++) { var r = Math.hypot(p.getX(i), p.getZ(i)); p.setY(i, p.getY(i) * .5 + dome(r) - .55 + (r > .8 ? -.02 : 0)); } w.geometry.computeVertexNormals(); }

    /* the plate leaves, a clean one comes */
    function clear(b, then) {
      var gone = pieces.filter(function (p) { return p.mode === 'plate' || p.mode === 'pan' || p.mode === 'fly'; }), x0 = plate.position.x, w = plateWet; plateWet = null;
      run(.42, function (t) { plate.position.x = PLATE.x + 6 * t * t; }, function () {
        drop(gone); if (w) { plate.remove(w); trash(w); } if (wet) { pan.remove(wet); trash(wet); wet = null; }
        o.kinds.forEach(function (k) { if (LOOK[k] && !of(k).length) add(k); });
        pan.position.copy(HOB).setY(PANY); pan.rotation.z = 0; grip.rotation.y = 2.2;
        setBase(b, true); run(.5, function (t) { plate.position.x = PLATE.x + 6 * (1 - ease(t)); }); if (then) then();
      });
      plate.position.x = x0;
    }

    api.put = function (kind, on) {
      if (WET[kind]) return;
      var l = of(kind); if (on) throwIn(l.length ? l.filter(function (p) { return p.mode === 'board'; }) : fresh(kind)); else takeOut(l.filter(function (p) { return p.mode === 'pan'; }));
    };
    function fresh(kind) { return add(kind, function (n) { return V(HOB.x + (rnd() - .5) * 1.4, 4.6 + n * .12, HOB.z + (rnd() - .5) * 1.4); }); }
    api.extra = function (kinds, quick) { kinds.forEach(function (k) { if (LOOK[k]) { var l = of(k).filter(function (p) { return p.mode === 'board'; }); throwIn(l.length ? l : of(k).length ? [] : fresh(k), quick); } }); };
    api.wet = setWet; api.base = setBase; api.tip = tip; api.clear = clear; api.toss = toss; api.after = function (s, fn) { run(s, function () {}, fn); };
    api.dispose = function () { envRT.dispose(); for (var k in shapes) shapes[k].dispose(); };
    api.frame = function (t, dt) {
      now += dt;
      for (var i = 0; i < runs.length; i++) { var r = runs[i], u = (now - r.a) / r.d; if (u < 0) continue; r.fn(Math.min(1, u)); if (u >= 1) { runs.splice(i--, 1); if (r.done) r.done(); } }
      var hot = 0;
      pieces.forEach(function (p) {
        if (p.mode !== 'pan' || p.fly) { return; }
        hot++; if (p.goal) p.at.lerp(p.goal, Math.min(1, dt * 5));
        var s = still ? 0 : Math.max(0, Math.sin(t * 9 + p.hop * 9)) * Math.max(0, Math.sin(t * 1.7 + p.hop)) * .03;
        p.m.position.set(p.at.x, p.at.y + s + (p.bounce || 0) + jump * .1, p.at.z).applyEuler(pan.rotation).add(pan.position);
      });
      if (pan.rotation.z === 0) pan.position.y = PANY + jump * .16;
      if (glow.color) glow.color.set('#ff6a1e').multiplyScalar(1.3 + (still ? .3 : Math.sin(t * 3) * .18));
      for (i = 0; i < DN; i++) {
        var d = dro[i]; d.t += dt; if (d.t > d.d) { d.t = 0; d.d = .3 + rnd() * .5; d.h = .15 + rnd() * .5; var a = rnd() * 6.3, q = Math.sqrt(rnd()) * 1.2; d.x = Math.cos(a) * q; d.z = Math.sin(a) * q; }
        var v = d.t / d.d, on = i < hot * 2 && !still ? 1 : 0; M4.makeScale(on, on, on); M4.setPosition(d.x, .05 + Math.sin(v * Math.PI) * d.h, d.z); drops.setMatrixAt(i, M4);
      }
      drops.instanceMatrix.needsUpdate = true;
    };
    api.resize = function (w, h) {
      var a = w / h, c = ctx.camera;
      if (solo) { var k = a > 1.35 ? 1 : a > 1 ? 1.08 : 1.2; c.position.set(0, 5.7 * k, 6.1 * k); c.lookAt(-.12, .1, -.12); return; }
      var head = o.head ? o.head() : 0; a = w / (h - head);   // head: extra px above the picture, so the pan has room to tip
      c.setViewOffset(w, h - head, 0, -head, w, h);
      var d = Math.max(1, 1.52 / a); c.position.set(.35, 6.9 * d, 8.6 * d); c.lookAt(.32, .1, a < 1.7 && ctx.small ? .3 : .42);
    };
    if (!solo) { o.kinds.forEach(function (k) { if (LOOK[k]) add(k); }); setBase(o.base, true); }
    else { o.put.forEach(function (k) { if (LOOK[k]) throwIn(fresh(k)); }); setWet(o.put); }
    return api;
  }

  /* ------------------------------------------------------------------ the first screen */
  function best(put, base, not) {
    var top = null, high = -99;
    DINNERS.forEach(function (d) {
      if (d[1].indexOf(base) < 0 || not.indexOf(d[0]) >= 0) return;
      var hit = put.filter(function (k) { return d[3].indexOf(k) >= 0; }).length, s = hit * 3 - (put.length - hit) * 2 - (d[3].length - hit) * .3 + (d[1][0] === base ? .5 : 0);
      if (s > high) { high = s; top = d; }
    });
    return top;
  }
  function words(l) { return l.length < 2 ? l.join('') : l.slice(0, -1).join(', ') + ' and ' + l[l.length - 1]; }

  function landing(root) {
    if (!root || root.__tn) return; root.__tn = true;
    var q = function (s) { return root.querySelector(s); }, all = function (s) { return [].slice.call(root.querySelectorAll(s)); };
    var puts = all('[data-put]'), kinds = puts.map(function (b) { return b.dataset.put; }), put = [], base = 'rice', not = [], a3 = null, busy = 0, dinner = null, host = q('[data-pan]');
    var h = window.ND && ND.stage(host, { fov: 30, build: function (ctx) { a3 = scene(ctx, { kinds: kinds, base: base, head: function () { return Math.max(0, -parseFloat(getComputedStyle(host).marginTop) || 0); } }); a3.pick = picked; put.forEach(function (k) { a3.put(k, true); }); a3.wet(put); return a3; } });
    function redraw() { if (h) h.redraw(); }
    function show() {
      puts.forEach(function (b) { b.setAttribute('aria-pressed', put.indexOf(b.dataset.put) >= 0 ? 'true' : 'false'); });
      all('[data-base]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.base === base ? 'true' : 'false'); });
      q('[data-tip]').textContent = 'Tip it over the ' + base;
      q('[data-tip]').disabled = !put.length;
      root.classList.toggle('is-named', !!dinner);
      if (!dinner) q('[data-say]').textContent = !put.length ? 'What have you got? Tap it in.' : put.length < 2 ? 'Good. One more thing?' : 'Lovely. Now tip it over your ' + base + '.';
    }
    function picked(obj) { var w = obj.userData.what; if (w === 'pan') { put.length && !dinner ? tip() : a3.toss(); } else if (w === 'plate') { if (!dinner && put.length) tip(); } else if (kinds.indexOf(w) >= 0) toggle(w); }
    function toggle(k) {
      if (busy) return;
      if (dinner) { again(function () { toggle(k); }); return; }
      var on = put.indexOf(k) < 0; put = put.filter(function (x) { return x !== k; }); if (on) put.push(k);
      if (a3) { a3.put(k, on); a3.wet(put); } show(); redraw();
    }
    function name(d, added, left) {
      dinner = d; q('[data-name]').textContent = d[0]; q('[data-facts]').textContent = d[2] + ' minutes, over ' + base + ', one pan.';
      var s = []; if (added.length) s.push('I’d put in ' + words(added.map(function (k) { return WORD[k] || k; })) + ' too.'); if (left.length) s.push(words(left.map(function (k) { return WORD[k]; })).replace(/^./, function (c) { return c.toUpperCase(); }) + ' can wait for another night.');
      q('[data-more]').textContent = s.join(' '); show();
    }
    function serve(d) {
      var see = d[3].filter(function (k) { return LOOK[k] || WET[k]; }), added = see.filter(function (k) { return put.indexOf(k) < 0; }), left = put.filter(function (k) { return d[3].indexOf(k) < 0; });
      name(d, added, left); not.push(d[0]);
      if (a3) {
        busy = 1; left.forEach(function (k) { a3.put(k, false); }); a3.extra(added, true); a3.wet(see);
        a3.after(added.length || left.length ? 1.25 : .1, function () { a3.tip(see, function () { busy = 0; }); });
      }
      redraw();
    }
    function tip() { if (busy || dinner || !put.length) return; serve(best(put, base, []) || DINNERS[0]); }
    function again(then) { busy = 1; dinner = null; put = []; not = []; if (a3) a3.clear(base, function () { busy = 0; if (then) then(); }); else { busy = 0; if (then) then(); } show(); redraw(); }
    function no() {
      if (busy || !dinner) return;
      var d = best(put, base, not); if (!d) { not = [dinner[0]]; d = best(put, base, not); }
      if (!a3) { serve(d); return; }
      busy = 1; var keep = put.slice(); a3.clear(base, function () { keep.forEach(function (k) { if (d[3].indexOf(k) >= 0) a3.put(k, true); }); serve(d); }); redraw();
    }
    puts.forEach(function (b) { b.addEventListener('click', function () { toggle(b.dataset.put); }); });
    all('[data-base]').forEach(function (b) { b.addEventListener('click', function () { if (busy) return; if (base === b.dataset.base) return; base = b.dataset.base; if (dinner) again(); else if (a3) a3.base(base); show(); redraw(); }); });
    q('[data-tip]').addEventListener('click', tip); q('[data-no]').addEventListener('click', no); q('[data-again]').addEventListener('click', function () { if (!busy) again(); });
    show();
  }

  function tonight(el, put) {
    if (!el || !window.ND) return;
    var kinds = []; put.forEach(function (g) { var k = KIND[g]; if (k && kinds.indexOf(k) < 0) kinds.push(k); });
    var key = kinds.join(); if (el.__tnKey === key && el.__nd) return; el.__tnKey = key;
    ND.stage(el, { fov: 30, build: function (ctx) { var s = scene(ctx, { solo: true, put: kinds, kinds: [] }); s.pick = function () { s.toss(); }; return s; } });
  }
  window.TNPan = { landing: landing, tonight: tonight, _best: best, _dinners: function () { return DINNERS; } };
})();
