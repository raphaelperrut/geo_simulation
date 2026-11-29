import type { Metadata } from "next";
import type { ReactNode } from "react";
import { ShellStyles } from "../features/platform/geo_0301_criar_app_web";

export const metadata: Metadata = {
  title: "Geo Simulation",
  description: "Plataforma de simulação geoespacial.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="pt-BR">
      <body>
        <ShellStyles />
        <a className="geo-skip-link" href="#conteudo-principal">
          Ir para o conteúdo principal
        </a>
        <header className="geo-header">
          <h1 className="geo-title">Geo Simulation</h1>
        </header>
        {children}
      </body>
    </html>
  );
}
