import '@testing-library/jest-dom/vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import * as api from '../servicos/api';
import Painel from './Painel.jsx';

vi.mock('../servicos/api');

const areasExemplo = [
  { id: 2, nome: 'Elétrica' },
  { id: 1, nome: 'Computação' },
];

const rankingEletrica = {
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
};

beforeEach(() => {
  vi.resetAllMocks();
});

describe('Painel', () => {
  it('carrega a primeira área', async () => {
    api.getAreas.mockResolvedValue(areasExemplo);
    api.getRanking.mockResolvedValue(rankingEletrica);

    render(<Painel />);

    expect(await screen.findByText('Energia Elétrica')).toBeInTheDocument();
    expect(api.getRanking).toHaveBeenCalledWith(2);
  });

  it('clica em Elétrica, marca o botão e carrega o ranking da área', async () => {
    api.getAreas.mockResolvedValue([
      { id: 1, nome: 'Computação' },
      { id: 2, nome: 'Elétrica' },
    ]);
    api.getRanking.mockImplementation((id) =>
      Promise.resolve(
        id === 1
          ? {
              area: 'Computação',
              setores: [
                {
                  ...rankingEletrica.setores[0],
                  setor: 'Comunicação e Informática',
                },
              ],
            }
          : rankingEletrica
      )
    );

    render(<Painel />);
    await screen.findByText('Comunicação e Informática');

    const botaoEletrica = screen.getByRole('button', { name: 'Elétrica' });
    expect(botaoEletrica).toHaveAttribute('aria-pressed', 'false');
    fireEvent.click(botaoEletrica);

    await waitFor(() => {
      expect(api.getRanking).toHaveBeenLastCalledWith(2);
      expect(botaoEletrica).toHaveAttribute('aria-pressed', 'true');
    });
    expect(await screen.findByText('Energia Elétrica')).toBeInTheDocument();
  });

  it('erro', async () => {
    api.getAreas.mockResolvedValue(areasExemplo);
    api.getRanking.mockRejectedValue(new Error('Falha de rede'));

    render(<Painel />);

    expect(
      await screen.findByRole('button', { name: 'tentar de novo' })
    ).toBeInTheDocument();
  });

  it('vazio', async () => {
    api.getAreas.mockResolvedValue(areasExemplo);
    api.getRanking.mockResolvedValue({ area: 'Elétrica', setores: [] });

    render(<Painel />);

    expect(await screen.findByText(/sem dados/i)).toBeInTheDocument();
  });

  it('mostra aviso de dupla contagem na área de Computação', async () => {
    api.getAreas.mockResolvedValue(areasExemplo);
    api.getRanking.mockImplementation((id) =>
      Promise.resolve(
        id === 1
          ? {
              area: 'Computação',
              setores: [
                {
                  setor_id: 1,
                  setor: 'Comunicação e Informática',
                  capex: '100000000.00',
                  intensidade: 0.1,
                  variacao: 0.05,
                  tendencia: 'estavel',
                  empresas: 10,
                  empresas_fora: 1,
                },
              ],
            }
          : rankingEletrica
      )
    );

    render(<Painel />);
    await screen.findByText('Energia Elétrica');

    fireEvent.click(screen.getByRole('button', { name: 'Computação' }));
    const setorComputacao = await screen.findByText(
      'Comunicação e Informática'
    );
    const aviso = screen.getByText(
      'Versão preliminar: os totais podem contar o mesmo investimento na holding e na controlada (ex.: Claro, em Telecomunicações).'
    );

    expect(aviso).toBeInTheDocument();
    expect(
      aviso.compareDocumentPosition(setorComputacao) &
        Node.DOCUMENT_POSITION_FOLLOWING
    ).toBeTruthy();
  });
});
