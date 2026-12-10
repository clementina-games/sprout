// Plays SPROUT stages from tools/plans.json in the headless emulator, frame
// by frame (a breakpoint on fw_after stops every frame), and checks Sprout's
// position against the planned one after every frame. Use a cheats build
// (python3 tools/make_manifest.py --cheats), where enemies cannot hurt.
//   node tools/playplan.mjs [--world N] [--stages K] [--shots dir]
import {spawnSync} from 'node:child_process';
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {dirname, join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

// The SDK checkout: CLEMENTINA_SDK, else a clementina-sdk beside this repo or beside its folder.
const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const sdk = process.env.CLEMENTINA_SDK
  ?? [resolve(repo, '../clementina-sdk'), resolve(repo, '../../clementina-sdk')].find(d => existsSync(d))
  ?? resolve(repo, '../clementina-sdk');
const {startEmulatorProcess} = await import(join(sdk, 'packages/emulator-client/dist/node.js'));
const bin = join(process.env.HOME, '.clementina/bin');
const arg = (n, d) => { const i = process.argv.indexOf(n); return i < 0 ? d : process.argv[i + 1]; };
const WORLD = Number(arg('--world', 1)), STAGES = Number(arg('--stages', 6));
const SHOTS = arg('--shots', null);
const MEASURE = process.argv.includes('--measure');
if (SHOTS) mkdirSync(SHOTS, {recursive: true});
const L = {};
for (const line of readFileSync('build/sprout.lbl', 'utf8').split('\n')) {
  const m = line.match(/^al ([0-9A-F]+) \.(\w+)$/); if (m) L[m[2]] = parseInt(m[1], 16);
}
const plans = JSON.parse(readFileSync('tools/plans.json', 'utf8'));
const K = {UP: 0x52, DOWN: 0x51, LEFT: 0x50, RIGHT: 0x4F, Z: 0x1D, ENTER: 0x28};
const e = await startEmulatorProcess({executable: join(bin, 'clementina-automation'), sdRoot: resolve('build/sd')});
const c = e.client;
const held = new Set();
async function hold(keys) {
  for (const k of [...held]) if (!keys.includes(k)) { await c.setHidUsage(7, K[k], false); held.delete(k); }
  for (const k of keys) if (!held.has(k)) { await c.setHidUsage(7, K[k], true); held.add(k); }
}
async function shot(name) {
  const vb = join(SHOTS, name + '.video.bin');
  writeFileSync(vb, Buffer.from(await c.video()));
  writeFileSync(join(SHOTS, name + '.png'), spawnSync(join(bin, 'clementina-render'), [vb]).stdout);
}
const keysOf = ch => ({'.': [], r: ['RIGHT'], l: ['LEFT'], R: ['RIGHT', 'Z'], L: ['LEFT', 'Z'], J: ['Z']})[ch];
let frame = 0, lastMode = -1, plan = null, k = 0, cleared = 0, bad = 0, ident = '', mism = 0;
let workSum = 0, workN = 0, workMax = 0, lastAfter = null; const works = [];
try {
  await c.launchBoot();
  await c.addBreakpoint(L.fw_after);
  if (MEASURE) await c.addBreakpoint(L.frame_wait);
  let started = false;
  while (frame < 200000) {
    if (!started) { await c.run(); started = true; } else await c.resume();
    let st; do { st = await c.state(); } while (st.running);
    if (MEASURE && st.pc === L.frame_wait) {
      const mode = (await c.readMemory(0x280, 3))[2];
      if (lastAfter !== null && mode === 2) {
        const w = Number(st.cycles) - lastAfter;
        if (w < 200000 && k > 1) { workSum += w; workN++; workMax = Math.max(workMax, w); works.push(w); if (w > 30000) console.log(`slow frame ${k} of ${ident}: ${w}`); }
      }
      await c.resume(); do { st = await c.state(); } while (st.running);
    }
    if (MEASURE) lastAfter = Number(st.cycles);
    frame++;
    const mode = (await c.readMemory(0x280, 3))[2];
    const level = (await c.readMemory(L.level, 1))[0];
    if (mode !== lastMode) {
      if (lastMode === 2 && plan) {
        const res = (await c.readMemory(L.result, 1))[0];
        console.log(`${ident}: ${res === 1 ? 'CLEARED' : 'LOST'} after ${k} of ${plan.inputs.length} planned frames, ${mism} position mismatches`);
        if (res === 1) cleared++; else bad++;
        if (SHOTS) await shot(`end_${ident}`);
        plan = null;
        if (cleared + bad >= STAGES) break;
      }
      lastMode = mode;
      if (mode === 2) {
        ident = `${Math.floor(level / 6) + 1}-${level % 6 + 1}`;
        plan = plans[ident]; k = 0; mism = 0;
        if (!plan) { console.log(`${ident}: no plan`); break; }
      }
    }
    if (mode === 1) { await hold(frame % 40 < 2 ? ['ENTER'] : []); continue; }
    if (mode === 6) {
      const sel = (await c.readMemory(L.sel_world, 1))[0];
      if (sel !== WORLD - 1) await hold(frame % 8 < 2 ? ['RIGHT'] : []); else await hold(frame % 40 < 2 ? ['ENTER'] : []);
      continue;
    }
    if (mode === 4 || mode === 5) { console.log('game over / ending'); break; }
    if (mode !== 2 || !plan) { await hold([]); continue; }
    // compare the previous frame's result with the plan
    if (k > 0 && k <= plan.xy.length) {
      const [x] = await c.readMemory(L.o_x, 1), [y] = await c.readMemory(L.o_y, 1);
      const [px, py] = plan.xy[k - 1];
      if ((x !== px || y !== py) && k < plan.xy.length && mism++ < 3) console.log(`${ident} frame ${k - 1}: at ${x},${y}, plan ${px},${py}`);
      if (SHOTS && k % 120 === 0) await shot(`${ident}_${String(k).padStart(5, '0')}`);
    }
    const ch = k < plan.inputs.length ? plan.inputs[k] : '.';
    await hold(keysOf(ch));
    k++;
  }
} finally {
  console.log(`cleared ${cleared}, lost ${bad}, frames ${frame}`);
  if (MEASURE) console.log(`play frames ${workN} avg cycles ${Math.round(workSum / workN)} max ${workMax}; top ${works.sort((a, b) => b - a).slice(0, 8).join(' ')} (60 Hz at 1.2 MHz: 20000)`);
  await e.close();
}
