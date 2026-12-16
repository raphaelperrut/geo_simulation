"use client";

import { useId, useRef } from "react";

export const REDO_MSG = {
  done: (order?: number) => order === undefined ? "Camada refeita" : `Camada ${String(order)} refeita`,
  nothing: "Nada a refazer",
  conflict: "A edição mudou. Nada foi refeito; confira o histórico antes de refazer.",
};

interface RedoIdentity { session_id: string; version: number }

/** One command_id per redo intent (session + server version); reused only when retrying the same intent. */
export function useRedoCommandId() {
  const current = useRef<{ key: string; id: string } | null>(null);
  return {
    next(session: RedoIdentity) {
      const key = `${session.session_id}:${String(session.version)}`;
      if (current.current?.key !== key) current.current = { key, id: crypto.randomUUID() };
      return current.current.id;
    },
    clear() { current.current = null; },
  };
}

interface RedoControlProps {
  available: boolean;
  locked: boolean;
  busy: boolean;
  redo: () => void;
}

/** Peer of "Desfazer". The server revalidates the target on POST; `available` is advisory only. */
export function RedoControl({ available, locked, busy, redo }: RedoControlProps) {
  const hint = useId();
  return (
    <div className="geo-history-redo">
      <button type="button" aria-busy={busy} aria-disabled={!available || undefined}
        aria-describedby={available ? undefined : hint} disabled={locked}
        onClick={() => { if (available) redo(); }}>
        {busy && <span className="geo-history-spin" aria-hidden="true" />}Refazer
      </button>
      {!available && <span id={hint} className="geo-history-hint">{REDO_MSG.nothing}</span>}
    </div>
  );
}
