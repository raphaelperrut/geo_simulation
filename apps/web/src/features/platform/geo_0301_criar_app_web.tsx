"use client";

import { useEffect, useState } from "react";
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
:root{
  --geo-gap:1rem;--geo-panel-w:18rem;--geo-radius:0.5rem;--geo-touch:2.75rem;
  --geo-accent:#2F6FEB;--geo-on-accent:#FFFFFF;--geo-focus:#4C8DFF;--geo-focus-offset:#0D1117;
  --geo-scrim:rgba(13,17,23,0.6);
}
:root,:root[data-theme="dark"]{
  color-scheme:dark;
  --geo-bg:#0D1117;--geo-surface:#151B23;--geo-border:#2B3440;--geo-fg:#E6EDF3;--geo-muted:#9AA6B4;
  --geo-accent-text:#82ADFF;--geo-accent-soft:rgba(47,111,235,0.14);--geo-warn:#F0A54A;--geo-error:#FF7B72;
  --geo-map-bg:#18222C;--geo-map-grid:#9AA6B4;
}
:root[data-theme="light"]{
  color-scheme:light;
  --geo-bg:#F4F6F9;--geo-surface:#FFFFFF;--geo-border:#D5DCE4;--geo-fg:#14202B;--geo-muted:#566372;
  --geo-accent-text:#2358BD;--geo-accent-soft:rgba(47,111,235,0.10);--geo-warn:#B45309;--geo-error:#A11D1D;
  --geo-map-bg:#e8edf2;--geo-map-grid:#4a5565;
}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;font-family:system-ui,sans-serif;background:var(--geo-bg);color:var(--geo-fg);min-height:100vh;display:flex;flex-direction:column}
:root :where(a,button,input,select,summary,[tabindex]):focus-visible{outline:2px solid var(--geo-focus);outline-offset:2px;box-shadow:0 0 0 2px var(--geo-focus-offset)}
.geo-skip-link{position:absolute;left:var(--geo-gap);top:-4rem;background:var(--geo-surface);color:var(--geo-accent-text);padding:var(--geo-gap);z-index:10}
.geo-skip-link:focus{top:var(--geo-gap)}
.geo-header{display:flex;align-items:center;justify-content:space-between;gap:var(--geo-gap);padding:calc(var(--geo-gap) / 2) var(--geo-gap);min-height:var(--geo-touch);background:var(--geo-surface);border-bottom:1px solid var(--geo-border)}
.geo-title{margin:0;font-size:1.125rem;min-width:0;overflow-wrap:anywhere}
.geo-theme-toggle,.geo-drawer-toggle{min-height:var(--geo-touch);min-width:var(--geo-touch);padding:0 calc(var(--geo-gap) / 2);font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-muted);border-radius:var(--geo-radius);cursor:pointer;overflow-wrap:anywhere}
.geo-theme-toggle[aria-pressed="true"]{background:var(--geo-accent-soft)}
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
.geo-drawer-toggle{display:none;padding:0 var(--geo-gap)}
@media (prefers-reduced-motion: reduce){
  *, *::before, *::after {
    transition: none !important;
    animation: none !important;
    scroll-behavior: auto !important;
  }
}
@media (max-width:48rem){
.geo-shell{grid-template-columns:minmax(0,1fr)}
.geo-drawer-toggle{display:inline-block}
.geo-panel[data-open="false"]{display:none}
.geo-panel{max-height:none}
}`;

export function ShellStyles() {
  return <style>{SHELL_CSS}</style>;
}

export function ThemeToggle() {
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  useEffect(() => {
    setTheme(document.documentElement.dataset.theme === "light" ? "light" : "dark");
  }, []);

  const toggle = () => {
    const next: typeof theme = theme === "dark" ? "light" : "dark";
    try {
      window.localStorage.setItem("geo-theme", next);
    } catch {
      // Falha ao gravar não impede a troca de tema.
    }
    document.documentElement.dataset.theme = next;
    setTheme(next);
  };

  return (
    <button type="button" className="geo-theme-toggle" aria-pressed={theme === "dark"} onClick={toggle}>
      Tema escuro
    </button>
  );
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
