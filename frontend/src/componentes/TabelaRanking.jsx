import { dinheiro, percentual } from '../utils/formatar.js';

const ROTULOS_TENDENCIA = {
  crescendo: '▲ crescendo',
  caindo: '▼ caindo',
  estavel: '■ estável',
  sem_base: 'sem dado',
};

function rotuloTendencia(tendencia) {
  return ROTULOS_TENDENCIA[tendencia] || 'sem dado';
}

export default function TabelaRanking({ setores, onSelecionar }) {
  return (
    <div style={{ overflowX: 'auto' }}>
      <table>
        <thead>
          <tr>
            <th>Setor</th>
            <th>CAPEX</th>
            <th>Intensidade</th>
            <th>Variação</th>
            <th>Situação</th>
          </tr>
        </thead>
        <tbody>
          {setores.map((item) => (
            <tr key={item.setor_id}>
              <td>
                <button
                  type="button"
                  onClick={() => onSelecionar?.(item)}
                  onKeyDown={(evento) => {
                    if (evento.key === 'Enter') {
                      evento.preventDefault();
                      onSelecionar?.(item);
                    }
                  }}
                >
                  {item.setor}
                </button>
              </td>
              <td>{dinheiro(item.capex)}</td>
              <td>{percentual(item.intensidade)}</td>
              <td>{percentual(item.variacao)}</td>
              <td>
                <span
                  className={`tendencia tendencia--${item.tendencia || 'sem-base'}`}
                >
                  {rotuloTendencia(item.tendencia)}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
