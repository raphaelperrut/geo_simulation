import type { Metadata } from "next";
import type { ReactNode } from "react";
import { ShellStyles, ThemeToggle } from "../features/platform/geo_0301_criar_app_web";

export const metadata: Metadata = {
  title: "Geo Simulation",
  description: "Plataforma de simulação geoespacial.",
};

const themeBootstrap = `
(() => {
  let theme = "dark";
  try {
    const saved = window.localStorage.getItem("geo-theme");
    if (saved === "dark" || saved === "light") {
      theme = saved;
    } else if (window.matchMedia?.("(prefers-color-scheme: light)").matches) {
      theme = "light";
    }
  } catch {
    theme = "dark";
  }
  document.documentElement.setAttribute("data-theme", theme);
})();
`;

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="pt-BR" data-theme="dark" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeBootstrap }} />
        <ShellStyles />
      </head>
      <body>
        <a className="geo-skip-link" href="#conteudo-principal">
          Ir para o conteúdo principal
        </a>
        <header className="geo-header">
          <h1 className="geo-title">Geo Simulation</h1>
          <ThemeToggle />
        </header>
        {children}
      </body>
    </html>
  );
}
