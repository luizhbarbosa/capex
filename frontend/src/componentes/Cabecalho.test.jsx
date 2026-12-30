import '@testing-library/jest-dom/vitest';
import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import Avisos from './Avisos.jsx';
import Cabecalho from './Cabecalho.jsx';

describe('Cabecalho e Avisos', () => {
  it('mostra data e anos', () => {
    render(
      <Cabecalho
        status={{
          ano_referencia: 2025,
          ano_base: 2023,
          atualizado_em: '2027-01-04T03:00:00Z',
          fonte: 'CVM - DFP',
        }}
      />
    );

    expect(screen.getByText(/04\/01\/2027/)).toBeInTheDocument();
    expect(screen.getByText(/2023/)).toBeInTheDocument();
    expect(screen.getByText(/2025/)).toBeInTheDocument();
    expect(screen.getByText(/CVM - DFP/)).toBeInTheDocument();
  });

  it('mostra avisos', () => {
    render(<Avisos />);

    expect(screen.getByText(/companhias abertas/i)).toBeInTheDocument();
    expect(screen.getByText(/sede/i)).toBeInTheDocument();
  });
});
