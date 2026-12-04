import type { NextConfig } from "next";

// GEO_API_URL: variável SÓ do servidor (sem NEXT_PUBLIC), lida apenas aqui. Padrão local: http://127.0.0.1:8000.
// Sem a variável, não há rewrite e o painel "Cache da área" mostra "Cache indisponível".
const apiUrl = (process.env.GEO_API_URL ?? "").trim().replace(/\/+$/, "");

const nextConfig: NextConfig = {
  reactStrictMode: true,
  rewrites() {
    return Promise.resolve(apiUrl === "" ? [] : [{ source: "/api/v1/:path*", destination: `${apiUrl}/api/v1/:path*` }]);
  },
};

export default nextConfig;
