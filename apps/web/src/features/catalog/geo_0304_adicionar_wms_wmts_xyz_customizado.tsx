"use client";

import { useId, useState, type SubmitEvent } from "react";

type TileType = "XYZ" | "WMS" | "WMTS";
type Field = "name" | "url" | "layers" | "format" | "header" | "secret" | "referrer";
type TileReferrer = "none" | "origin";

interface SourceInput {
  readonly url: string;
  readonly type: TileType;
  readonly layers?: string;
  readonly format?: string;
  readonly header?: string;
  readonly secret?: string;
  readonly referrer?: string;
}

export interface CustomTileSource {
  readonly template: string;
  readonly origin: string;
  readonly header?: readonly [string, string];
  readonly referrer?: TileReferrer;
}

export class CustomTileInputError extends Error {
  constructor(readonly field: Field, message: string) {
    super(message);
  }
}

const HEADERS = ["Authorization", "X-API-Key", "API-Key", "X-Auth-Token", "X-Access-Token"];
const COORDINATES = ["{z}", "{y}", "{x}"];
const BBOX = "{bbox-epsg-3857}";
const TILE_SIZE = "256";
const CREDENTIAL_PARAMETER = /(?:^|_)(?:keys?|tokens?|secrets?|pass(?:word|wd)?|credentials?|auth(?:orization)?|signatures?|sig|session(?:id)?|user(?:name)?)(?:_|$)/i;
const TILE_MARKER = /%7B(z|x|y|TileMatrix|TileRow|TileCol)%7D/gi;

const NON_PUBLIC_IPV4_PREFIXES = [
  /^(?:0|10|127)\./,
  /^100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\./,
  /^169\.254\./,
  /^172\.(?:1[6-9]|2\d|3[01])\./,
  /^192\.(?:168\.|0\.[02]\.)/,
  /^198\.(?:1[89]\.|51\.100\.)/,
  /^203\.0\.113\./,
  /^(?:22[4-9]|2[34]\d|25[0-5])\./,
];

function isPublicHost(hostname: string): boolean {
  const host = hostname.replace(/\.$/, "");
  if (host.startsWith("[")) {
    // Global unicast only. Exclude transition, documentation and special-purpose ranges.
    return /^\[[23][\da-f]{3}:/i.test(host)
      && !/^\[(?:2001:(?:[01]?[\da-f]{0,2}:|db8:)|2002:|3fff:)/i.test(host);
  }
  if (!/^\d+\.\d+\.\d+\.\d+$/.test(host)) {
    return host.includes(".") && !/\.(?:localhost|local|localdomain|internal|home\.arpa)$/.test(host);
  }
  return !NON_PUBLIC_IPV4_PREFIXES.some((prefix) => prefix.test(host));
}

function isCredentialParameter(name: string): boolean {
  const normalized = name.replace(/([a-z\d])([A-Z])/g, "$1_$2").replace(/[^a-z\d]+/gi, "_");
  return CREDENTIAL_PARAMETER.test(normalized)
    || /^(?:apikey|accesstoken|clientsecret|subscriptionkey|accesskeyid|authorization|jwt|bearer)$/i.test(normalized);
}

function hasControlCharacters(text: string): boolean {
  return Array.from(text, (char) => char.charCodeAt(0)).some((code) => code < 32 || code === 127);
}

function isPlatformUrl(url: URL): boolean {
  return (typeof window !== "undefined" && url.origin === window.location.origin)
    || /(?:^|\/)data-sources(?:\/|$)/i.test(decodeURIComponent(url.pathname));
}

function remoteUrl(raw: string): URL {
  const invalid = () => new CustomTileInputError("url", "Informe uma URL HTTPS pública, sem credenciais ou fragmento.");
  const text = raw.trim();
  if (!/^https:\/\/[^/?#]+(?=[/?]|$)/i.test(text) || /[\s\\#]/u.test(text) || hasControlCharacters(text)) throw invalid();
  let url: URL;
  try {
    url = new URL(text);
    if (isPlatformUrl(url)) throw invalid();
  } catch {
    throw invalid();
  }
  const authority = text.slice(8).split(/[/?]/, 1)[0] ?? "";
  if (!isPublicHost(url.hostname) || /[@{}]/.test(authority)) throw invalid();
  if (Array.from(url.searchParams.keys()).some(isCredentialParameter)) throw invalid();
  return url;
}

function paramsWithout(url: URL, names: readonly string[]): Map<string, string> {
  const replaced = new Map<string, string>();
  for (const [key, value] of [...url.searchParams]) {
    const name = key.toUpperCase();
    if (names.includes(name)) {
      replaced.set(name, value);
      url.searchParams.delete(key);
    }
  }
  return replaced;
}

function wmsTemplate(url: URL, input: SourceInput): string {
  const layers = (input.layers ?? "").trim();
  if (layers.split(",").some((name) => !name.trim())) {
    throw new CustomTileInputError("layers", "Informe os nomes das camadas WMS.");
  }
  const format = input.format ?? "";
  if (!/^image\/[a-z0-9.+-]+$/i.test(format)) {
    throw new CustomTileInputError("format", "Informe um formato de imagem, como image/png.");
  }
  const previous = paramsWithout(url, ["SERVICE", "REQUEST", "VERSION", "LAYERS", "STYLES", "FORMAT", "CRS", "SRS",
    "BBOX", "WIDTH", "HEIGHT", "TRANSPARENT"]);
  const version = previous.get("VERSION") ?? "1.3.0";
  if (!["1.3.0", "1.1.1"].includes(version)) {
    throw new CustomTileInputError("url", "Use uma URL WMS das versões 1.3.0 ou 1.1.1.");
  }
  const params = {
    SERVICE: "WMS", REQUEST: "GetMap", VERSION: version, LAYERS: layers, STYLES: previous.get("STYLES") ?? "",
    FORMAT: format, [version === "1.1.1" ? "SRS" : "CRS"]: "EPSG:3857",
    WIDTH: TILE_SIZE, HEIGHT: TILE_SIZE, TRANSPARENT: "TRUE",
  };
  for (const [name, value] of Object.entries(params)) url.searchParams.set(name, value);
  return `${url.href}&BBOX=${BBOX}`;
}

function wmtsMarkers(template: string): string {
  return template.replace(TILE_MARKER, "{$1}")
    .replaceAll("{TileMatrix}", "{z}").replaceAll("{TileRow}", "{y}").replaceAll("{TileCol}", "{x}");
}

function wmtsTemplate(url: URL): string {
  const pathname = wmtsMarkers(url.pathname);
  if (COORDINATES.every((token) => pathname.includes(token))) return wmtsMarkers(url.href);

  const params = paramsWithout(url, ["SERVICE", "REQUEST", "VERSION", "TILEMATRIX", "TILEROW", "TILECOL"]);
  const required = ["LAYER", "STYLE", "FORMAT", "TILEMATRIXSET"];
  const specified = new Map([...url.searchParams].map(([key, value]) => [key.toUpperCase(), value.trim()]));
  if (!required.every((key) => specified.get(key)) || (params.has("VERSION") && params.get("VERSION") !== "1.0.0")) {
    throw new CustomTileInputError("url", "Informe um template WMTS ou uma URL KVP 1.0.0 com Layer, Style, Format e TileMatrixSet.");
  }
  url.searchParams.set("SERVICE", "WMTS");
  url.searchParams.set("REQUEST", "GetTile");
  url.searchParams.set("VERSION", "1.0.0");
  return `${url.href}&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}`;
}

export function createCustomTileSource(input: SourceInput): CustomTileSource {
  const referrer = configuredReferrer(input.referrer);
  const url = remoteUrl(input.url);
  const template = input.type === "WMS" ? wmsTemplate(url, input)
    : input.type === "WMTS" ? wmtsTemplate(url) : url.href.replace(TILE_MARKER, "{$1}");
  const tokens = input.type === "WMS" ? [BBOX] : COORDINATES;
  if (!tokens.every((token) => template.includes(token)) || /[{}]/.test(tokens.reduce((s, token) => s.replaceAll(token, ""), template))) {
    throw new CustomTileInputError("url", "Confira os marcadores de coordenadas do template da fonte.");
  }

  const header = authenticationHeader(input.header ?? "", input.secret ?? "");
  return { template, origin: url.origin, ...(header === undefined ? {} : { header }), ...referrer };
}

function configuredReferrer(value: SourceInput["referrer"]): { referrer?: "origin" } {
  if (value === undefined || value === "none") return {};
  if (value === "origin") return { referrer: value };
  throw new CustomTileInputError("referrer", "Escolha se deseja enviar a origem do site.");
}

function authenticationHeader(header: string, secret: string): CustomTileSource["header"] {
  if (!header && !secret) return undefined;
  const allowed = HEADERS.find((name) => name.toLowerCase() === header.toLowerCase());
  if (allowed === undefined) throw new CustomTileInputError("header", "Escolha um cabeçalho de autenticação permitido.");
  if (/[^ -~]/.test(secret) || !secret.trim()) {
    throw new CustomTileInputError("secret", "Informe um valor de autenticação válido, sem quebras de linha.");
  }
  return [allowed, secret];
}

/** O estilo carrega somente o ID local e as coordenadas da imagem. */
export function customTileUrl(protocol: string, id: string, source: CustomTileSource): string {
  return `${protocol}://${id}/${source.template.includes(BBOX) ? BBOX : "{z}/{y}/{x}"}`;
}

export class CustomTileAccessError extends Error {}

const TILE_ERROR = "Não foi possível carregar as imagens da fonte.";
const ACCESS_ERROR = "A fonte recusou o acesso. Confira o cabeçalho e o valor de autenticação.";
const REFERRER_POLICY = { none: "no-referrer", origin: "origin" } as const;

function tileReferrerPolicy(referrer: CustomTileSource["referrer"]): ReferrerPolicy {
  return REFERRER_POLICY[referrer === "origin" ? "origin" : "none"];
}

function expandTile(template: string, path: string): URL {
  if (template.includes(BBOX)) {
    const bbox = path.split(",");
    if (bbox.length !== 4 || !bbox.every((value) => /^-?\d+(?:\.\d+)?(?:e[+-]?\d+)?$/i.test(value))) {
      throw new Error(TILE_ERROR);
    }
    return new URL(template.replaceAll(BBOX, path));
  }
  if (!/^\d+\/\d+\/\d+$/.test(path)) throw new Error(TILE_ERROR);
  const [z = "", y = "", x = ""] = path.split("/");
  return new URL(template.replaceAll("{z}", z).replaceAll("{y}", y).replaceAll("{x}", x));
}

export async function loadCustomTile(source: CustomTileSource, path: string, signal: AbortSignal) {
  try {
    const url = expandTile(source.template, path);
    if (url.origin !== source.origin || url.protocol !== "https:") throw new Error(TILE_ERROR);
    const response = await fetch(url, {
      ...(source.header === undefined ? {} : { headers: new Headers([[...source.header]]) }),
      credentials: "omit",
      redirect: "error",
      cache: "no-store",
      referrerPolicy: tileReferrerPolicy(source.referrer),
      signal,
    });
    if (response.status === 401 || response.status === 403) throw new CustomTileAccessError(ACCESS_ERROR);
    if (response.ok) return { data: await response.arrayBuffer() };
  } catch (error) {
    if (signal.aborted) throw new DOMException("Requisição cancelada.", "AbortError");
    if (error instanceof CustomTileAccessError) throw error;
  }
  throw new Error(TILE_ERROR);
}

const FORM_CSS = `
.geo-custom{min-width:0;margin-top:var(--geo-gap);overflow-wrap:anywhere}
.geo-custom summary{display:list-item;align-content:center;min-height:var(--geo-touch);cursor:pointer;color:var(--geo-accent)}
.geo-custom form,.geo-custom label{display:grid;min-width:0;gap:calc(var(--geo-gap) / 2)}
.geo-custom form{margin-top:calc(var(--geo-gap) / 2)}
.geo-custom input,.geo-custom select,.geo-custom button{box-sizing:border-box;min-width:0;min-height:var(--geo-touch);font:inherit;color:var(--geo-fg);background:var(--geo-surface);border:1px solid var(--geo-muted);border-radius:var(--geo-radius);padding:0 calc(var(--geo-gap) / 2)}
.geo-custom button{color:var(--geo-surface);background:var(--geo-accent);border-color:var(--geo-accent);cursor:pointer}
.geo-custom :focus-visible{outline:3px solid var(--geo-accent);outline-offset:2px}
`;

type AddSource = (name: string, kind: "base" | "overlay", source: CustomTileSource) => void;

function useCustomTileForm(onAdd: AddSource) {
  const id = useId();
  const [type, setType] = useState<TileType>("XYZ");
  const [error, setError] = useState<CustomTileInputError | null>(null);
  const fieldId = (field: string) => `${id}-${field}`;
  const feedback = (field: Field) => error?.field === field
    ? <small id={fieldId("error")} className="geo-error" role="alert">{error.message}</small>
    : null;
  const attributes = (field: Field) => ({
    id: fieldId(field),
    "aria-invalid": error?.field === field || undefined,
    "aria-describedby": error?.field === field ? fieldId("error") : undefined,
  });

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    // Os campos são identificados por ID para que um submit nativo não serialize valores.
    const element = (field: string) => form.elements.namedItem(fieldId(field)) as HTMLInputElement | HTMLSelectElement | null;
    const value = (field: string) => element(field)?.value ?? "";
    try {
      const name = value("name").trim();
      if (!name) throw new CustomTileInputError("name", "Informe o nome da fonte.");
      const source = createCustomTileSource({
        type, url: value("url"), layers: value("layers"), format: value("format").trim(),
        header: value("header"), secret: value("secret"), referrer: value("referrer"),
      });
      onAdd(name, value("kind") === "base" ? "base" : "overlay", source);
      form.reset();
      setType("XYZ");
      setError(null);
    } catch (failure) {
      if (!(failure instanceof CustomTileInputError)) throw failure;
      setError(failure);
      element(failure.field)?.focus();
    }
  }

  return { fieldId, feedback, attributes, submit, type, changeType: (value: TileType) => {
    setType(value);
    setError(null);
  } };
}

function ReferrerField({ attributes, feedback }: Pick<ReturnType<typeof useCustomTileForm>, "attributes" | "feedback">) {
  return (
    <label>
      Origem enviada ao provedor (Referer)
      <select {...attributes("referrer")} defaultValue="none">
        <option value="none">Não enviar (padrão)</option>
        <option value="origin">Enviar só a origem do site</option>
      </select>
      {feedback("referrer")}
    </label>
  );
}

export function CustomTileForm({ onAdd }: { readonly onAdd: AddSource }) {
  const { fieldId, feedback, attributes, submit, type, changeType } = useCustomTileForm(onAdd);
  return (
    <details className="geo-custom">
      <style>{FORM_CSS}</style>
      <summary>Adicionar fonte de mapa</summary>
      <form aria-label="Fonte de mapa" autoComplete="off" onSubmit={submit}>
        <label>Nome da fonte<input {...attributes("name")} />{feedback("name")}</label>
        <label>
          Tipo de fonte
          <select value={type} onChange={(event) => { changeType(event.target.value as TileType); }}>
            <option>XYZ</option><option>WMS</option><option>WMTS</option>
          </select>
        </label>
        <label>URL da fonte<input {...attributes("url")} inputMode="url" spellCheck={false} />{feedback("url")}</label>
        {type === "WMS" && <>
          <label>Camadas WMS<input {...attributes("layers")} />{feedback("layers")}</label>
          <label>Formato WMS<input {...attributes("format")} defaultValue="image/png" />{feedback("format")}</label>
        </>}
        <label>
          Exibir como
          <select id={fieldId("kind")} defaultValue="overlay">
            <option value="overlay">Sobreposição</option><option value="base">Camada base</option>
          </select>
        </label>
        <ReferrerField attributes={attributes} feedback={feedback} />
        <label>
          Cabeçalho de autenticação (opcional)
          <select {...attributes("header")}>
            <option value="">Nenhum</option>
            {HEADERS.map((header) => <option key={header}>{header}</option>)}
          </select>
          {feedback("header")}
        </label>
        <label>
          Valor de autenticação
          <input {...attributes("secret")} type="password" autoComplete="new-password" />
          {feedback("secret")}
        </label>
        <button type="submit">Adicionar fonte</button>
      </form>
    </details>
  );
}
