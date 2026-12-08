"use client";

import { useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import { isProjectId } from "../projects/geo_0901_projeto_ativo";

interface ClearPreviewsPanelProps {
  readonly projectId?: string | undefined;
  readonly onCleared: () => void;
}

const GENERIC_FAILURE = "Não foi possível limpar as prévias. Tente novamente.";
const HTTP_ERRORS = new Map<number, string>([
  [0, "Sem conexão para limpar as prévias. Verifique sua internet."],
  [401, "Sua sessão expirou. Entre novamente."],
  [404, "Projeto não encontrado. Selecione um projeto ativo."],
  [500, "Ocorreu um erro interno ao limpar as prévias. Tente novamente."],
  [503, "Serviço de limpeza de prévias indisponível. Tente novamente em instantes."],
]);
const BATCH_LIMIT = 500;
const COUNT_KEYS = ["examined", "deleted", "already_missing", "held", "skipped_unproven", "failed"] as const;
type ClearCounts = Readonly<Record<(typeof COUNT_KEYS)[number], number>>;
type ClearResult = { readonly counts: ClearCounts } | { readonly error: string };

function isClearCounts(value: unknown): value is ClearCounts {
  if (value === null || typeof value !== "object" || Array.isArray(value)) return false;
  const counts = value as Record<string, unknown>;
  return Object.keys(counts).length === COUNT_KEYS.length && COUNT_KEYS.every((key) => {
    const count = counts[key];
    return Object.hasOwn(counts, key) && typeof count === "number" && Number.isInteger(count) && count >= 0;
  });
}

function requestFailure(status: number): ClearResult {
  console.warn("Falha na limpeza de prévias.", status);
  return { error: HTTP_ERRORS.get(status) ?? GENERIC_FAILURE };
}

async function clearPreviews(projectId: string): Promise<ClearResult> {
  let response: Response;
  try {
    response = await fetch(`/api/v1/projects/${encodeURIComponent(projectId)}/previews/artifacts`, { method: "DELETE" });
  } catch {
    return requestFailure(0);
  }

  if (response.status !== 200) return requestFailure(response.status);
  try {
    const counts: unknown = JSON.parse(await response.text());
    if (isClearCounts(counts)) return { counts };
  } catch {
    // Uma resposta 200 com corpo ilegível recebe a mesma mensagem que um formato inválido.
  }
  console.warn("Resposta inválida na limpeza de prévias.");
  return { error: GENERIC_FAILURE };
}

function resultText({ deleted, already_missing, held, skipped_unproven, failed, examined }: ClearCounts): string {
  const cleared = deleted + already_missing;
  const protectedCount = held + skipped_unproven;
  const messages = [cleared === 0 && protectedCount === 0 && failed === 0
    ? "Nenhuma prévia encontrada."
    : cleared === 1 ? "1 prévia apagada." : `${String(cleared)} prévias apagadas.`];
  if (protectedCount > 0) messages.push(protectedCount === 1
    ? "1 prévia mantida por proteção."
    : `${String(protectedCount)} prévias mantidas por proteção.`);
  if (failed > 0) messages.push(failed === 1
    ? "1 prévia falhou ao apagar. Tente novamente."
    : `${String(failed)} prévias falharam ao apagar. Tente novamente.`);
  if (examined >= BATCH_LIMIT) messages.push("Pode haver mais prévias. Clique em Limpar prévias de novo.");
  return messages.join(" ");
}

const CSS = `
.geo-clear-previews{display:grid;justify-items:start;gap:calc(var(--geo-gap,1rem) / 2);min-width:0;
padding:var(--geo-gap,1rem);overflow-wrap:anywhere;color:var(--geo-fg,#14202B);background:var(--geo-surface,#FFFFFF);
border:1px solid var(--geo-border,#D5DCE4);border-radius:var(--geo-radius,0.5rem)}
.geo-clear-previews p{margin:0;min-width:0}
.geo-clear-previews__confirmation{display:flex;align-items:center;flex-wrap:wrap;gap:calc(var(--geo-gap,1rem) / 2);min-width:0}
.geo-clear-previews button{min-width:var(--geo-touch,2.75rem);min-height:var(--geo-touch,2.75rem);max-width:100%;
padding:0 calc(var(--geo-gap,1rem) / 2);font:inherit;color:inherit;background:inherit;cursor:pointer;
border:2px solid var(--geo-muted,#566372);border-radius:var(--geo-radius,0.5rem)}
.geo-clear-previews button.geo-clear-previews__confirm{color:var(--geo-error,#A11D1D);border-color:currentColor;font-weight:700}
.geo-clear-previews button:disabled{color:var(--geo-muted,#566372);border-style:dashed;cursor:not-allowed}
.geo-clear-previews button:focus-visible{outline:3px solid var(--geo-focus,#4C8DFF);outline-offset:2px}
.geo-clear-previews [role=alert]{color:var(--geo-error,#A11D1D)}
.geo-clear-previews p:empty{margin-bottom:calc(var(--geo-gap,1rem) / -2)}
`;

export function ClearPreviewsPanel(props: ClearPreviewsPanelProps) {
  return <ClearPreviewsPanelContent key={props.projectId} {...props} />;
}

function useClearPreviews({ projectId, onCleared }: ClearPreviewsPanelProps) {
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<ClearResult>();
  const clearing = useRef(false);
  const mounted = useRef(false);
  const clearButton = useRef<HTMLButtonElement>(null);
  const restoreFocus = useRef(false);
  const disabled = !isProjectId(projectId) || busy;

  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; };
  }, []);

  useLayoutEffect(() => {
    if (confirming || disabled || !restoreFocus.current) return;
    restoreFocus.current = false;
    clearButton.current?.focus();
  }, [confirming, disabled]);

  function closeConfirmation() {
    restoreFocus.current = true;
    setConfirming(false);
  }

  async function confirm() {
    if (!isProjectId(projectId) || clearing.current) return;
    clearing.current = true;
    setBusy(true);
    setResult(undefined);
    const next = await clearPreviews(projectId);
    clearing.current = false;
    if (!mounted.current) return;
    setBusy(false);
    closeConfirmation();
    setResult(next);
    if ("counts" in next) onCleared();
  }

  return { busy, clearButton, confirming, disabled, result, setConfirming, closeConfirmation, confirm };
}

function ClearPreviewsPanelContent(props: ClearPreviewsPanelProps) {
  const confirmationId = useId();
  const { busy, clearButton, confirming, disabled, result, setConfirming, closeConfirmation, confirm } = useClearPreviews(props);
  return (
    <div className="geo-clear-previews" aria-busy={busy}>
      <style>{CSS}</style>
      <button ref={clearButton} type="button" disabled={disabled} aria-disabled={disabled} aria-expanded={confirming}
        aria-controls={confirming ? confirmationId : undefined} onClick={() => { setConfirming(true); }}>
        Limpar prévias
      </button>
      {confirming && (
        <div id={confirmationId} className="geo-clear-previews__confirmation" role="group" aria-label="Confirmar limpeza de prévias">
          <p>Apagar as prévias geradas deste projeto? Isso não pode ser desfeito.</p>
          <button type="button" className="geo-clear-previews__confirm" disabled={busy} onClick={() => { void confirm(); }}>
            {busy ? "Limpando…" : "Confirmar"}
          </button>
          <button type="button" disabled={busy} onClick={closeConfirmation}>Cancelar</button>
        </div>
      )}
      <p role="status" aria-live="polite">{result && "counts" in result ? resultText(result.counts) : ""}</p>
      {result && "error" in result && <p role="alert">{result.error}</p>}
    </div>
  );
}
