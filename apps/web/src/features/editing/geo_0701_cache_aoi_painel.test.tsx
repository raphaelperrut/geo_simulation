import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from "vitest";
import type { LayerDescriptor } from "../projects/geo_0305_painel_de_camadas";
import type { SelectionOutput } from "./geo_0701_brush_poligono_e_retangulo";
import { CacheAoiPanel, clampZoom, PRELOAD_URL, selectionBbox } from "./geo_0701_cache_aoi_painel";

const base: LayerDescriptor = {
  id: "geo-google-satellite", nome: "Google Satellite", tipo: "base", visivel: true, opacidade: 1, ordem: 0, removivel: false,
  termos: "Uso sujeito aos termos do provedor", atribuicao: "Imagens © Google", policy: "VIEW_ONLY",
};
const rect: SelectionOutput = { tipo: "retangulo", vertices: [[-46.5, -23.9], [-46.1, -23.4]] };

let fetchMock: MockInstance<typeof fetch>;
const json = (status: number, body: unknown) => Promise.resolve(new Response(JSON.stringify(body), { status }));
const flush = async (ms = 0) => { await act(async () => { await vi.advanceTimersByTimeAsync(ms); }); };

beforeEach(() => {
  vi.useFakeTimers();
  fetchMock = vi.spyOn(globalThis, "fetch");
});
afterEach(() => {
  fetchMock.mockRestore();
  vi.useRealTimers();
});

const renderPanel = (selection: SelectionOutput | undefined = rect) =>
  render(<CacheAoiPanel selection={selection} activeBase={base} zoom={12.4} />);
const status = () => (screen.getByRole("status").textContent);
async function start() {
  fireEvent.click(screen.getByRole("button", { name: "Pré-carregar área" }));
  await flush();
}

describe("bbox e zoom", () => {
  it("calcula bbox para retângulo, polígono e brush", () => {
    expect(selectionBbox(rect)).toEqual([-46.5, -23.9, -46.1, -23.4]);
    expect(selectionBbox({ tipo: "poligono", vertices: [[1, 5], [3, 2], [2, 9]] })).toEqual([1, 2, 3, 9]);
    expect(selectionBbox({ tipo: "brush", pontos: [[-1, 4], [6, -2]], raio: 3 })).toEqual([-1, -2, 6, 4]);
  });
  it("arredonda e limita o zoom a 0..30", () => {
    expect([clampZoom(12.6), clampZoom(-3), clampZoom(99), clampZoom(undefined)]).toEqual([13, 0, 30, 0]);
  });
  it("envia o corpo esperado no POST", async () => {
    fetchMock.mockImplementation(() => json(400, {}));
    renderPanel();
    await start();
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe("/api/v1/projects/local/aoi-cache/preloads");
    expect(init.method).toBe("POST");
    expect(JSON.parse(init.body as string)).toEqual({ source_id: base.id, bbox: [-46.5, -23.9, -46.1, -23.4], zoom: 12 });
  });
});

describe("erros do POST", () => {
  it.each([
    [400, "Área inválida"],
    [422, "Área grande demais: diminua a área ou o zoom (máx. 1024 tiles)"],
    [403, "Esta fonte não permite cache"],
    [429, "Já existe uma pré-carga em andamento"],
    [401, "Sem autenticação (use o modo local)"],
    [503, "Cache indisponível"],
    [404, "Cache indisponível"],
  ])("mapeia %i", async (code, text) => {
    fetchMock.mockImplementation(() => json(code, { detail: "http://10.0.0.1/segredo /var/x" }));
    renderPanel();
    await start();
    expect(status()).toBe(`Falha: ${text}`);
    expect(document.body.textContent).not.toMatch(/10\.0\.0\.1|\/var\/x|segredo/);
  });
  it("falha de rede vira Cache indisponível", async () => {
    fetchMock.mockRejectedValue(new TypeError("fetch failed http://127.0.0.1:8000"));
    renderPanel();
    await start();
    expect(status()).toBe("Falha: Cache indisponível");
    expect(document.body.textContent).not.toContain("127.0.0.1");
  });
});

const prov = { source_id: "x", url_template: "https://tiles.example/{z}/{x}/{y}", fetched_at_utc: "2026-01-02T03:04:05Z" };

describe("polling: complete", () => {
  it("avança até complete com barra de progresso e sem URL", async () => {
    let n = 0;
    fetchMock.mockImplementation((input) => {
      if (input === PRELOAD_URL) return json(202, { preload_id: "p1", status: "running" });
      n += 1;
      return n === 1
        ? json(200, { preload_id: "p1", status: "running", expected: 10, obtained: 4, provenance: null })
        : json(200, { preload_id: "p1", status: "complete", expected: 10, obtained: 10, provenance: prov });
    });
    renderPanel();
    await start();
    expect(status()).toBe("Pré-carga iniciada");
    expect(screen.getByRole("button", { name: "Pré-carregar área" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Limpar cache" })).toBeDisabled();
    await flush(1000);
    expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe("4");
    await flush(1000);
    expect(status()).toBe("Área pronta (10 tiles)");
    expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe("10");
    expect(screen.getByRole("button", { name: "Limpar cache" })).toBeEnabled();
    const text = document.body.textContent;
    expect(text).toContain("2026-01-02T03:04:05Z");
    expect(text).toContain("Uso sujeito aos termos da fonte");
    expect(text).toContain("Imagens © Google");
    expect(text).not.toMatch(/tiles\.example|https?:|\/api\//);
    expect(fetchMock).toHaveBeenCalledTimes(3);
  });

});

describe("polling: incomplete, erro e desmontagem", () => {
  it("incomplete mostra faltantes e Tentar de novo repete o POST", async () => {
    fetchMock.mockImplementation((input) => input === PRELOAD_URL
      ? json(202, { preload_id: "p1", status: "running" })
      : json(200, { preload_id: "p1", status: "incomplete", expected: 10, obtained: 7, provenance: null }));
    renderPanel();
    await start();
    await flush(1000);
    expect(status()).toBe("Faltaram 3 tiles");
    fireEvent.click(screen.getByRole("button", { name: "Tentar de novo" }));
    await flush();
    expect(fetchMock.mock.calls.filter(([, i]) => i?.method === "POST")).toHaveLength(2);
  });

  it("erro no status vira Cache indisponível", async () => {
    fetchMock.mockImplementation((input) => input === PRELOAD_URL
      ? json(202, { preload_id: "p1", status: "running" }) : json(404, { detail: "Pre-carga inexistente" }));
    renderPanel();
    await start();
    await flush(1000);
    expect(status()).toBe("Falha: Cache indisponível");
  });

  it("para o polling ao desmontar", async () => {
    fetchMock.mockImplementation((input) => input === PRELOAD_URL
      ? json(202, { preload_id: "p1", status: "running" })
      : json(200, { preload_id: "p1", status: "running", expected: 10, obtained: 1, provenance: null }));
    const { unmount } = renderPanel();
    await start();
    await flush(1000);
    const calls = fetchMock.mock.calls.length;
    unmount();
    await flush(5000);
    expect(fetchMock.mock.calls.length).toBe(calls);
  });
});

describe("estados e limpeza", () => {
  it("desabilita Pré-carregar sem seleção", () => {
    render(<CacheAoiPanel selection={undefined} activeBase={base} zoom={12} />);
    expect(screen.getByRole("button", { name: "Pré-carregar área" })).toBeDisabled();
    expect(fetchMock).not.toHaveBeenCalled();
  });
  it("limpa só após confirmação no painel", async () => {
    fetchMock.mockImplementation(() => json(200, { deleted: 12 }));
    renderPanel();
    fireEvent.click(screen.getByRole("button", { name: "Limpar cache" }));
    expect(fetchMock).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    expect(fetchMock).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "Limpar cache" }));
    fireEvent.click(screen.getByRole("button", { name: "Confirmar limpeza" }));
    await flush();
    expect(fetchMock).toHaveBeenCalledWith("/api/v1/aoi-cache", { method: "DELETE" });
    expect(document.body.textContent).toContain("12 tiles apagados");
  });
  it("falha na limpeza mostra Cache indisponível", async () => {
    fetchMock.mockImplementation(() => json(503, {}));
    renderPanel();
    fireEvent.click(screen.getByRole("button", { name: "Limpar cache" }));
    fireEvent.click(screen.getByRole("button", { name: "Confirmar limpeza" }));
    await flush();
    expect(document.body.textContent).toContain("Cache indisponível");
  });
});
