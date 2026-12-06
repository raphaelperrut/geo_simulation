import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from "vitest";
import { FALLBACK_NOTICE, JobProgressPanel, parseJob } from "./geo_0904_progresso_em_tempo_real";

class FakeEventSource {
  static instances: FakeEventSource[] = [];
  readonly url: string;
  readyState = 0;
  closed = false;
  onopen: (() => void) | null = null;
  onerror: (() => void) | null = null;
  private readonly listeners = new Map<string, ((event: MessageEvent) => void)[]>();
  constructor(url: string) {
    this.url = url;
    FakeEventSource.instances.push(this);
  }
  addEventListener(name: string, fn: (event: MessageEvent) => void) {
    this.listeners.set(name, [...(this.listeners.get(name) ?? []), fn]);
  }
  close() {
    this.closed = true;
    this.readyState = 2;
  }
  emit(body: Record<string, unknown>) {
    for (const fn of this.listeners.get("progress") ?? []) fn({ data: JSON.stringify(body) } as MessageEvent);
  }
  fail() { this.onerror?.(); }
}

const event = (lifecycle: string, extra: Record<string, unknown> = {}) => ({
  job_id: "j1", state: "RUNNING", progress_phase: null, lifecycle, message: `Mensagem ${lifecycle}`, attempts: 1,
  error_code: null, artifacts: [], updated_at: "2026-01-01T00:00:00Z", ...extra,
});
const json = (status: number, body: unknown) => Promise.resolve(new Response(JSON.stringify(body), { status }));
const flush = async (ms = 0) => { await act(async () => { await vi.advanceTimersByTimeAsync(ms); }); };
const es = () => FakeEventSource.instances[FakeEventSource.instances.length - 1] as FakeEventSource;
const emit = (body: Record<string, unknown>) => { act(() => { es().emit(body); }); };
const fail = () => { act(() => { es().fail(); }); };

let fetchMock: MockInstance<typeof fetch>;
beforeEach(() => {
  vi.useFakeTimers();
  FakeEventSource.instances = [];
  vi.stubGlobal("EventSource", FakeEventSource);
  fetchMock = vi.spyOn(globalThis, "fetch");
});
afterEach(() => {
  fetchMock.mockRestore();
  vi.unstubAllGlobals();
  vi.useRealTimers();
});
const renderPanel = () => render(<JobProgressPanel projectId="p1" jobId="j1" />);
const step = (name: string) => screen.getByTestId(`step-${name}`);

describe("eventos SSE", () => {
  it("abre o EventSource no caminho relativo", () => {
    renderPanel();
    expect(es().url).toBe("/api/v1/projects/p1/jobs/j1/events");
    expect(screen.getByText("Aguardando eventos do job…")).toBeTruthy();
  });
  it("acompanha a sequência até completed e fecha o stream", () => {
    renderPanel();
    emit(event("pending"));
    expect(step("pending").dataset["state"]).toBe("current");
    emit(event("preparing", { progress_phase: "PREPARING", attempts: 2 }));
    expect(step("pending").dataset["state"]).toBe("done");
    expect(screen.getByTestId("job-message").textContent).toBe("Mensagem preparing");
    expect(screen.getByTestId("job-phase").textContent).toContain("Preparando");
    expect(screen.getByTestId("job-attempts").textContent).toContain("2");
    emit(event("running"));
    emit(event("compositing"));
    emit(event("publishing"));
    expect(es().closed).toBe(false);
    emit(event("completed", { artifacts: [{ role: "preview", artifact_id: "segredo-id-123" }] }));
    expect(step("completed").dataset["state"]).toBe("current");
    expect(screen.getByTestId("job-roles").textContent).toContain("preview");
    expect(document.body.textContent).not.toContain("segredo-id-123");
    expect(es().closed).toBe(true);
    expect(screen.queryByRole("button", { name: "Cancelar" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Tentar de novo" })).toBeNull();
  });
  it("ignora eventos inválidos", () => {
    renderPanel();
    emit({ lifecycle: "desconhecido" });
    expect(screen.getByTestId("job-progress-panel").textContent).toContain("Aguardando");
    expect(parseJob(null, true)).toBeUndefined();
  });
});

describe("estados e acessibilidade", () => {
  it("failed e cancelled têm estado final distinto, com texto", () => {
    const first = renderPanel();
    emit(event("failed"));
    expect(step("completed").dataset["state"]).toBe("failed");
    expect(step("completed").textContent).toContain("Falhou");
    first.unmount();
    renderPanel();
    emit(event("cancelled"));
    expect(step("completed").dataset["state"]).toBe("cancelled");
    expect(step("completed").textContent).toContain("Cancelado");
  });
  it("anuncia a etapa em região aria-live e rotula a lista", () => {
    renderPanel();
    emit(event("running"));
    const live = screen.getByRole("status");
    expect(live.getAttribute("aria-live")).toBe("polite");
    expect(live.textContent).toBe("Etapa: Executando");
    expect(screen.getByRole("list", { name: "Etapas do processamento" })).toBeTruthy();
    expect(step("running").getAttribute("aria-current")).toBe("step");
  });
  it("fecha o EventSource ao desmontar", () => {
    const view = renderPanel();
    view.unmount();
    expect(es().closed).toBe(true);
  });
});

describe("ações", () => {
  it("cancela via POST e some só no terminal", async () => {
    fetchMock.mockImplementation(() => json(202, {}));
    renderPanel();
    emit(event("running"));
    fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    await flush();
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe("/api/v1/projects/p1/jobs/j1/cancel");
    expect(init.method).toBe("POST");
    expect(screen.queryByTestId("job-error")).toBeNull();
  });
  it("tenta de novo em failed e reabre o stream", async () => {
    fetchMock.mockImplementation(() => json(202, {}));
    renderPanel();
    emit(event("failed"));
    expect(screen.queryByRole("button", { name: "Cancelar" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Tentar de novo" }));
    await flush();
    expect((fetchMock.mock.calls[0] as [string])[0]).toBe("/api/v1/projects/p1/jobs/j1/retry");
    expect(FakeEventSource.instances).toHaveLength(2);
    expect(es().closed).toBe(false);
    emit(event("pending"));
    expect(screen.queryByRole("button", { name: "Tentar de novo" })).toBeNull();
  });
});

describe("códigos de erro", () => {
  it.each([
    [404, "Job não encontrado"],
    [409, "Ação não permitida no estado atual"],
    [429, "Muitas conexões abertas; tente em instantes"],
    [503, "Serviço de jobs indisponível"],
    [401, "Sem autenticação (use o modo local)"],
  ])("mostra a mensagem do código %i", async (status, text) => {
    fetchMock.mockImplementation(() => json(status, { detail: "texto interno da API" }));
    renderPanel();
    emit(event("running"));
    fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    await flush();
    expect(screen.getByTestId("job-error").textContent).toBe(text);
    expect(document.body.textContent).not.toContain("texto interno da API");
  });
  it("falha de rede vira serviço indisponível", async () => {
    fetchMock.mockImplementation(() => Promise.reject(new Error("rede")));
    renderPanel();
    fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    await flush();
    expect(screen.getByTestId("job-error").textContent).toBe("Serviço de jobs indisponível");
  });
});

describe("fallback de polling", () => {
  it("3 falhas seguidas fecham o stream e fazem polling a cada 2 s até o terminal", async () => {
    const replies = ["running", "publishing", "completed"];
    fetchMock.mockImplementation(() => json(200, { job_id: "j1", state: "RUNNING", progress_phase: null,
      lifecycle: replies.shift() ?? "completed", attempts: 1, max_attempts: 3, error_code: null, message: "não usar" }));
    renderPanel();
    fail();
    fail();
    expect(es().closed).toBe(false);
    expect(screen.queryByTestId("job-fallback")).toBeNull();
    fail();
    expect(es().closed).toBe(true);
    expect(screen.getByTestId("job-fallback").textContent).toBe(FALLBACK_NOTICE);
    await flush();
    expect((fetchMock.mock.calls[0] as [string])[0]).toBe("/api/v1/projects/p1/jobs/j1");
    expect(step("running").dataset["state"]).toBe("current");
    expect(screen.queryByTestId("job-message")).toBeNull();
    await flush(1999);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    await flush(1);
    expect(step("publishing").dataset["state"]).toBe("current");
    await flush(2000);
    expect(step("completed").dataset["state"]).toBe("current");
    await flush(10000);
    expect(fetchMock).toHaveBeenCalledTimes(3);
  });
  it("sucesso reinicia a contagem de falhas", () => {
    renderPanel();
    fail();
    fail();
    act(() => { es().onopen?.(); });
    fail();
    fail();
    expect(es().closed).toBe(false);
    emit(event("running"));
    fail();
    fail();
    expect(es().closed).toBe(false);
  });
});

describe("fallback: parada e erros", () => {
  it("para o polling ao desmontar", async () => {
    fetchMock.mockImplementation(() => json(200, { lifecycle: "running", attempts: 1 }));
    const view = renderPanel();
    fail(); fail(); fail();
    await flush();
    view.unmount();
    await flush(10000);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
  it("erro 404 no polling mostra a mensagem e para", async () => {
    fetchMock.mockImplementation(() => json(404, {}));
    renderPanel();
    fail(); fail(); fail();
    await flush();
    expect(screen.getByTestId("job-error").textContent).toBe("Job não encontrado");
    await flush(10000);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
  it("erro transitório no polling continua tentando", async () => {
    fetchMock.mockImplementation(() => json(503, {}));
    renderPanel();
    fail(); fail(); fail();
    await flush(4000);
    expect(fetchMock).toHaveBeenCalledTimes(3);
    expect(screen.getByTestId("job-error").textContent).toBe("Serviço de jobs indisponível");
  });
});
