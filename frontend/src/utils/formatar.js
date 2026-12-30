const SEM_DADO = 'sem dado';

const formatadorNumero = new Intl.NumberFormat('pt-BR', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

const formatadorMoeda = new Intl.NumberFormat('pt-BR', {
  style: 'currency',
  currency: 'BRL',
});

export function dinheiro(valor) {
  if (valor === null || valor === undefined || valor === '') {
    return SEM_DADO;
  }

  const numero = Number(valor);
  if (!Number.isFinite(numero)) {
    return SEM_DADO;
  }

  const sinal = numero < 0 ? '-' : '';
  const absoluto = Math.abs(numero);

  if (absoluto >= 1_000_000_000) {
    return `${sinal}R$ ${formatadorNumero.format(absoluto / 1_000_000_000)} bi`;
  }
  if (absoluto >= 1_000_000) {
    return `${sinal}R$ ${formatadorNumero.format(absoluto / 1_000_000)} mi`;
  }
  if (absoluto >= 1_000) {
    return `${sinal}R$ ${formatadorNumero.format(absoluto / 1_000)} mil`;
  }
  return `${sinal}${formatadorMoeda.format(absoluto)}`;
}

export function percentual(valor) {
  if (valor === null || valor === undefined || valor === '') {
    return SEM_DADO;
  }

  const numero = Number(valor);
  if (!Number.isFinite(numero)) {
    return SEM_DADO;
  }

  return `${formatadorNumero.format(numero * 100)}%`;
}
