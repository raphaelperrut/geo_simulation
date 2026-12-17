import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from "vitest";
import HomePage from "../../app/page";
import type { CacheAoiPanelProps } from "../editing/geo_0701_cache_aoi_painel";
import type { EditPlan } from "../editing/geo_0703_editor_de_mascara";
import { ClearPreviewsPanel } from "./geo_0901_limpar_previas";

vi.mock("../projects/geo_0302_integrar_mapa", () => ({ MapView: () => null, parseXyzUrl: () => undefined }));
vi.mock("../editing/geo_0701_cache_aoi_painel", async (importOriginal) => ({
  ...await importOriginal<typeof import("../editing/geo_0701_cache_aoi_painel")>(),
  CacheAoiPanel: ({ onReady }: CacheAoiPanelProps) => (
    <button onClick={() => { onReady?.({ bbox: [-46.5, -23.9, -46.1, -23.4], zoom: 12 }); }}>Preparar área</button>
  ),
}));
vi.mock("../editing/geo_0703_editor_de_mascara", async (importOriginal) => ({
  ...await importOriginal<typeof import("../editing/geo_0703_editor_de_mascara")>(),
  MaskEditor: ({ onPlanChange }: { onPlanChange: (plan: EditPlan) => void }) => (
    <button onClick={() => { onPlanChange({ steps: [{ operation: "invert" }] }); }}>Preparar plano</button>
  ),
}));

const projectId = "45f58fb1-d22e-41f4-a619-421763d56cf0";
const projectUrl = `/api/v1/projects/${projectId}`;
const clearUrl = `${projectUrl}/previews/artifacts`;
const empty = { examined: 0, deleted: 0, already_missing: 0, held: 0, skipped_unproven: 0, failed: 0 };
const internal = "/var/cache/privado/chave-secreta";
const generic = "Não foi possível limpar as prévias. Tente novamente.";
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const clearButton = () => screen.getByRole("button", { name: "Limpar prévias" });
const confirmation = () => screen.getByRole("group", { name: "Confirmar limpeza de prévias" });

let fetchMock: MockInstance<typeof fetch>;
beforeEach(() => {
  fetchMock = vi.spyOn(globalThis, "fetch");
  vi.spyOn(console, "warn").mockImplementation(() => undefined);
});
afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

function renderPanel() {
  const onCleared = vi.fn();
  render(<ClearPreviewsPanel projectId={projectId} onCleared={onCleared} />);
  return onCleared;
}

function confirmClear() {
  fireEvent.click(clearButton());
  const confirm = within(confirmation()).getByRole("button", { name: "Confirmar" });
  confirm.focus();
  fireEvent.click(confirm);
}

describe("Confirmação de limpeza", () => {
  it.each([undefined, "../outro-projeto"])("desabilita a limpeza sem UUID válido (%s)", (invalid) => {
    render(<ClearPreviewsPanel projectId={invalid} onCleared={vi.fn()} />);
    expect(clearButton()).toBeDisabled();
    expect(clearButton()).toHaveAttribute("aria-disabled", "true");
    fireEvent.click(clearButton());
    expect(screen.queryByRole("group")).toBeNull();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("pede confirmação inline e cancela sem chamar a API", () => {
    const onCleared = renderPanel();
    fireEvent.click(clearButton());
    expect(confirmation()).toHaveTextContent("Apagar as prévias geradas deste projeto? Isso não pode ser desfeito.");
    expect(fetchMock).not.toHaveBeenCalled();
    const cancel = within(confirmation()).getByRole("button", { name: "Cancelar" });
    cancel.focus();
    fireEvent.click(cancel);
    expect(screen.queryByRole("group")).toBeNull();
    expect(clearButton()).toHaveFocus();
    expect(fetchMock).not.toHaveBeenCalled();
    expect(onCleared).not.toHaveBeenCalled();
  });
});

describe("Contagens de limpeza", () => {
  it("envia um DELETE relativo sem corpo ou cabeçalhos e notifica após o 200 válido", async () => {
    fetchMock.mockResolvedValueOnce(json({ ...empty, examined: 3, deleted: 1, already_missing: 2 }));
    const onCleared = renderPanel();
    confirmClear();
    expect(fetchMock.mock.calls).toEqual([[clearUrl, { method: "DELETE" }]]);
    expect(onCleared).not.toHaveBeenCalled();
    await waitFor(() => { expect(screen.getByRole("status")).toHaveTextContent("3 prévias apagadas."); });
    expect(screen.getByRole("status")).toHaveAttribute("aria-live", "polite");
    expect(clearButton()).toHaveFocus();
    expect(onCleared).toHaveBeenCalledTimes(1);
  });
});

describe("Resposta inválida", () => {
  it.each([
    [empty, "Nenhuma prévia encontrada."],
    [{ ...empty, examined: 3, held: 1, skipped_unproven: 2 }, "3 prévias mantidas por proteção."],
    [{ ...empty, examined: 2, failed: 2 }, "2 prévias falharam ao apagar. Tente novamente."],
    [{ ...empty, examined: 500, deleted: 500 }, "Pode haver mais prévias. Clique em Limpar prévias de novo."],
  ])("mostra a mensagem de resultado para %j", async (counts, message) => {
    fetchMock.mockResolvedValueOnce(json(counts));
    const onCleared = renderPanel();
    confirmClear();
    await waitFor(() => { expect(screen.getByRole("status")).toHaveTextContent(message); });
    expect(onCleared).toHaveBeenCalledTimes(1);
  });

  it.each([
    ["chave ausente", JSON.stringify({ examined: 0 })],
    ["chave extra", JSON.stringify({ ...empty, extra: internal })],
    ["valor nulo", JSON.stringify({ ...empty, held: null })],
    ["texto", JSON.stringify({ ...empty, deleted: "0" })],
    ["NaN", JSON.stringify(empty).replace('"failed":0', '"failed":NaN')],
    ["negativo", JSON.stringify({ ...empty, already_missing: -1 })],
    ["fração", JSON.stringify({ ...empty, skipped_unproven: 0.5 })],
    ["JSON nulo", "null"],
    ["corpo vazio", ""],
    ["HTML", `<html>${internal}</html>`],
  ])("rejeita 200 com %s", async (name, body) => {
    fetchMock.mockResolvedValueOnce(new Response(body));
    const onCleared = renderPanel();
    confirmClear();
    expect(await screen.findByRole("alert"), name).toHaveTextContent(generic);
    expect(clearButton()).toHaveFocus();
    expect(document.body).not.toHaveTextContent(internal);
    expect(console.warn).toHaveBeenCalledWith("Resposta inválida na limpeza de prévias.");
    expect(onCleared).not.toHaveBeenCalled();
  });
});

describe("Falhas da limpeza", () => {
  it.each([
    [401, "Sua sessão expirou. Entre novamente."],
    [404, "Projeto não encontrado. Selecione um projeto ativo."],
    [500, "Ocorreu um erro interno ao limpar as prévias. Tente novamente."],
    [503, "Serviço de limpeza de prévias indisponível. Tente novamente em instantes."],
    [201, generic],
  ])("mapeia HTTP %i e só aceita status 200", async (status, message) => {
    fetchMock.mockResolvedValueOnce(json(status === 201 ? empty : { detail: internal }, status));
    const onCleared = renderPanel();
    confirmClear();
    expect(await screen.findByRole("alert")).toHaveTextContent(message);
    expect(clearButton()).toHaveFocus();
    expect(document.body).not.toHaveTextContent(internal);
    expect(console.warn).toHaveBeenCalledWith("Falha na limpeza de prévias.", status);
    expect(onCleared).not.toHaveBeenCalled();
  });
});

describe("Limpeza em andamento", () => {
  it("mapeia falha de rede sem expor detalhes", async () => {
    fetchMock.mockRejectedValueOnce(new Error(internal));
    const onCleared = renderPanel();
    confirmClear();
    expect(await screen.findByRole("alert")).toHaveTextContent("Sem conexão para limpar as prévias. Verifique sua internet.");
    expect(clearButton()).toHaveFocus();
    expect(document.body).not.toHaveTextContent(internal);
    expect(console.warn).toHaveBeenCalledWith("Falha na limpeza de prévias.", 0);
    expect(onCleared).not.toHaveBeenCalled();
  });

  it("bloqueia o duplo clique e reabilita a limpeza depois da resposta", async () => {
    const pending = Promise.withResolvers<Response>();
    fetchMock.mockReturnValueOnce(pending.promise);
    const onCleared = renderPanel();
    fireEvent.click(clearButton());
    const confirm = within(confirmation()).getByRole("button", { name: "Confirmar" });
    act(() => { fireEvent.click(confirm); fireEvent.click(confirm); });
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(confirmation().closest('[aria-busy="true"]')).not.toBeNull();
    expect(within(confirmation()).getByRole("button", { name: "Limpando…" })).toBeDisabled();
    expect(within(confirmation()).getByRole("button", { name: "Cancelar" })).toBeDisabled();
    expect(clearButton()).toBeDisabled();
    expect(onCleared).not.toHaveBeenCalled();
    pending.resolve(json(empty));
    await waitFor(() => { expect(clearButton()).toBeEnabled(); });
    expect(onCleared).toHaveBeenCalledTimes(1);
  });
});

describe("Limpeza na página", () => {
  it("apaga a imagem e os links da página após a limpeza bem-sucedida", async () => {
    const jobId = "0cb1a29c-f14b-45b6-b67b-1e8f634828f1";
    const jobUrl = `${projectUrl}/jobs/${jobId}`;
    class PreviewEvents extends EventTarget {
      static current: PreviewEvents | undefined;
      constructor() { super(); PreviewEvents.current = this; }
      close() { /* O teste controla a entrega dos eventos. */ }
    }
    vi.stubGlobal("EventSource", PreviewEvents);
    fetchMock.mockResolvedValueOnce(json([{ project_id: projectId, name: "Teste", archived_at: null }]))
    .mockResolvedValueOnce(new Response(null, { status: 404 }))
      .mockResolvedValueOnce(json({ session_id: crypto.randomUUID(), version: 1, active_revision_id: null, layers: [] }))
      .mockResolvedValueOnce(json({ job_id: jobId }, 202))
      .mockResolvedValueOnce(json({ ...empty, examined: 3, deleted: 3 }));
    render(<HomePage />);
    await waitFor(() => { expect(clearButton()).toBeEnabled(); });
    fireEvent.click(screen.getByRole("button", { name: "Preparar área" }));
    fireEvent.click(screen.getByRole("button", { name: "Preparar plano" }));
    fireEvent.click(screen.getByRole("button", { name: "Gerar prévia" }));
    await screen.findByTestId("job-progress-panel");
    act(() => { PreviewEvents.current?.dispatchEvent(new MessageEvent("progress", { data: '{"lifecycle":"completed"}' })); });
    const preview = screen.getByRole("region", { name: "Prévia da edição" });
    expect(within(preview).getByRole("img")).toHaveAttribute("src", `${jobUrl}/artifacts/overlay`);
    expect(within(preview).getAllByRole("link")).toHaveLength(2);
    confirmClear();
    await screen.findByText("3 prévias apagadas.");
    const reset = within(screen.getByRole("region", { name: "Prévia da edição" }));
    expect(reset.queryByRole("img")).toBeNull();
    expect(reset.queryAllByRole("link")).toHaveLength(0);
    expect(fetchMock).toHaveBeenLastCalledWith(clearUrl, { method: "DELETE" });
  });
});
