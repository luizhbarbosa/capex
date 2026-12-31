import { describe, expect, it } from 'vitest';
import { dinheiro, percentual } from './formatar.js';

function normalizar(texto) {
  return texto.replace(/\u00a0/g, ' ');
}

describe('dinheiro', () => {
  it('formata milhões', () => {
    expect(normalizar(dinheiro('130000000.00'))).toBe('R$ 130,0 mi');
  });

  it('formata bilhões e milhares', () => {
    expect(normalizar(dinheiro('2500000000.00'))).toBe('R$ 2,5 bi');
    expect(normalizar(dinheiro('45000.00'))).toBe('R$ 45,0 mil');
  });

  it('formata valores de referência do gráfico', () => {
    expect(normalizar(dinheiro(37900000000))).toBe('R$ 37,9 bi');
    expect(normalizar(dinheiro(1200000000))).toBe('R$ 1,2 bi');
  });

  it('formata negativos', () => {
    expect(normalizar(dinheiro('-5000000.00'))).toBe('-R$ 5,0 mi');
  });

  it('nulo', () => {
    expect(dinheiro(null)).toBe('sem dado');
  });
});

describe('percentual', () => {
  it('percentual', () => {
    expect(percentual(0.13)).toBe('13,0%');
  });

  it('negativo', () => {
    expect(percentual(-0.125)).toBe('-12,5%');
  });

  it('nulo', () => {
    expect(percentual(null)).toBe('sem dado');
  });
});
