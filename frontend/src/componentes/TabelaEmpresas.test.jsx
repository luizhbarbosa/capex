import '@testing-library/jest-dom/vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import * as api from '../servicos/api';
import Painel from '../telas/Painel.jsx';
import TabelaEmpresas from './TabelaEmpresas.jsx';

vi.mock('../servicos/api');

beforeAll(() => {
  globalThis.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  };
});

beforeEach(() => {
  vi.resetAllMocks();
});

describe('TabelaEmpresas', () => {
  it('lista empresas', () => {
    render(
      <TabelaEmpresas
        empresas={[
          {
            cnpj: '00.000.000/0001-00',
            nome: 'Empresa Exemplo',
            capex: '20000000.00',
            intensidade: 0.1,
            uf: 'BA',
            origem_uf: 'sede',
            situacao: 'ok',
            fonte: 'dfp_cia_aberta_2025.zip',
          },
        ]}
      />
    );

    expect(screen.getByText('BA (sede)')).toBeInTheDocument();
  });

  it('sem dado', () => {
    render(
      <TabelaEmpresas
        empresas={[
          {
            cnpj: '00.000.000/0001-00',
            nome: 'Empresa Exemplo',
            capex: null,
            intensidade: null,
            uf: 'BA',
            origem_uf: 'sede',
            situacao: 'conferir',
            fonte: 'dfp_cia_aberta_2025.zip',
          },
        ]}
      />
    );

    expect(screen.getAllByText('sem dado').length).toBeGreaterThanOrEqual(2);
    expect(screen.queryByText('0,0%')).not.toBeInTheDocument();
  });

  it('teclado', async () => {
    api.getAreas.mockResolvedValue([{ id: 2, nome: 'Elétrica' }]);
    api.getRanking.mockResolvedValue({
      area: 'Elétrica',
      setores: [
        {
          setor_id: 3,
          setor: 'Energia Elétrica',
          capex: '130000000.00',
          intensidade: 0.13,
          variacao: 0.3,
          tendencia: 'crescendo',
          empresas: 12,
          empresas_fora: 2,
        },
      ],
    });
    api.getEmpresas.mockResolvedValue([
      {
        cnpj: '00.000.000/0001-00',
        nome: 'Empresa Exemplo',
        capex: '20000000.00',
        intensidade: 0.1,
        uf: 'BA',
        origem_uf: 'sede',
        situacao: 'ok',
        fonte: 'dfp_cia_aberta_2025.zip',
      },
    ]);

    render(<Painel />);

    const botaoSetor = await screen.findByRole('button', {
      name: 'Energia Elétrica',
    });
    fireEvent.keyDown(botaoSetor, { key: 'Enter', code: 'Enter' });

    await waitFor(() => {
      expect(api.getEmpresas).toHaveBeenCalledWith(3);
    });
    expect(await screen.findByText('Empresa Exemplo')).toBeInTheDocument();
  });
});
