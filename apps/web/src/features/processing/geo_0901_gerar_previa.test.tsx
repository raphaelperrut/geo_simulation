import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from "vitest";
import type { EditPlan, EditStep } from "../editing/geo_0703_editor_de_mascara";
import { PreviewPanel } from "./geo_0901_gerar_previa";

const projectId = "45f58fb1-d22e-41f4-a619-421763d56cf0";
const jobId = "0cb1a29c-f14b-45b6-b67b-1e8f634828f1";
const sourceId = "geo-source";
const area = { bbox: [-46.5, -23.9, -46.1, -23.4], zoom: 12 } as const;
const plan: EditPlan = { steps: [{ operation: "invert" }] };
const props = { projectId, sourceId, area, plan };
const projectUrl = `/api/v1/projects/${projectId}`;
const progressUrl = `${projectUrl}/jobs/${jobId}`;
const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status });
const button = () => screen.getByRole("button", { name: "Gerar prévia" });
const click = () => fireEvent.click(button());
const internalPath = `/var/cache/segredo/${projectId}`;

class PreviewEvents extends EventTarget {
  static current: PreviewEvents | undefined;
  readonly readyState = 2;
  onerror?: () => void;

  constructor(readonly url: string) {
    super();
    PreviewEvents.current = this;
  }

  close() { /* O teste controla a entrega dos eventos. */ }
}

function emit(lifecycle: string, errorCode?: string) {
  act(() => {
    PreviewEvents.current?.dispatchEvent(new MessageEvent("progress", {
      data: JSON.stringify({ lifecycle, error_code: errorCode, message: internalPath, artifacts: [{ role: internalPath }] }),
    }));
  });
}

let fetchMock: MockInstance<typeof fetch>;
beforeEach(() => {
  PreviewEvents.current = undefined;
  vi.stubGlobal("EventSource", PreviewEvents);
  vi.spyOn(console, "warn").mockImplementation(() => undefined);
  fetchMock = vi.spyOn(globalThis, "fetch");
});
afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("estado do botão", () => {
  it.each([
    [{ area: undefined, sourceId: undefined, plan: { steps: [] } }, "Prepare a área primeiro"],
    [{ projectId: undefined }, "Prepare a área primeiro"],
    [{ projectId: "../local" }, "Prepare a área primeiro"],
    [{ sourceId: undefined, plan: { steps: [] } }, "Desenhe uma seleção"],
    [{ plan: { steps: [] } }, "Adicione um passo ao plano"],
  ] as const)("descreve por que o botão está indisponível (%j)", (override, reason) => {
    render(<PreviewPanel {...props} {...override} />);
    expect(button()).toHaveAttribute("aria-disabled", "true");
    expect(button()).toHaveAccessibleDescription(reason);
    click();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("habilita quando os pré-requisitos estão prontos", () => {
    render(<PreviewPanel {...props} />);
    expect(button()).toHaveAttribute("aria-disabled", "false");
    expect(button()).not.toHaveAttribute("aria-describedby");
  });
});

describe("envio da prévia", () => {
  it("envia apenas os campos do contrato em todos os níveis", async () => {
    const extraPlan = {
      extra: internalPath,
      steps: [
        { operation: "add_selection", selection: { tipo: "retangulo", vertices: [[-46.5, -23.9, 99], [-46.1, -23.4]], extra: internalPath }, extra: internalPath },
        { operation: "remove_selection", selection: { tipo: "poligono", vertices: [[0, 0], [1, 0], [0, 1]], extra: internalPath } },
        { operation: "add_selection", selection: { tipo: "brush", pontos: [[0, 0], [1, 2]], raio: 3.6, extra: internalPath } },
        { operation: "smooth", radius: 2.6, extra: internalPath },
        { operation: "invert", extra: internalPath },
        { operation: "clear", extra: internalPath },
      ],
    } as unknown as EditPlan;
    fetchMock.mockResolvedValueOnce(json(202, { job_id: jobId }));
    render(<PreviewPanel {...props} area={{ ...area }} plan={extraPlan} />);
    click();
    await screen.findByTestId("job-progress-panel");
    const [url, request] = fetchMock.mock.calls[0] ?? [];
    expect(url).toBe(`${projectUrl}/previews`);
    expect(request?.method).toBe("POST");
    expect(new Headers(request?.headers).get("Content-Type")).toBe("application/json");
    if (typeof request?.body !== "string") throw new Error("Corpo JSON ausente");
    expect(JSON.parse(request.body)).toEqual({
      source_id: sourceId, bbox: [-46.5, -23.9, -46.1, -23.4], zoom: 12,
      edit_plan: { steps: [
        { operation: "add_selection", selection: { tipo: "retangulo", vertices: [[-46.5, -23.9], [-46.1, -23.4]] } },
        { operation: "remove_selection", selection: { tipo: "poligono", vertices: [[0, 0], [1, 0], [0, 1]] } },
        { operation: "add_selection", selection: { tipo: "brush", pontos: [[0, 0], [1, 2]], raio: 4 } },
        { operation: "smooth", radius: 3 },
        { operation: "invert" },
        { operation: "clear" },
      ] },
    });
  });
});

describe("validação do plano e da área", () => {
  it.each([
    { operation: "extra" },
    { operation: "add_selection", selection: { tipo: "extra" } },
    { operation: "smooth", radius: 0 },
    { operation: "add_selection", selection: { tipo: "brush", pontos: [[0, 0]], raio: Infinity } },
  ])("recusa um passo inválido (%j)", async (step) => {
    render(<PreviewPanel {...props} plan={{ steps: [step as EditStep] }} />);
    click();
    expect(await screen.findByRole("alert")).toHaveTextContent("Confira a seleção, a área e os passos do plano.");
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it.each([
    { bbox: [0, 0, Infinity, 1], zoom: 0 },
    { bbox: [0, 0, 0, 1], zoom: 0 },
    { bbox: [0, 0, 1, 1], zoom: 22.5 },
    { bbox: [0, 0, 1, 1], zoom: 23 },
  ] as const)("recusa uma área inválida (%j)", async (invalid) => {
    render(<PreviewPanel {...props} area={invalid} />);
    click();
    expect(await screen.findByRole("alert")).toHaveTextContent("Confira a seleção, a área e os passos do plano.");
    expect(fetchMock).not.toHaveBeenCalled();
  });
});

describe("idempotência", () => {
  it("bloqueia o duplo clique e usa uma nova chave em cada tentativa", async () => {
    const pending = Promise.withResolvers<Response>();
    fetchMock.mockReturnValueOnce(pending.promise).mockResolvedValueOnce(json(202, { job_id: jobId }));
    const uuid = /^[0-9a-f-]{36}$/i;
    render(<PreviewPanel {...props} />);
    const generate = button();
    act(() => {
      fireEvent.click(generate);
      fireEvent.click(generate);
    });
    const busy = screen.getByRole("button", { name: "Gerando…" });
    expect(busy).toHaveAttribute("aria-disabled", "true");
    expect(busy).toHaveAttribute("aria-busy", "true");
    fireEvent.click(busy);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    pending.resolve(json(503, {}));
    await screen.findByRole("alert");
    click();
    await screen.findByTestId("job-progress-panel");
    const keys = fetchMock.mock.calls.map(([, init]) => new Headers(init?.headers).get("Idempotency-Key"));
    expect(keys).toHaveLength(2);
    expect(keys[0]).toMatch(uuid);
    expect(keys[1]).toMatch(uuid);
    expect(keys[0]).not.toBe(keys[1]);
  });
});

describe("falhas na criação", () => {
  it.each([
    [401, "Sua sessão expirou. Entre novamente."],
    [404, "Projeto ou área não encontrado. Prepare a área novamente."],
    [413, "A seleção é grande demais. Reduza a área ou o plano."],
    [422, "Confira a seleção, a área e os passos do plano."],
    [503, "Serviço de prévia indisponível. Tente novamente em instantes."],
  ])("exibe mensagem local para HTTP %i", async (status, message) => {
    fetchMock.mockResolvedValueOnce(json(status, { detail: internalPath }));
    render(<PreviewPanel {...props} />);
    click();
    expect(await screen.findByRole("alert")).toHaveTextContent(message);
    expect(document.body).not.toHaveTextContent(internalPath);
    expect(screen.queryByTestId("job-progress-panel")).toBeNull();
    expect(button()).toHaveAttribute("aria-disabled", "false");
  });

  it("mapeia erro de rede", async () => {
    fetchMock.mockRejectedValueOnce(new Error(internalPath));
    render(<PreviewPanel {...props} />);
    click();
    expect(await screen.findByRole("alert")).toHaveTextContent("Sem conexão para gerar a prévia.");
    expect(document.body).not.toHaveTextContent(internalPath);
  });
});

async function createJob() {
  fetchMock.mockResolvedValueOnce(json(202, { job_id: jobId }));
  render(<PreviewPanel {...props} />);
  click();
  await waitFor(() => { expect(PreviewEvents.current?.url).toBe(`${progressUrl}/events`); });
}

describe("progresso e artefatos", () => {
  it("acompanha o job após 202 e exibe os três artefatos apenas ao concluir", async () => {
    await createJob();
    expect(screen.getByTestId("job-progress-panel")).toBeVisible();
    emit("running");
    expect(screen.getByTestId("job-step-status")).toHaveTextContent("Etapa: Executando");
    expect(screen.queryByRole("img")).toBeNull();
    expect(screen.queryAllByRole("link")).toEqual([]);
    expect(screen.queryByText("Prévias expiram em 15 dias.")).toBeNull();
    emit("completed");
    expect(screen.getByRole("img", { name: "Prévia da máscara de edição sobre a imagem da área" }))
      .toHaveAttribute("src", `${progressUrl}/artifacts/overlay`);
    expect(screen.getByText("Sobreposição da máscara na área preparada")).toBeVisible();
    const mask = screen.getByRole("link", { name: "Baixar máscara PNG" });
    const output = screen.getByRole("link", { name: "Baixar GeoTIFF da máscara" });
    expect(mask).toHaveAttribute("href", `${progressUrl}/artifacts/mask`);
    expect(output).toHaveAttribute("href", `${progressUrl}/artifacts/output`);
    expect(mask).toHaveAttribute("download");
    expect(output).toHaveAttribute("download");
    expect(screen.getByText("Prévias expiram em 15 dias.")).toBeVisible();
    expect(document.body).not.toHaveTextContent(internalPath);
  });

  it("recebe o error_code também quando o status chega por polling", async () => {
    await createJob();
    fetchMock.mockResolvedValueOnce(json(200, { lifecycle: "failed", error_code: "CACHE_UNREADABLE", message: internalPath }));
    act(() => { PreviewEvents.current?.onerror?.(); });
    expect(await screen.findByRole("alert")).toHaveTextContent("Não foi possível ler a área em cache.");
    expect(fetchMock).toHaveBeenLastCalledWith(progressUrl);
    expect(document.body).not.toHaveTextContent(internalPath);
  });
});

describe("falhas do processamento", () => {
  it.each([
    ["SOURCE_POLICY_DENIED", "A política da fonte não permite gerar esta prévia."],
    ["AOI_CACHE_INCOMPLETE", "A área está incompleta no cache. Pré-carregue a área novamente."],
    ["AOI_TOO_LARGE", "A área é grande demais. Reduza a área ou o zoom."],
    ["EMPTY_SELECTION_MASK", "O plano deixou a máscara vazia. Revise os passos da seleção."],
    ["CACHE_UNREADABLE", "Não foi possível ler a área em cache. Pré-carregue a área novamente."],
    ["ARTIFACT_STORAGE_FAILED", "Não foi possível salvar os arquivos da prévia. Tente novamente."],
    ["PREVIEW_NOT_CONFIGURED", "A geração de prévias está indisponível neste ambiente."],
    ["INVALID_JOB", "Os dados da prévia são inválidos. Revise a área e o plano."],
    ["UNKNOWN_ERROR", "Não foi possível concluir a prévia. Tente novamente."],
  ])("redige falha do job %s", async (code, message) => {
    await createJob();
    emit("failed", code);
    expect(screen.getByRole("alert")).toHaveTextContent(message);
    expect(document.body).not.toHaveTextContent(internalPath);
    expect(document.body).not.toHaveTextContent(code);
    expect(screen.queryByRole("img")).toBeNull();
    expect(screen.queryAllByRole("link")).toEqual([]);
  });
});
