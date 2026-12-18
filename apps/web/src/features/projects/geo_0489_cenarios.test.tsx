import { useEffect } from "react";
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import HomePage from "../../app/page";
import type { MapViewProps } from "./geo_0302_integrar_mapa";
import type { CacheAoiPanelProps } from "../editing/geo_0701_cache_aoi_painel";
import { LAST_SCENARIO, PROJECTS_URL } from "./geo_0901_projeto_ativo";
import { pngFilename, scenarioInput, ScenarioPanel, useScenarios } from "./geo_0489_cenarios";

const a = { project_id: crypto.randomUUID(), name: "Vale", archived_at: null };
const b = { ...a, project_id: crypto.randomUUID(), name: "Serra" };
const base = { preload_id: "b".repeat(32), bbox: [-50,-20,-49,-19] as const, zoom: 7, base_layer: "geo-background" };
const view = { center: [-49.5,-19.5] as [number, number], zoom: 7.25, rotation: 15 };
const layer = { revision_id: crypto.randomUUID(), model_id: "Relevo", layer_order: 1, available: false,
  created_at: "2026-03-01T00:00:00Z", accepted: true, active: true, removed: false, overlay_id: crypto.randomUUID() };
const photo = { view, base_ref: { ...base, base_layer: "geo-xyz", available: true }, layers: [layer], created_at: layer.created_at };
const session = { session_id: crypto.randomUUID(), version: 2, layers: [], active_revision_id: null };
const api = vi.fn<typeof fetch>();
const missing = () => new Response(null, { status: 404 });
const button = (name: string) => screen.getByRole("button", { name });
const row = (name: string) => within(screen.getByRole("article", { name }));
const click = (name: string) => fireEvent.click(button(name));

vi.mock("./geo_0302_integrar_mapa", () => ({
  parseXyzUrl: () => "xyz",
  MapView({ initialView, onViewChange }: MapViewProps) {
    useEffect(() => { onViewChange?.(initialView ?? view); }, [initialView, onViewChange]);
    return <>
      <button onClick={() => { onViewChange?.({ ...view, rotation: 17 }); }}>Girar mapa</button>
      <button onClick={() => { onViewChange?.({ ...view, zoom: 31 }); }}>Vista inválida</button>
    </>;
  },
}));
vi.mock("../editing/geo_0701_cache_aoi_painel", () => ({
  CacheAoiPanel: ({ onReady }: CacheAoiPanelProps) => <button onClick={() => { onReady?.(base); }}>Preparar</button>,
}));

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  vi.useRealTimers();
  api.mockReset();
  localStorage.removeItem(LAST_SCENARIO);
});

async function start() {
  vi.stubGlobal("fetch", api);
  api.mockResolvedValueOnce(Response.json([a,b,{ ...a, name: "Antigo", archived_at: layer.created_at }]))
    .mockResolvedValueOnce(missing()).mockResolvedValueOnce(Response.json(photo))
    .mockResolvedValueOnce(Response.json(session));
  render(<HomePage />);
  await screen.findByText("Vale · Ativo");
  await waitFor(() => { expect(api).toHaveBeenCalledTimes(4); });
}

it("ordena pela última foto e abre a sessão correta sem publicar camada indisponível", async () => {
  await start();
  fireEvent.click(screen.getByRole("switch", { name: "Grade de referência" }));
  expect(screen.getAllByRole("article").map((el) => el.getAttribute("aria-label"))).toEqual(["Serra","Vale"]);
  expect(row("Vale").getByText(/Nunca salvo/)).toBeInTheDocument();
  api.mockResolvedValueOnce(Response.json(photo))
    .mockResolvedValueOnce(Response.json({ ...session, layers: [layer], active_revision_id: layer.revision_id }));
  fireEvent.click(row("Serra").getByText("Abrir"));
  await screen.findByText("Serra · Ativo");
  await waitFor(() => { expect(screen.getByRole("radio", { name: "Mapa base XYZ" })).toBeChecked(); });
  expect(await within(screen.getByRole("region", { name: "Histórico de edição" })).findByText(/Indisponível/)).toBeInTheDocument();
  expect(api.mock.calls.slice(4).map(([path]) => path)).toEqual([
    `${PROJECTS_URL}/${b.project_id}/scenario`, `${PROJECTS_URL}/${b.project_id}/edit-session`,
  ]);
  expect(localStorage.getItem(LAST_SCENARIO)).toBe(b.project_id);
});

it("envia só a área pronta e a vista real, bloqueia repetição e usa a versão do servidor", async () => {
  await start();
  click("Preparar");
  click("Girar mapa");
  const pending = Promise.withResolvers<Response>();
  api.mockReturnValueOnce(pending.promise);
  click("Salvar cenário");
  expect(button("Salvar cenário")).toBeDisabled();
  expect(api.mock.calls[4]?.[0]).toBe(`${PROJECTS_URL}/${a.project_id}/scenario`);
  expect(JSON.parse(api.mock.calls[4]?.[1]?.body as string)).toEqual({ base_ref: base, view: { ...view, rotation: 17 } });
  pending.resolve(Response.json({ version: 23, created_at: "2026-12-01T00:00:00Z" }));
  expect(await screen.findByText("Cenário salvo (versão 23)")).toHaveAttribute("aria-live", "polite");
  expect(button("Salvar cenário")).toBeEnabled();
  click("Girar mapa");
  api.mockResolvedValueOnce(missing()).mockResolvedValueOnce(Response.json(session));
  fireEvent.click(row("Serra").getByText("Abrir"));
  await screen.findByText("Serra · Ativo");
});

it("só avisa ao trocar com vista alterada e permite cancelar", async () => {
  await start();
  click("Girar mapa");
  fireEvent.click(row("Serra").getByText("Abrir"));
  expect(screen.getByRole("dialog")).toHaveTextContent("As edições ficam no histórico");
  click("Cancelar");
  expect(button("Abrir Serra")).toHaveFocus();
  expect(api).toHaveBeenCalledTimes(4);
  expect(localStorage.getItem(LAST_SCENARIO)).toBe(a.project_id);
});

it("cria com o nome, valida a renomeação e confirma o arquivamento", async () => {
  await start();
  const project = { ...a, name: "Lago", project_id: crypto.randomUUID() };
  api.mockResolvedValueOnce(Response.json(project)).mockResolvedValueOnce(Response.json(session))
    .mockResolvedValueOnce(Response.json({ ...project, name: "Rio" }))
    .mockResolvedValueOnce(Response.json(photo)).mockResolvedValueOnce(Response.json(project)).mockResolvedValueOnce(Response.json(session));
  click("Novo cenário");
  const enter = (value: string) => fireEvent.change(screen.getByLabelText("Nome do cenário"), { target: { value } });
  enter("Lago");
  click("Criar cenário");
  await screen.findByText("Lago · Ativo");
  expect(screen.getByRole("region", { name: "Cenários" })).toHaveFocus();
  expect(api.mock.calls[4]?.[1]?.body).toBe('{"name":"Lago"}');
  click("Renomear Lago");
  enter(" ");
  click("Salvar nome");
  expect(screen.getByLabelText("Nome do cenário")).toHaveAccessibleDescription("Informe o nome do cenário.");
  enter("Rio");
  click("Salvar nome");
  await screen.findByText("Rio · Ativo");
  expect(api.mock.calls[6]?.[1]?.method).toBe("PATCH");
  expect(button("Renomear Rio")).toHaveFocus();
  click("Arquivar Rio");
  expect(screen.getByRole("dialog")).toHaveTextContent("Rio");
  click("Confirmar arquivamento");
  await waitFor(() => { expect(screen.queryByRole("article", { name: "Rio" })).toBeNull(); });
  expect(api.mock.calls[8]?.[0]).toBe(`${PROJECTS_URL}/${project.project_id}/archive`);
});

it.each([
  { zoom: 31 }, { zoom: 1.5 }, { zoom: -1 }, { bbox: [1,2,1,4] as const }, { bbox: [1,3,2,2] as const },
  { bbox: [-181,0,0,1] as const }, { asset_id: a.project_id }, { preload_id: "" }, { base_layer: "custom" },
])("rejeita base inválida %j", (change) => {
  expect(() => scenarioInput({ ...base, ...change }, view)).toThrow("Base ou vista inválida.");
});

it.each([{ rotation: 181 }, { zoom: -1 }, { zoom: 31 }, { rotation: NaN }])("rejeita vista inválida %j", (change) => {
  expect(() => scenarioInput(base, { ...view, ...change })).toThrow("Base ou vista inválida.");
});


it("restaura o cenário lembrado e exige confirmação só ao mudar a base", async () => {
  localStorage.setItem(LAST_SCENARIO, b.project_id);
  vi.stubGlobal("fetch", api);
  api.mockResolvedValueOnce(Response.json([a,b])).mockResolvedValueOnce(missing())
    .mockResolvedValueOnce(Response.json(photo)).mockResolvedValueOnce(Response.json(session))
    .mockResolvedValueOnce(missing()).mockResolvedValueOnce(Response.json(session));
  render(<HomePage />);
  await waitFor(() => { expect(button("Salvar cenário")).toBeEnabled(); });
  expect(api.mock.calls[3]?.[0]).toBe(`${PROJECTS_URL}/${b.project_id}/edit-session`);
  fireEvent.click(screen.getByRole("radio", { name: "Fundo plano" }));
  fireEvent.click(row("Vale").getByText("Abrir"));
  click("Abrir sem salvar");
  await screen.findByText("Vale · Ativo");
  expect(localStorage.getItem(LAST_SCENARIO)).toBe(a.project_id);
});

it("mantém a ação de criar acessível depois de arquivar o último cenário", async () => {
  vi.stubGlobal("fetch", api);
  api.mockResolvedValueOnce(Response.json([a])).mockResolvedValueOnce(missing())
    .mockResolvedValueOnce(Response.json(session)).mockResolvedValueOnce(Response.json({ ...a, archived_at: layer.created_at }));
  render(<HomePage />);
  await screen.findByText("Vale · Ativo");
  click("Arquivar Vale");
  click("Confirmar arquivamento");
  await screen.findByText("Nenhum cenário ativo.");
  expect(screen.getByRole("region", { name: "Cenários" })).toHaveFocus();
  const empty = within(screen.getByRole("group", { name: "Lista vazia" }));
  fireEvent.click(empty.getByRole("button", { name: "Novo cenário" }));
  expect(screen.getByLabelText("Nome do cenário")).toHaveFocus();
  expect(localStorage.getItem(LAST_SCENARIO)).toBeNull();
});

it.each(["Novo cenário", "Renomear Vale", "Arquivar Serra"])("Escape devolve foco a %s", async (name) => {
  await start();
  click(name);
  fireEvent.keyDown(screen.getByRole("dialog"), { key: "Escape" });
  expect(button(name)).toHaveFocus();
});

it("explica a vista inválida no painel sem enviar a foto", async () => {
  await start();
  click("Preparar");
  click("Vista inválida");
  click("Salvar cenário");
  expect(await screen.findByText("Base ou vista inválida.")).toHaveAttribute("role", "alert");
  expect(api).toHaveBeenCalledTimes(4);
});

const exportLabel = "Exportar PNG";
const notice = "A imagem leva o aviso da fonte.";
const png = () => new Response("pixels", { headers: { "Content-Type": "image/png" } });

function downloads() {
  const create = vi.fn(() => "blob:png");
  const revoke = vi.fn();
  vi.stubGlobal("URL", class extends URL {
    static override createObjectURL = create;
    static override revokeObjectURL = revoke;
  });
  const download = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => undefined);
  return { create, revoke, download };
}

it("sanitiza o nome do PNG e usa a data UTC", () => {
  const date = new Date("2026-03-01T22:00:00-03:00");
  expect(pngFilename(' Vale<>:"/\\|?*\nSul. ', date)).toBe("Vale__________Sul_2026-03-02.png");
  expect(pngFilename(" ", date)).toBe("cenario_2026-03-02.png");
});

it("exporta uma vez por clique com a base ativa, aviso único e nome do cenário", async () => {
  const { create, revoke, download } = downloads();
  await start();
  expect(button(exportLabel)).toBeDisabled();
  click("Preparar");
  fireEvent.click(screen.getByRole("radio", { name: "Mapa base XYZ" }));
  expect(button(exportLabel)).toBeDisabled();
  click("Preparar");
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(new Date("2026-03-02T01:00:00Z"));
  const pending = Promise.withResolvers<Response>();
  api.mockReturnValueOnce(pending.promise).mockResolvedValueOnce(png());
  click(exportLabel);
  expect(screen.getByText(notice)).toHaveAttribute("role", "status");
  expect(button("Exportando...")).toBeDisabled();
  click("Exportando...");
  click("Girar mapa");
  expect(api).toHaveBeenCalledTimes(5);
  expect(api.mock.calls[4]?.[0]).toBe(PROJECTS_URL + "/" + a.project_id + "/exports/png");
  expect(api.mock.calls[4]?.[1]).toMatchObject({ method: "POST", headers: { "Content-Type": "application/json" } });
  expect(JSON.parse(api.mock.calls[4]?.[1]?.body as string)).toEqual({ ...base, base_layer: "geo-xyz" });
  expect(create).not.toHaveBeenCalled();
  pending.resolve(png());
  expect(await screen.findByText(/Download iniciado: Vale_2026-03-02.png/)).toHaveAttribute("role", "status");
  expect(download.mock.contexts[0]).toMatchObject({ download: "Vale_2026-03-02.png", href: "blob:png" });
  expect(revoke).toHaveBeenCalledWith("blob:png");
  click(exportLabel);
  expect(screen.queryByText(notice)).toBeNull();
  await waitFor(() => { expect(download).toHaveBeenCalledTimes(2); });
  expect(revoke).toHaveBeenCalledTimes(2);
});

const generic = "Não foi possível exportar o PNG. Tente novamente.";
it.each([
  [403, "A fonte Fundo plano nao permite exportar a composicao."],
  [409, "Alguma camada esta indisponivel; confira o historico."],
  [422, "Area grande demais para exportar; reduza a area."],
  [404, generic], [503, generic], [200, generic],
] as const)("foca o erro %i sem iniciar download", async (status, message) => {
  const { create, download } = downloads();
  await start();
  click("Preparar");
  api.mockResolvedValueOnce(Response.json({}, { status, headers: { "Content-Type": "application/problem+json" } }));
  click(exportLabel);
  const error = await screen.findByText(message);
  expect(error).toHaveAttribute("role", "alert");
  expect(screen.queryByText(notice)).toBeNull();
  expect(error).toHaveFocus();
  expect(create).not.toHaveBeenCalled();
  expect(download).not.toHaveBeenCalled();
  expect(button(exportLabel)).toBeEnabled();
});

it("libera a URL mesmo quando o navegador falha ao iniciar o download", async () => {
  const { revoke, download } = downloads();
  download.mockImplementationOnce(() => { throw new Error(); });
  await start();
  click("Preparar");
  api.mockResolvedValueOnce(png());
  click(exportLabel);
  await waitFor(() => { expect(screen.getByText(generic)).toHaveFocus(); });
  expect(screen.queryByText(notice)).toBeNull();
  expect(revoke).toHaveBeenCalledWith("blob:png");
});

it("usa texto neutro no 403 quando o painel não recebe o nome da fonte", async () => {
  function Panel() {
    return <ScenarioPanel library={useScenarios()} area={base} base={base.base_layer} view={view} />;
  }
  const { create } = downloads();
  vi.stubGlobal("fetch", api);
  api.mockResolvedValueOnce(Response.json([a])).mockResolvedValueOnce(missing())
    .mockResolvedValueOnce(Response.json({ source_id: base.base_layer }, { status: 403 }));
  render(<Panel />);
  await screen.findByText("Vale · Ativo");
  click(exportLabel);
  expect(await screen.findByRole("alert")).toHaveTextContent("Esta fonte nao permite exportar a composicao.");
  expect(screen.queryByText(notice)).toBeNull();
  expect(create).not.toHaveBeenCalled();
});
