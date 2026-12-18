import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import HomePage from "../../app/page";
import { UndoPanel } from "./geo_1702_undo";

vi.mock("../projects/geo_0302_integrar_mapa", () => ({
  parseXyzUrl: () => undefined,
  MapView: ({ layers, overlaySources }: { layers: { id: string }[]; overlaySources: Map<string, unknown> }) =>
    <div data-testid="map">{JSON.stringify([layers.map((layer) => layer.id), [...overlaySources.keys()]])}</div>,
}));

const projectId = crypto.randomUUID();
const sessionId = crypto.randomUUID();
const layer = { revision_id: crypto.randomUUID(), layer_order: 0, model_id: "engine-a", created_at: "2026-03-04T15:30:00Z", removed: false, active: true, accepted: false, overlay_id: crypto.randomUUID(),
  before_ref: "/before.png", after_ref: "/after.png" };
const draft = { session_id: sessionId, version: 7, active_revision_id: layer.revision_id, layers: [layer] };
const empty = { ...draft, version: 12, active_revision_id: null, layers: [] };
const path = `/api/v1/projects/${projectId}/edit-session`;
const retry = "Tentar novamente";
const button = (name: string) => screen.getByRole("button", { name });
const api = vi.fn<typeof fetch>();
const body = (index: number) => JSON.parse(api.mock.calls[index]?.[1]?.body as string) as Record<string, unknown>;

function mount() {
  vi.stubGlobal("fetch", api);
  return render(<UndoPanel projectId={projectId} onOverlay={vi.fn()} />);
}

afterEach(() => {
  vi.unstubAllGlobals();
  api.mockReset();
});

it("mantém a prévia, bloqueia os sete botões e repete a mesma decisão após 503", async () => {
  const pending = Promise.withResolvers<Response>();
  api.mockResolvedValueOnce(Response.json(draft)).mockReturnValueOnce(pending.promise)
    .mockResolvedValueOnce(Response.json({ ...empty, status: "discarded" })).mockResolvedValueOnce(Response.json(empty));
  const { container } = mount();
  fireEvent.click(await screen.findByText("Descartar"));
  expect(screen.getAllByRole("button")).toHaveLength(7);
  for (const node of screen.getAllByRole("button")) expect(node).toBeDisabled();
  expect(screen.getByRole("slider")).toBeInTheDocument();
  expect(container.querySelectorAll("button[aria-busy=true]")).toHaveLength(1);
  expect(api.mock.calls[1]?.[0]).toBe(`/api/v1/edit-revisions/${layer.revision_id}/decisions`);
  expect(body(1)).toEqual({ action: "discard", command_id: expect.stringMatching(/^[0-9a-f-]{36}$/) as unknown, expected_version: 7 });
  pending.resolve(new Response("segredo", { status: 503 }));
  fireEvent.click(await screen.findByText(retry));
  await waitFor(() => { expect(screen.queryByText("Desfazer")).toBeNull(); });
  expect(body(2)).toEqual(body(1));
  expect(api.mock.calls[3]?.[0]).toBe(path);
  expect(screen.queryByText("segredo")).toBeNull();
});

it("desfaz sem duplo envio e repete o UUID após falha de rede", async () => {
  const pending = Promise.withResolvers<Response>();
  api.mockResolvedValueOnce(Response.json(draft)).mockReturnValueOnce(pending.promise)
    .mockResolvedValueOnce(Response.json(empty)).mockResolvedValueOnce(Response.json(empty));
  mount();
  const undo = await screen.findByText("Desfazer");
  undo.focus();
  fireEvent.click(undo);
  fireEvent.click(undo);
  expect(button("Aceitar")).toBeDisabled();
  expect(undo).toBeDisabled();
  expect(api).toHaveBeenCalledTimes(2);
  expect(api.mock.calls[1]?.[0]).toBe(`/api/v1/edit-sessions/${sessionId}/undo`);
  pending.reject(new Error("privado"));
  await screen.findByText(retry);
  expect(undo).toHaveFocus();
  fireEvent.click(button(retry));
  expect(await screen.findByText("Última camada desfeita")).toHaveAttribute("aria-live", "polite");
  expect(body(1)).toEqual({ command_id: expect.stringMatching(/^[0-9a-f-]{36}$/) as unknown, expected_version: 7 });
  expect(body(2)).toEqual(body(1));
});

it("recarrega no conflito sem repetir o comando e usa a nova versão na próxima ação", async () => {
  api.mockResolvedValueOnce(Response.json(draft)).mockResolvedValueOnce(new Response(null, { status: 409 }))
    .mockResolvedValueOnce(Response.json({ ...draft, version: 21 })).mockResolvedValueOnce(new Response(null, { status: 503 }));
  mount();
  fireEvent.click(await screen.findByText("Aceitar"));
  await screen.findByText(/A edição mudou/);
  expect(api).toHaveBeenCalledTimes(3);
  expect(api.mock.calls[2]?.[0]).toBe(path);
  fireEvent.click(button("Gerar variação"));
  await screen.findByText(retry);
  expect(body(3)).toMatchObject({ action: "generate_variation", expected_version: 21 });
  expect(body(3).command_id).not.toBe(body(1).command_id);
});

it("cria somente se ausente, anuncia erro de criação e relê a sessão", async () => {
  api.mockResolvedValueOnce(Response.json(null)).mockResolvedValueOnce(new Response(null, { status: 503 }))
    .mockResolvedValueOnce(Response.json(null)).mockResolvedValueOnce(Response.json(empty)).mockResolvedValueOnce(Response.json(draft));
  mount();
  expect(await screen.findByText(/Serviço indisponível/)).toHaveAttribute("role", "alert");
  fireEvent.click(button(retry));
  await screen.findByText("Desfazer");
  expect(api.mock.calls.map(([, init]) => init?.method ?? "GET")).toEqual(["GET", "POST", "GET", "POST", "GET"]);
});

it.each([403, 404])("não revela existência nem tenta criar após HTTP %i", async (status) => {
  api.mockResolvedValueOnce(new Response(null, { status }));
  mount();
  expect(await screen.findByText("Não foi possível acessar a sessão.")).toHaveAttribute("role", "alert");
  expect(button(retry)).toBeEnabled();
  expect(api).toHaveBeenCalledTimes(1);
});

it("mostra a prévia de rascunho sem overlay_id (after_ref de armazenamento) sem Desfazer", async () => {
  const stored = { ...layer, overlay_id: null, after_ref: "s3://bucket/after.png" };
  api.mockResolvedValueOnce(Response.json({ ...draft, layers: [stored] }));
  mount();
  expect(await screen.findByText("Aceitar")).toBeInTheDocument();
  expect(button("Descartar")).toBeInTheDocument();
  expect(button("Gerar variação")).toBeInTheDocument();
  expect(screen.queryByText("Desfazer")).toBeNull();
});

function published(id: string) {
  return Response.json({ asset_id: id, project_id: projectId, max_zoom: 16, version: "a".repeat(64),
    url: `/api/v1/projects/${projectId}/overlays/${id}/tiles/{z}/{x}/{y}.png` });
}

it("monta na página após o projeto e troca A por B e depois pela base no mapa e no registro", async () => {
  const a = { ...layer, accepted: true };
  const b = { ...a, revision_id: crypto.randomUUID(), overlay_id: crypto.randomUUID() };
  const previous = { ...draft, version: 10, active_revision_id: b.revision_id, layers: [b, { ...a, active: false }] };
  api.mockResolvedValueOnce(Response.json([{ project_id: projectId, name: "Teste", archived_at: null }]))
    .mockResolvedValueOnce(new Response(null, { status: 404 }))
    .mockResolvedValueOnce(Response.json({ ...draft, layers: [b, a] })).mockResolvedValueOnce(published(a.overlay_id))
    .mockResolvedValueOnce(Response.json(previous)).mockResolvedValueOnce(Response.json(previous)).mockResolvedValueOnce(published(b.overlay_id))
    .mockResolvedValueOnce(Response.json(empty)).mockResolvedValueOnce(Response.json(empty));
  vi.stubGlobal("fetch", api);
  render(<HomePage />);
  const map = screen.getByTestId("map");
  await waitFor(() => { expect(map.textContent.split(a.overlay_id)).toHaveLength(3); });
  fireEvent.click(button("Desfazer"));
  await waitFor(() => { expect(map.textContent.split(b.overlay_id)).toHaveLength(3); });
  expect(map).not.toHaveTextContent(a.overlay_id);
  fireEvent.click(button("Desfazer"));
  await waitFor(() => { expect(map).not.toHaveTextContent(b.overlay_id); });
  expect(body(7).command_id).not.toBe(body(4).command_id);
  expect(body(7).expected_version).toBe(10);
  expect(api).toHaveBeenCalledTimes(9);
});

it("publica só após o aceite confirmado pelo GET e não repete o comando se a leitura falhar", async () => {
  const accepted = { ...draft, version: 14, layers: [{ ...layer, accepted: true }] };
  api.mockResolvedValueOnce(Response.json(draft)).mockResolvedValueOnce(Response.json({ ...accepted, status: "accepted" }))
    .mockResolvedValueOnce(new Response(null, { status: 503 }))
    .mockResolvedValueOnce(Response.json(accepted)).mockResolvedValueOnce(published(layer.overlay_id));
  mount();
  fireEvent.click(await screen.findByText("Aceitar"));
  fireEvent.click(await screen.findByText(retry));
  await waitFor(() => { expect(button("Desfazer")).toBeEnabled(); });
  expect(screen.queryByText("Aceitar")).toBeNull();
  expect(api.mock.calls.map(([url]) => url)).toEqual([
    path, `/api/v1/edit-revisions/${layer.revision_id}/decisions`, path, path, `/api/v1/overlays/${layer.overlay_id}/publish`,
  ]);
});
