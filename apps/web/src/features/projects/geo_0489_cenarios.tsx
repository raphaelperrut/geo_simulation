"use client";

import { useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import type { Bbox, ReadyArea } from "../editing/geo_0701_cache_aoi_painel";
import type { MapCamera } from "./geo_0302_integrar_mapa";
import { FLAT_LAYER_ID, SATELLITE_LAYER_ID, XYZ_LAYER_ID } from "./geo_0305_painel_de_camadas";
import { isProject, isProjectId, PROJECTS_URL, rememberProject, useActiveProject, type Project } from "./geo_0901_projeto_ativo";

interface Base {
  preload_id?: string;
  artifact_id?: string;
  asset_id?: string;
  bbox: Bbox;
  zoom: number;
  base_layer: string;
}
interface Snapshot {
  created_at: string;
  view: MapCamera;
  base_ref: Base & { available: boolean };
  layers: { revision_id: string; available: boolean; model_id: string }[];
}
type Row = Project & { date?: string | null | undefined };
type Opened = { id: string; snapshot: Snapshot | null };
const url = (id: string) => `${PROJECTS_URL}/${id}/scenario`;
const json = (body: unknown, method = "POST") => ({
  method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
});

const size = (values: readonly number[]) => values.length;
function bounds([w, s, e, n]: Bbox) {
  return [w,s,e,n].every(Number.isFinite) && w >= -180 && w < e && e <= 180 && s >= -90 && s < n && n <= 90;
}
const validZoom = (zoom: number) => Number.isFinite(zoom) && zoom >= 0 && zoom <= 30;
function validCamera({ center, zoom, rotation }: MapCamera) {
  return size(center) === 2 && center.every(Number.isFinite) && Math.abs(center[0]) <= 180 &&
    Math.abs(center[1]) <= 90 && validZoom(zoom) && Number.isFinite(rotation) && Math.abs(rotation) <= 180;
}

function oneReference({ preload_id, artifact_id, asset_id }: Base) {
  const refs = [preload_id, artifact_id, asset_id].filter((id) => id != null);
  const validId = preload_id != null ? /^[a-f0-9]{32}$/.test(preload_id) : isProjectId(artifact_id ?? asset_id);
  return refs.length === 1 && validId;
}

class InvalidScenario extends Error {}

// Reconstrói a entrada sem propagar available, camadas ou campos extras do GET.
export function scenarioInput(base: Base, view: MapCamera) {
  const { bbox, zoom, base_layer, preload_id, artifact_id, asset_id } = base;
  if (!oneReference(base) || size(bbox) !== 4 || !bounds(bbox) || !Number.isInteger(zoom) ||
      !validZoom(zoom) || ![FLAT_LAYER_ID, XYZ_LAYER_ID, SATELLITE_LAYER_ID].includes(base_layer) || !validCamera(view)) {
    throw new InvalidScenario("Base ou vista inválida.");
  }
  const ref = preload_id ? { preload_id } : artifact_id ? { artifact_id } : { asset_id };
  return { base_ref: { ...ref, bbox, zoom, base_layer }, view: { center: view.center, zoom: view.zoom, rotation: view.rotation } };
}

async function latest(id: string) {
  const response = await fetch(url(id), { cache: "no-store" });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error();
  const photo = await response.json() as Snapshot;
  scenarioInput(photo.base_ref, photo.view);
  if (!Array.isArray(photo.layers) || !Number.isFinite(Date.parse(photo.created_at))) throw new Error();
  return photo;
}

async function changeProject(project: Project | undefined, name: string) {
  const response = project
    ? await fetch(`${PROJECTS_URL}/${project.project_id}`, json({ name }, "PATCH"))
    : await fetch(PROJECTS_URL, json({ name }));
  if (!response.ok) throw new Error();
  const result: unknown = await response.json();
  if (!isProject(result) || result.archived_at !== null) throw new Error();
  return result;
}

const time = (row: Row) => row.date ? Date.parse(row.date) : -Infinity;

function useInitialScenarios() {
  const initial = useActiveProject();
  const [rows, setRows] = useState<Row[]>([]);
  const [opened, setOpened] = useState<Opened>();

  function date(id: string, value: string | null) {
    setRows((items) => items.map((item) => item.project_id === id ? { ...item, date: value } : item));
  }
  useEffect(() => {
    if (initial.status !== "ready") return;
    let current = true;
    setRows(initial.projects);
    for (const { project_id: id } of initial.projects) {
      void latest(id).then((snapshot) => {
        if (!current) return;
        date(id, snapshot?.created_at ?? null);
        if (id === initial.projectId) {
          rememberProject(id);
          setOpened({ id, snapshot });
        }
      }).catch(() => { if (current) date(id, ""); });
    }
    return () => { current = false; };
  }, [initial]);

  return { initial, rows, setRows, opened, setOpened, date };
}

export function useScenarios() {
  const { initial, rows, setRows, opened, setOpened, date } = useInitialScenarios();
  const [generation, setGeneration] = useState(0);
  function activate(next?: Opened) {
    rememberProject(next?.id);
    setOpened(next);
    setGeneration((value) => value + 1);
  }
  async function open(id: string) {
    const snapshot = await latest(id);
    date(id, snapshot?.created_at ?? null);
    activate({ id, snapshot });
  }
  async function archive(id: string) {
    const next = rows.find((row) => row.project_id !== id)?.project_id;
    const switchActive = id === opened?.id;
    const snapshot = switchActive && next ? await latest(next) : null;
    const response = await fetch(`${PROJECTS_URL}/${id}/archive`, { method: "POST" });
    if (!response.ok) throw new Error();
    setRows((items) => items.filter((row) => row.project_id !== id));
    if (switchActive) activate(next ? { id: next, snapshot } : undefined);
  }
  async function nameProject(project: Project | undefined, name: string) {
    const result = await changeProject(project, name);
    if (project) {
      setRows((items) => items.map((item) => item.project_id === project.project_id ? { ...item, ...result } : item));
    } else {
      setRows((items) => [...items, { ...result, date: null }]);
      activate({ id: result.project_id, snapshot: null });
    }
  }
  const loading = initial.status === "loading" || (generation === 0 && initial.status === "ready" &&
    !opened && rows.find((item) => item.project_id === initial.projectId)?.date === undefined);
  return { initial, opened, generation, loading, rows: [...rows].sort((a,b) => time(b) - time(a)), date, open, archive, nameProject };
}

type Library = ReturnType<typeof useScenarios>;
interface PanelProps {
  library: Library;
  baseName?: string | undefined;
  area: ReadyArea | undefined;
  base: string | undefined;
  view: MapCamera | undefined;
}

function Stamp({ date }: Pick<Row, "date">) {
  if (date === undefined) return <span className="geo-stamp" aria-busy="true">Carregando data…</span>;
  const label = date === null ? "Nunca salvo" : date ? new Date(date).toLocaleString("pt-BR") : "Falha ao carregar";
  return <span className="geo-stamp"><span aria-hidden="true">◷</span> Última alteração<br />{label}</span>;
}

type Intent = { kind: "new" } | { kind: "rename" | "archive" | "open"; row: Row };
function Prompt({ intent, error, busy, cancel, confirm }: {
  intent: Intent; error: string; busy: boolean; cancel: () => void; confirm: (name: string) => void;
}) {
  const id = useId();
  const form = useRef<HTMLFormElement>(null);
  useEffect(() => { form.current?.querySelector<HTMLElement>("input,button")?.focus(); }, []);
  const labels = { new: "Criar cenário", rename: "Salvar nome", archive: "Confirmar arquivamento", open: "Abrir sem salvar" };
  const naming = intent.kind === "new" || intent.kind === "rename";
  return <form ref={form} role="dialog" onKeyDown={(event) => { if (event.key === "Escape" && !busy) cancel(); }} aria-label={labels[intent.kind]} onSubmit={(event) => {
    event.preventDefault();
    const name = new FormData(event.currentTarget).get("name");
    confirm(typeof name === "string" ? name.trim() : "");
  }}>
    {intent.kind === "archive" && <p>Arquivar “{intent.row.name}”? O histórico será preservado. Este painel não permite desarquivar.</p>}
    {intent.kind === "open" && <p>A vista do mapa mudou. Abrir “{intent.row.name}” sem salvar a vista? As edições ficam no histórico.</p>}
    {naming && <label>Nome do cenário<input name="name" defaultValue={intent.kind === "rename" ? intent.row.name : ""}
      aria-invalid={!!error} aria-describedby={id} /></label>}
    <span id={id} role="alert">{error}</span>
    <button type="submit" disabled={busy}>{labels[intent.kind]}</button>
    <button type="button" disabled={busy} onClick={cancel}>Cancelar</button>
  </form>;
}

function signature(view: MapCamera | undefined, base: string | undefined) {
  return JSON.stringify([base, view?.center, view?.zoom, view?.rotation]);
}

function preparedBase(area: ReadyArea | undefined, base: string | undefined) {
  if (area?.preload_id && base) return { ...area, preload_id: area.preload_id, base_layer: base };
  return undefined;
}

function useSave({ library, base, view, area }: PanelProps) {
  const { opened } = library;
  const previous = opened?.snapshot?.base_ref;
  const [saved, setSaved] = useState<string>();
  const [first, setFirst] = useState<string>();
  const current = signature(view, base);
  useEffect(() => { if (view && opened && !first) setFirst(current); }, [current, first, opened, view]);
  const ref = preparedBase(area, base) ?? previous;
  const canSave = !!ref && ref.base_layer === base && !!view;
  async function save() {
    if (!opened || !view || !ref) throw new Error();
    const response = await fetch(url(opened.id), json(scenarioInput(ref, view)));
    if (!response.ok) throw new Error();
    const result = await response.json() as { version: number; created_at: string };
    if (!Number.isSafeInteger(result.version)) throw new Error();
    library.date(opened.id, result.created_at);
    setSaved(current);
    return `Cenário salvo (versão ${String(result.version)})`;
  }
  return { canSave, ref, save, dirty: !!first && current !== (saved ?? first) };
}

function usePanelFocus(generation: number, locked: boolean) {
  const section = useRef<HTMLElement>(null);
  const origin = useRef<HTMLButtonElement | null>(null);
  useEffect(() => {
    if (locked || !origin.current) return;
    const target = origin.current.isConnected ? origin.current : section.current;
    origin.current = null;
    target?.focus();
  }, [locked]);

  // A troca de projeto remonta o workspace, inclusive o painel lateral.
  useLayoutEffect(() => {
    if (!generation) return;
    section.current?.focus();
    if (document.activeElement !== section.current) {
      section.current?.closest(".geo-shell")?.querySelector<HTMLButtonElement>(".geo-drawer-toggle")?.focus();
    }
  }, [generation]);

  return { section, origin };
}

function useActions(props: PanelProps) {
  const { library } = props;
  const { canSave, ref, save, dirty } = useSave(props);
  const [intent, setIntent] = useState<Intent>();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const { section, origin } = usePanelFocus(library.generation, !!intent || busy);
  function prompt(next?: Intent, trigger?: HTMLButtonElement) {
    if (trigger) origin.current = trigger;
    setError("");
    setMessage("");
    setIntent(next);
  }
  async function run(action: () => Promise<unknown>) {
    setBusy(true);
    setMessage("");
    setError("");
    try {
      const result = await action();
      setMessage(typeof result === "string" ? result : "");
      setIntent(undefined);
    } catch (cause) {
      setError(cause instanceof InvalidScenario ? cause.message : "Não foi possível concluir a ação. Confira os dados e tente novamente.");
    } finally {
      setBusy(false);
    }
  }
  function confirm(name: string) {
    if (!intent) return;
    if (intent.kind === "open") void run(() => library.open(intent.row.project_id));
    else if (intent.kind === "archive") void run(() => library.archive(intent.row.project_id));
    else if (!name) setError("Informe o nome do cenário.");
    else void run(() => library.nameProject(intent.kind === "rename" ? intent.row : undefined, name));
  }
  function open(row: Row, trigger: HTMLButtonElement) {
    if (dirty) prompt({ kind: "open", row }, trigger);
    else void run(() => library.open(row.project_id));
  }
  return { section, intent, prompt, busy, error, message, confirm, open, dirty, canSave, ref, save: () => { void run(save); } };
}

function Availability({ opened }: { opened: Library["opened"] }) {
  const photo = opened?.snapshot;
  if (!photo) return null;
  return <>
    {!photo.base_ref.available && <span>⚠ Base indisponível</span>}
    {photo.layers.filter((item) => !item.available).map((item) =>
      <small key={item.revision_id} style={{ opacity: 0.85 }}>⚠ {item.model_id} indisponível na foto</small>)}
  </>;
}

function ScenarioRows({ rows, opened, actions, locked }: Pick<Library,"rows" | "opened"> & {
  actions: ReturnType<typeof useActions>; locked: boolean;
}) {
  const { prompt, open } = actions;
  return rows.map((row) => <article key={row.project_id} aria-label={row.name} aria-current={row.project_id === opened?.id}>
      <strong>{row.name}{row.project_id === opened?.id && " · Ativo"}</strong>
      <Stamp date={row.date} />
      <button aria-label={`Abrir ${row.name}`} disabled={locked || row.date === undefined}
        onClick={(event) => { open(row, event.currentTarget); }}>Abrir</button>
      <button aria-label={`Renomear ${row.name}`} disabled={locked}
        onClick={(event) => { prompt({ kind: "rename", row }, event.currentTarget); }}>Renomear</button>
      <button aria-label={`Arquivar ${row.name}`} disabled={locked}
        onClick={(event) => { prompt({ kind: "archive", row }, event.currentTarget); }}>Arquivar</button>
    </article>);
}

function ScenarioPrompt({ actions, opened }: { actions: ReturnType<typeof useActions>; opened: Library["opened"] }) {
  const { intent, error, busy, confirm, prompt, dirty } = actions;
  if (!intent) return error ? <span role="alert">{error}</span> : null;
  const switching = intent.kind === "new" || (intent.kind === "archive" && intent.row.project_id === opened?.id);
  return <>
    {dirty && switching && <p>A vista do mapa mudou e não será salva. As edições ficam no histórico.</p>}
    <Prompt intent={intent} error={error} busy={busy} confirm={confirm} cancel={() => { prompt(); }} />
  </>;
}

export function pngFilename(name: string, date: Date) {
  const safe = Array.from(name, (char) => char.charCodeAt(0) < 32 || /[<>:"/\\|?*]/u.test(char) ? "_" : char)
    .join("").trim().replace(/[. ]+$/u, "");
  return (safe || "cenario") + "_" + date.toISOString().slice(0, 10) + ".png";
}

function exportError(status: number, source?: string) {
  switch (status) {
    case 403: return (source?.trim() ? "A fonte " + source.trim() : "Esta fonte") + " nao permite exportar a composicao.";
    case 409: return "Alguma camada esta indisponivel; confira o historico.";
    case 422: return "Area grande demais para exportar; reduza a area.";
    default: return "Não foi possível exportar o PNG. Tente novamente.";
  }
}

function isPng(response: Response) {
  return response.ok && response.headers.get("content-type")?.split(";")[0]?.trim().toLowerCase() === "image/png";
}

function downloadPng(blob: Blob, filename: string) {
  const link = document.createElement("a");
  const href = URL.createObjectURL(blob);
  try {
    link.href = href;
    link.download = filename;
    link.click();
  } finally {
    URL.revokeObjectURL(href);
  }
}

function ExportPng({ project, source, input }: {
  project: Row | undefined; source: string | undefined; input: Base | undefined;
}) {
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<"new" | "visible" | "seen">("new");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const alert = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => { if (error) alert.current?.focus(); }, [error]);

  async function start() {
    if (busy || !project || !input?.preload_id) return;
    const { preload_id, bbox, zoom, base_layer } = input;
    setBusy(true);
    setNotice((state) => state === "new" ? "visible" : "seen");
    setError("");
    setMessage("");
    try {
      const response = await fetch(PROJECTS_URL + "/" + project.project_id + "/exports/png",
        json({ preload_id, bbox, zoom, base_layer }));
      if (!isPng(response)) {
        setError(exportError(response.status, source));
        return;
      }
      const filename = pngFilename(project.name, new Date());
      downloadPng(await response.blob(), filename);
      setMessage("Download iniciado: " + filename);
    } catch {
      setError(exportError(0));
    } finally {
      setBusy(false);
    }
  }

  return <>
    <button disabled={busy || !project || !input?.preload_id} aria-busy={busy}
      onClick={() => { void start(); }}>{busy ? "Exportando..." : "Exportar PNG"}</button>
    {!error && notice === "visible" && <span role="status" aria-live="polite">A imagem leva o aviso da fonte.</span>}
    <span role="status" aria-live="polite">{busy ? "Exportando PNG…" : message}</span>
    {error && <span ref={alert} tabIndex={-1} role="alert">{error}</span>}
  </>;
}

function ScenarioOutputs({ library, baseName, actions, locked }: Pick<PanelProps, "library" | "baseName"> & {
  actions: ReturnType<typeof useActions>; locked: boolean;
}) {
  const { opened, rows } = library;
  const disabled = locked || !actions.canSave;
  const project = rows.find((row) => row.project_id === opened?.id);
  return <>
    <button disabled={disabled} onClick={actions.save}>Salvar cenário</button>
    <ExportPng project={project} source={baseName} input={disabled ? undefined : actions.ref} />
    {opened && !actions.canSave && <small>Pré-carregue uma área da base ativa para salvar e exportar.</small>}
  </>;
}

export function ScenarioPanel(props: PanelProps) {
  const { rows, opened, loading, initial } = props.library;
  const actions = useActions(props);
  const { intent, prompt, busy, message } = actions;
  const locked = busy || loading || !!intent;
  if (initial.status === "error") return <p role="status">{initial.message}</p>;
  const create = <button disabled={locked} onClick={(event) => { prompt({ kind: "new" }, event.currentTarget); }}>Novo cenário</button>;
  return <section ref={actions.section} tabIndex={-1} className="geo-scenarios" aria-label="Cenários">
    <style>{CSS}</style>
    <h2>Cenários</h2>
    {!loading && !rows.length
      ? <div role="group" aria-label="Lista vazia"><p>Nenhum cenário ativo.</p>{create}</div>
      : create}
    <ScenarioOutputs library={props.library} baseName={props.baseName} actions={actions} locked={locked} />
    <span aria-live="polite">{message}</span>
    <Availability opened={opened} />
    <ScenarioPrompt actions={actions} opened={opened} />
    {loading && <p role="status" aria-busy="true">Carregando projeto…</p>}
    <ScenarioRows rows={rows} opened={opened} actions={actions} locked={locked} />
  </section>;
}

const CSS = `
.geo-scenarios,.geo-scenarios :is(article,form,label,[role=group]){display:grid;gap:calc(var(--geo-gap)/2);min-width:0;overflow-wrap:anywhere}
.geo-scenarios :is(h2,p){margin:0}
.geo-scenarios :is(article,form){padding:calc(var(--geo-gap)/2);border:1px solid var(--geo-border);border-radius:var(--geo-radius)}
.geo-scenarios article{grid-template-columns:repeat(auto-fit,minmax(min(100%,6rem),1fr))}
.geo-scenarios :is(strong,.geo-stamp){grid-column:1/-1}
.geo-scenarios [aria-current=true]{border-color:var(--geo-accent-text);background:var(--geo-accent-soft)}
.geo-scenarios :is(button,input){box-sizing:border-box;min-width:0;min-height:var(--geo-touch);font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-muted);border-radius:var(--geo-radius);overflow-wrap:anywhere}
.geo-scenarios button:enabled{cursor:pointer}
.geo-scenarios button:disabled{color:var(--geo-muted);border-style:dashed}
.geo-scenarios:focus-visible,.geo-scenarios :focus-visible{outline:2px solid var(--geo-focus);outline-offset:2px}
.geo-scenarios [role=alert]{color:var(--geo-error)}
.geo-stamp{min-height:2lh;font-size:.875rem}
.geo-stamp[aria-busy]{background:var(--geo-accent-soft);border-radius:var(--geo-radius)}
`;
