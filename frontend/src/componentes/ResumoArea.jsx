import { dinheiro, percentual } from '../utils/formatar.js';

function paraCentavos(valor) {
  if (typeof valor !== 'string') {
    return null;
  }

  const partes = /^(-?)(\d+)(?:\.(\d{1,2}))?$/.exec(valor);
  if (!partes) {
    return null;
  }

  const unidades = BigInt(partes[2]);
  const fracao = BigInt((partes[3] || '').padEnd(2, '0'));
  const centavos = unidades * 100n + fracao;
  return partes[1] === '-' ? -centavos : centavos;
}

function deCentavos(valor) {
  const sinal = valor < 0n ? '-' : '';
  const absoluto = valor < 0n ? -valor : valor;
  const unidades = absoluto / 100n;
  const fracao = String(absoluto % 100n).padStart(2, '0');
  return `${sinal}${unidades}.${fracao}`;
}

function resumir(setores) {
  const valores = setores
    .map((setor) => ({ setor, centavos: paraCentavos(setor.capex) }))
    .filter((item) => item.centavos !== null);

  const total = valores.reduce((soma, item) => soma + item.centavos, 0n);
  const maiorCapex = valores.reduce(
    (maior, item) => (maior === null || item.centavos > maior.centavos ? item : maior),
    null
  );
  const maiorVariacao = setores
    .filter(
      (setor) =>
        typeof setor.variacao === 'number' &&
        Number.isFinite(setor.variacao) &&
        setor.variacao > 0
    )
    .reduce(
      (maior, setor) => (maior === null || setor.variacao > maior.variacao ? setor : maior),
      null
    );

  return {
    capex: valores.length > 0 ? dinheiro(deCentavos(total)) : 'sem dado',
    maiorCapex,
    maiorVariacao,
  };
}

export default function ResumoArea({ setores }) {
  const resumo = resumir(setores);

  return (
    <section className="resumo-area" aria-label="Resumo preliminar da área">
      <article className="cartao-resumo">
        <span className="cartao-resumo__selo">Preliminar</span>
        <h2>CAPEX da área</h2>
        <p className="cartao-resumo__valor">{resumo.capex}</p>
        <p className="cartao-resumo__detalhe">Soma dos setores exibidos</p>
      </article>

      <article className="cartao-resumo">
        <span className="cartao-resumo__selo">Preliminar</span>
        <h2>Setor que mais investe</h2>
        <p className="cartao-resumo__valor">
          {resumo.maiorCapex?.setor.setor || 'sem dado'}
        </p>
        {resumo.maiorCapex && (
          <p className="cartao-resumo__detalhe">
            {dinheiro(resumo.maiorCapex.setor.capex)}
          </p>
        )}
      </article>

      <article className="cartao-resumo">
        <span className="cartao-resumo__selo">Preliminar</span>
        <h2>Setor com maior variação positiva</h2>
        <p className="cartao-resumo__valor">
          {resumo.maiorVariacao?.setor || 'nenhum'}
        </p>
        {resumo.maiorVariacao && (
          <p className="cartao-resumo__detalhe">
            {percentual(resumo.maiorVariacao.variacao)}
          </p>
        )}
      </article>
    </section>
  );
}
