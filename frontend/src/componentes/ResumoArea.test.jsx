import '@testing-library/jest-dom/vitest';
import { render, screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import TabelaRanking from './TabelaRanking.jsx';
import ResumoArea from './ResumoArea.jsx';

const setores = [
  {
    setor_id: 1,
    setor: 'Telecomunicações',
    capex: '100000.01',
    intensidade: 0.1,
    variacao: 0.12,
    tendencia: 'crescendo',
  },
  {
    setor_id: 2,
    setor: 'Energia Elétrica',
    capex: '250000.02',
    intensidade: 0.2,
    variacao: -0.05,
    tendencia: 'caindo',
  },
  {
    setor_id: 3,
    setor: 'Comunicação e Informática',
    capex: '50000.03',
    intensidade: 0.05,
    variacao: 0.3,
    tendencia: 'crescendo',
  },
];

describe('ResumoArea', () => {
  it('resume CAPEX e setores com os dados exibidos na tabela', () => {
    render(
      <>
        <ResumoArea setores={setores} />
        <TabelaRanking setores={setores} />
      </>
    );

    const resumo = screen.getByRole('region', {
      name: 'Resumo preliminar da área',
    });

    expect(within(resumo).getByText('R$ 400,0 mil')).toBeInTheDocument();
    expect(
      within(resumo).getByText('Energia Elétrica')
    ).toBeInTheDocument();
    expect(
      within(resumo).getByText('Comunicação e Informática')
    ).toBeInTheDocument();
    expect(within(resumo).getByText('30,0%')).toBeInTheDocument();
    expect(within(resumo).getAllByText('Preliminar')).toHaveLength(3);
    expect(
      within(screen.getByRole('table')).getByText('R$ 250,0 mil')
    ).toBeInTheDocument();
  });

  it('mostra nenhum quando não há variação positiva', () => {
    render(
      <ResumoArea
        setores={[
          { setor: 'Setor A', capex: '10.00', variacao: 0 },
          { setor: 'Setor B', capex: '20.00', variacao: -0.1 },
          { setor: 'Setor C', capex: null, variacao: null },
        ]}
      />
    );

    expect(screen.getByText('nenhum')).toBeInTheDocument();
  });
});
