"use client";

import { useEffect, useState } from "react";

// GEO-2804 (parte web): termos internos versionados no front. Só memória: nenhuma chamada de rede,
// nenhuma persistência. A persistência/banco continua planejada no servidor (fora desta parte).

export interface InternalTerms {
  readonly terms_id: string;
  readonly version: string;
  readonly text: string;
  /** SHA-256 hex minúsculo (64 chars) do texto em UTF-8; nulo/malformado/divergente => fail-closed. */
  readonly license_text_hash: string | null;
}

export const TERMS_ID = "geo-termos-internos";
export const TERMS_VERSION = "0-provisorio";
export const TERMS_TEXT = "Mensagem temporária, depois modifique isso antes da entrega do sistema";
/** Constante (não calculada em runtime); mesma semântica de compute_license_text_hash (source_terms.py). */
export const TERMS_LICENSE_TEXT_HASH = "b972b9a96b0756ff925c5317c0edcd918a0cd82a1a4fcf5291a0e42c33783e14";

export const INTERNAL_TERMS: InternalTerms = {
  terms_id: TERMS_ID,
  version: TERMS_VERSION,
  text: TERMS_TEXT,
  license_text_hash: TERMS_LICENSE_TEXT_HASH,
};

const HASH_FORMAT = /^[0-9a-f]{64}$/;

/** SHA-256 hex minúsculo do texto UTF-8. Sem Web Crypto disponível, rejeita (fail-closed). */
export async function computeLicenseTextHash(text: string): Promise<string> {
  const subtle: SubtleCrypto | undefined = (globalThis as { crypto?: Crypto }).crypto?.subtle;
  if (subtle === undefined) {
    throw new Error("Web Crypto indisponível");
  }
  const digest = await subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

/** true só se o hash existe, é hex minúsculo de 64 chars e coincide com o recálculo do texto. */
export async function verifyTerms(terms: InternalTerms): Promise<boolean> {
  const hash = terms.license_text_hash;
  if (typeof hash !== "string" || !HASH_FORMAT.test(hash)) {
    return false;
  }
  try {
    return (await computeLicenseTextHash(terms.text)) === hash;
  } catch {
    return false;
  }
}

export type TermsIntegrity = "checking" | "valid" | "invalid";

export function useTermsIntegrity(terms: InternalTerms): TermsIntegrity {
  const [result, setResult] = useState<{ readonly terms: InternalTerms; readonly valid: boolean } | null>(null);
  useEffect(() => {
    let active = true;
    void verifyTerms(terms).then((valid) => {
      if (active) setResult({ terms, valid });
    });
    return () => {
      active = false;
    };
  }, [terms]);
  if (result === null || result.terms !== terms) return "checking";
  return result.valid ? "valid" : "invalid";
}

const TERMS_CSS = `
.geo-terms{display:flex;flex-direction:column;gap:calc(var(--geo-gap) / 2);min-width:0;overflow-wrap:anywhere}
.geo-terms__badge{align-self:flex-start;margin:0;padding:calc(var(--geo-gap) / 4) calc(var(--geo-gap) / 2);font-weight:700;color:var(--geo-fg);background:var(--geo-surface);border:2px solid var(--geo-error);border-radius:var(--geo-radius)}
.geo-terms dl{display:grid;grid-template-columns:minmax(0,1fr);gap:calc(var(--geo-gap) / 4);margin:0}
.geo-terms dt{font-weight:600;color:var(--geo-muted)}
.geo-terms dd{margin:0;min-width:0;overflow-wrap:anywhere}
.geo-terms__hash{font-family:ui-monospace,monospace;font-size:0.8125rem;user-select:all;word-break:break-all}
.geo-terms__error{margin:0;padding:calc(var(--geo-gap) / 2);color:var(--geo-error);border:1px solid var(--geo-error);border-radius:var(--geo-radius)}
`;

export function TermosInternos({ terms = INTERNAL_TERMS, integrity, textId }: {
  readonly terms?: InternalTerms;
  readonly integrity: TermsIntegrity;
  /** id do elemento com o texto (alvo de aria-describedby do modal). */
  readonly textId?: string;
}) {
  return (
    <section className="geo-terms" aria-label="Termos internos" data-testid="termos-internos">
      <style>{TERMS_CSS}</style>
      <p className="geo-terms__badge" role="note" data-testid="termos-provisorio">TEXTO PROVISÓRIO</p>
      <dl>
        <dt>terms_id</dt>
        <dd data-testid="termos-id">{terms.terms_id}</dd>
        <dt>Versão (version)</dt>
        <dd data-testid="termos-version">{terms.version}</dd>
        <dt>Texto (text)</dt>
        <dd id={textId} data-testid="termos-text">{terms.text}</dd>
        <dt>license_text_hash (SHA-256)</dt>
        <dd className="geo-terms__hash" data-testid="termos-hash">{terms.license_text_hash ?? "(ausente)"}</dd>
      </dl>
      <p className="geo-muted" role="status" aria-live="polite" data-testid="termos-integridade">
        {integrity === "checking" && "Verificando integridade dos termos…"}
        {integrity === "valid" && "Integridade verificada: o hash confere com o texto."}
      </p>
      {integrity === "invalid" && (
        <p className="geo-terms__error" role="alert" data-testid="termos-erro">
          Os termos não passaram na verificação de integridade (hash ausente, malformado ou divergente). O aceite está bloqueado.
        </p>
      )}
    </section>
  );
}
