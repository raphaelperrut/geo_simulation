import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from "vitest";
import type { LayerDescriptor } from "../projects/geo_0305_painel_de_camadas";
import type { SelectionOutput } from "./geo_0701_brush_poligono_e_retangulo";
import { CacheAoiPanel, clampZoom, selectionBbox, type CacheAoiPanelProps } from "./geo_0701_cache_aoi_painel";

const projectId = "45f58fb1-d22e-41f4-a619-421763d56cf0";
const preload = `/api/v1/projects/${projectId}/aoi-cache/preloads`;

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
  vi.setSystemTime(new Date("2026-12-05T22:21:38.193Z"));
  fetchMock = vi.spyOn(globalThis, "fetch");
});
afterEach(() => {
  fetchMock.mockRestore();
  vi.useRealTimers();
});

const renderPanel = (selection: SelectionOutput | undefined = rect, onReady?: CacheAoiPanelProps["onReady"]) =>
  render(<CacheAoiPanel projectId={projectId} onReady={onReady} selection={selection} activeBase={base} zoom={12.4} />);
const status = () => (screen.getByRole("status").textContent);
const zoomInput = () => screen.getByRole("spinbutton", { name: "Zoom da pré-carga" });
const changeZoom = (value: string) => fireEvent.change(zoomInput(), { target: { value } });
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
  it("arredonda e limita o zoom a 0..22", () => {
    expect([clampZoom(12.6), clampZoom(-3), clampZoom(99), clampZoom(undefined)]).toEqual([13, 0, 22, 0]);
  });
});

describe("campo de zoom", () => {
  it("acompanha o zoom do mapa até o usuário editar", async () => {
    fetchMock.mockImplementation(() => json(400, {}));
    const { rerender } = renderPanel();
    expect(zoomInput()).toHaveValue(12);
    rerender(<CacheAoiPanel projectId={projectId} selection={rect} activeBase={base} zoom={13.6} />);
    expect(zoomInput()).toHaveValue(14);
    changeZoom("11");
    rerender(<CacheAoiPanel projectId={projectId} selection={rect} activeBase={base} zoom={9} />);
    expect(zoomInput()).toHaveValue(11);
    await start();
    expect(fetchMock.mock.calls[0]?.[1]?.body).toBe(JSON.stringify({
      source_id: base.id, bbox: selectionBbox(rect), zoom: 11,
    }));
  });
  it.each(["0", "22"])("aceita o limite de zoom %s", (value) => {
    renderPanel({ tipo: "retangulo", vertices: [[0, 0], [0.00001, 0.00001]] });
    changeZoom(value);
    expect(zoomInput()).toHaveAttribute("aria-invalid", "false");
    expect(screen.getByRole("button", { name: "Pré-carregar área" })).toBeEnabled();
  });
  it.each(["23", "-1", "1.5", ""])("rejeita o zoom %j com descrição acessível", (value) => {
    renderPanel();
    changeZoom(value);
    expect(zoomInput()).toHaveAttribute("aria-invalid", "true");
    expect(zoomInput()).toHaveAccessibleDescription("Informe um zoom inteiro de 0 a 22.");
    expect(screen.getByText("Informe um zoom inteiro de 0 a 22.")).toBeVisible();
    expect(screen.getByRole("button", { name: "Pré-carregar área" })).toBeDisabled();
  });
});

describe("estimativa XYZ", () => {
  it.each([
    [[[0, 0], [0.06, 0.03]], "14", 6],
    [[[-180, 0], [0, 30]], "1", 1],
  ] as const)("estima os tiles da bbox %j no zoom %s", (vertices, zoom, expected) => {
    renderPanel({ tipo: "retangulo", vertices });
    changeZoom(zoom);
    expect(screen.getByText(`Estimativa: ${String(expected)} tiles`)).toBeVisible();
  });
  it("permite 1024 tiles e bloqueia acima do limite", async () => {
    renderPanel({ tipo: "retangulo", vertices: [[-179, -85], [179, 85]] });
    changeZoom("5");
    expect(screen.getByText("Estimativa: 1024 tiles")).toBeVisible();
    expect(screen.getByRole("button", { name: "Pré-carregar área" })).toBeEnabled();
    changeZoom("6");
    expect(screen.getByText("Estimativa: 4096 tiles")).toBeVisible();
    expect(screen.getByText("Área grande demais para esse zoom (máx. 1024 tiles)")).toBeVisible();
    expect(screen.getByRole("button", { name: "Pré-carregar área" })).toBeDisabled();
    await start();
    expect(fetchMock).not.toHaveBeenCalled();
  });
  it("envia o corpo esperado no POST", async () => {
    fetchMock.mockImplementation(() => json(400, {}));
    renderPanel();
    await start();
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe(preload);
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

const prov = { source_id: "x", url_template: "https://tiles.example/{z}/{x}/{y}", fetched_at_utc: "2026-12-05T22:21:38.193002+00:00" };

describe("polling: complete", () => {
  it("avança até complete com barra de progresso e sem URL", async () => {
    let n = 0;
    fetchMock.mockImplementation((input) => {
      if (input === preload) return json(202, { preload_id: "p1", status: "running" });
      n += 1;
      return n === 1
        ? json(200, { preload_id: "p1", status: "running", expected: 10, obtained: 4, provenance: null })
        : json(200, { preload_id: "p1", status: "complete", expected: 10, obtained: 10, provenance: prov });
    });
    const onReady = vi.fn();
    renderPanel(rect, onReady);
    await start();
    expect(status()).toBe("Pré-carga iniciada");
    expect(screen.getByRole("button", { name: "Pré-carregar área" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Limpar cache" })).toBeDisabled();
    await flush(1000);
    expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe("4");
    await flush(1000);
    expect(status()).toBe("Área pronta (10 tiles)");
    expect(onReady).toHaveBeenCalledExactlyOnceWith({ preload_id: "p1", bbox: selectionBbox(rect), zoom: 12 });
    expect(fetchMock).toHaveBeenNthCalledWith(3, `${preload}/p1`);
    expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe("10");
    expect(screen.getByRole("button", { name: "Limpar cache" })).toBeEnabled();
    const text = document.body.textContent;
    expect(text).toContain("Fonte: Google Satellite — baixado em 05/12/2026, 19:21:38");
    expect(text).toContain("Uso sujeito aos termos da fonte");
    expect(text).toContain("Imagens © Google");
    expect(text).not.toMatch(/tiles\.example|https?:|\/api\//);
    expect(fetchMock).toHaveBeenCalledTimes(3);
  });

  it("omite a linha de proveniência se a data ISO for inválida", async () => {
    fetchMock.mockImplementation((input) => input === preload
      ? json(202, { preload_id: "p1" })
      : json(200, { status: "complete", expected: 6, obtained: 6, provenance: { fetched_at_utc: "2026-02-30T22:21:38Z" } }));
    renderPanel();
    await start();
    await flush(1000);
    expect(status()).toBe("Área pronta (6 tiles)");
    expect(screen.queryByText(/baixado em/)).toBeNull();
  });
});

describe("polling: incomplete, erro e desmontagem", () => {
  it("incomplete mostra faltantes e Tentar de novo repete o POST", async () => {
    fetchMock.mockImplementation((input) => input === preload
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
    fetchMock.mockImplementation((input) => input === preload
      ? json(202, { preload_id: "p1", status: "running" }) : json(404, { detail: "Pre-carga inexistente" }));
    renderPanel();
    await start();
    await flush(1000);
    expect(status()).toBe("Falha: Cache indisponível");
  });

  it("para o polling ao desmontar", async () => {
    fetchMock.mockImplementation((input) => input === preload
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

describe("ações indisponíveis", () => {
  it.each([undefined, "local"])("bloqueia as ações sem projeto UUID (%s)", (invalidId) => {
    render(<CacheAoiPanel projectId={invalidId} selection={rect} activeBase={base} zoom={12} />);
    expect(screen.getByText("Cache indisponível sem projeto ativo.")).toBeVisible();
    for (const name of ["Pré-carregar área", "Limpar cache"]) {
      const button = screen.getByRole("button", { name });
      expect(button).toBeDisabled();
      fireEvent.click(button);
    }
    expect(fetchMock).not.toHaveBeenCalled();
  });
  it("desabilita Pré-carregar sem seleção", () => {
    render(<CacheAoiPanel projectId={projectId} selection={undefined} activeBase={base} zoom={12} />);
    expect(screen.getByRole("button", { name: "Pré-carregar área" })).toBeDisabled();
    expect(fetchMock).not.toHaveBeenCalled();
  });
});

describe("limpeza", () => {
  it("limpa só após confirmação no painel", async () => {
    fetchMock.mockImplementation((input, init) => {
      if (init?.method === "DELETE") return json(200, { deleted: 12 });
      return input === preload ? json(202, { preload_id: "p1" })
        : json(200, { status: "complete", expected: 6, obtained: 6, provenance: prov });
    });
    const onReady = vi.fn();
    renderPanel(rect, onReady);
    await start();
    await flush(1000);
    expect(status()).toBe("Área pronta (6 tiles)");
    expect(screen.getByRole("progressbar")).toBeVisible();
    expect(screen.getByText(/baixado em/)).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "Limpar cache" }));
    expect(fetchMock).toHaveBeenCalledTimes(2);
    fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    expect(fetchMock).toHaveBeenCalledTimes(2);
    fireEvent.click(screen.getByRole("button", { name: "Limpar cache" }));
    fireEvent.click(screen.getByRole("button", { name: "Confirmar limpeza" }));
    await flush();
    expect(fetchMock).toHaveBeenCalledWith("/api/v1/aoi-cache", { method: "DELETE" });
    expect(document.body.textContent).toContain("12 tiles apagados");
    expect(onReady).toHaveBeenCalledTimes(2);
    expect(onReady).toHaveBeenLastCalledWith(undefined);
    expect(status()).toBe("");
    expect(screen.queryByRole("progressbar")).toBeNull();
    expect(screen.queryByText(/baixado em/)).toBeNull();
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
