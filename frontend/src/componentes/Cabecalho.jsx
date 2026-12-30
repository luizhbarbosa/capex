function formatarData(valor) {
  if (!valor) {
    return 'sem dado';
  }
  const data = new Date(valor);
  if (Number.isNaN(data.getTime())) {
    return 'sem dado';
  }
  return data.toLocaleDateString('pt-BR', { timeZone: 'America/Bahia' });
}

export default function Cabecalho({ status }) {
  if (!status) {
    return (
      <header className="cabecalho">
        <p>Atualização: sem dado</p>
      </header>
    );
  }

  return (
    <header className="cabecalho">
      <p>Atualizado em {formatarData(status.atualizado_em)}</p>
      <p>
        Fonte: {status.fonte} · Anos {status.ano_base} e {status.ano_referencia},
        corrigidos pelo IPCA.
      </p>
    </header>
  );
}
