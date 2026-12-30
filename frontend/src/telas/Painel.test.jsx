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

  it('troca de área', async () => {
    api.getAreas.mockResolvedValue(areasExemplo);
    api.getRanking.mockResolvedValue(rankingEletrica);

    render(<Painel />);
    await screen.findByText('Energia Elétrica');

    fireEvent.change(screen.getByLabelText('Área'), { target: { value: '1' } });

    await waitFor(() => {
      expect(api.getRanking).toHaveBeenCalledWith(1);
    });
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
});
