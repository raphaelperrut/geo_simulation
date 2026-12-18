import { StrictMode } from "react";
import { renderHook, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { LAST_SCENARIO, useActiveProject } from "./geo_0901_projeto_ativo";

const id = "45f58fb1-d22e-41f4-a619-421763d56cf0";
const project = { project_id: id, name: "Projeto existente", archived_at: null };
const url = "/api/v1/projects";
const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status });
afterEach(() => { vi.restoreAllMocks(); localStorage.removeItem(LAST_SCENARIO); });

describe("projeto ativo", () => {
  it("começa carregando e usa o primeiro projeto não arquivado", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(json(200, [
      { ...project, archived_at: "2026-11-01T00:00:00Z" },
      project,
      { ...project, project_id: "0cb1a29c-f14b-45b6-b67b-1e8f634828f1" },
    ]));
    const { result } = renderHook(useActiveProject);
    expect(result.current).toEqual({ status: "loading" });
    await waitFor(() => { expect(result.current).toMatchObject({ status: "ready", projectId: id }); });
    expect(fetchMock).toHaveBeenCalledExactlyOnceWith(url);
  });

  it("cria um Cenário 1 quando a lista está vazia, uma vez em StrictMode", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(json(200, []))
      .mockResolvedValueOnce(json(201, project));
    const { result } = renderHook(useActiveProject, { wrapper: StrictMode });
    await waitFor(() => { expect(result.current).toMatchObject({ status: "ready", projectId: id }); });
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(fetchMock).toHaveBeenNthCalledWith(1, url);
    expect(fetchMock).toHaveBeenNthCalledWith(2, url, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: '{"name":"Cenário 1"}',
    });
  });

  it.each([
    [200, [{ ...project, project_id: "local" }]],
    [201, { ...project, project_id: "/var/cache/segredo" }],
  ])("recusa um identificador inválido na resposta %i", async (status, body) => {
    const fetchMock = vi.spyOn(globalThis, "fetch");
    if (status === 201) fetchMock.mockResolvedValueOnce(json(200, []));
    fetchMock.mockResolvedValueOnce(json(status, body));
    const { result } = renderHook(useActiveProject);
    await waitFor(() => {
      expect(result.current).toEqual({ status: "error", message: "Não foi possível acessar o projeto. Tente novamente." });
    });
    expect(fetchMock).toHaveBeenCalledTimes(status === 201 ? 2 : 1);
  });

});

describe("falhas na API de projetos", () => {
  it.each([
    [401, "Sua sessão expirou. Entre novamente."],
    [503, "Serviço de projetos indisponível. Tente novamente em instantes."],
  ])("redige falha HTTP %i de listagem e criação", async (status, message) => {
    const fetchMock = vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(json(status, { detail: "segredo" }))
      .mockResolvedValueOnce(json(200, []))
      .mockResolvedValueOnce(json(status, { detail: "segredo" }));
    const listing = renderHook(useActiveProject);
    await waitFor(() => { expect(listing.result.current).toEqual({ status: "error", message }); });
    const creating = renderHook(useActiveProject);
    await waitFor(() => { expect(creating.result.current).toEqual({ status: "error", message }); });
    expect(fetchMock).toHaveBeenCalledTimes(3);
  });

  it("redige falha de rede", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValueOnce(new Error("segredo"));
    const { result } = renderHook(useActiveProject);
    await waitFor(() => {
      expect(result.current).toEqual({ status: "error", message: "Sem conexão para acessar o projeto. Verifique sua internet." });
    });
  });
});

describe("preferência do navegador", () => {
  it.each(["corrompido", "0cb1a29c-f14b-45b6-b67b-1e8f634828f1", id])("isola a chave e ignora cenário inválido ou arquivado (%s)", async (last) => {
    const second = crypto.randomUUID();
    localStorage.setItem(LAST_SCENARIO, last === id ? second : last);
    localStorage.setItem("outro", second);
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(json(200, [
      project, { ...project, project_id: second }, { ...project, project_id: "0cb1a29c-f14b-45b6-b67b-1e8f634828f1", archived_at: "2026-01-01" },
    ]));
    const { result } = renderHook(useActiveProject);
    await waitFor(() => { expect(result.current.projectId).toBe(last === id ? second : id); });
    expect(localStorage.getItem("outro")).toBe(second);
    localStorage.removeItem("outro");
  });

});
