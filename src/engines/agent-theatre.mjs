import fs from 'node:fs';
import path from 'node:path';
import { buildCinemaHtml } from '../render/three-scene-builder.mjs';

const STATIONS = {
  planner: { pos: [0, 0, -9], color: '#38bdf8', label: 'Mission Core' },
  read: { pos: [-11, 0, -3], color: '#22c55e', label: 'Knowledge Vault' },
  search: { pos: [-9, 0, 8], color: '#a855f7', label: 'Radar Array' },
  write: { pos: [11, 0, -3], color: '#f59e0b', label: 'Code Forge' },
  command: { pos: [9, 0, 8], color: '#00f0ff', label: 'Execution Terminal' },
  subagent: { pos: [0, 0, 11], color: '#ec4899', label: 'Subagent Portal' },
  error: { pos: [0, 0, 0], color: '#ef4444', label: 'Alert Beacon' }
};

function classifyAction(ev) {
  const raw = String(ev.type || ev.tool || ev.action || '').toLowerCase();
  if (raw.includes('err') || raw.includes('fail')) return 'error';
  if (raw.includes('subagent') || raw.includes('delegate')) return 'subagent';
  if (raw.includes('read') || raw.includes('view')) return 'read';
  if (raw.includes('search') || raw.includes('grep') || raw.includes('web')) return 'search';
  if (raw.includes('write') || raw.includes('edit')) return 'write';
  if (raw.includes('cmd') || raw.includes('run') || raw.includes('exec') || raw.includes('test')) return 'command';
  return 'planner';
}

function parseTraceFile(filePath) {
  const content = fs.readFileSync(filePath, 'utf8').trim();
  if (!content) throw new Error(`Agent trace file is empty: ${filePath}`);

  if (content.startsWith('[')) {
    return JSON.parse(content);
  }
  return content
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter(Boolean)
    .map((line) => JSON.parse(line));
}

export async function runAgentTheatre({ input, outDir, theme = 'cyberpunk', durationSec = 14 }) {
  if (!input) {
    throw new Error('agent-theatre requires --input <path-to-trace.jsonl|json>');
  }
  const tracePath = path.resolve(input);
  const events = parseTraceFile(tracePath);
  if (!Array.isArray(events) || events.length === 0) {
    throw new Error('No agent events found in trace file.');
  }

  const entities = [];
  const links = [];

  // Build 3D War-Room stations
  for (const [key, st] of Object.entries(STATIONS)) {
    entities.push({
      id: `station_${key}`,
      label: st.label,
      shape: key === 'planner' ? 'octahedron' : key === 'error' ? 'torus' : 'cylinder',
      size: key === 'planner' ? [2.8, 3.5, 2.8] : [2.2, 2.6, 2.2],
      position: st.pos,
      color: st.color,
      spinSpeed: key === 'planner' || key === 'error' ? 0.6 : 0
    });
  }

  // Group events by actor/agent
  const actorMap = new Map();
  const stepSec = durationSec / Math.max(1, events.length);
  const captions = [];

  events.forEach((ev, idx) => {
    const actor = ev.agent || 'main-agent';
    const stationKey = classifyAction(ev);
    const st = STATIONS[stationKey] || STATIONS.planner;
    const t = Number((idx * stepSec).toFixed(2));

    if (!actorMap.has(actor)) {
      actorMap.set(actor, {
        id: `actor_${actorMap.size}`,
        name: actor,
        color: actorMap.size === 0 ? '#00f0ff' : actorMap.size === 1 ? '#ff2a85' : '#34d399',
        keyframes: []
      });
    }

    const offset = actorMap.size * 0.9;
    actorMap.get(actor).keyframes.push({
      t,
      pos: [
        Number((st.pos[0] * 0.72 + Math.cos(idx) * offset).toFixed(2)),
        1.2,
        Number((st.pos[2] * 0.72 + Math.sin(idx) * offset).toFixed(2))
      ]
    });

    if (idx > 0) {
      const prevStation = classifyAction(events[idx - 1]);
      if (prevStation !== stationKey) {
        links.push({
          from: `station_${prevStation}`,
          to: `station_${stationKey}`,
          color: st.color,
          startTime: t,
          speed: 0.65
        });
      }
    }

    captions.push({
      t,
      text: `[${actor}] ${ev.summary || ev.tool || ev.action || stationKey}`
    });
  });

  // Add animated 3D Agent Actors
  for (const actor of actorMap.values()) {
    const first = actor.keyframes[0]?.pos || [0, 1.2, 0];
    entities.push({
      id: actor.id,
      label: actor.name,
      shape: 'cone',
      size: [1.5, 2.6, 1.5],
      position: first,
      color: actor.color,
      emissiveIntensity: 0.6,
      spinSpeed: 1.5,
      keyframes: actor.keyframes
    });
  }

  const scene = {
    version: '1.0.0',
    mode: 'agent-theatre',
    title: `Agent Theatre: ${path.basename(tracePath)}`,
    subtitle: `${actorMap.size} AI Actors | ${events.length} Tool Events`,
    theme,
    durationSec,
    lookAt: [0, 2.0, 0],
    cameraPath: [
      [20, 15, 20],
      [0, 13, 24],
      [-20, 16, 10],
      [-14, 14, -20],
      [18, 18, -16]
    ],
    entities,
    links,
    captions,
    stats: {
      actors: actorMap.size,
      events: events.length,
      stations: Object.keys(STATIONS).length,
      links: links.length
    }
  };

  fs.mkdirSync(outDir, { recursive: true });
  const sceneJsonPath = path.join(outDir, 'scene.json');
  const htmlPath = path.join(outDir, 'cinema.html');
  fs.writeFileSync(sceneJsonPath, JSON.stringify(scene, null, 2), 'utf8');
  fs.writeFileSync(htmlPath, buildCinemaHtml(scene), 'utf8');

  return {
    engine: 'agent-theatre',
    title: scene.title,
    sceneJsonPath,
    htmlPath,
    stats: scene.stats
  };
}
