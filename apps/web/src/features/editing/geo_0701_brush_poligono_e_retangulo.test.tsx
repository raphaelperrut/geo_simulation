import { fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from "vitest";
import { ResponsibilityEditor } from "../catalog/geo_0401_modal_de_responsabilidade";
import {
  MAX_BRUSH_POINTS, MAX_POLYGON_VERTICES, SelectionTools, validateSelection,
  type LngLat, type SelectionMap, type SelectionOutput,
} from "./geo_0701_brush_poligono_e_retangulo";

let fetchSpy: MockInstance<typeof fetch>;

beforeEach(() => {
  fetchSpy = vi.spyOn(globalThis, "fetch");
});

afterEach(() => {
  // Sem rede nem storage em nenhum teste.
  expect(fetchSpy).not.toHaveBeenCalled();
  fetchSpy.mockRestore();
});

// Mapa falso: 1 px de tela = 0.001 grau; origem da tela em (-46, -23); y cresce para baixo.
const fakeMap: SelectionMap = {
  unproject: ([x, y]) => ({ lng: -46 + x / 1000, lat: -23 - y / 1000 }),
  project: ([lng, lat]) => ({ x: (lng + 46) * 1000, y: (-23 - lat) * 1000 }),
};

function setup(props: Partial<Parameters<typeof SelectionTools>[0]> = {}) {
  const onSelectionChange = vi.fn<(selection: SelectionOutput) => void>();
  render(<SelectionTools map={fakeMap} onSelectionChange={onSelectionChange} {...props} />);
  const surface = screen.getByTestId("selection-surface");
  surface.getBoundingClientRect = () => ({ left: 0, top: 0, width: 400, height: 300, right: 400, bottom: 300, x: 0, y: 0, toJSON: () => ({}) });
  return { onSelectionChange, surface };
}

const tool = (name: string) => screen.getByRole("button", { name });
const at = (x: number, y: number) => ({ clientX: x, clientY: y, button: 0, pointerId: 1 });
const lngLat = (x: number, y: number): LngLat => [-46 + x / 1000, -23 - y / 1000];

function expectInactive(surface: HTMLElement, name: string) {
  expect(tool(name)).toHaveAttribute("aria-pressed", "false");
  expect(surface).toHaveAttribute("data-active", "false");
  expect(surface).toHaveStyle({ pointerEvents: "none" });
  expect(surface).toHaveAttribute("tabindex", "-1");
}

it("retângulo: press-drag-release converte tela→mapa e emite objeto serializável", async () => {
  const { onSelectionChange, surface } = setup();
  await userEvent.click(tool("Retângulo"));
  expect(surface).toHaveStyle({ pointerEvents: "auto" });
  fireEvent.pointerDown(surface, at(10, 20));
  fireEvent.pointerMove(surface, at(60, 90));
  expect(surface.querySelector("rect[data-preview='true']")).toHaveAttribute("stroke-dasharray");
  expect(onSelectionChange).not.toHaveBeenCalled();
  fireEvent.pointerUp(surface, at(110, 80));
  expect(onSelectionChange).toHaveBeenCalledTimes(1);
  const selection = onSelectionChange.mock.calls[0]?.[0];
  expect(selection).toEqual({ tipo: "retangulo", vertices: [lngLat(10, 20), lngLat(110, 80)] });
  expect(JSON.parse(JSON.stringify(selection))).toEqual(selection);
  expect(screen.getByTestId("selection-legend")).toHaveTextContent("Retângulo: 2 vértice(s)");
  expectInactive(surface, "Retângulo");
  expect(screen.getByText("Seleção confirmada. Clique numa ferramenta para desenhar de novo.")).toBeVisible();
});

it("polígono: clique por vértice e duplo clique fecha, consolidando duplicatas", async () => {
  const { onSelectionChange, surface } = setup();
  await userEvent.click(tool("Polígono"));
  for (const [x, y] of [[10, 10], [100, 10], [100, 100]] as const) fireEvent.pointerDown(surface, at(x, y));
  fireEvent.pointerMove(surface, at(40, 120));
  expect(surface.querySelector("polygon[data-preview='true']")).not.toBeNull();
  fireEvent.pointerDown(surface, at(50, 100));
  fireEvent.pointerDown(surface, at(50, 100));
  fireEvent.doubleClick(surface);
  expect(onSelectionChange).toHaveBeenCalledTimes(1);
  expect(onSelectionChange.mock.calls[0]?.[0]).toEqual({
    tipo: "poligono", vertices: [lngLat(10, 10), lngLat(100, 10), lngLat(100, 100), lngLat(50, 100)],
  });
  expectInactive(surface, "Polígono");
});

it("polígono com menos de 3 vértices mostra erro explícito e não emite", async () => {
  const { onSelectionChange, surface } = setup();
  await userEvent.click(tool("Polígono"));
  fireEvent.pointerDown(surface, at(10, 10));
  fireEvent.pointerDown(surface, at(80, 10));
  fireEvent.keyDown(surface, { key: "Enter" });
  expect(onSelectionChange).not.toHaveBeenCalled();
  expect(screen.getByRole("alert")).toHaveTextContent("Erro: O polígono precisa de ao menos 3 vértices.");
  expect(screen.getByTestId("selection-tools")).toHaveAttribute("data-state", "error");
});

it("brush: arrastar mostra prévia do raio em tempo real e emite pontos e raio", async () => {
  const { onSelectionChange, surface } = setup({ screenPxPerPatchPx: 2 });
  await userEvent.click(tool("Brush"));
  fireEvent.change(screen.getByLabelText("Raio do brush (px)"), { target: { value: "5" } });
  fireEvent.pointerDown(surface, at(20, 20));
  fireEvent.pointerMove(surface, at(50, 40));
  const wide = surface.querySelector("polyline[stroke-width='20']");
  expect(wide).not.toBeNull();
  fireEvent.pointerMove(surface, at(50, 40));
  fireEvent.pointerUp(surface, at(50, 40));
  expect(onSelectionChange.mock.calls[0]?.[0]).toEqual({ tipo: "brush", pontos: [lngLat(20, 20), lngLat(50, 40)], raio: 5 });
  expectInactive(surface, "Brush");
});

it("raio é limitado a inteiro 1..256", () => {
  setup();
  const input = screen.getByLabelText("Raio do brush (px)");
  fireEvent.change(input, { target: { value: "999" } });
  expect(input).toHaveValue(256);
  fireEvent.change(input, { target: { value: "0" } });
  expect(input).toHaveValue(1);
});

it("Esc cancela o rascunho, libera o ponteiro e desativa sem disparar onSelectionChange", async () => {
  const { onSelectionChange, surface } = setup();
  let captured = false;
  surface.setPointerCapture = vi.fn(() => { captured = true; });
  surface.hasPointerCapture = vi.fn(() => captured);
  const releasePointerCapture = vi.fn(() => { captured = false; });
  surface.releasePointerCapture = releasePointerCapture;
  await userEvent.click(tool("Retângulo"));
  fireEvent.pointerDown(surface, at(10, 20));
  fireEvent.pointerMove(surface, at(60, 90));
  fireEvent.keyDown(surface, { key: "Escape" });
  expect(releasePointerCapture).toHaveBeenCalledWith(1);
  expectInactive(surface, "Retângulo");
  fireEvent.pointerUp(surface, at(60, 90));
  expect(onSelectionChange).not.toHaveBeenCalled();
  expect(surface.querySelector("rect")).toBeNull();
  expect(screen.getByTestId("selection-legend")).toHaveTextContent("Seleção cancelada.");
});

it("teclado: Tab/foco, setas ajustam o canto e Enter confirma; Espaço inicia", async () => {
  const { onSelectionChange, surface } = setup();
  const user = userEvent.setup();
  await user.tab();
  expect(tool("Retângulo")).toHaveFocus();
  expect(screen.getByRole("radiogroup", { name: "Ferramentas de seleção" })).toBeInTheDocument();
  await user.keyboard(" ");
  expect(tool("Retângulo")).toHaveAttribute("aria-pressed", "true");
  surface.focus();
  expect(surface).toHaveFocus();
  fireEvent.keyDown(surface, { key: " " });
  fireEvent.keyDown(surface, { key: "ArrowRight" });
  fireEvent.keyDown(surface, { key: "ArrowDown" });
  fireEvent.keyDown(surface, { key: "ArrowRight", shiftKey: true });
  fireEvent.keyDown(surface, { key: "Enter" });
  // Cursor inicial no centro 200x150; segundo canto = +8+1 em x, +8 em y.
  expect(onSelectionChange.mock.calls[0]?.[0]).toEqual({ tipo: "retangulo", vertices: [lngLat(200, 150), lngLat(209, 158)] });
  expectInactive(surface, "Retângulo");
});

it("teclado: polígono com Espaço e setas, Enter fecha; brush desloca com setas", () => {
  const { onSelectionChange, surface } = setup();
  fireEvent.click(tool("Polígono"));
  surface.focus();
  fireEvent.keyDown(surface, { key: " " });
  fireEvent.keyDown(surface, { key: "ArrowRight" });
  fireEvent.keyDown(surface, { key: " " });
  fireEvent.keyDown(surface, { key: "ArrowDown" });
  fireEvent.keyDown(surface, { key: " " });
  fireEvent.keyDown(surface, { key: "ArrowLeft" });
  fireEvent.keyDown(surface, { key: "Enter" });
  expect(onSelectionChange.mock.calls[0]?.[0]).toEqual({
    tipo: "poligono", vertices: [lngLat(208, 150), lngLat(208, 158), lngLat(200, 158)],
  });
  expectInactive(surface, "Polígono");
  fireEvent.click(tool("Brush"));
  fireEvent.keyDown(surface, { key: " " });
  fireEvent.keyDown(surface, { key: "ArrowRight" });
  fireEvent.keyDown(surface, { key: "Enter" });
  expect(onSelectionChange.mock.calls[1]?.[0]).toEqual({ tipo: "brush", pontos: [lngLat(200, 158), lngLat(208, 158)], raio: 8 });
  expectInactive(surface, "Brush");
});

it("seleção toda fora do patch gera erro (cor + texto + role=alert) e não emite; parcial emite", async () => {
  const patch = { west: -46, east: -45.9, south: -23.2, north: -23 };
  const { onSelectionChange, surface } = setup({ patch });
  await userEvent.click(tool("Retângulo"));
  fireEvent.pointerDown(surface, at(200, 10));
  fireEvent.pointerUp(surface, at(300, 90));
  expect(onSelectionChange).not.toHaveBeenCalled();
  expect(screen.getByRole("alert")).toHaveTextContent("toda fora do patch");
  expect(screen.getByTestId("selection-tools")).toHaveAttribute("data-state", "error");
  fireEvent.pointerDown(surface, at(50, 10));
  fireEvent.pointerUp(surface, at(300, 90));
  expect(onSelectionChange).toHaveBeenCalledTimes(1);
  expect(screen.queryByRole("alert")).toBeNull();
  // Prévia/seleção cortada ao patch: clipPath com a caixa do patch projetada.
  expect(Number(surface.querySelector("clipPath rect")?.getAttribute("width"))).toBeCloseTo(100, 6);
});

it("estado bloqueado: enabled=false desabilita ferramentas e não emite", async () => {
  const { onSelectionChange, surface } = setup({ enabled: false });
  expect(screen.getByTestId("selection-tools")).toHaveAttribute("data-state", "blocked");
  for (const name of ["Retângulo", "Polígono", "Brush"]) {
    expect(tool(name)).toHaveAttribute("aria-disabled", "true");
    await userEvent.click(tool(name));
    expect(tool(name)).toHaveAttribute("aria-pressed", "false");
  }
  fireEvent.pointerDown(surface, at(10, 10));
  fireEvent.pointerUp(surface, at(50, 50));
  expect(onSelectionChange).not.toHaveBeenCalled();
  expect(surface).toHaveAttribute("aria-disabled", "true");
  expect(screen.getByTestId("selection-legend")).toHaveTextContent("desativadas");
});

it("enabled tem padrão true e vale com policy VIEW_ONLY, sem alterar o botão Editar", () => {
  render(
    <>
      <ResponsibilityEditor source={{ id: "geo-google-satellite", nome: "Google Satellite", policy: "VIEW_ONLY" }} />
      <SelectionTools map={fakeMap} />
    </>,
  );
  const group = screen.getByRole("radiogroup", { name: "Ferramentas de seleção" });
  for (const name of ["Retângulo", "Polígono", "Brush"]) {
    expect(within(group).getByRole("button", { name })).toHaveAttribute("aria-disabled", "false");
  }
  expect(screen.getByTestId("selection-tools")).toHaveAttribute("data-state", "allowed");
  expect(screen.getByRole("button", { name: "Editar" })).toBeDisabled();
});

it("sem map: coordenada inválida vira erro explícito", async () => {
  const onSelectionChange = vi.fn();
  render(<SelectionTools map={undefined} onSelectionChange={onSelectionChange} />);
  const surface = screen.getByTestId("selection-surface");
  await userEvent.click(tool("Brush"));
  fireEvent.pointerDown(surface, at(10, 10));
  fireEvent.pointerUp(surface, at(10, 10));
  expect(onSelectionChange).not.toHaveBeenCalled();
  expect(screen.getByRole("alert")).toHaveTextContent("não finita");
});

it("alvos ≥40px por token, legenda aria-live=polite e contorno não depende só de cor", () => {
  setup();
  expect(screen.getByTestId("selection-legend")).toHaveAttribute("aria-live", "polite");
  const css = document.querySelector("style")?.textContent ?? "";
  expect(css).toContain("min-height:var(--sel-touch)");
  expect(css).toContain("--sel-touch:var(--geo-touch,2.75rem)");
  expect(css).toContain("text-decoration:underline");
});

describe("GEO-0701 validateSelection", () => {
  const ok: LngLat[] = [[-46, -23], [-45.9, -23], [-45.9, -23.1]];
  it("aplica limites de cardinalidade antes de qualquer conversão", () => {
    const many = [...Array(MAX_POLYGON_VERTICES + 1).keys()].map((i) => [-46 + i * 1e-6, -23] as LngLat);
    expect(validateSelection("poligono", many, 1).ok).toBe(false);
    expect(validateSelection("poligono", ok.slice(0, 2), 1).ok).toBe(false);
    expect(validateSelection("poligono", ok, 1).ok).toBe(true);
    const points = Array.from({ length: MAX_BRUSH_POINTS }, () => [-46, -23] as LngLat);
    expect(validateSelection("brush", points, 256).ok).toBe(true);
    expect(validateSelection("brush", [...points, [-46, -23]], 1).ok).toBe(false);
    expect(validateSelection("brush", [], 1).ok).toBe(false);
  });

  it("recusa NaN, ±Infinity, lon fora de [-180,180], polos e antimeridiano", () => {
    for (const bad of [[Number.NaN, 0], [0, Number.POSITIVE_INFINITY], [0, Number.NEGATIVE_INFINITY], [181, 0], [-180.1, 0], [0, 90], [0, -91]] as LngLat[]) {
      expect(validateSelection("brush", [bad], 1).ok).toBe(false);
    }
    expect(validateSelection("poligono", [[179, 0], [-179, 0], [-179, 1]], 1)).toMatchObject({ ok: false });
    expect(validateSelection("brush", [[180, 0]], 1).ok).toBe(true);
  });

  it("raio: inteiro 1..256; retângulo precisa de área; vértices distintos", () => {
    for (const radius of [0, 257, 1.5, Number.NaN]) expect(validateSelection("brush", [[0, 0]], radius).ok).toBe(false);
    expect(validateSelection("retangulo", [[0, 0], [0, 1]], 1).ok).toBe(false);
    expect(validateSelection("retangulo", [[0, 0], [1, 1]], 1).ok).toBe(true);
    expect(validateSelection("poligono", [[0, 0], [1, 0], [0, 0]], 1).ok).toBe(false);
  });
});
