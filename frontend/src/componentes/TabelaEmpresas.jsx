import { dinheiro, percentual } from '../utils/formatar.js';

function formatarUf(uf, origemUf) {
  if (!uf) {
    return 'sem dado';
  }
  return origemUf ? `${uf} (${origemUf})` : uf;
}

export default function TabelaEmpresas({ empresas }) {
  return (
    <div style={{ overflowX: 'auto' }}>
      <table>
        <thead>
          <tr>
            <th>Empresa</th>
            <th>CAPEX</th>
            <th>Intensidade</th>
            <th>UF</th>
          </tr>
        </thead>
        <tbody>
          {empresas.map((empresa) => (
            <tr key={empresa.cnpj}>
              <td>{empresa.nome}</td>
              <td>{dinheiro(empresa.capex)}</td>
              <td>{percentual(empresa.intensidade)}</td>
              <td>{formatarUf(empresa.uf, empresa.origem_uf)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
