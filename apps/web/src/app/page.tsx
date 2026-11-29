"use client";

import { AppShell } from "../features/platform/geo_0301_criar_app_web";
import { MapView, parseXyzUrl } from "../features/projects/geo_0302_integrar_mapa";
import { LayerPanel, useLayerRegistry } from "../features/projects/geo_0305_painel_de_camadas";

export default function HomePage() {
  const xyzUrl = parseXyzUrl(process.env.NEXT_PUBLIC_GEO_BASE_XYZ_URL);
  const registry = useLayerRegistry(xyzUrl !== undefined);
  return (
    <AppShell panel={<LayerPanel registry={registry} />}>
      <MapView xyzUrl={xyzUrl} layers={registry.layers} />
    </AppShell>
  );
}
