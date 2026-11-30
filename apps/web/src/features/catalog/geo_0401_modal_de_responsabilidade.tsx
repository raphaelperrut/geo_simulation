"use client";

import { useEffect, useId, useRef, useState, type KeyboardEvent, type RefObject } from "react";
import { INTERNAL_TERMS, TermosInternos, useTermsIntegrity, type InternalTerms, type TermsIntegrity } from "./geo_2804_termos_internos";

// GEO-0401 (só frontend): modal de responsabilidade + botão "Editar" bloqueado até o aceite da fonte ativa.
// O aceite vive só em memória (some ao recarregar) e NÃO habilita edição/captura/exportação: a proteção
// real é a guarda do servidor (403). Nenhuma chamada de rede.

export interface ResponsibilitySource {
  readonly id: string;
  readonly nome: string;
  readonly policy?: "VIEW_ONLY";
}

interface GateState {
  readonly sourceId: string;
  readonly acceptedFor: string | null;
  readonly notice: string;
  readonly editClicked: boolean;
}

export interface ResponsibilityGate {
  readonly integrity: TermsIntegrity;
  /** Aceite da fonte ativa vigente (exige hash válido). */
  readonly accepted: boolean;
  readonly notice: string;
  readonly editClicked: boolean;
  readonly accept: () => void;
  readonly edit: () => void;
}

/** Lógica de aceite por fonte: trocar a fonte ativa zera o aceite (A→B→A também exige novo aceite). */
export function useResponsibilityGate(sourceId: string, terms: InternalTerms = INTERNAL_TERMS): ResponsibilityGate {
  const integrity = useTermsIntegrity(terms);
  const [state, setState] = useState<GateState>({ sourceId, acceptedFor: null, notice: "", editClicked: false });
  if (state.sourceId !== sourceId) {
    setState({
      sourceId,
      acceptedFor: null,
      editClicked: false,
      notice: "Fonte ativa alterada: o aceite foi zerado e um novo aceite é necessário para editar.",
    });
  }
  const accepted = integrity === "valid" && state.sourceId === sourceId && state.acceptedFor === sourceId;
  return {
    integrity,
    accepted,
    notice: state.notice,
    editClicked: accepted && state.editClicked,
    accept: () => {
      if (integrity === "valid") setState({ sourceId, acceptedFor: sourceId, notice: "", editClicked: false });
    },
    edit: () => {
      if (accepted) setState((current) => ({ ...current, editClicked: true }));
    },
  };
}

const MODAL_CSS = `
.geo-resp{display:flex;flex-direction:column;gap:calc(var(--geo-gap) / 2);min-width:0;overflow-wrap:anywhere}
.geo-resp button{min-height:var(--geo-touch);min-width:var(--geo-touch);padding:0 var(--geo-gap);font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-border);border-radius:var(--geo-radius);cursor:pointer;max-width:100%;overflow-wrap:anywhere}
.geo-resp button:disabled{color:var(--geo-muted);background:var(--geo-bg);cursor:not-allowed}
.geo-resp button:focus-visible,.geo-resp input:focus-visible{outline:3px solid var(--geo-accent);outline-offset:2px}
.geo-resp__reason{margin:0;color:var(--geo-fg)}
.geo-resp__backdrop{position:fixed;inset:0;z-index:1000;display:flex;align-items:center;justify-content:center;padding:var(--geo-gap);background:color-mix(in srgb,var(--geo-fg) 60%,transparent)}
.geo-resp__dialog{display:flex;flex-direction:column;gap:var(--geo-gap);box-sizing:border-box;width:min(100%,32rem);max-height:100%;overflow:auto;padding:var(--geo-gap);color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-border);border-radius:var(--geo-radius)}
.geo-resp__dialog h2{margin:0;font-size:1.125rem}
.geo-resp__check{display:flex;align-items:center;gap:0.5rem;min-height:var(--geo-touch);cursor:pointer}
.geo-resp__check input{width:1.5rem;height:1.5rem;flex:none}
.geo-resp__actions{display:flex;flex-wrap:wrap;gap:0.5rem;justify-content:flex-end}
.geo-resp__restriction{margin:0;padding:calc(var(--geo-gap) / 2);border:1px solid var(--geo-border);border-radius:var(--geo-radius)}
`;

const FOCUSABLE = "button:not(:disabled),input:not(:disabled),[href],[tabindex]:not([tabindex='-1'])";
const VIEW_ONLY_REASON = "Camada somente visualização (VIEW_ONLY): edição indisponível.";

function trapTab(event: KeyboardEvent<HTMLDivElement>, dialog: HTMLDivElement): void {
  const items = [...dialog.querySelectorAll<HTMLElement>(FOCUSABLE)];
  const first = items[0];
  const last = items[items.length - 1];
  if (first === undefined || last === undefined) {
    event.preventDefault();
    dialog.focus();
    return;
  }
  const current = document.activeElement;
  const outside = !(current instanceof HTMLElement) || !dialog.contains(current) || current === dialog;
  if (outside || current === (event.shiftKey ? first : last)) {
    event.preventDefault();
    (event.shiftKey ? last : first).focus();
  }
}

function Restriction({ source }: { readonly source: ResponsibilitySource }) {
  return (
    <p className="geo-resp__restriction" data-testid="modal-restricao">
      Fonte ativa: <strong>{source.nome}</strong>.{" "}
      {source.policy === "VIEW_ONLY"
        ? `${VIEW_ONLY_REASON} O botão Editar continua desabilitado após o aceite.`
        : "O aceite vale só para esta fonte, fica apenas nesta página e é perdido ao recarregar."}{" "}
      O aceite não habilita edição, captura nem exportação; a proteção real é a guarda do servidor (403).
    </p>
  );
}

interface AcceptControlsProps {
  readonly checkRef: RefObject<HTMLInputElement | null>;
  readonly usable: boolean;
  readonly onAccept: () => void;
  readonly onClose: () => void;
}

function AcceptControls({ checkRef, usable, onAccept, onClose }: AcceptControlsProps) {
  const [checked, setChecked] = useState(false);
  const canAccept = usable && checked;
  return (
    <>
      <label className="geo-resp__check">
        <input ref={checkRef} type="checkbox" checked={checked} disabled={!usable} required
          onChange={(event) => { setChecked(event.target.checked); }} />
        Li e aceito os termos
      </label>
      <div className="geo-resp__actions">
        <button type="button" onClick={onClose}>Cancelar</button>
        <button type="button" disabled={!canAccept} aria-disabled={!canAccept} onClick={() => {
          if (canAccept) onAccept();
        }}>Aceitar</button>
      </div>
    </>
  );
}

export function ResponsibilityModal({ source, terms = INTERNAL_TERMS, integrity, onAccept, onClose }: {
  readonly source: ResponsibilitySource;
  readonly terms?: InternalTerms;
  readonly integrity: TermsIntegrity;
  readonly onAccept: () => void;
  readonly onClose: () => void;
}) {
  const uid = useId();
  const dialogRef = useRef<HTMLDivElement | null>(null);
  const checkRef = useRef<HTMLInputElement | null>(null);
  const usable = integrity === "valid";

  useEffect(() => {
    // Foco inicial no checkbox; se bloqueado (hash inválido/verificando), no próprio diálogo.
    (checkRef.current?.disabled === false ? checkRef.current : dialogRef.current)?.focus();
  }, [usable]);

  const onKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    if (event.key === "Escape") {
      event.stopPropagation();
      onClose();
    } else if (event.key === "Tab" && dialogRef.current !== null) {
      trapTab(event, dialogRef.current);
    }
  };

  return (
    <div className="geo-resp__backdrop" data-testid="modal-backdrop" onMouseDown={(event) => {
      if (event.target === event.currentTarget) onClose();
    }}>
      <div ref={dialogRef} className="geo-resp__dialog" role="dialog" aria-modal="true" tabIndex={-1} onKeyDown={onKeyDown}
        aria-labelledby={`${uid}-titulo`} aria-describedby={`${uid}-texto`}>
        <h2 id={`${uid}-titulo`}>Termos de responsabilidade</h2>
        <Restriction source={source} />
        <TermosInternos terms={terms} integrity={integrity} textId={`${uid}-texto`} />
        <AcceptControls checkRef={checkRef} usable={usable} onAccept={onAccept} onClose={onClose} />
      </div>
    </div>
  );
}

/** Foco: ao fechar o modal volta ao gatilho ou ao "Editar" quando habilitado pelo aceite. */
function useFocusReturn(open: boolean) {
  const triggerRef = useRef<HTMLButtonElement | null>(null);
  const editRef = useRef<HTMLButtonElement | null>(null);
  const target = useRef<"trigger" | "edit" | null>(null);
  useEffect(() => {
    if (open || target.current === null) return;
    (target.current === "edit" ? editRef.current : triggerRef.current)?.focus();
    target.current = null;
  }, [open]);
  return { triggerRef, editRef, returnTo: (next: "trigger" | "edit") => { target.current = next; } };
}

/** Painel: abre o modal, mostra o estado do aceite e o botão "Editar" ligado à fonte ativa. */
export function ResponsibilityEditor({ source, terms = INTERNAL_TERMS }: {
  readonly source: ResponsibilitySource;
  readonly terms?: InternalTerms;
}) {
  const uid = useId();
  const gate = useResponsibilityGate(source.id, terms);
  const viewOnly = source.policy === "VIEW_ONLY";
  const canEdit = gate.accepted && !viewOnly;
  const [open, setOpen] = useState(false);
  const { triggerRef, editRef, returnTo } = useFocusReturn(open);
  const close = (after: "trigger" | "edit") => {
    returnTo(after);
    setOpen(false);
  };
  const reason = gate.integrity === "invalid"
    ? "Editar está bloqueado: os termos não passaram na verificação de integridade."
    : `Editar está bloqueado até você aceitar os termos da fonte ativa: ${source.nome}.`;
  return (
    <section className="geo-resp" aria-label="Edição e responsabilidade" data-testid="responsabilidade">
      <style>{MODAL_CSS}</style>
      <button ref={triggerRef} type="button" aria-haspopup="dialog" onClick={() => { setOpen(true); }}>
        {gate.accepted ? "Rever termos" : "Ler e aceitar os termos"}
      </button>
      <button ref={editRef} type="button" disabled={!canEdit} aria-describedby={`${uid}-motivo`} onClick={gate.edit}>
        Editar
      </button>
      <p id={`${uid}-motivo`} className="geo-resp__reason" data-testid="editar-motivo">
        {viewOnly ? VIEW_ONLY_REASON : gate.accepted ? `Termos aceitos para ${source.nome} (apenas nesta página).` : reason}
      </p>
      <p role="status" aria-live="polite" data-testid="editar-status">{canEdit && gate.editClicked ? "Edição ainda não disponível" : ""}</p>
      <p role="status" aria-live="polite" data-testid="editar-aviso">{gate.notice}</p>
      {open && (
        <ResponsibilityModal source={source} terms={terms} integrity={gate.integrity} onClose={() => { close("trigger"); }}
          onAccept={() => { gate.accept(); close(viewOnly ? "trigger" : "edit"); }} />
      )}
    </section>
  );
}
