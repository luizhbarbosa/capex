import { afterEach, describe, expect, it, vi } from 'vitest';
import { getAreas, getEmpresas, getRanking, getStatus } from './api.js';

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('serviço de API', () => {
  it('erro da API', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 500,
        json: async () => ({ detail: 'Erro interno' }),
      })
    );

    await expect(getStatus()).rejects.toThrow();
  });

  it('chama todas as rotas e devolve o JSON', async () => {
    const fetchSimulado = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ ok: true }),
    });
    vi.stubGlobal('fetch', fetchSimulado);

    await getStatus();
    await getAreas();
    await getRanking(2);
    await getEmpresas(3);

    expect(fetchSimulado).toHaveBeenCalledTimes(4);
    expect(fetchSimulado.mock.calls[0][0]).toMatch(/\/api\/status$/);
    expect(fetchSimulado.mock.calls[1][0]).toMatch(/\/api\/areas$/);
    expect(fetchSimulado.mock.calls[2][0]).toMatch(/\/api\/areas\/2\/ranking$/);
    expect(fetchSimulado.mock.calls[3][0]).toMatch(/\/api\/setores\/3\/empresas$/);
  });
});
