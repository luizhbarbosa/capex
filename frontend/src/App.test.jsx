import '@testing-library/jest-dom/vitest';
import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import App from './App.jsx';

describe('App', () => {
  it('mostra o título', () => {
    render(<App />);
    expect(screen.getByText('Monitoramento de CAPEX')).toBeInTheDocument();
  });
});
