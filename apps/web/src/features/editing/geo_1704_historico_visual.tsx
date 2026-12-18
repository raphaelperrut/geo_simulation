"use client";

import { useEffect, useId, useRef, useState } from "react";
import type { OverlayTileSource } from "../raster/geo_0605_renderizar_overlay_no_mapa";

export const REMOVE_CONFIRM = "Remover esta edição? Ela não poderá ser refeita.";
export const REMOVE_DONE = "Edição removida";
const HIDE_ONLY_ACTIVE = "só a edição ativa aparece no mapa";

export interface HistoryLayer {
  unavailable?: boolean;
  revision_id: string;
  layer_order?: number;
  model_id: string;
  created_at: string;
  active: boolean;
  removed: boolean;
}

interface RemoveIdentity { session_id: string; version: number }

/** One command_id per remove intent (session + server version + revision); reused only when retrying the same intent. */
export function useRemoveCommandId() {
  const current = useRef<{ key: string; id: string } | null>(null);
  return {
    next(session: RemoveIdentity, revisionId: string) {
      const key = `${session.session_id}:${String(session.version)}:${revisionId}`;
      if (current.current?.key !== key) current.current = { key, id: crypto.randomUUID() };
      return current.current.id;
    },
    clear() { current.current = null; },
  };
}

export function removeBody(commandId: string, version: number) {
  return JSON.stringify({ command_id: commandId, expected_version: version });
}

const formatter = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "short" });

export function formatTime(iso: string) {
  const date = new Date(iso);
  return Number.isNaN(date.getTime()) ? "—" : formatter.format(date);
}

type Situation = "Ativa" | "Desfeita" | "Removida";
const SYMBOL: Record<Situation, string> = { Ativa: "●", Desfeita: "○", Removida: "✕" };

export function situation(layer: HistoryLayer): Situation {
  if (layer.removed) return "Removida";
  return layer.active ? "Ativa" : "Desfeita";
}

function Badge({ layer }: { layer: HistoryLayer }) {
  const label = situation(layer);
  return <span className={`geo-history-badge geo-history-badge-${label.toLowerCase()}`}>
    <span aria-hidden="true">{SYMBOL[label]} </span>{label}
  </span>;
}

interface RowProps {
  layer: HistoryLayer;
  isActive: boolean;
  hidden: boolean;
  locked: boolean;
  removing: boolean;
  hasSource: boolean;
  onToggle: (id: string) => void;
  onAskRemove: (id: string) => void;
}

function Toggle({ layer, isActive, hidden, locked, hasSource, onToggle }: RowProps) {
  const hint = `${useId()}-hint`;
  const enabled = isActive && hasSource;
  return <>
    <button type="button" aria-pressed={hidden} aria-disabled={!enabled || undefined}
      aria-describedby={enabled ? undefined : hint} disabled={locked}
      onClick={() => { if (enabled) onToggle(layer.revision_id); }}>
      {hidden ? "Mostrar" : "Ocultar"}
    </button>
    {!enabled && <span id={hint} className="geo-history-hint">{HIDE_ONLY_ACTIVE}</span>}
  </>;
}

function Row(props: RowProps) {
  const { layer, locked, removing, onAskRemove } = props;
  const rowId = useId();
  return <li id={rowId} className="geo-history-row">
    <span className="geo-history-engine">{layer.model_id}</span>
    <time dateTime={layer.created_at}>{formatTime(layer.created_at)}</time>
    <Badge layer={layer} />
    {layer.unavailable && <span style={{ opacity: 0.85 }}><span aria-hidden="true">⚠</span> Indisponível</span>}
    {!layer.removed && <span className="geo-history-row-actions">
      <Toggle {...props} />
      <button type="button" aria-busy={removing} aria-describedby={rowId} disabled={locked}
        onClick={() => { onAskRemove(layer.revision_id); }}>
        {removing && <span className="geo-history-spin" aria-hidden="true" />}Remover
      </button>
    </span>}
  </li>;
}

function ConfirmRemove({ onConfirm, onCancel }: { onConfirm: () => void; onCancel: () => void }) {
  const text = useId();
  const cancel = useRef<HTMLButtonElement>(null);
  useEffect(() => { cancel.current?.focus(); }, []);
  return <div role="alertdialog" aria-labelledby={text} className="geo-history-confirm"
    onKeyDown={(event) => { if (event.key === "Escape") onCancel(); }}>
    <p id={text}>{REMOVE_CONFIRM}</p>
    <button type="button" ref={cancel} onClick={onCancel}>Cancelar</button>
    <button type="button" onClick={onConfirm}>Confirmar remoção</button>
  </div>;
}

export interface HistoricoVisualProps {
  layers: readonly HistoryLayer[];
  activeId: string | undefined;
  source: OverlayTileSource | null;
  /** Identity of the loaded snapshot; hidden state resets whenever it changes. */
  snapshot: unknown;
  locked: boolean;
  removingBusy: boolean;
  onOverlay: (source: OverlayTileSource | null) => void;
  onRemove: (revisionId: string) => void;
}

/** Edit list in layer order. Data comes from the parent snapshot (no extra GET); hide/show is local only. */
export function HistoricoVisual({ layers, activeId, source, snapshot, locked, removingBusy, onOverlay, onRemove }: HistoricoVisualProps) {
  const [hiddenIds, setHiddenIds] = useState<ReadonlySet<string>>(new Set());
  const [asking, setAsking] = useState<string | null>(null);
  const [removing, setRemoving] = useState<string | null>(null);
  useEffect(() => { setHiddenIds(new Set()); setAsking(null); }, [snapshot]);

  function toggle(id: string) {
    const next = new Set(hiddenIds);
    if (next.delete(id)) onOverlay(source);
    else { next.add(id); onOverlay(null); }
    setHiddenIds(next);
  }
  function confirm() {
    if (asking === null) return;
    setRemoving(asking);
    setAsking(null);
    onRemove(asking);
  }
  if (layers.length === 0) return null;
  const ordered = [...layers].sort((a, b) => (a.layer_order ?? 0) - (b.layer_order ?? 0));
  return <div className="geo-history-list">
    <ul aria-label="Edições">
      {ordered.map((layer) => <Row key={layer.revision_id} layer={layer} isActive={layer.revision_id === activeId}
        hidden={hiddenIds.has(layer.revision_id)} locked={locked} hasSource={source !== null}
        removing={removingBusy && removing === layer.revision_id} onToggle={toggle} onAskRemove={setAsking} />)}
    </ul>
    {asking !== null && <ConfirmRemove onConfirm={confirm} onCancel={() => { setAsking(null); }} />}
  </div>;
}

export const HISTORICO_STYLE = `
.geo-history-list ul{list-style:none;margin:0;padding:0}
.geo-history-row{display:flex;flex-wrap:wrap;align-items:center;gap:var(--geo-gap);min-width:0;border-top:1px solid var(--geo-border);padding-block:var(--geo-gap)}
.geo-history-row>*{min-width:0}
.geo-history-engine{font-weight:600}
.geo-history-row-actions{display:flex;flex-wrap:wrap;align-items:center;gap:var(--geo-gap)}
.geo-history-badge{display:inline-block;border:1px solid var(--geo-fg);border-radius:var(--geo-radius);padding:0 var(--geo-gap);color:var(--geo-fg);background:var(--geo-surface)}
.geo-history-badge-ativa{border-width:2px;font-weight:700}
.geo-history-badge-desfeita{border-style:dashed}
.geo-history-badge-removida{border-style:dotted;text-decoration:line-through}
.geo-history-list button{min-height:var(--geo-touch);max-width:100%;font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-muted);border-radius:var(--geo-radius);padding:0 var(--geo-gap);cursor:pointer}
.geo-history-list button[aria-disabled=true]{opacity:.65;cursor:not-allowed}
.geo-history-confirm{display:flex;flex-wrap:wrap;gap:var(--geo-gap);border:2px solid var(--geo-fg);border-radius:var(--geo-radius);padding:var(--geo-gap)}
.geo-history-confirm p{flex:1 1 100%;margin:0}
`;
