"use client";

import { parseSatelliteUrl } from "../features/catalog/geo_0303_adicionar_google_satellite_como_camada_padrao";
import { AppShell } from "../features/platform/geo_0301_criar_app_web";
import { MapView, parseXyzUrl } from "../features/projects/geo_0302_integrar_mapa";
import { LayerPanel, useLayerRegistry } from "../features/projects/geo_0305_painel_de_camadas";

export default function HomePage() {
  const xyzUrl = parseXyzUrl(process.env.NEXT_PUBLIC_GEO_BASE_XYZ_URL);
  const satelliteUrl = parseSatelliteUrl(process.env.NEXT_PUBLIC_GEO_GOOGLE_SATELLITE_URL);
  const registry = useLayerRegistry(xyzUrl !== undefined, [], satelliteUrl !== undefined);
  return (
    <AppShell panel={<LayerPanel registry={registry} />}>
      <MapView xyzUrl={xyzUrl} satelliteUrl={satelliteUrl} layers={registry.layers} />
    </AppShell>
  );
}
