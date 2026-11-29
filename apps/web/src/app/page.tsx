import { AppShell } from "../features/platform/geo_0301_criar_app_web";
import { MapView } from "../features/projects/geo_0302_integrar_mapa";

export default function HomePage() {
  return (
    <AppShell>
      <MapView />
    </AppShell>
  );
}
