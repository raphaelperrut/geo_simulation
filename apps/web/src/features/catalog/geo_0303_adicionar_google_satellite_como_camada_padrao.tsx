import type { AddProtocolAction } from "maplibre-gl";

const XYZ_PLACEHOLDERS = ["{z}", "{x}", "{y}"];

function isSafeHttpsUrl(template: string): boolean {
  try {
    const url = new URL(template.replace(/\{[xyz]\}/g, "0"));
    return url.protocol === "https:" && url.hostname !== "" && url.username === "" && url.password === "";
  } catch {
    return false;
  }
}

/** Accepts only an absolute https:// XYZ template without credentials; otherwise undefined. */
export function parseXyzUrl(raw: unknown): string | undefined {
  if (typeof raw !== "string") {
    return undefined;
  }
  const value = raw.trim();
  const hasShape = /^https:\/\//i.test(value) && XYZ_PLACEHOLDERS.every((token) => value.includes(token));
  return hasShape && isSafeHttpsUrl(value) ? value : undefined;
}

// Coordenadas só podem variar no caminho ou na query, mantendo a origem fixa.
const SATELLITE_TEMPLATE = /^https:\/\/(?:[a-z0-9.-]+|\[[a-f0-9:.]+\])(?::[0-9]+)?[/?][^#\\\s]*$/i;

export function parseSatelliteUrl(raw: unknown): string | undefined {
  const template = parseXyzUrl(raw);
  return template !== undefined && SATELLITE_TEMPLATE.test(template) ? template : undefined;
}

export const SATELLITE_PROTOCOL = "geo-satellite";
const SATELLITE_PREFIX = `${SATELLITE_PROTOCOL}://`;

export function satelliteTileTemplate(template: string): string {
  return SATELLITE_PREFIX + template.slice("https://".length);
}

/** MapLibre chama este loader apenas para tiles da fonte satélite. */
export const loadSatelliteTile: AddProtocolAction = async ({ url }, controller) => {
  try {
    const response = await fetch(`https://${url.slice(SATELLITE_PREFIX.length)}`, {
      cache: "no-store",
      credentials: "omit",
      redirect: "error",
      referrerPolicy: "strict-origin-when-cross-origin",
      signal: controller.signal,
    });
    if (response.ok) {
      return { data: await response.arrayBuffer() };
    }
  } catch {
    if (controller.signal.aborted) {
      throw new DOMException("Requisição cancelada.", "AbortError");
    }
    // A exceção do navegador pode conter o template expandido com a chave pública.
  }
  throw new Error("Não foi possível carregar a imagem do mapa.");
};
