import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { afterEach, beforeEach, describe, expect, it, vi, type MockInstance } from "vitest";
import { ResponsibilityEditor, type ResponsibilitySource } from "./geo_0401_modal_de_responsabilidade";
import { INTERNAL_TERMS, type InternalTerms } from "./geo_2804_termos_internos";

const A: ResponsibilitySource = { id: "geo-xyz", nome: "Mapa base XYZ" };
const B: ResponsibilitySource = { id: "geo-google-satellite", nome: "Google Satellite", policy: "VIEW_ONLY" };

let fetchSpy: MockInstance<typeof fetch>;

beforeEach(() => {
  fetchSpy = vi.spyOn(globalThis, "fetch");
});

afterEach(() => {
  expect(fetchSpy).not.toHaveBeenCalled();
  fetchSpy.mockRestore();
  vi.restoreAllMocks();
});

function Harness({ terms }: { terms?: InternalTerms }) {
  const [source, setSource] = useState(A);
  return (
    <>
      <button type="button" onClick={() => { setSource(source === A ? B : A); }}>trocar fonte</button>
      <ResponsibilityEditor source={source} {...(terms === undefined ? {} : { terms })} />
    </>
  );
}

const editar = () => screen.getByRole("button", { name: "Editar" });
const abrir = () => screen.getByRole("button", { name: /Ler e aceitar os termos|Rever termos/ });

async function aceitar(user: ReturnType<typeof userEvent.setup>) {
  await user.click(abrir());
  const dialog = screen.getByRole("dialog");
  await waitFor(() => { expect(within(dialog).getByRole("checkbox")).toBeEnabled(); });
  await user.click(within(dialog).getByRole("checkbox", { name: "Li e aceito os termos" }));
  await user.click(within(dialog).getByRole("button", { name: "Aceitar" }));
}

describe("modal de responsabilidade (GEO-0401)", () => {
  it("Editar começa bloqueado, com motivo em texto ligado por aria-describedby", () => {
    render(<Harness />);
    expect(editar()).toBeDisabled();
    expect(editar()).toHaveAccessibleDescription(/bloqueado até você aceitar os termos da fonte ativa: Mapa base XYZ/);
  });

  it("diálogo acessível com texto, versão provisória e checkbox obrigatório", async () => {
    const user = userEvent.setup();
    render(<Harness />);
    await user.click(abrir());
    const dialog = screen.getByRole("dialog");
    expect(dialog).toHaveAttribute("aria-modal", "true");
    expect(dialog).toHaveAccessibleName("Termos de responsabilidade");
    expect(dialog).toHaveAccessibleDescription("Mensagem temporária, depois modifique isso antes da entrega do sistema");
    expect(within(dialog).getByTestId("termos-version")).toHaveTextContent("0-provisorio");
    expect(within(dialog).getByRole("note")).toHaveTextContent("TEXTO PROVISÓRIO");
    const aceitarBtn = within(dialog).getByRole("button", { name: "Aceitar" });
    expect(aceitarBtn).toBeDisabled();
    expect(aceitarBtn).toHaveAttribute("aria-disabled", "true");
    await waitFor(() => { expect(within(dialog).getByRole("checkbox")).toHaveFocus(); });
    await user.click(within(dialog).getByRole("checkbox"));
    expect(aceitarBtn).toBeEnabled();
    expect(aceitarBtn).toHaveAttribute("aria-disabled", "false");
    await user.click(within(dialog).getByRole("checkbox"));
    expect(aceitarBtn).toBeDisabled();
  });

  it("em fonte sem VIEW_ONLY, aceitar habilita Editar e clicar só mostra a mensagem, sem rede", async () => {
    const user = userEvent.setup();
    render(<Harness />);
    await aceitar(user);
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(editar()).toBeEnabled();
    expect(editar()).toHaveFocus();
    expect(screen.getByTestId("editar-status")).toHaveTextContent("");
    await user.click(editar());
    expect(screen.getByTestId("editar-status")).toHaveTextContent("Edição ainda não disponível");
  });

});

describe("teclado e foco", () => {
  it("Esc, Cancelar e backdrop fecham sem aceitar e devolvem o foco ao gatilho", async () => {
    const user = userEvent.setup();
    render(<Harness />);
    const gatilho = abrir();
    await user.click(gatilho);
    await user.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(gatilho).toHaveFocus();
    await user.click(abrir());
    await user.click(screen.getByRole("button", { name: "Cancelar" }));
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(gatilho).toHaveFocus();
    await user.click(abrir());
    await user.click(screen.getByTestId("modal-backdrop"));
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(editar()).toBeDisabled();
  });

  it("foco preso: Tab e Shift+Tab ciclam dentro do diálogo", async () => {
    const user = userEvent.setup();
    render(<Harness />);
    await user.click(abrir());
    const dialog = screen.getByRole("dialog");
    const check = within(dialog).getByRole("checkbox");
    await waitFor(() => { expect(check).toHaveFocus(); });
    await user.tab();
    expect(within(dialog).getByRole("button", { name: "Cancelar" })).toHaveFocus();
    await user.tab();
    expect(check).toHaveFocus();
    await user.tab({ shift: true });
    expect(within(dialog).getByRole("button", { name: "Cancelar" })).toHaveFocus();
    await user.click(check);
    await user.tab();
    await user.tab();
    expect(within(dialog).getByRole("button", { name: "Aceitar" })).toHaveFocus();
    await user.tab();
    expect(check).toHaveFocus();
  });

});

describe("aceite por fonte", () => {
  it("troca de fonte zera o aceite, re-bloqueia Editar e avisa; A→B→A exige novo aceite", async () => {
    const user = userEvent.setup();
    render(<Harness />);
    await aceitar(user);
    expect(editar()).toBeEnabled();
    await user.click(screen.getByRole("button", { name: "trocar fonte" }));
    expect(editar()).toBeDisabled();
    expect(screen.getByTestId("editar-aviso")).toHaveTextContent("aceite foi zerado");
    expect(abrir()).toHaveAccessibleName("Ler e aceitar os termos");
    await user.click(screen.getByRole("button", { name: "trocar fonte" }));
    expect(editar()).toBeDisabled();
    await aceitar(user);
    expect(editar()).toBeEnabled();
  });

  it("Google Satellite registra o aceite e mantém Editar desabilitado com o motivo VIEW_ONLY", async () => {
    const user = userEvent.setup();
    render(<ResponsibilityEditor source={B} />);
    const motivo = "Camada somente visualização (VIEW_ONLY): edição indisponível.";
    expect(editar()).toBeDisabled();
    expect(editar()).toHaveAccessibleDescription(motivo);
    await user.click(abrir());
    const dialog = screen.getByRole("dialog");
    const restricao = screen.getByTestId("modal-restricao");
    expect(restricao).toHaveTextContent(motivo);
    expect(restricao).toHaveTextContent("O botão Editar continua desabilitado após o aceite.");
    expect(restricao).toHaveTextContent("não habilita edição, captura nem exportação");
    expect(restricao).toHaveTextContent("403");

    await waitFor(() => { expect(within(dialog).getByRole("checkbox")).toBeEnabled(); });
    await user.click(within(dialog).getByRole("checkbox", { name: "Li e aceito os termos" }));
    await user.click(within(dialog).getByRole("button", { name: "Aceitar" }));
    expect(screen.queryByRole("dialog")).toBeNull();
    const rever = screen.getByRole("button", { name: "Rever termos" });
    expect(rever).toHaveFocus();
    expect(editar()).toBeDisabled();
    expect(editar()).toHaveAccessibleDescription(motivo);
    await user.click(editar());
    expect(screen.getByTestId("editar-status")).toBeEmptyDOMElement();
  });
});

it("sem persistência: remontar zera o aceite", async () => {
  const user = userEvent.setup();
  const first = render(<Harness />);
  await aceitar(user);
  expect(editar()).toBeEnabled();
  first.unmount();
  render(<Harness />);
  expect(editar()).toBeDisabled();
  expect(localStorage.length).toBe(0);
  expect(sessionStorage.length).toBe(0);
});

describe("integridade dos termos", () => {
  it.each([
    { nome: "nulo", hash: null },
    { nome: "vazio", hash: "" },
    { nome: "malformado", hash: "xyz" },
    { nome: "divergente", hash: "1".repeat(64) },
  ])("hash $nome bloqueia aceite e Editar com alerta", async ({ hash }) => {
    const user = userEvent.setup();
    render(<Harness terms={{ ...INTERNAL_TERMS, license_text_hash: hash }} />);
    await user.click(abrir());
    const dialog = screen.getByRole("dialog");
    expect(await within(dialog).findByRole("alert")).toHaveTextContent("bloqueado");
    expect(within(dialog).getByRole("checkbox")).toBeDisabled();
    expect(within(dialog).getByRole("button", { name: "Aceitar" })).toBeDisabled();
    await user.keyboard("{Escape}");
    expect(editar()).toBeDisabled();
    expect(editar()).toHaveAccessibleDescription(/integridade/);
  });

  it("enquanto a integridade é verificada, não permite aceitar", () => {
    render(<Harness />);
    // abre sem aguardar a verificação assíncrona
    abrir().click();
    expect(editar()).toBeDisabled();
  });
});
