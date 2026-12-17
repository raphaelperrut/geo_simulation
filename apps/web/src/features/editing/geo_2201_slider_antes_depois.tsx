"use client";

import { useCallback, useEffect, useLayoutEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import type { Map as LibreMap } from "maplibre-gl";
import type { LoadedMap } from "../projects/geo_0302_integrar_mapa";
import type { LayerRegistry } from "../projects/geo_0305_painel_de_camadas";
import { clampOverlayOpacity } from "../raster/geo_0605_renderizar_overlay_no_mapa";

const POSITION = "Posição da comparação";
const OPACITY = "Opacidade da edição";
const percent = (value: number) => `${String(value)}%`;
const limit = (value: number) => Math.max(0, Math.min(100, value));

function camera(map: LibreMap) {
  return { center: map.getCenter(), zoom: map.getZoom(), bearing: map.getBearing() };
}

function synchronize(main: LibreMap, before: LibreMap, id: string) {
  let style = JSON.stringify(baseStyle(main, id));
  const refresh = () => {
    const next = baseStyle(main, id);
    const serialized = JSON.stringify(next);
    if (serialized === style) return;
    style = serialized;
    before.setStyle(next);
  };
  main.on("styledata", refresh);
  let syncing = false;
  function mirror(from: LibreMap, to: LibreMap, resize = false) {
    if (syncing) return;
    syncing = true;
    try {
      if (resize) to.resize();
      to.jumpTo(camera(from));
    } finally {
      syncing = false;
    }
  }
  const forward = () => { mirror(main, before); };
  const reverse = () => { mirror(before, main); };
  const resizeBefore = () => { mirror(main, before, true); };
  const resizeMain = () => { mirror(before, main, true); };
  main.on("move", forward);
  before.on("move", reverse);
  main.on("resize", resizeBefore);
  before.on("resize", resizeMain);
  return () => {
    main.off("styledata", refresh);
    main.off("move", forward);
    before.off("move", reverse);
    main.off("resize", resizeBefore);
    before.off("resize", resizeMain);
  };
}

function baseStyle(map: LibreMap, id: string) {
  // Preserve resolved XYZ/protocol URLs, tile size, maxzoom and base visibility.
  const style = map.getStyle();
  return { ...style, layers: style.layers.filter((layer) => layer.id !== id) };
}

interface Position {
  value: number;
  update: (value: number) => void;
  announce: (message: string) => void;
}

function moveKey(event: KeyboardEvent, { value, update }: Position) {
  const keys: Record<string, number> = {
    Home: 0, End: 100, ArrowRight: value + 5, ArrowUp: value + 5, ArrowDown: value - 5, ArrowLeft: value - 5,
  };
  const next = keys[event.key];
  if (next === undefined) return;
  event.preventDefault();
  update(limit(next));
}

function useDrag(map: LibreMap, position: Position) {
  const second = useRef<LibreMap | null>(null);
  const drag = useRef<{ pointer: number; restore: () => void } | null>(null);
  function start(event: PointerEvent<HTMLDivElement>) {
    if (drag.current || !second.current || event.button !== 0) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    const pans = [map.dragPan, second.current.dragPan].filter((pan) => pan.isEnabled());
    pans.forEach((pan) => { pan.disable(); });
    drag.current = { pointer: event.pointerId, restore: () => { pans.forEach((pan) => { pan.enable(); }); } };
  }
  function move(event: PointerEvent<HTMLDivElement>) {
    if (drag.current?.pointer !== event.pointerId) return;
    const box = map.getContainer().getBoundingClientRect();
    if (box.width > 0) position.update(limit(Math.round(100 * (event.clientX - box.left) / box.width)));
  }
  function finish(event: PointerEvent<HTMLDivElement>) {
    if (drag.current?.pointer !== event.pointerId) return;
    drag.current.restore();
    drag.current = null;
    position.announce(`${POSITION} ${percent(position.value)}`);
  }
  useLayoutEffect(() => () => { drag.current?.restore(); drag.current = null; }, [map]);
  return { second, start, move, finish };
}

function createBefore({ map, MapClass }: LoadedMap, container: HTMLDivElement, id: string) {
  return new MapClass({
    container, style: baseStyle(map, id), ...camera(map),
    attributionControl: false, maxTileCacheSize: 0,
  });
}

function Curtain({ loaded, id, position, fail }: {
  loaded: LoadedMap; id: string; position: Position; fail: () => void;
}) {
  const [loading, setLoading] = useState(true);
  const container = useRef<HTMLDivElement>(null);
  const { map } = loaded;
  const { second, start, move, finish } = useDrag(map, position);
  useLayoutEffect(() => {
    if (!container.current) return;
    let before: LibreMap;
    try {
      before = createBefore(loaded, container.current, id);
    } catch {
      fail();
      return;
    }
    second.current = before;
    const disconnect = synchronize(map, before, id);
    const ready = () => { setLoading(false); };
    before.on("load", ready);
    before.on("error", fail);
    return function teardown() {
      disconnect();
      before.off("load", ready);
      before.off("error", fail);
      before.remove();
      second.current = null;
    };
  }, [loaded, map, id, second, fail]);

  const at = percent(position.value);
  return <>
    {loading && <span className="geo-mapview__chip geo-compare-loading" role="status">Carregando comparação…</span>}
    <div className="geo-before" aria-hidden="true" inert style={{ clipPath: `inset(0 ${percent(100 - position.value)} 0 0)` }}>
      <div ref={container} className="geo-mapview__canvas" />
    </div>
    <div className="geo-seam" aria-hidden="true" style={{ left: at }} />
    <div className="geo-divider" style={{ left: `clamp(0px, calc(${at} - var(--geo-touch) / 2), calc(100% - var(--geo-touch)))` }}
      role="slider" tabIndex={0} aria-label="Divisória antes e depois"
      aria-valuemin={0} aria-valuemax={100} aria-valuenow={position.value} aria-valuetext={at}
      onKeyDown={(event) => { moveKey(event, position); }}
      onKeyUp={() => { position.announce(`${POSITION} ${at}`); }}
      onPointerDown={start} onPointerMove={move} onPointerUp={finish} onPointerCancel={finish} onLostPointerCapture={finish}>
      <span aria-hidden="true">↔</span>
    </div>
  </>;
}

function Range({ label, disabled, value, update, announce }: Position & { label: string; disabled: boolean }) {
  const input = useRef<HTMLInputElement>(null);
  useEffect(() => {
    const node = input.current;
    if (!node) return;
    // React onChange also fires during input. Announce only the native commit.
    const commit = () => { announce(`${label} ${node.value}%`); };
    node.addEventListener("change", commit);
    return () => { node.removeEventListener("change", commit); };
  }, [announce, label]);
  return <label>{label} · {percent(value)}
    <input ref={input} type="range" aria-label={label} min={0} max={100} step={label === OPACITY ? 5 : 1} disabled={disabled}
      value={value} aria-valuenow={value} aria-valuetext={percent(value)}
      onKeyDown={(event) => { moveKey(event, { value, update, announce }); }}
      onKeyUp={() => { announce(`${label} ${percent(value)}`); }}
      onChange={(event) => { update(event.currentTarget.valueAsNumber); }} />
  </label>;
}

function Opacity({ registry, id, disabled, announce }: {
  registry: LayerRegistry; id: string | null; disabled: boolean; announce: Position["announce"];
}) {
  const frame = useRef<number | undefined>(undefined);
  const current = registry.layers.find((layer) => layer.id === id)?.opacidade ?? 1;
  const [draft, setDraft] = useState<number>();
  useEffect(() => () => {
    if (frame.current !== undefined) cancelAnimationFrame(frame.current);
  }, []);
  function update(value: number) {
    if (!id || disabled) return;
    const next = Math.round(value / 5) * 5;
    setDraft(next);
    if (frame.current !== undefined) cancelAnimationFrame(frame.current);
    frame.current = requestAnimationFrame(() => {
      registry.setOpacity(id, clampOverlayOpacity(next / 100));
      frame.current = undefined;
      setDraft(undefined);
    });
  }
  return <Range label={OPACITY} disabled={disabled} value={draft ?? Math.round(current * 100)} update={update} announce={announce} />;
}

const CSS = `
.geo-compare{display:grid;gap:calc(var(--geo-gap)/2);min-width:0;overflow-wrap:anywhere}
.geo-compare>*{min-width:0}
.geo-compare input,.geo-compare button{display:block;width:100%;min-height:var(--geo-touch);margin:0;accent-color:var(--geo-accent)}
.geo-compare button{font:inherit;background:var(--geo-surface);color:var(--geo-fg);border:1px solid var(--geo-muted);border-radius:var(--geo-radius)}
.geo-compare button:enabled{cursor:pointer}
.geo-compare button:disabled{color:var(--geo-muted)}
.geo-compare [role=alert]{min-height:2lh}
.geo-compare-loading{position:absolute;inset-inline:var(--geo-gap);top:45%;z-index:2;pointer-events:none}
.geo-before{position:absolute;inset:0;pointer-events:none}
.geo-divider{width:var(--geo-touch);position:absolute;top:0;bottom:0;touch-action:none;cursor:grab;display:flex;align-items:center;justify-content:center;z-index:1;user-select:none}
.geo-divider:focus-visible span{outline:2px solid var(--geo-focus);outline-offset:2px}
.geo-divider:active{cursor:grabbing}
.geo-seam{pointer-events:none;transform:translateX(-50%);position:absolute;inset-block:0;width:2px;background:var(--geo-surface);box-shadow:0 0 0 1px var(--geo-fg)}
.geo-divider span{position:relative;flex-shrink:0;display:grid;place-items:center;width:var(--geo-touch);height:var(--geo-touch);border-radius:50%;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-fg)}
`;

export function useComparison(registry: LayerRegistry, id: string | null) {
  const [enabled, setEnabled] = useState<string | null>(null);
  const [value, update] = useState(50);
  const [message, announce] = useState("");
  const [failed, setFailed] = useState(false);
  const active = registry.layers.find((layer) => layer.id === id && layer.visivel);
  const disabled = !active;
  const on = !disabled && enabled === id;
  const position = { value, update, announce };
  const fail = useCallback(() => { setFailed(true); setEnabled(null); }, []);
  useEffect(() => { setEnabled(null); setFailed(false); }, [id, disabled]);
  const controls = <section className="geo-compare" aria-label="Antes e depois">
    <style>{CSS}</style>
    <Opacity key={active?.id} registry={registry} id={id} disabled={disabled} announce={announce} />
    <button type="button" disabled={disabled} aria-pressed={on} onClick={() => {
      setFailed(false);
      setEnabled(on ? null : id);
    }}>{on ? "Desligar comparação" : "Comparar antes e depois"}</button>
    {on && <>
      <Range label={POSITION} disabled={false} {...position} />
      <span>Antes à esquerda, depois à direita.</span>
    </>}
    <span role="alert" aria-live="polite">{disabled ? "Exiba uma edição ativa." : failed ? "Falha na comparação." : ""}</span>
    <span className="geo-sr-only" aria-live="polite">{message}</span>
  </section>;
  function render(loaded: LoadedMap) {
    if (!on || !id) return null;
    return <Curtain key={id} loaded={loaded} id={id} position={position} fail={fail} />;
  }
  return { controls, render };
}
