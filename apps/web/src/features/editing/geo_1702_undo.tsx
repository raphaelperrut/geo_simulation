"use client";

import { useEffect, useEffectEvent, useRef, useState } from "react";
import { publishOverlayTiles, type OverlayTileSource } from "../raster/geo_0605_renderizar_overlay_no_mapa";
import { REDO_MSG, RedoControl, useRedoCommandId } from "./geo_1703_redo";
import { HISTORICO_STYLE, HistoricoVisual, REMOVE_DONE, removeBody, useRemoveCommandId } from "./geo_1704_historico_visual";
import { MSG, PreviewBeforeAccept, type DecisionAction, type Decide } from "./geo_1604_preview_antes_de_aceitar";

interface Layer {
  revision_id: string;
  layer_order?: number;
  model_id: string;
  created_at: string;
  removed: boolean;
  active: boolean;
  accepted: boolean;
  overlay_id: string | null;
  before_ref: string;
  after_ref: string;
}
interface Session {
  session_id: string;
  version: number;
  active_revision_id: string | null;
  layers: readonly Layer[];
  redo_available: boolean;
}
interface Props {
  unavailable?: ReadonlySet<string> | undefined;
  projectId: string;
  onOverlay: (source: OverlayTileSource | null) => void;
}
type Action = DecisionAction | "undo" | "redo" | "remove";
type Receipt = Pick<Session, "version" | "active_revision_id" | "session_id"> & { status?: string; variation_count?: number; revision_id?: string | null };
const success = { accept: MSG.accepted, discard: MSG.discarded, generate_variation: MSG.variation, undo: "Última camada desfeita", remove: REMOVE_DONE };
const CONFLICT = "A edição mudou. Confira a camada atual antes de continuar.";

class HttpFailure extends Error {
  constructor(readonly status: number) { super(); }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`/api/v1/${path}`, { cache: "no-store", ...options });
  if (!response.ok) throw new HttpFailure(response.status);
  return await response.json() as T;
}

async function load(projectId: string, signal: AbortSignal): Promise<Session> {
  const path = `projects/${encodeURIComponent(projectId)}/edit-session`;
  let session = await request<Session | null>(path, { signal });
  if (session === null) {
    await request(path, { method: "POST", signal });
    session = await request<Session | null>(path, { signal });
  }
  if (!session || !Number.isSafeInteger(session.version) || session.version < 1) throw new Error();
  return { ...session, redo_available: session.redo_available };
}

function active(session: Session | undefined) {
  return session?.layers.find((layer) => layer.active && layer.revision_id === session.active_revision_id);
}

function submit(session: Session, action: Action, commandId: string, target?: string) {
  if (action === "remove") {
    return request<Receipt>(`edit-revisions/${encodeURIComponent(String(target))}/remove`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: removeBody(commandId, session.version),
    });
  }
  const path = action === "undo" || action === "redo"
    ? `edit-sessions/${encodeURIComponent(session.session_id)}/${action}`
    : `edit-revisions/${encodeURIComponent(String(session.active_revision_id))}/decisions`;
  return request<Receipt>(path, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ command_id: commandId, expected_version: session.version, ...(action === "undo" || action === "redo" ? {} : { action }) }),
  });
}

function failure(error: unknown) {
  if (error instanceof HttpFailure) {
    if (error.status === 403 || error.status === 404) return "Não foi possível acessar a sessão.";
    if (error.status === 503) return "Serviço indisponível no momento.";
  }
  return "Não foi possível atualizar a edição.";
}

function validateSnapshot(next: Session, receipt?: Receipt) {
  if (!receipt) return;
  if (receipt.session_id !== next.session_id || next.version < receipt.version ||
      (next.version === receipt.version && receipt.active_revision_id !== next.active_revision_id)) throw new Error();
}

function useSession({ projectId, onOverlay, unavailable }: Props) {
  const [session, setSession] = useState<Session>();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [source, setSource] = useState<OverlayTileSource | null>(null);
  const notify = useEffectEvent(onOverlay);
  useEffect(() => { notify(source); }, [source]);
  const controller = useRef<AbortController | null>(null);

  const missing = (item: Layer) => unavailable?.has(item.revision_id) === true;
  async function refresh(receipt?: Receipt) {
    controller.current?.abort();
    controller.current = new AbortController();
    const { signal } = controller.current;
    setError("");
    setLoading(true);
    try {
      const next = await load(projectId, signal);
      if (signal.aborted) return;
      validateSnapshot(next, receipt);
      const layer = active(next);
      setSession({ ...next, layers: next.layers.map((item) => ({
        ...item, unavailable: missing(item),
      })) });
      setSource(null);
      if (layer?.accepted && layer.overlay_id && !missing(layer)) {
        const published = await publishOverlayTiles(projectId, layer.overlay_id);
        signal.throwIfAborted();
        setSource(published);
      }
    } catch (reason) {
      if (!signal.aborted) {
        setSession(undefined);
        setSource(null);
        setError(failure(reason));
      }
    } finally {
      if (!signal.aborted) setLoading(false);
    }
  }
  useEffect(() => {
    void refresh();
    return () => { controller.current?.abort(); };
  }, [projectId]);
  return { session, loading, error, refresh, source };
}

function doneMessage(action: Action, session: Session, receipt: Receipt) {
  if (action !== "redo") return success[action];
  if (!receipt.revision_id) return REDO_MSG.nothing;
  return REDO_MSG.done(session.layers.find((l) => l.revision_id === receipt.revision_id)?.layer_order);
}

async function recover(reason: unknown, action: Action, refresh: () => Promise<void>) {
  if (!(reason instanceof HttpFailure && reason.status === 409)) return failure(reason);
  await refresh();
  return action === "redo" ? REDO_MSG.conflict : CONFLICT;
}

function useActions({ session, refresh }: ReturnType<typeof useSession>) {
  const [busy, setBusy] = useState<Action | null>(null);
  const [message, setMessage] = useState("");
  const [retryTarget, setRetryTarget] = useState<string | null>(null);
  const undoId = useRef<{ target: string; id: string } | null>(null);
  const pending = useRef(false);
  const redoId = useRedoCommandId();
  const removeId = useRemoveCommandId();
  async function run(action: Action, id: string, target?: string) {
    if (!session || pending.current) throw new Error();
    pending.current = true;
    setBusy(action);
    setRetryTarget(null);
    setMessage("");
    try {
      const receipt = await submit(session, action, id, target);
      undoId.current = null; redoId.clear(); removeId.clear();
      await refresh(receipt);
      setMessage(doneMessage(action, session, receipt));
      return receipt;
    } catch (reason) {
      setMessage(await recover(reason, action, refresh));
      if (action === "undo") setRetryTarget(session.active_revision_id);
      throw reason;
    } finally {
      pending.current = false;
      setBusy(null);
    }
  }

  const decide: Decide = async (action, { commandId }) => {
    const { status = "", version, variation_count: variationCount = 0 } = await run(action, commandId);
    return { status, version, variationCount };
  };
  function undo() {
    const target = session?.active_revision_id;
    if (!target) return;
    if (undoId.current?.target !== target) undoId.current = { target, id: crypto.randomUUID() };
    void run("undo", undoId.current.id).catch(() => undefined);
  }
  function redo() {
    if (session) void run("redo", redoId.next(session)).catch(() => undefined);
  }
  function remove(revisionId: string) {
    if (session) void run("remove", removeId.next(session, revisionId), revisionId).catch(() => undefined);
  }
  const retryUndo = retryTarget !== null && retryTarget === session?.active_revision_id;
  return { busy, message, retryUndo, decide, undo, redo, remove };
}

function statusText(error: string, loading: boolean, message: string, layer?: Layer) {
  if (error) return error;
  if (loading) return "Carregando edição…";
  return message || (layer ? "" : "Nenhuma camada ativa para revisar.");
}

function useFocusRestore(locked: boolean) {
  const status = useRef<HTMLParagraphElement>(null);
  const focus = useRef<HTMLElement | null>(null);
  useEffect(() => {
    if (!locked && focus.current) {
      const target = focus.current;
      focus.current = null;
      if (target.isConnected && !target.matches(":disabled")) target.focus();
      else status.current?.focus();
    }
  }, [locked]);
  return { status, focus };
}

interface ActionsProps {
  layer: Layer;
  session: Session;
  locked: boolean;
  busy: Action | null;
  retryUndo: boolean;
  decide: Decide;
  undo: () => void;
}

function LayerActions({ layer, session, locked, busy, retryUndo, decide, undo }: ActionsProps) {
  return (
    <fieldset disabled={locked} key={layer.revision_id}>
      {!layer.accepted && <PreviewBeforeAccept revisionId={layer.revision_id} version={session.version}
        beforeUrl={layer.before_ref} afterUrl={layer.after_ref} decide={decide} />}
      {layer.overlay_id !== null && <div className="geo-history-undo">
        <button type="button" aria-busy={busy === "undo"} onClick={undo}>
          {busy === "undo" && <span className="geo-history-spin" aria-hidden="true" />}Desfazer
        </button>
        {retryUndo && <button type="button" onClick={undo}>Tentar novamente</button>}
      </div>}
    </fieldset>
  );
}

interface RedoSlotProps { session: Session; layer: Layer | undefined; locked: boolean; busy: boolean; redo: () => void }

function RedoSlot({ session, layer, locked, busy, redo }: RedoSlotProps) {
  if (!session.redo_available && !layer?.overlay_id) return null;
  return <fieldset disabled={locked}>
    <RedoControl available={session.redo_available} locked={locked} busy={busy} redo={redo} />
  </fieldset>;
}

interface TailProps {
  session: Session;
  layer: Layer | undefined;
  source: OverlayTileSource | null;
  locked: boolean;
  busy: Action | null;
  onOverlay: Props["onOverlay"];
  remove: (revisionId: string) => void;
  redo: () => void;
}

function HistoryTail({ session, layer, source, locked, busy, onOverlay, remove, redo }: TailProps) {
  return <>
    <HistoricoVisual layers={session.layers} activeId={layer?.revision_id} source={source} snapshot={session}
      locked={locked} removingBusy={busy === "remove"} onOverlay={onOverlay} onRemove={remove} />
    <RedoSlot session={session} layer={layer} locked={locked} busy={busy === "redo"} redo={redo} />
  </>;
}

export function UndoPanel(props: Props) {
  const history = useSession(props);
  const { session, loading, error, refresh, source } = history;
  const { busy, message, retryUndo, decide, undo, redo, remove } = useActions(history);
  const layer = active(session);
  const locked = loading || busy !== null;
  const { status, focus } = useFocusRestore(locked);
  return (
    <section aria-label="Histórico de edição" className="geo-history" aria-busy={locked}
      onClickCapture={(event) => { if (event.target instanceof HTMLElement) focus.current = event.target.closest("button"); }}>
      <style>{STYLE}</style>
      <p role={error ? "alert" : "status"} aria-live={error ? undefined : "polite"} ref={status} tabIndex={-1}>
        {statusText(error, loading && !busy, message, layer)}
      </p>
      {error && <button type="button" onClick={() => { void refresh(); }}>Tentar novamente</button>}
      {layer && session && <LayerActions layer={layer} session={session} locked={locked} busy={busy}
        retryUndo={retryUndo} decide={decide} undo={undo} />}
      {session && <HistoryTail session={session} layer={layer} source={source} locked={locked} busy={busy}
        onOverlay={props.onOverlay} remove={remove} redo={redo} />}
    </section>
  );
}

const STYLE = `${HISTORICO_STYLE}
.geo-history,.geo-history fieldset{min-width:0;margin:0;border:0;padding:0;overflow-wrap:anywhere}
.geo-history-undo{border-top:1px solid var(--geo-border);margin-top:var(--geo-gap);padding-block:var(--geo-gap)}
.geo-history-redo{padding-block:var(--geo-gap)}
.geo-history-hint{margin-left:var(--geo-gap);color:var(--geo-fg)}
.geo-history>button,.geo-history-undo button,.geo-history-redo button{min-height:var(--geo-touch);max-width:100%;font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-muted);border-radius:var(--geo-radius);padding:0 var(--geo-gap);cursor:pointer}
.geo-history button:disabled{cursor:wait;opacity:.65}
.geo-history :focus-visible{outline:3px solid var(--geo-focus);outline-offset:2px}
.geo-history-spin{display:inline-block;width:1em;height:1em;margin-right:calc(var(--geo-gap)/2);border:2px solid currentColor;border-top-color:transparent;border-radius:50%;animation:geo-history-spin .8s linear infinite}
@keyframes geo-history-spin{to{transform:rotate(360deg)}}
`;
