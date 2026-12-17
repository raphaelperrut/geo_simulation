import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import HomePage from "../../app/page";
import { UndoPanel } from "./geo_1702_undo";
import { formatTime, REMOVE_CONFIRM } from "./geo_1704_historico_visual";

vi.mock("../projects/geo_0302_integrar_mapa", () => ({
  parseXyzUrl: () => undefined,
  MapView: ({ overlaySources }: { overlaySources: Map<string, unknown> }) =>
    <div data-testid="map">{JSON.stringify([...overlaySources.keys()])}</div>,
}));

const projectId = crypto.randomUUID();
const sessionId = crypto.randomUUID();
const mk = (order: number, active: boolean, removed = false) => ({ revision_id: crypto.randomUUID(), layer_order: order,
  model_id: `engine-${String(order)}`, created_at: `2026-03-0${String(order + 1)}T15:30:00Z`, removed, active, accepted: true,
  overlay_id: crypto.randomUUID(), before_ref: "/b.png", after_ref: "/a.png" });
const l0 = mk(0, true);
const l1 = mk(1, false);
const l2 = mk(2, false, true);
const l3 = mk(3, true);
const session = { session_id: sessionId, version: 9, active_revision_id: l3.revision_id, redo_available: false,
  layers: [l3, l2, l0, l1] };
const path = `/api/v1/projects/${projectId}/edit-session`;
const api = vi.fn<typeof fetch>();
const body = (index: number) => JSON.parse(api.mock.calls[index]?.[1]?.body as string) as Record<string, unknown>;
const buttons = (name: string) => screen.getAllByRole("button", { name });
const CONFIRM_TEXT = "Remover esta edição? Ela não poderá ser refeita.";

function published(id: string) {
  return Response.json({ asset_id: id, project_id: projectId, max_zoom: 16, version: "a".repeat(64),
    url: `/api/v1/projects/${projectId}/overlays/${id}/tiles/{z}/{x}/{y}.png` });
}

function mount(onOverlay = vi.fn()) {
  vi.stubGlobal("fetch", api);
  render(<UndoPanel projectId={projectId} onOverlay={onOverlay} />);
  return onOverlay;
}

afterEach(() => {
  vi.unstubAllGlobals();
  api.mockReset();
});

it("lista em layer_order com engine, horário local pt-BR e situação por linha", async () => {
  api.mockResolvedValueOnce(Response.json(session)).mockResolvedValueOnce(published(l3.overlay_id));
  mount();
  await screen.findByRole("list", { name: "Edições" });
  const rows = screen.getAllByRole("listitem");
  expect(rows.map((row) => within(row).getByText(/^engine-/).textContent)).toEqual(["engine-0", "engine-1", "engine-2", "engine-3"]);
  expect(within(rows[0] as HTMLElement).getByText(formatTime(l0.created_at))).toBeInTheDocument();
  expect(formatTime(l0.created_at)).toBe(new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "short" }).format(new Date(l0.created_at)));
  expect(within(rows[0] as HTMLElement).getByText(/Ativa/)).toBeInTheDocument();
  expect(within(rows[1] as HTMLElement).getByText(/Desfeita/)).toBeInTheDocument();
  expect(within(rows[2] as HTMLElement).getByText(/Removida/)).toBeInTheDocument();
});

it("camada removida fica marcada e sem botões", async () => {
  api.mockResolvedValueOnce(Response.json(session)).mockResolvedValueOnce(published(l3.overlay_id));
  mount();
  await screen.findByRole("list", { name: "Edições" });
  expect(within(screen.getAllByRole("listitem")[2] as HTMLElement).queryAllByRole("button")).toHaveLength(0);
});

it("só a camada ativa tem toggle; as demais ficam aria-disabled com motivo", async () => {
  api.mockResolvedValueOnce(Response.json(session)).mockResolvedValueOnce(published(l3.overlay_id));
  mount();
  await screen.findByRole("list", { name: "Edições" });
  await waitFor(() => { expect(buttons("Ocultar")[2]).not.toHaveAttribute("aria-disabled"); });
  const toggles = buttons("Ocultar");
  expect(toggles).toHaveLength(3);
  expect(toggles[0]).toHaveAttribute("aria-disabled", "true");
  expect(toggles[0]).toHaveAccessibleDescription("só a edição ativa aparece no mapa");
  expect(toggles[2]).toHaveAttribute("aria-pressed", "false");
});

it("ocultar e mostrar só troca o overlay: sem fetch, sem mudar versão, e reseta ao recarregar", async () => {
  api.mockResolvedValueOnce(Response.json(session)).mockResolvedValueOnce(published(l3.overlay_id));
  const onOverlay = mount();
  await screen.findByRole("list", { name: "Edições" });
  await waitFor(() => { expect(buttons("Ocultar")[2]).not.toHaveAttribute("aria-disabled"); });
  const shown = onOverlay.mock.calls.at(-1)?.[0] as unknown;
  expect(shown).not.toBeNull();
  const calls = api.mock.calls.length;
  fireEvent.click(buttons("Ocultar")[2] as HTMLElement);
  expect(onOverlay).toHaveBeenLastCalledWith(null);
  const show = screen.getByRole("button", { name: "Mostrar" });
  expect(show).toHaveAttribute("aria-pressed", "true");
  fireEvent.click(show);
  expect(onOverlay).toHaveBeenLastCalledWith(shown);
  fireEvent.click(buttons("Ocultar")[2] as HTMLElement);
  expect(api).toHaveBeenCalledTimes(calls);
  const next = { ...session, version: 10, active_revision_id: l0.revision_id, layers: [{ ...l3, active: false }, l0] };
  api.mockResolvedValueOnce(Response.json(next)).mockResolvedValueOnce(Response.json(next)).mockResolvedValueOnce(published(l0.overlay_id));
  fireEvent.click(button("Desfazer"));
  await screen.findByText("Última camada desfeita");
  await waitFor(() => { expect(screen.queryByRole("button", { name: "Mostrar" })).toBeNull(); });
});

function button(name: string) { return screen.getByRole("button", { name }); }

it("remover exige confirmação e envia command_id + expected_version no corpo, sem Idempotency-Key", async () => {
  const after = { ...session, version: 10, active_revision_id: l0.revision_id, layers: [{ ...l3, removed: true, active: false }, l0] };
  api.mockResolvedValueOnce(Response.json(session)).mockResolvedValueOnce(published(l3.overlay_id))
    .mockResolvedValueOnce(Response.json({ session_id: sessionId, version: 10, active_revision_id: l0.revision_id }))
    .mockResolvedValueOnce(Response.json(after)).mockResolvedValueOnce(published(l0.overlay_id));
  mount();
  await screen.findByRole("list", { name: "Edições" });
  await waitFor(() => { expect(buttons("Ocultar")[2]).not.toHaveAttribute("aria-disabled"); });
  fireEvent.click(buttons("Remover")[2] as HTMLElement);
  expect(screen.getByRole("alertdialog")).toHaveTextContent(CONFIRM_TEXT);
  expect(REMOVE_CONFIRM).toBe(CONFIRM_TEXT);
  fireEvent.click(button("Cancelar"));
  expect(screen.queryByRole("alertdialog")).toBeNull();
  expect(api).toHaveBeenCalledTimes(2);
  fireEvent.click(buttons("Remover")[2] as HTMLElement);
  fireEvent.click(button("Confirmar remoção"));
  await screen.findByText("Edição removida");
  expect(api.mock.calls[2]?.[0]).toBe(`/api/v1/edit-revisions/${l3.revision_id}/remove`);
  expect(body(2)).toEqual({ command_id: expect.stringMatching(/^[0-9a-f-]{36}$/) as unknown, expected_version: 9 });
  expect(JSON.stringify(api.mock.calls[2]?.[1]?.headers)).not.toMatch(/idempotency/i);
  expect(api.mock.calls[3]?.[0]).toBe(path);
});

it("409 no remover relê a sessão, avisa e não repete o comando", async () => {
  api.mockResolvedValueOnce(Response.json(session)).mockResolvedValueOnce(published(l3.overlay_id))
    .mockResolvedValueOnce(new Response(null, { status: 409 }))
    .mockResolvedValueOnce(Response.json({ ...session, version: 11 })).mockResolvedValueOnce(published(l3.overlay_id));
  mount();
  await waitFor(() => { expect(buttons("Remover")[2]).toBeEnabled(); });
  fireEvent.click(buttons("Remover")[2] as HTMLElement);
  fireEvent.click(button("Confirmar remoção"));
  await screen.findByText(/A edição mudou/);
  expect(api.mock.calls.filter(([url]) => (typeof url === "string" ? url : "").endsWith("/remove"))).toHaveLength(1);
  expect(api.mock.calls[3]?.[0]).toBe(path);
});

it("503 seguido de nova tentativa reutiliza o mesmo command_id", async () => {
  api.mockResolvedValueOnce(Response.json(session)).mockResolvedValueOnce(published(l3.overlay_id))
    .mockResolvedValueOnce(new Response(null, { status: 503 })).mockResolvedValueOnce(new Response(null, { status: 503 }));
  mount();
  await waitFor(() => { expect(buttons("Remover")[2]).toBeEnabled(); });
  fireEvent.click(buttons("Remover")[2] as HTMLElement);
  fireEvent.click(button("Confirmar remoção"));
  await screen.findByText(/Serviço indisponível/);
  await waitFor(() => { expect(buttons("Remover")[2]).toBeEnabled(); });
  fireEvent.click(buttons("Remover")[2] as HTMLElement);
  fireEvent.click(button("Confirmar remoção"));
  await waitFor(() => { expect(api).toHaveBeenCalledTimes(4); });
  expect(body(3)).toEqual(body(2));
});

it("na página, remover a ativa troca o overlay do mapa e o registro sem releitura dupla", async () => {
  const a = { ...mk(0, true) };
  const b = { ...mk(1, true) };
  const before = { ...session, version: 3, active_revision_id: b.revision_id, layers: [a, b] };
  const after = { ...session, version: 4, active_revision_id: a.revision_id, layers: [a, { ...b, active: false, removed: true }] };
  api.mockResolvedValueOnce(Response.json([{ project_id: projectId, name: "Teste", archived_at: null }]))
    .mockResolvedValueOnce(new Response(null, { status: 404 }))
    .mockResolvedValueOnce(Response.json(before)).mockResolvedValueOnce(published(b.overlay_id))
    .mockResolvedValueOnce(Response.json({ session_id: sessionId, version: 4, active_revision_id: a.revision_id }))
    .mockResolvedValueOnce(Response.json(after)).mockResolvedValueOnce(published(a.overlay_id));
  vi.stubGlobal("fetch", api);
  render(<HomePage />);
  const map = screen.getByTestId("map");
  await waitFor(() => { expect(map).toHaveTextContent(b.overlay_id); });
  fireEvent.click(buttons("Remover")[1] as HTMLElement);
  fireEvent.click(button("Confirmar remoção"));
  await waitFor(() => { expect(map).toHaveTextContent(a.overlay_id); });
  expect(map).not.toHaveTextContent(b.overlay_id);
  expect(await screen.findByText(/Removida/)).toBeInTheDocument();
  expect(api).toHaveBeenCalledTimes(7);
});
