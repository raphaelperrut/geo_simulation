"use client";

import { useState } from "react";
import type { ReactNode } from "react";

export type LayersStatus = "empty" | "loading" | "error";

export interface AppShellProps {
  readonly layers?: readonly string[];
  readonly layersStatus?: LayersStatus;
  /** Conteúdo próprio do painel lateral (ex.: painel de camadas); substitui a lista simples. */
  readonly panel?: ReactNode;
  readonly children?: ReactNode;
}

const PANEL_ID = "painel-lateral";

const SHELL_CSS = `
:root{--geo-gap:1rem;--geo-bg:#f6f7f9;--geo-surface:#fff;--geo-fg:#14181f;--geo-muted:#4a5565;--geo-border:#c4cad4;--geo-accent:#0b5cad;--geo-error:#a11d1d;--geo-panel-w:18rem;--geo-radius:0.5rem;--geo-touch:2.75rem}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;font-family:system-ui,sans-serif;background:var(--geo-bg);color:var(--geo-fg);min-height:100vh;display:flex;flex-direction:column}
:where(a,button,[tabindex]):focus-visible{outline:3px solid var(--geo-accent);outline-offset:2px}
.geo-skip-link{position:absolute;left:var(--geo-gap);top:-4rem;background:var(--geo-surface);padding:var(--geo-gap);z-index:10}
.geo-skip-link:focus{top:var(--geo-gap)}
.geo-header{display:flex;align-items:center;gap:var(--geo-gap);padding:0 var(--geo-gap);min-height:var(--geo-touch);background:var(--geo-surface);border-bottom:1px solid var(--geo-border)}
.geo-title{margin:0;font-size:1.125rem;min-width:0;overflow-wrap:anywhere}
.geo-shell{display:grid;grid-template-columns:var(--geo-panel-w) minmax(0,1fr);gap:var(--geo-gap);padding:var(--geo-gap);flex:1}
.geo-panel{min-width:0;overflow-y:auto;max-height:calc(100vh - 6rem);background:var(--geo-surface);border:1px solid var(--geo-border);border-radius:var(--geo-radius);padding:var(--geo-gap)}
.geo-panel h2{margin:0 0 var(--geo-gap);font-size:1rem}
.geo-layers{margin:0;padding:0;list-style:none}
.geo-muted{color:var(--geo-muted);overflow-wrap:anywhere}
.geo-error{color:var(--geo-error);overflow-wrap:anywhere}
.geo-skeleton{height:var(--geo-gap);background:var(--geo-border);border-radius:var(--geo-radius)}
.geo-main{min-width:0;display:flex}
.geo-map{flex:1;min-width:0;min-height:20rem;display:flex;background:var(--geo-surface);border:1px solid var(--geo-border);border-radius:var(--geo-radius);overflow:hidden}
.geo-map-empty{margin:auto;padding:var(--geo-gap);text-align:center}
.geo-drawer-toggle{display:none;min-height:var(--geo-touch);min-width:var(--geo-touch);padding:0 var(--geo-gap);font:inherit;background:var(--geo-surface);border:1px solid var(--geo-border);border-radius:var(--geo-radius);cursor:pointer}
@media (max-width:48rem){
.geo-shell{grid-template-columns:minmax(0,1fr)}
.geo-drawer-toggle{display:inline-block}
.geo-panel[data-open="false"]{display:none}
.geo-panel{max-height:none}
}`;

export function ShellStyles() {
  return <style>{SHELL_CSS}</style>;
}

function LayersList({ layers, status }: { layers: readonly string[]; status: LayersStatus }) {
  if (status === "loading") {
    return (
      <div role="status" aria-label="Carregando camadas">
        <div className="geo-skeleton" />
      </div>
    );
  }
  if (status === "error") {
    return (
      <p role="alert" className="geo-error">
        Não foi possível carregar as camadas.
      </p>
    );
  }
  if (layers.length === 0) {
    return <p className="geo-muted">Nenhuma camada</p>;
  }
  return (
    <ul className="geo-layers">
      {layers.map((name) => (
        <li key={name}>{name}</li>
      ))}
    </ul>
  );
}

function SidePanel(props: { layers: readonly string[]; status: LayersStatus; open: boolean; panel?: ReactNode }) {
  return (
    <aside id={PANEL_ID} className="geo-panel" aria-label="Painel lateral" data-open={String(props.open)}>
      <nav aria-label="Camadas">
        <h2>Camadas</h2>
        {props.panel ?? <LayersList layers={props.layers} status={props.status} />}
      </nav>
    </aside>
  );
}

function MapArea({ children }: { children: ReactNode }) {
  return (
    <main id="conteudo-principal" className="geo-main" tabIndex={-1}>
      <div role="region" aria-label="Area do mapa" data-testid="map-area" className="geo-map">
        {children ?? <p className="geo-muted geo-map-empty">Nenhum mapa carregado.</p>}
      </div>
    </main>
  );
}

export function AppShell({ layers = [], layersStatus = "empty", panel, children }: AppShellProps) {
  const [open, setOpen] = useState(false);
  return (
    <div className="geo-shell">
      <button
        type="button"
        className="geo-drawer-toggle"
        aria-expanded={open}
        aria-controls={PANEL_ID}
        onClick={() => {
          setOpen((value) => !value);
        }}
      >
        {open ? "Fechar painel" : "Abrir painel"}
      </button>
      <SidePanel layers={layers} status={layersStatus} open={open} panel={panel} />
      <MapArea>{children}</MapArea>
    </div>
  );
}
