import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from "vitest";
import {
  QuickEditPanel, REFUSED_MESSAGE, acceptLicense, chooseVariation, fetchLicenseTerms, fetchVariationImage, rollbackQuickEdit,
  sha256Hex, submitQuickEdit, validate,
} from "./geo_1203_quick_edit";

class FakeEventSource {
  static instances: FakeEventSource[] = [];
  onopen: (() => void) | null = null;
  onerror: (() => void) | null = null;
  readyState = 0;
  private readonly listeners: ((event: MessageEvent) => void)[] = [];
  constructor(readonly url: string) { FakeEventSource.instances.push(this); }
  addEventListener(name: string, fn: (event: MessageEvent) => void) { if (name === "progress") this.listeners.push(fn); }
  close() { this.readyState = 2; }
  emit(body: Record<string, unknown>) { for (const fn of this.listeners) fn({ data: JSON.stringify(body) } as MessageEvent); }
}
const emit = (lifecycle: string, extra: Record<string, unknown> = {}) => {
  const source = FakeEventSource.instances[FakeEventSource.instances.length - 1] as FakeEventSource;
  act(() => { source.emit({ job_id: "j", state: "RUNNING", lifecycle, message: "m", attempts: 1, error_code: null, artifacts: [], ...extra }); });
};

const reply = (status: number, body: unknown = {}) => Promise.resolve(new Response(JSON.stringify(body), { status }));
const png = () => Promise.resolve(new Response(new Blob(["png"]), { status: 200 }));
let fetchMock: MockInstance<typeof fetch>;
let created = 0;
let revoked: string[] = [];

beforeEach(() => {
  FakeEventSource.instances = [];
  created = 0;
  revoked = [];
  vi.stubGlobal("EventSource", FakeEventSource);
  URL.createObjectURL = vi.fn(() => `blob:v${String(++created)}`);
  URL.revokeObjectURL = vi.fn((url: string) => { revoked.push(url); });
  fetchMock = vi.spyOn(globalThis, "fetch");
});
afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

const props = { projectId: "p1", sourceId: "src-1", baseId: "patch-1", maskId: "mask-1" };
const urlOf = (input: Parameters<typeof fetch>[0]): string => (typeof input === "string" ? input : input instanceof URL ? input.href : input.url);
const calls = () => fetchMock.mock.calls.map(([url, init]) => ({ url: urlOf(url), init }));
const parse = (init: RequestInit | undefined) => JSON.parse(typeof init?.body === "string" ? init.body : "{}") as Record<string, unknown>;
const bodyOf = (index: number) => parse(calls()[index]?.init);

function submit(count = 1) {
  fireEvent.change(screen.getByTestId("quick-edit-instruction"), { target: { value: "  remover o carro  " } });
  fireEvent.change(screen.getByTestId("quick-edit-variations"), { target: { value: String(count) } });
  fireEvent.click(screen.getByTestId("quick-edit-submit"));
}

describe("cliente da API", () => {
  it("submit 202 envia o corpo do contrato com Idempotency-Key", async () => {
    fetchMock.mockReturnValueOnce(reply(202, { session_id: "s1", job_id: "j1" }));
    const result = await submitQuickEdit("p1", { instruction: "x", sourceId: "src", baseId: "b", maskId: "m", variations: 2 });
    expect(result).toEqual({ ok: true, value: { sessionId: "s1", jobId: "j1" } });
    const { url, init } = calls()[0] ?? { url: "", init: undefined };
    expect(url).toBe("/api/v1/projects/p1/quick-edits");
    expect(parse(init)).toEqual({ instruction: "x", source_id: "src", base_id: "b", mask_id: "m", variations: 2 });
    expect((init?.headers as Record<string, string>)["Idempotency-Key"]).toMatch(/^[0-9a-f-]{36}$/);
  });
  it("distingue recusa tipada de 422 comum e trata falha de rede", async () => {
    fetchMock.mockReturnValueOnce(reply(422, { reason_codes: ["X"] })).mockReturnValueOnce(reply(422, { detail: "x" })).mockRejectedValueOnce(new Error("net"));
    const input = { instruction: "x", sourceId: "s", baseId: "b", maskId: "m", variations: 1 };
    expect(await submitQuickEdit("p1", input)).toEqual({ ok: false, status: 422, refused: true });
    expect(await submitQuickEdit("p1", input)).toEqual({ ok: false, status: 422, refused: false });
    expect(await submitQuickEdit("p1", input)).toEqual({ ok: false, status: 0 });
  });
  it("choice, rollback e imagem usam os endpoints do contrato", async () => {
    fetchMock.mockReturnValueOnce(reply(200)).mockReturnValueOnce(reply(200)).mockReturnValueOnce(png()).mockReturnValueOnce(reply(404));
    expect((await chooseVariation("s1", 2)).ok).toBe(true);
    expect((await rollbackQuickEdit("s1")).ok).toBe(true);
    expect(await fetchVariationImage("s1", 1)).toEqual({ ok: true, value: "blob:v1" });
    expect(await fetchVariationImage("s1", 0)).toEqual({ ok: false, status: 404 });
    const [choice, rollback, image] = calls();
    expect(choice?.url).toBe("/api/v1/quick-edits/s1/choice");
    expect(parse(choice?.init)).toEqual({ index: 2 });
    expect(rollback?.url).toBe("/api/v1/quick-edits/s1/rollback");
    expect(image?.url).toBe("/api/v1/quick-edits/s1/variations/1/image");
    expect(image?.init).toMatchObject({ cache: "no-store", credentials: "same-origin" });
  });
  it("licença: hash SHA-256 do texto exibido e mapeamento 201/409/404", async () => {
    expect(await sha256Hex("abc")).toBe("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    fetchMock.mockReturnValueOnce(reply(201, { attestation_id: "a" })).mockReturnValueOnce(reply(409)).mockReturnValueOnce(reply(404));
    expect((await acceptLicense("p1", "g", "abc")).ok).toBe(true);
    expect(bodyOf(0)).toEqual({ license_text_hash: "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" });
    expect(await acceptLicense("p1", "g", "abc")).toMatchObject({ ok: false, status: 409 });
    expect(await acceptLicense("p1", "g", "abc")).toMatchObject({ ok: false, status: 404 });
  });
  it("lê o texto da licença do servidor", async () => {
    fetchMock.mockReturnValueOnce(reply(200, { license_text: "Texto", license_text_hash: "a".repeat(64) })).mockReturnValueOnce(reply(404));
    expect(await fetchLicenseTerms("p1", "g")).toEqual({ ok: true, value: { text: "Texto" } });
    expect(calls()[0]?.url).toBe("/api/v1/projects/p1/sources/g/license-terms");
    expect(await fetchLicenseTerms("p1", "g")).toMatchObject({ ok: false, status: 404 });
  });
});

describe("QuickEditPanel", () => {
  it("valida máscara ausente e instrução vazia sem chamar a API", () => {
    const { rerender } = render(<QuickEditPanel projectId="p1" sourceId="s" />);
    expect(screen.getByTestId("quick-edit-submit")).toBeDisabled();
    expect(screen.getByTestId("quick-edit-hint")).toHaveTextContent("Desenhe a máscara");
    rerender(<QuickEditPanel {...props} />);
    fireEvent.click(screen.getByTestId("quick-edit-submit"));
    expect(screen.getByTestId("quick-edit-validation")).toHaveTextContent("Escreva a instrução");
    expect(fetchMock).not.toHaveBeenCalled();
  });
  it("valida limites só como UX", () => {
    expect(validate("a".repeat(1001), 1, true)).toContain("1000");
    expect(validate("ok", 4, true)).toContain("variações");
    expect(validate("ok", 3, true)).toBe("");
  });
});

describe("QuickEditPanel: variações", () => {
  it("1 variação: candidata não aplica nada; escolha vira overlay e rollback limpa", async () => {
    fetchMock.mockReturnValueOnce(reply(202, { session_id: "s1", job_id: "j1" }));
    render(<QuickEditPanel {...props} />);
    submit(1);
    await screen.findByTestId("job-progress-panel");
    expect(bodyOf(0)).toMatchObject({ instruction: "remover o carro", base_id: "patch-1", mask_id: "mask-1", variations: 1 });
    expect(FakeEventSource.instances[0]?.url).toBe("/api/v1/projects/p1/jobs/j1/events");
    fetchMock.mockReturnValueOnce(png());
    emit("completed");
    const candidates = await screen.findByTestId("quick-edit-candidates");
    expect(within(candidates).getAllByRole("img")).toHaveLength(1);
    expect(screen.queryByTestId("quick-edit-overlay")).toBeNull();
    fetchMock.mockReturnValueOnce(reply(200, { state: "CHOSEN" }));
    fireEvent.click(screen.getByTestId("quick-edit-choose-0"));
    expect(await screen.findByTestId("quick-edit-overlay")).toBeInTheDocument();
    fetchMock.mockReturnValueOnce(reply(200));
    fireEvent.click(screen.getByTestId("quick-edit-rollback"));
    await waitFor(() => { expect(screen.queryByTestId("quick-edit-overlay")).toBeNull(); });
    expect(revoked).toContain("blob:v1");
  });
  it("3 variações: lado a lado, só a escolhida fica e as outras são revogadas", async () => {
    fetchMock.mockReturnValueOnce(reply(202, { session_id: "s1", job_id: "j1" }));
    render(<QuickEditPanel {...props} />);
    submit(3);
    await screen.findByTestId("job-progress-panel");
    fetchMock.mockImplementation(() => png());
    emit("completed");
    await screen.findByTestId("quick-edit-variation-2");
    expect(screen.getAllByRole("img")).toHaveLength(3);
    fetchMock.mockReset();
    fetchMock.mockReturnValueOnce(reply(200));
    fireEvent.click(screen.getByTestId("quick-edit-choose-1"));
    const overlay = await screen.findByTestId("quick-edit-overlay");
    expect(within(overlay).getByRole("img")).toHaveAttribute("src", "blob:v2");
    expect(revoked.sort()).toEqual(["blob:v1", "blob:v3"]);
    expect(screen.queryByTestId("quick-edit-variation-0")).toBeNull();
  });
});

describe("QuickEditPanel: estados", () => {
  it("recusa do roteador no job é estado próprio, sem texto técnico", async () => {
    fetchMock.mockReturnValueOnce(reply(202, { session_id: "s1", job_id: "j1" }));
    render(<QuickEditPanel {...props} />);
    submit();
    await screen.findByTestId("job-progress-panel");
    emit("failed", { error_code: "EDIT_REFUSED" });
    const alert = await screen.findByTestId("quick-edit-refused");
    expect(alert).toHaveTextContent(REFUSED_MESSAGE);
    expect(document.body.textContent).not.toContain("EDIT_REFUSED");
  });
  it("recusa tipada no submit (422 com reason_codes) mostra a mesma mensagem", async () => {
    fetchMock.mockReturnValueOnce(reply(422, { reason_codes: ["MODEL_NOT_ENABLED"], refusal_hash: "h", audit_id: "a" }));
    render(<QuickEditPanel {...props} />);
    submit();
    expect(await screen.findByTestId("quick-edit-refused")).toHaveTextContent(REFUSED_MESSAGE);
    expect(document.body.textContent).not.toMatch(/MODEL_NOT_ENABLED|audit/);
  });
});

describe("QuickEditPanel: erros", () => {
  it.each([[401, "sessão expirou"], [403, "licença"], [404, "não foi encontrada"], [409, "não é mais válida"], [422, "inválida"]])(
    "mensagem própria para %i sem botão de retry", async (status, text) => {
      fetchMock.mockReturnValueOnce(reply(status, { detail: "SEGREDO-INTERNO", stack: "trace" }));
      render(<QuickEditPanel {...props} />);
      submit();
      expect(await screen.findByTestId("quick-edit-error")).toHaveTextContent(text);
      expect(document.body.textContent).not.toContain("SEGREDO-INTERNO");
      expect(screen.queryByTestId("quick-edit-retry")).toBeNull();
    });
  it("502 oferece 'Tentar novamente' que reenvia", async () => {
    fetchMock.mockReturnValueOnce(reply(502)).mockReturnValueOnce(reply(202, { session_id: "s2", job_id: "j2" }));
    render(<QuickEditPanel {...props} />);
    submit();
    fireEvent.click(await screen.findByTestId("quick-edit-retry"));
    expect(await screen.findByTestId("job-progress-panel")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });
});

describe("QuickEditPanel: sessão", () => {
  it("revoga as URLs ao desmontar", async () => {
    fetchMock.mockReturnValueOnce(reply(202, { session_id: "s1", job_id: "j1" }));
    const { unmount } = render(<QuickEditPanel {...props} />);
    submit(1);
    await screen.findByTestId("job-progress-panel");
    fetchMock.mockReturnValueOnce(png());
    emit("completed");
    await screen.findByTestId("quick-edit-candidates");
    unmount();
    expect(revoked).toEqual(["blob:v1"]);
  });
  it("job cancelado não deixa overlay parcial", async () => {
    fetchMock.mockReturnValueOnce(reply(202, { session_id: "s1", job_id: "j1" }));
    render(<QuickEditPanel {...props} />);
    submit();
    await screen.findByTestId("job-progress-panel");
    emit("cancelled");
    expect(await screen.findByTestId("quick-edit-cancelled")).toBeInTheDocument();
    expect(screen.queryByTestId("quick-edit-overlay")).toBeNull();
  });
  it("409 na escolha mostra sessão inválida", async () => {
    fetchMock.mockReturnValueOnce(reply(202, { session_id: "s1", job_id: "j1" }));
    render(<QuickEditPanel {...props} />);
    submit();
    await screen.findByTestId("job-progress-panel");
    fetchMock.mockReturnValueOnce(png());
    emit("completed");
    await screen.findByTestId("quick-edit-candidates");
    fetchMock.mockReturnValueOnce(reply(409));
    fireEvent.click(screen.getByTestId("quick-edit-choose-0"));
    expect(await screen.findByTestId("quick-edit-error")).toHaveTextContent("não é mais válida");
  });
});

describe("licença Google (ADR-062)", () => {
  const google = { ...props, sourceId: "geo-google-satellite", requiresLicense: true };
  const TEXT = "Termos <b>do</b> provedor";

  it("Editar fica bloqueado até o aceite; texto puro e hash do texto exibido", async () => {
    render(<QuickEditPanel {...google} />);
    expect(screen.getByTestId("quick-edit-submit")).toBeDisabled();
    fetchMock.mockReturnValueOnce(reply(200, { license_text: TEXT, license_text_hash: "f".repeat(64) }));
    fireEvent.click(screen.getByTestId("quick-edit-license-open"));
    const shown = await screen.findByTestId("quick-edit-license-text");
    expect(shown.textContent).toBe(TEXT);
    expect(shown.querySelector("b")).toBeNull();
    fireEvent.click(screen.getByRole("checkbox"));
    fetchMock.mockReturnValueOnce(reply(201, { attestation_id: "a" }));
    fireEvent.click(screen.getByRole("button", { name: "Aceitar licença" }));
    await waitFor(() => { expect(screen.getByTestId("quick-edit-submit")).toBeEnabled(); });
    expect(bodyOf(1)).toEqual({ license_text_hash: await sha256Hex(TEXT) });
    expect(screen.getByTestId("quick-edit-license-open")).toHaveFocus();
  });
});

describe("licença Google: falhas", () => {
  const google = { ...props, sourceId: "geo-google-satellite", requiresLicense: true };

  it("409 recarrega o texto e pede novo aceite", async () => {
    render(<QuickEditPanel {...google} />);
    fetchMock.mockReturnValueOnce(reply(200, { license_text: "v1" }));
    fireEvent.click(screen.getByTestId("quick-edit-license-open"));
    await screen.findByText("v1");
    fireEvent.click(screen.getByRole("checkbox"));
    fetchMock.mockReturnValueOnce(reply(409)).mockReturnValueOnce(reply(200, { license_text: "v2" }));
    fireEvent.click(screen.getByRole("button", { name: "Aceitar licença" }));
    expect(await screen.findByText("v2")).toBeInTheDocument();
    expect(screen.getByTestId("quick-edit-license-notice")).toHaveTextContent("mudou");
    expect(screen.getByRole("checkbox")).not.toBeChecked();
    expect(screen.getByTestId("quick-edit-submit")).toBeDisabled();
  });
  it("termos não cadastrados (404) mostram mensagem clara e não permitem aceitar", async () => {
    render(<QuickEditPanel {...google} />);
    fetchMock.mockReturnValueOnce(reply(404));
    fireEvent.click(screen.getByTestId("quick-edit-license-open"));
    expect(await screen.findByTestId("quick-edit-license-error")).toHaveTextContent("não estão cadastrados");
    expect(screen.getByRole("button", { name: "Aceitar licença" })).toBeDisabled();
    fireEvent.keyDown(screen.getByRole("dialog"), { key: "Escape" });
    expect(screen.queryByRole("dialog")).toBeNull();
  });
});
