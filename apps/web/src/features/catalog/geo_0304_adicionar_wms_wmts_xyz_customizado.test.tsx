import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  createCustomTileSource,
  CustomTileForm,
  CustomTileInputError,
  customTileUrl,
  loadCustomTile,
} from "./geo_0304_adicionar_wms_wmts_xyz_customizado";

const XYZ = "https://example.com/tiles/{z}/{x}/{y}.png";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("templates de tiles", () => {
  it.each([
    ["1.3.0", "CRS", "SRS"],
    ["1.1.1", "SRS", "CRS"],
  ])("monta GetMap %s em EPSG:3857", (version, projection, otherProjection) => {
    const source = createCustomTileSource({
      url: `https://example.com/wms?request=GetCapabilities&crs=EPSG:4326&srs=EPSG:4326&version=${version}`,
      type: "WMS", layers: "grupo:a,b", format: "image/png",
    });
    expect(Object.fromEntries(new URL(source.template).searchParams)).toEqual({
      SERVICE: "WMS", REQUEST: "GetMap", VERSION: version, LAYERS: "grupo:a,b", STYLES: "",
      FORMAT: "image/png", [projection]: "EPSG:3857", WIDTH: "256", HEIGHT: "256",
      TRANSPARENT: "TRUE", BBOX: "{bbox-epsg-3857}",
    });
    expect(new URL(source.template).searchParams.has(otherProjection)).toBe(false);
    expect(customTileUrl("geo-custom", "sample", source)).toBe("geo-custom://sample/{bbox-epsg-3857}");
  });

  it("monta WMTS REST e KVP", () => {
    const rest = createCustomTileSource({ url: "https://example.com/{TileMatrix}/{TileRow}/{TileCol}.png", type: "WMTS" });
    expect(rest.template).toBe("https://example.com/{z}/{y}/{x}.png");
    const kvp = createCustomTileSource({
      url: "https://example.com/wmts?Layer=a&Style=default&Format=image%2Fpng&TileMatrixSet=WebMercatorQuad&Request=GetCapabilities",
      type: "WMTS",
    });
    expect(Object.fromEntries(new URL(kvp.template).searchParams)).toEqual({
      Layer: "a", Style: "default", Format: "image/png", TileMatrixSet: "WebMercatorQuad",
      SERVICE: "WMTS", REQUEST: "GetTile", VERSION: "1.0.0", TILEMATRIX: "{z}", TILEROW: "{y}", TILECOL: "{x}",
    });
    expect(() => createCustomTileSource({ url: "https://example.com/wmts?Layer=a", type: "WMTS" })).toThrow("WMTS");
  });

});

describe("validação da fonte", () => {
  it("omite a configuração de Referer por padrão", () => {
    expect(createCustomTileSource({ url: XYZ, type: "XYZ" })).toEqual({
      origin: "https://example.com", template: XYZ,
    });
  });

  it("rejeita uma configuração de Referer fora das opções permitidas", () => {
    const create = () => createCustomTileSource({ url: XYZ, type: "XYZ", referrer: "unsafe-url" });
    expect(create).toThrow(CustomTileInputError);
    expect(create).toThrow(expect.objectContaining({ field: "referrer" }));
  });

  it.each([
    "http://example.com", "//example.com", "data:text/plain,foo", "javascript:foo",
    "https://localhost", "https://sub.localhost.", "https://127.1", "https://0x7f000001",
    "https://192.168.1.1", "https://169.254.169.254", "https://[::1]", "https://[::ffff:10.0.0.1]",
    "https://[fe80::1]", "https://[fc00::1]", "https://[200::1]", "https://foo:bar@example.com", "https://{z}.example.com",
  ])("recusa origem inválida (%s)", (origin) => {
    expect(() => createCustomTileSource({ url: `${origin}/{z}/{x}/{y}`, type: "XYZ" })).toThrow("HTTPS pública");
  });

  it.each(["token", "KEY", "apiKey", "access_token", "X-Amz-Signature", "%61pi_key"])("recusa %s na URL", (field) => {
    expect(() => createCustomTileSource({ url: `${XYZ}?${field}=example`, type: "XYZ" })).toThrow("sem credenciais");
    expect(() => createCustomTileSource({ url: `https://example.com/wms?${field}=example`, type: "WMS" })).toThrow("sem credenciais");
  });

  it("impede registrar /data-sources como fonte de tiles", () => {
    const url = "https://example.com/api/v1/%64ata-sources?z={z}&x={x}&y={y}";
    expect(() => createCustomTileSource({ url, type: "XYZ" })).toThrow("HTTPS pública");
  });

  it.each(["Host", "Cookie", "Content-Length", "Proxy-Authorization", "*", "X-API-Key\r\n"])("recusa o cabeçalho %s", (header) => {
    expect(() => createCustomTileSource({ url: XYZ, type: "XYZ", header, secret: "exemplo" })).toThrow("permitido");
  });

  it("recusa quebras de linha e parâmetros obrigatórios faltando", () => {
    expect(() => createCustomTileSource({ url: XYZ, type: "XYZ", header: "X-API-Key", secret: "exemplo\r\noutra linha" })).toThrow("quebras de linha");
    expect(() => createCustomTileSource({ url: "https://example.com", type: "XYZ" })).toThrow("coordenadas");
    expect(() => createCustomTileSource({ url: "https://example.com/wms", type: "WMS" })).toThrow("camadas WMS");
  });
});

describe("política de Referer do loader", () => {
  it.each([
    ["none", "no-referrer"],
    ["origin", "origin"],
  ] as const)("mapeia Referer %s para a política %s", async (referrer, referrerPolicy) => {
    const fetchTiles = vi.fn<typeof fetch>().mockResolvedValue(new Response("tile"));
    vi.stubGlobal("fetch", fetchTiles);
    const source = createCustomTileSource({ url: XYZ, type: "XYZ", referrer });
    const loaderSource = { ...source, referrer: source.referrer ?? "none" };
    await loadCustomTile(loaderSource, "5/7/12", new AbortController().signal);
    expect(fetchTiles.mock.calls[0]?.[1]?.referrerPolicy).toBe(referrerPolicy);
  });
});

describe("loader de tiles", () => {
  it("expande z/y/x, envia o cabeçalho à origem cadastrada e omite credenciais, redirect e cache", async () => {
    const fetchTiles = vi.fn<typeof fetch>().mockResolvedValue(new Response("tile"));
    vi.stubGlobal("fetch", fetchTiles);
    const source = createCustomTileSource({ url: XYZ, type: "XYZ", header: "x-api-key", secret: "exemplo" });
    const { signal } = new AbortController();
    expect(customTileUrl("geo-custom", "sample", source)).toBe("geo-custom://sample/{z}/{y}/{x}");
    await loadCustomTile(source, "5/7/12", signal);
    const [url, init] = fetchTiles.mock.calls[0] ?? [];
    expect((url as URL).href).toBe("https://example.com/tiles/5/12/7.png");
    expect(init).toMatchObject({ credentials: "omit", redirect: "error", cache: "no-store", referrerPolicy: "no-referrer", signal });
    expect(new Headers(init?.headers).get("x-api-key")).toBe("exemplo");
    await expect(loadCustomTile({ ...source, template: "https://other.example.com/{z}/{x}/{y}" }, "5/7/12", signal)).rejects.toThrow("Não foi possível");
    await expect(loadCustomTile(source, "5/7/12?unexpected=true", signal)).rejects.toThrow("Não foi possível");
    expect(fetchTiles).toHaveBeenCalledTimes(1);
  });

  it("envia a bbox fornecida pelo mapa e omite cabeçalho em outra fonte", async () => {
    const fetchTiles = vi.fn<typeof fetch>().mockResolvedValue(new Response("tile"));
    vi.stubGlobal("fetch", fetchTiles);
    const source = createCustomTileSource({ url: "https://example.com/wms", type: "WMS", layers: "a", format: "image/png" });
    const bbox = "-10.25,0,0,10.25";
    await loadCustomTile(source, bbox, new AbortController().signal);
    const [url, init] = fetchTiles.mock.calls[0] ?? [];
    expect(new URL((url as URL).href).searchParams.get("BBOX")).toBe(bbox);
    expect(init?.headers).toBeUndefined();
  });

  it.each([401, 403])("reporta acesso recusado (%i) sem dados da solicitação", async (status) => {
    vi.stubGlobal("fetch", vi.fn<typeof fetch>().mockResolvedValue(new Response("exemplo", { status })));
    const source = createCustomTileSource({ url: XYZ, type: "XYZ", header: "Authorization", secret: "exemplo" });
    await expect(loadCustomTile(source, "3/4/5", new AbortController().signal))
      .rejects.toThrow(/^A fonte recusou o acesso\. Confira o cabeçalho e o valor de autenticação\.$/);
  });

  it("sanitiza erros de rede e de redirect", async () => {
    vi.stubGlobal("fetch", vi.fn<typeof fetch>().mockRejectedValue(new Error("exemplo https://other.example.com")));
    const source = createCustomTileSource({ url: XYZ, type: "XYZ" });
    await expect(loadCustomTile(source, "3/4/5", new AbortController().signal))
      .rejects.toThrow(/^Não foi possível carregar as imagens da fonte\.$/);
  });
});

it("valida o formulário junto ao campo e cadastra a sobreposição sem fazer fetch", async () => {
  const fetchTiles = vi.fn();
  vi.stubGlobal("fetch", fetchTiles);
  const onAdd = vi.fn();
  const user = userEvent.setup();
  const { container } = render(<CustomTileForm onAdd={onAdd} />);
  await user.click(screen.getByText("Adicionar fonte de mapa"));
  const submit = screen.getByRole("button", { name: "Adicionar fonte" });
  const name = screen.getByRole("textbox", { name: "Nome da fonte" });
  const url = screen.getByRole("textbox", { name: "URL da fonte" });
  const authInput = screen.getByLabelText("Valor de autenticação");
  await user.click(submit);
  expect(name).toHaveAccessibleDescription("Informe o nome da fonte.");
  expect(name).toHaveFocus();
  await user.type(name, "Cartografia");
  await user.type(url, "http://example.com");
  await user.click(submit);
  expect(url).toHaveAccessibleDescription("Informe uma URL HTTPS pública, sem credenciais ou fragmento.");
  await user.clear(url);
  await user.paste(XYZ);
  await user.selectOptions(screen.getByRole("combobox", { name: "Cabeçalho de autenticação (opcional)" }), "Authorization");
  await user.type(authInput, "segredo-de-teste");
  expect(authInput).toHaveAttribute("type", "password");
  expect(container.innerHTML).not.toContain("segredo-de-teste");
  await user.click(submit);
  expect(onAdd).toHaveBeenCalledWith("Cartografia", "overlay", {
    origin: "https://example.com", template: XYZ, header: ["Authorization", "segredo-de-teste"],
  });
  expect(authInput).toHaveValue("");
  expect(fetchTiles).not.toHaveBeenCalled();
});

it("cadastra a opção de enviar somente a origem pelo formulário", async () => {
  const onAdd = vi.fn();
  const user = userEvent.setup();
  render(<CustomTileForm onAdd={onAdd} />);
  await user.click(screen.getByText("Adicionar fonte de mapa"));
  await user.type(screen.getByRole("textbox", { name: "Nome da fonte" }), "Cartografia");
  await user.click(screen.getByRole("textbox", { name: "URL da fonte" }));
  await user.paste(XYZ);
  const referrer = screen.getByRole("combobox", { name: "Origem enviada ao provedor (Referer)" });
  expect(referrer).toHaveValue("none");
  await user.selectOptions(referrer, "origin");
  await user.click(screen.getByRole("button", { name: "Adicionar fonte" }));
  expect(onAdd).toHaveBeenCalledWith("Cartografia", "overlay", {
    origin: "https://example.com", template: XYZ, referrer: "origin",
  });
  expect(referrer).toHaveValue("none");
});
