import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { UndoPanel } from "./geo_1702_undo";

vi.mock("../raster/geo_0605_renderizar_overlay_no_mapa", () => ({
  publishOverlayTiles: vi.fn(() => Promise.resolve({ tiles: ["/t/{z}/{x}/{y}.png"] })),
}));

const projectId = crypto.randomUUID();
const sessionId = crypto.randomUUID();
const first = crypto.randomUUID();
const top = crypto.randomUUID();
const mk = (id: string, order: number, active: boolean) => ({ revision_id: id, layer_order: order, active,
  accepted: true, overlay_id: crypto.randomUUID(), before_ref: "/b.png", after_ref: "/a.png" });
const afterUndo = { session_id: sessionId, version: 5, active_revision_id: first, redo_available: true,
  layers: [mk(first, 1, true), mk(top, 2, false)] };
const afterRedo = { ...afterUndo, version: 6, active_revision_id: top, redo_available: false,
  layers: [mk(first, 1, true), mk(top, 2, true)] };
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

it("só habilita Refazer com redo_available, com motivo perceptível", async () => {
  api.mockResolvedValueOnce(Response.json(afterRedo));
  mount();
  const redo = await screen.findByRole("button", { name: "Refazer" });
  expect(redo).toHaveAttribute("aria-disabled", "true");
  expect(redo).toHaveAccessibleDescription("Nada a refazer");
  fireEvent.click(redo);
  expect(api).toHaveBeenCalledTimes(1);
});

it("refaz com command_id e expected_version, relê a sessão e nomeia a camada", async () => {
  const pending = Promise.withResolvers<Response>();
  api.mockResolvedValueOnce(Response.json(afterUndo)).mockReturnValueOnce(pending.promise)
    .mockResolvedValueOnce(Response.json(afterRedo));
  mount();
  const redo = await screen.findByRole("button", { name: "Refazer" });
  expect(redo).not.toHaveAttribute("aria-disabled");
  fireEvent.click(redo);
  fireEvent.click(redo);
  expect(screen.getByRole("button", { name: "Desfazer" })).toBeDisabled();
  expect(redo).toHaveAttribute("aria-busy", "true");
  expect(api).toHaveBeenCalledTimes(2);
  expect(api.mock.calls[1]?.[0]).toBe(`/api/v1/edit-sessions/${sessionId}/redo`);
  expect(body(1)).toEqual({ command_id: expect.stringMatching(/^[0-9a-f-]{36}$/) as unknown, expected_version: 5 });
  pending.resolve(Response.json({ session_id: sessionId, version: 6, active_revision_id: top, revision_id: top, action: "redo" }));
  expect(await screen.findByText("Camada 2 refeita")).toHaveAttribute("aria-live", "polite");
  expect(api.mock.calls[2]?.[0]).toBe(`/api/v1/projects/${projectId}/edit-session`);
  expect(screen.getByRole("button", { name: "Refazer" })).toHaveAttribute("aria-disabled", "true");
});

it("reusa o command_id no retry após falha e recarrega no 409 sem repetir", async () => {
  api.mockResolvedValueOnce(Response.json(afterUndo)).mockResolvedValueOnce(new Response(null, { status: 503 }))
    .mockResolvedValueOnce(new Response(null, { status: 409 })).mockResolvedValueOnce(Response.json(afterRedo));
  mount();
  fireEvent.click(await screen.findByRole("button", { name: "Refazer" }));
  expect(await screen.findByText("Serviço indisponível no momento.")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Refazer" }));
  expect(await screen.findByText(/Nada foi refeito/)).toBeInTheDocument();
  await waitFor(() => { expect(api).toHaveBeenCalledTimes(4); });
  expect(body(2)).toEqual(body(1));
  expect(api.mock.calls.filter(([url]) => (url as string).endsWith("/redo"))).toHaveLength(2);
});
