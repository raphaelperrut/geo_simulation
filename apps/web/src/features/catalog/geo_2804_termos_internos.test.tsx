import { createHash } from "node:crypto";
import { render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  computeLicenseTextHash,
  INTERNAL_TERMS,
  TermosInternos,
  TERMS_ID,
  TERMS_LICENSE_TEXT_HASH,
  TERMS_TEXT,
  TERMS_VERSION,
  verifyTerms,
  type InternalTerms,
} from "./geo_2804_termos_internos";

const TEXT = "Mensagem temporária, depois modifique isso antes da entrega do sistema";

afterEach(() => {
  vi.restoreAllMocks();
});

describe("termos internos versionados (GEO-2804, parte web)", () => {
  it("versão 0-provisorio e texto verbatim exato", () => {
    expect(TERMS_VERSION).toBe("0-provisorio");
    expect(TERMS_ID).not.toBe("");
    expect(TERMS_TEXT).toBe(TEXT);
    expect(INTERNAL_TERMS).toEqual({ terms_id: TERMS_ID, version: "0-provisorio", text: TEXT, license_text_hash: TERMS_LICENSE_TEXT_HASH });
  });

  it("a constante de hash é o SHA-256 hex minúsculo (64) do texto UTF-8, recalculado de forma independente", async () => {
    const independent = createHash("sha256").update(TERMS_TEXT, "utf8").digest("hex");
    expect(TERMS_LICENSE_TEXT_HASH).toMatch(/^[0-9a-f]{64}$/);
    expect(TERMS_LICENSE_TEXT_HASH).toBe(independent);
    expect(await computeLicenseTextHash(TERMS_TEXT)).toBe(independent);
    expect(await verifyTerms(INTERNAL_TERMS)).toBe(true);
  });

  it.each([
    { nome: "nulo", hash: null },
    { nome: "vazio", hash: "" },
    { nome: "malformado", hash: "abc123" },
    { nome: "maiúsculo", hash: TERMS_LICENSE_TEXT_HASH.toUpperCase() },
    { nome: "divergente", hash: "0".repeat(64) },
  ])("hash $nome é inválido (fail-closed)", async ({ hash }) => {
    expect(await verifyTerms({ ...INTERNAL_TERMS, license_text_hash: hash })).toBe(false);
  });

  it("texto alterado com o hash antigo é inválido", async () => {
    expect(await verifyTerms({ ...INTERNAL_TERMS, text: `${TEXT} ` })).toBe(false);
  });

  it("sem Web Crypto, rejeita", async () => {
    vi.stubGlobal("crypto", undefined);
    expect(await verifyTerms(INTERNAL_TERMS)).toBe(false);
    vi.unstubAllGlobals();
  });

});

describe("exibição dos termos", () => {
  it("exibe terms_id, versão, texto, hash e selo de texto provisório", () => {
    render(<TermosInternos integrity="valid" />);
    expect(screen.getByTestId("termos-id")).toHaveTextContent(TERMS_ID);
    expect(screen.getByTestId("termos-version")).toHaveTextContent("0-provisorio");
    expect(screen.getByTestId("termos-text")).toHaveTextContent(TEXT);
    expect(screen.getByTestId("termos-hash")).toHaveTextContent(TERMS_LICENSE_TEXT_HASH);
    expect(screen.getByRole("note")).toHaveTextContent("TEXTO PROVISÓRIO");
    expect(screen.getByTestId("termos-integridade")).toHaveTextContent("Integridade verificada");
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("integridade inválida mostra alerta acessível", () => {
    const broken: InternalTerms = { ...INTERNAL_TERMS, license_text_hash: null };
    render(<TermosInternos terms={broken} integrity="invalid" />);
    expect(screen.getByRole("alert")).toHaveTextContent("bloqueado");
    expect(screen.getByTestId("termos-hash")).toHaveTextContent("(ausente)");
  });

  it("estado de verificação em andamento é anunciado", async () => {
    render(<TermosInternos integrity="checking" />);
    await waitFor(() => { expect(screen.getByRole("status")).toHaveTextContent("Verificando"); });
  });
});
