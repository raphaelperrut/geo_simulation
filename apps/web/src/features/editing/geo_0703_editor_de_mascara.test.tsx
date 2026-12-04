import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from "vitest";
import type { SelectionOutput } from "./geo_0701_brush_poligono_e_retangulo";
import {
  drawPreview, MAX_PLAN_STEPS, MaskEditor, parseSmoothRadius, stepLabel, type EditPlan,
} from "./geo_0703_editor_de_mascara";

let fetchSpy: MockInstance<typeof fetch>;
const calls: string[] = [];
const ctxMock = {
  clearRect: vi.fn(() => { calls.push("clear"); }), beginPath: vi.fn(), rect: vi.fn(), moveTo: vi.fn(), lineTo: vi.fn(), closePath: vi.fn(),
  stroke: vi.fn(() => { calls.push(`stroke:${ctxMock.strokeStyle}`); }),
  fill: vi.fn(() => { calls.push(`fill:${ctxMock.fillStyle}:${ctxMock.globalCompositeOperation}`); }),
  fillRect: vi.fn(() => { calls.push(`fillRect:${ctxMock.globalCompositeOperation}`); }),
  createPattern: vi.fn(() => "PATTERN"),
  fillStyle: "", strokeStyle: "", lineWidth: 1, lineCap: "", lineJoin: "", globalCompositeOperation: "source-over",
};

beforeEach(() => {
  fetchSpy = vi.spyOn(globalThis, "fetch");
  calls.length = 0;
  vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(ctxMock as unknown as CanvasRenderingContext2D);
});

afterEach(() => {
  // Sem rede em nenhum teste: a máscara oficial é a do Python.
  expect(fetchSpy).not.toHaveBeenCalled();
  fetchSpy.mockRestore();
  vi.restoreAllMocks();
});

const rect: SelectionOutput = { tipo: "retangulo", vertices: [[-46, -23], [-45.9, -23.1]] };
const poly: SelectionOutput = { tipo: "poligono", vertices: [[-46, -23], [-45.9, -23], [-45.9, -23.1]] };
const brush: SelectionOutput = { tipo: "brush", pontos: [[-46, -23], [-45.95, -23.05]], raio: 8 };
const btn = (name: string) => screen.getByRole("button", { name });

function Harness({ initial, onPlan }: { readonly initial?: SelectionOutput; readonly onPlan?: (plan: EditPlan) => void }) {
  const [selection, setSelection] = useState<SelectionOutput | undefined>(initial);
  return (
    <>
      <button type="button" onClick={() => { setSelection(rect); }}>emitir retângulo</button>
      <button type="button" onClick={() => { setSelection({ ...poly }); }}>emitir polígono</button>
      <button type="button" onClick={() => { setSelection(brush); }}>emitir brush</button>
      <MaskEditor selection={selection} onPlanChange={onPlan} />
    </>
  );
}

describe("modo e passos", () => {
  it("modo adicionar/remover decide o passo e usa aria-pressed com ícone", async () => {
    const onPlan = vi.fn<(plan: EditPlan) => void>();
    render(<Harness onPlan={onPlan} />);
    expect(btn("⊕ Adicionar")).toHaveAttribute("aria-pressed", "true");
    expect(btn("⊖ Remover")).toHaveAttribute("aria-pressed", "false");
    await userEvent.click(btn("emitir retângulo"));
    await userEvent.click(btn("⊖ Remover"));
    expect(btn("⊖ Remover")).toHaveAttribute("aria-pressed", "true");
    await userEvent.click(btn("emitir polígono"));
    const plan = onPlan.mock.calls.at(-1)?.[0];
    expect(plan?.steps.map((s) => s.operation)).toEqual(["add_selection", "remove_selection"]);
    expect(JSON.parse(JSON.stringify(plan))).toEqual(plan);
    const items = within(screen.getByTestId("mask-steps")).getAllByRole("listitem");
    expect(items[0]).toHaveTextContent("⊕ Adicionar retângulo (2 vértice(s))");
    expect(items[1]).toHaveTextContent("⊖ Remover polígono (3 vértice(s))");
  });

  it("anuncia cada passo e o total em aria-live", async () => {
    render(<Harness />);
    const status = screen.getByTestId("mask-status");
    expect(status).toHaveAttribute("aria-live", "polite");
    await userEvent.click(btn("emitir retângulo"));
    expect(status).toHaveTextContent("Passo 1 de 256 adicionado");
    await userEvent.click(btn("emitir brush"));
    expect(status).toHaveTextContent("Passo 2 de 256 adicionado");
  });

  it("remove passo individual e anuncia o total", async () => {
    const onPlan = vi.fn<(plan: EditPlan) => void>();
    render(<Harness onPlan={onPlan} />);
    await userEvent.click(btn("emitir retângulo"));
    await userEvent.click(btn("emitir brush"));
    await userEvent.click(btn("Remover passo 1"));
    expect(screen.getByTestId("mask-status")).toHaveTextContent("Passo 1 removido. Total: 1 de 256.");
    expect(onPlan.mock.calls.at(-1)?.[0].steps).toHaveLength(1);
    expect(screen.getByTestId("mask-steps")).toHaveTextContent("brush");
  });

});

describe("limites e ações", () => {
  it("rejeita o passo 257 com aviso e mantém 256", async () => {
    const onPlan = vi.fn<(plan: EditPlan) => void>();
    render(<Harness onPlan={onPlan} />);
    await userEvent.click(btn("emitir retângulo"));
    for (let i = 1; i < MAX_PLAN_STEPS; i += 1) await userEvent.click(btn("Inverter"));
    expect(onPlan.mock.calls.at(-1)?.[0].steps).toHaveLength(MAX_PLAN_STEPS);
    await userEvent.click(btn("Inverter"));
    expect(screen.getByTestId("mask-status")).toHaveTextContent("Limite de 256 passos atingido: passo rejeitado.");
    expect(screen.getByTestId("mask-status")).toHaveAttribute("data-kind", "warning");
    expect(onPlan.mock.calls.at(-1)?.[0].steps).toHaveLength(MAX_PLAN_STEPS);
  }, 60000);

  it("desabilita ações sem efeito quando não há passos", async () => {
    render(<Harness />);
    for (const name of ["Suavizar", "Inverter", "Limpar"]) expect(btn(name)).toBeDisabled();
    await userEvent.click(btn("emitir retângulo"));
    for (const name of ["Suavizar", "Inverter", "Limpar"]) expect(btn(name)).toBeEnabled();
  });
});

describe("campo de raio", () => {
  it.each(["0", "33", "1.5", ""])("valor inválido %j: texto visível, aria-describedby, aria-invalid e Suavizar desabilitado", async (value) => {
    render(<Harness initial={rect} />);
    const input = screen.getByLabelText("Raio da suavização (px)");
    await userEvent.clear(input);
    if (value !== "") await userEvent.type(input, value);
    const hint = screen.getByText("Raio de 1 a 32 pixels");
    expect(hint).toBeVisible();
    expect(hint).toHaveAttribute("role", "alert");
    expect(input).toHaveAttribute("aria-invalid", "true");
    expect(input.getAttribute("aria-describedby")).toBe(hint.id);
    expect(btn("Suavizar")).toBeDisabled();
  });

  it.each(["1", "32", "7"])("valor válido %s habilita Suavizar e emite passo", async (value) => {
    const onPlan = vi.fn<(plan: EditPlan) => void>();
    render(<Harness initial={rect} onPlan={onPlan} />);
    const input = screen.getByLabelText("Raio da suavização (px)");
    await userEvent.clear(input);
    await userEvent.type(input, value);
    expect(input).toHaveAttribute("aria-invalid", "false");
    expect(screen.queryByText("Raio de 1 a 32 pixels")).toBeNull();
    await userEvent.click(btn("Suavizar"));
    expect(onPlan.mock.calls.at(-1)?.[0].steps.at(-1)).toEqual({ operation: "smooth", radius: Number(value) });
    expect(screen.getByTestId("mask-steps")).toHaveTextContent(`Suavizar raio ${value} — aplicado no servidor`);
  });

  it("parseSmoothRadius aceita só inteiros de 1 a 32", () => {
    expect(["1", "32", " 5 "].map(parseSmoothRadius)).toEqual([1, 32, 5]);
    expect(["0", "33", "1.5", "", "-1", "abc"].map(parseSmoothRadius)).toEqual([undefined, undefined, undefined, undefined, undefined, undefined]);
  });
});

describe("prévia", () => {
  it("adicionar em verde, remover hachurado, inverter e limpar; Suavizar nunca é desenhado", async () => {
    render(<Harness initial={rect} />);
    expect(calls).toContain("fill:#1A7F37:source-over");
    await userEvent.click(btn("⊖ Remover"));
    await userEvent.click(btn("emitir polígono"));
    expect(calls).toContain("fill:#000000:destination-out");
    expect(calls).toContain("fill:PATTERN:source-over");
    await userEvent.click(btn("emitir brush")); // modo remover: brush hachurado
    expect(calls).toContain("stroke:PATTERN");

    calls.length = 0;
    await userEvent.click(btn("Inverter"));
    expect(calls).toContain("fillRect:xor");
    calls.length = 0;
    await userEvent.click(btn("Limpar"));
    expect(calls.filter((c) => c === "clear")).toHaveLength(2); // início do redesenho + passo "limpar"
  });

  it("o passo suavizar não altera nenhuma chamada de desenho", async () => {
    render(<Harness initial={rect} />);
    calls.length = 0;
    await userEvent.click(btn("Suavizar"));
    // Redesenho idêntico ao anterior: apenas o clearRect inicial + o preenchimento do retângulo.
    expect(calls).toEqual(["clear", "fill:#1A7F37:source-over"]);
  });
});

describe("selo, nota e acessibilidade", () => {
  it("selo e nota ficam no fluxo do painel, sem position:absolute", () => {
    render(<MaskEditor />);
    const seal = screen.getByTestId("mask-seal");
    const note = screen.getByTestId("mask-note");
    expect(seal).toHaveTextContent("Prévia aproximada");
    expect(note).toHaveTextContent(/máscara oficial definida no servidor/i);
    const editor = screen.getByTestId("mask-editor");
    expect(editor).toContainElement(seal);
    expect(editor).toContainElement(note);
    expect(editor.querySelector("style")?.textContent ?? "").not.toMatch(/position:\s*absolute/);
  });

  it("alvos ≥ 40px e contorno ≥ 2px declarados em CSS; estado vazio informado", () => {
    render(<MaskEditor />);
    const css = screen.getByTestId("mask-editor").querySelector("style")?.textContent ?? "";
    expect(css).toMatch(/min-height:var\(--mk-touch\)/);
    expect(css).toContain("--geo-touch,2.75rem");
    expect(css).toMatch(/outline:3px solid/);
    expect(css).toMatch(/border:2px solid/);
    expect(screen.getByText("Nenhum passo ainda.")).toBeInTheDocument();
    expect(screen.getByRole("img", { name: /Prévia aproximada da máscara com 0 passo/ })).toBeInTheDocument();
  });

  it("stepLabel descreve todos os passos serializáveis", () => {
    expect([
      { operation: "invert" }, { operation: "clear" }, { operation: "smooth", radius: 3 },
      { operation: "add_selection", selection: brush },
    ].map((s) => stepLabel(s as Parameters<typeof stepLabel>[0]))).toEqual([
      "Inverter", "Limpar", "Suavizar raio 3 — aplicado no servidor", "⊕ Adicionar brush (2 ponto(s), raio 8)",
    ]);
  });
});

describe("prévia grande", () => {
  it("desenha 300 000 pontos no total sem lançar erro", () => {
    const pontos = [...Array(100_000).keys()].map((i) => [-46 + i * 1e-6, -23 - i * 1e-6] as const);
    const big: SelectionOutput = { tipo: "brush", pontos, raio: 8 };
    const items = [1, 2, 3].map((key) => ({ key, step: { operation: "add_selection", selection: big } }));
    expect(() => { drawPreview(ctxMock as unknown as CanvasRenderingContext2D, items as unknown as Parameters<typeof drawPreview>[1], undefined, 256); }).not.toThrow();
  });
});
