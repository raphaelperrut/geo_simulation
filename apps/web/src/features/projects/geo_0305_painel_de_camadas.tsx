"use client";

import { useCallback, useId, useLayoutEffect, useRef, useState } from "react";

// --- Tipos e registro (estado só em memória; #146/#147 apenas registram camadas novas) ---

export type LayerKind = "base" | "overlay";

export interface LayerDescriptor {
  /** Identificador estável; coincide com o id da camada no estilo do mapa. */
  readonly id: string;
  /** Nome em pt-BR: fonte única de texto para painel e anúncios. */
  readonly nome: string;
  readonly tipo: LayerKind;
  readonly visivel: boolean;
  /** 0 a 1 (sempre clampada). Opacidade 0 mantém a camada visível: liga/desliga é o interruptor. */
  readonly opacidade: number;
  /** Posição na pilha do mapa (menor = mais abaixo). */
  readonly ordem: number;
  readonly indisponibilidade?: string;
  readonly termos?: string;
  readonly atribuicao?: string;
  readonly policy?: "VIEW_ONLY";
  readonly removivel?: boolean;
}

export const FLAT_LAYER_ID = "geo-background";
export const XYZ_LAYER_ID = "geo-xyz";
export const GRID_LAYER_ID = "geo-grid";
export const SATELLITE_LAYER_ID = "geo-google-satellite";

export function clampOpacity(value: number): number {
  if (!Number.isFinite(value)) {
    return 1;
  }
  return Math.min(1, Math.max(0, value));
}

const isText = (value: unknown): boolean => typeof value === "string" && value !== "";

const inRange = (value: unknown, min: number, max: number): boolean => typeof value === "number" && value >= min && value <= max;

export function isLayerDescriptor(value: unknown): value is LayerDescriptor {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const v = value as Record<string, unknown>;
  const validKind = v.tipo === "base" || v.tipo === "overlay";
  const validOrder = inRange(v.ordem, -Infinity, Infinity);
  return [isText(v.id), isText(v.nome), validKind, typeof v.visivel === "boolean", inRange(v.opacidade, 0, 1), validOrder].every(Boolean);
}

/** Registra uma camada nova (id único; opacidade clampada). Base visível desativa as demais bases. */
export function registerLayer(layers: readonly LayerDescriptor[], layer: LayerDescriptor): readonly LayerDescriptor[] {
  if (layers.some((item) => item.id === layer.id)) {
    throw new Error("camada já registrada");
  }
  const next = { ...layer, opacidade: clampOpacity(layer.opacidade) };
  if (!isLayerDescriptor(next) || (next.visivel && next.indisponibilidade !== undefined)) {
    throw new TypeError("camada inválida");
  }
  const rest = next.tipo === "base" && next.visivel ? layers.map((item) => (item.tipo === "base" ? { ...item, visivel: false } : item)) : layers;
  return [...rest, next];
}

export function createDefaultLayers(hasXyz: boolean, hasSatellite = false): readonly LayerDescriptor[] {
  let layers: readonly LayerDescriptor[] = [
    { id: FLAT_LAYER_ID, nome: "Fundo plano", tipo: "base", visivel: true, opacidade: 1, ordem: 0 },
  ];
  if (hasXyz) {
    layers = registerLayer(layers, { id: XYZ_LAYER_ID, nome: "Mapa base XYZ", tipo: "base", visivel: false, opacidade: 1, ordem: 1 });
  }
  layers = registerLayer(layers, {
    id: SATELLITE_LAYER_ID,
    nome: "Google Satellite",
    tipo: "base",
    visivel: hasSatellite,
    opacidade: 1,
    ordem: 2,
    termos: "Uso sujeito aos termos do provedor",
    atribuicao: "Imagens © Google",
    policy: "VIEW_ONLY",
    ...(hasSatellite ? {} : { indisponibilidade: "Não configurada: defina NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL" }),
  });
  return registerLayer(layers, { id: GRID_LAYER_ID, nome: "Grade de referência", tipo: "overlay", visivel: false, opacidade: 1, ordem: 2 });
}

export const byOrder = (layers: readonly LayerDescriptor[]): readonly LayerDescriptor[] =>
  [...layers].sort((a, b) => a.ordem - b.ordem);

/** Seleção exclusiva: sempre exatamente uma base ativa. Id inválido ou não-base é ignorado. */
export function selectBase(layers: readonly LayerDescriptor[], id: string): readonly LayerDescriptor[] {
  if (!layers.some((item) => item.id === id && item.tipo === "base" && item.indisponibilidade === undefined)) {
    return layers;
  }
  return layers.map((item) => (item.tipo === "base" ? { ...item, visivel: item.id === id } : item));
}

export function setVisible(layers: readonly LayerDescriptor[], id: string, visivel: boolean): readonly LayerDescriptor[] {
  return layers.map((item) => (item.id === id && item.tipo === "overlay" ? { ...item, visivel } : item));
}

export function setOpacity(layers: readonly LayerDescriptor[], id: string, opacidade: number): readonly LayerDescriptor[] {
  return layers.map((item) => (item.id === id ? { ...item, opacidade: clampOpacity(opacidade) } : item));
}

/** "up" sobe na pilha (ordem maior); troca de posição com a sobreposição vizinha. Nas pontas não faz nada. */
export function moveOverlay(layers: readonly LayerDescriptor[], id: string, direction: "up" | "down"): readonly LayerDescriptor[] {
  const overlays = byOrder(layers.filter((item) => item.tipo === "overlay"));
  const index = overlays.findIndex((item) => item.id === id);
  const target = direction === "up" ? index + 1 : index - 1;
  const a = overlays[index];
  const b = overlays[target];
  if (a === undefined || b === undefined) {
    return layers;
  }
  return layers.map((item) => (item.id === a.id ? { ...item, ordem: b.ordem } : item.id === b.id ? { ...item, ordem: a.ordem } : item));
}

function removeCustomLayer(layers: readonly LayerDescriptor[], id: string): readonly LayerDescriptor[] {
  const remaining = layers.filter((item) => item.id !== id);
  return remaining.some((item) => item.tipo === "base" && item.visivel) ? remaining : selectBase(remaining, FLAT_LAYER_ID);
}

export interface LayerRegistry {
  readonly layers: readonly LayerDescriptor[];
  readonly announce: string;
  readonly selectBase: (id: string) => void;
  readonly setVisible: (id: string, visivel: boolean) => void;
  readonly setOpacity: (id: string, opacidade: number) => void;
  readonly announceOpacity: (id: string) => void;
  readonly move: (id: string, direction: "up" | "down") => void;
  readonly add?: (layer: LayerDescriptor) => void;
  readonly remove?: (id: string) => void;
}

/** `extra`: camadas adicionais registradas no estado inicial (ponto de extensão para #146/#147). */
export function useLayerRegistry(hasXyz: boolean, extra: readonly LayerDescriptor[] = [], hasSatellite = false) {
  const [layers, setLayers] = useState<readonly LayerDescriptor[]>(() => extra.reduce(registerLayer, createDefaultLayers(hasXyz, hasSatellite)));
  const activeBase = layers.find((item) => item.tipo === "base" && item.visivel);
  const [announce, setAnnounce] = useState(hasSatellite && activeBase ? `Camada base: ${activeBase.nome}` : "");
  const nameOf = useCallback((id: string) => layers.find((item) => item.id === id)?.nome ?? "", [layers]);
  return {
    layers,
    announce,
    add: (layer: LayerDescriptor) => {
      setLayers((current) => registerLayer(current, {
        ...layer,
        ordem: Math.max(0, ...current.map((item) => item.ordem)) + 1,
      }));
      setAnnounce(`${layer.nome} adicionada`);
    },
    remove: (id: string) => {
      const layer = layers.find((item) => item.id === id && item.removivel);
      if (layer === undefined) return;
      setLayers((current) => removeCustomLayer(current, id));
      setAnnounce(`${layer.nome} removida`);
    },
    selectBase: (id: string) => {
      if (selectBase(layers, id) === layers) {
        return;
      }
      setLayers((current) => selectBase(current, id));
      setAnnounce(`Camada base: ${nameOf(id)}`);
    },
    setVisible: (id: string, visivel: boolean) => {
      setLayers((current) => setVisible(current, id, visivel));
      setAnnounce(`${nameOf(id)} ${visivel ? "ativada" : "desativada"}`);
    },
    setOpacity: (id: string, opacidade: number) => {
      setLayers((current) => setOpacity(current, id, opacidade));
    },
    announceOpacity: (id: string) => {
      const item = layers.find((layer) => layer.id === id);
      if (item !== undefined) {
        setAnnounce(`${item.nome}: opacidade ${percent(item.opacidade)}%`);
      }
    },
    move: (id: string, direction: "up" | "down") => {
      setLayers((current) => moveOverlay(current, id, direction));
      setAnnounce(`Ordem alterada: ${nameOf(id)} ${direction === "up" ? "subiu" : "desceu"}`);
    },
  };
}

function percent(value: number): string {
  return String(Math.round(value * 100));
}

// --- Componente ---

const PANEL_CSS = `
.geo-layer-panel{display:flex;flex-direction:column;gap:var(--geo-gap);min-width:0}
.geo-layer-panel fieldset{margin:0;padding:0;border:0;min-width:0}
.geo-layer-panel legend,.geo-layer-panel h3{padding:0;margin:0 0 0.5rem;font-size:0.9375rem;font-weight:600}
.geo-layer-panel ul{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:0.75rem}
.geo-layer-panel li{min-width:0;display:flex;flex-direction:column;gap:0.5rem;overflow-wrap:anywhere}
.geo-layer-panel label{display:flex;align-items:center;gap:0.5rem;min-height:var(--geo-touch);overflow-wrap:anywhere}
.geo-layer-panel input[type=radio],.geo-layer-panel input[type=checkbox]{width:1.25rem;height:1.25rem;flex:none}
.geo-layer-panel input[type=range]{width:100%;min-height:var(--geo-touch)}
.geo-layer-panel input:focus-visible,.geo-layer-panel button:focus-visible{outline:3px solid var(--geo-accent);outline-offset:2px}
.geo-layer-panel__move{display:flex;flex-wrap:wrap;gap:0.5rem}
.geo-layer-panel button{min-height:var(--geo-touch);min-width:var(--geo-touch);padding:0 var(--geo-gap);font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-border);border-radius:var(--geo-radius);cursor:pointer}
.geo-layer-panel button:disabled{color:var(--geo-muted);background:var(--geo-bg);cursor:not-allowed}
.geo-layer-panel__remove{max-width:100%;overflow-wrap:anywhere}
.geo-layer-panel .geo-layer-panel__note{display:block;margin:0 0 calc(var(--geo-gap) / 2);color:var(--geo-fg);overflow-wrap:anywhere}
.geo-layer-panel__terms{align-self:flex-start;margin:0;border:1px solid var(--geo-border);border-radius:var(--geo-radius);padding:calc(var(--geo-gap) / 4);color:var(--geo-fg);overflow-wrap:anywhere}
.geo-layer-panel__sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
`;

function RemoveLayer({ layer, remove }: { layer: LayerDescriptor; remove: LayerRegistry["remove"] }) {
  if (!layer.removivel || remove === undefined) return null;
  return <button className="geo-layer-panel__remove" type="button" aria-label={`Remover ${layer.nome}`}
    onClick={() => { remove(layer.id); }}>Remover</button>;
}

function BaseLayers({ registry }: { registry: LayerRegistry }) {
  const group = useId();
  const bases = byOrder(registry.layers.filter((item) => item.tipo === "base"));
  return (
    <fieldset>
      <legend>Camadas base</legend>
      {bases.map((layer) => (
        <div key={layer.id}>
          <label>
            <input
              type="radio"
              name={group}
              checked={layer.visivel}
              disabled={layer.indisponibilidade !== undefined}
              aria-disabled={layer.indisponibilidade !== undefined || undefined}
              aria-describedby={layer.indisponibilidade === undefined ? undefined : `${group}-${layer.id}-note`}
              onChange={() => {
                registry.selectBase(layer.id);
              }}
            />
            {layer.nome}
          </label>
          {layer.indisponibilidade !== undefined && (
            <small id={`${group}-${layer.id}-note`} className="geo-layer-panel__note">{layer.indisponibilidade}</small>
          )}
          {layer.termos !== undefined && <small className="geo-layer-panel__terms" aria-hidden="true">{layer.termos}</small>}
          <RemoveLayer layer={layer} remove={registry.remove} />
        </div>
      ))}
    </fieldset>
  );
}

interface OverlayItemProps {
  readonly layer: LayerDescriptor;
  readonly position: number;
  readonly total: number;
  readonly registry: LayerRegistry;
}

function OverlayItem({ layer, position, total, registry }: OverlayItemProps) {
  const rangeId = useId();
  const commit = () => {
    registry.announceOpacity(layer.id);
  };
  return (
    <li data-layer-id={layer.id}>
      <label>
        <input
          type="checkbox"
          role="switch"
          checked={layer.visivel}
          onChange={(event) => {
            registry.setVisible(layer.id, event.target.checked);
          }}
        />
        {layer.nome}
      </label>
      <label htmlFor={rangeId}>Opacidade {percent(layer.opacidade)}%</label>
      <input
        id={rangeId}
        type="range"
        min={0}
        max={1}
        step={0.05}
        value={layer.opacidade}
        aria-describedby={`${rangeId}-nome`}
        onChange={(event) => {
          registry.setOpacity(layer.id, Number(event.target.value));
        }}
        onPointerUp={commit}
        onKeyUp={commit}
      />
      <span id={`${rangeId}-nome`} className="geo-layer-panel__sr">
        {layer.nome}
      </span>
      <div className="geo-layer-panel__move" role="group" aria-label={`Ordem de ${layer.nome}`}>
        <button type="button" data-move="up" disabled={position === 0} onClick={() => { registry.move(layer.id, "up"); }}>
          Subir
        </button>
        <button type="button" data-move="down" disabled={position === total - 1} onClick={() => { registry.move(layer.id, "down"); }}>
          Descer
        </button>
        <RemoveLayer layer={layer} remove={registry.remove} />
      </div>
    </li>
  );
}

function restoreFocus(list: HTMLElement, id: string, direction: "up" | "down"): void {
  const item = [...list.querySelectorAll<HTMLElement>("li")].find((li) => li.dataset.layerId === id);
  const same = item?.querySelector<HTMLButtonElement>(`button[data-move="${direction}"]`);
  const other = item?.querySelector<HTMLButtonElement>(`button[data-move="${direction === "up" ? "down" : "up"}"]`);
  const fallback = item?.querySelector<HTMLElement>('input[role="switch"]');
  const candidates = [same, other].filter((button) => button?.disabled === false);
  (candidates[0] ?? fallback)?.focus();
}

function OverlayControls({ registry }: { registry: LayerRegistry }) {
  const listRef = useRef<HTMLUListElement | null>(null);
  const pending = useRef<{ id: string; direction: "up" | "down" } | null>(null);
  // Topo da pilha primeiro; "Subir" leva o item para cima na lista.
  const overlays = [...byOrder(registry.layers.filter((item) => item.tipo === "overlay"))].reverse();

  // Mantém o foco no teclado quando o botão acionado fica desabilitado na ponta.
  useLayoutEffect(() => {
    const target = pending.current;
    pending.current = null;
    if (target !== null && listRef.current !== null) {
      restoreFocus(listRef.current, target.id, target.direction);
    }
  });

  const wrapped: LayerRegistry = {
    ...registry,
    move: (id, direction) => {
      pending.current = { id, direction };
      registry.move(id, direction);
    },
  };
  return (
    <section aria-labelledby="geo-overlays-titulo">
      <h3 id="geo-overlays-titulo">Sobreposições (de cima para baixo)</h3>
      {overlays.length === 0 ? (
        <p className="geo-muted">Nenhuma sobreposição.</p>
      ) : (
        <ul ref={listRef}>
          {overlays.map((layer, index) => (
            <OverlayItem key={layer.id} layer={layer} position={index} total={overlays.length} registry={wrapped} />
          ))}
        </ul>
      )}
    </section>
  );
}

export function LayerPanel({ registry, onRemove = registry.remove }: {
  registry: LayerRegistry;
  onRemove?: (id: string) => void;
}) {
  const terms = registry.layers.find((layer) => layer.id === SATELLITE_LAYER_ID)?.termos;
  const controls = onRemove === undefined ? registry : { ...registry, remove: onRemove };
  return (
    <div className="geo-layer-panel" data-testid="layer-panel">
      <style>{PANEL_CSS}</style>
      {terms !== undefined && <p className="geo-layer-panel__terms">{terms}</p>}
      <BaseLayers registry={controls} />
      <OverlayControls registry={controls} />
      <div className="geo-layer-panel__sr" aria-live="polite" data-testid="layers-live">
        {registry.announce}
      </div>
    </div>
  );
}
