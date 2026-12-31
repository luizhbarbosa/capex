import {
  Bar,
  BarChart,
  CartesianGrid,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { dinheiro } from '../utils/formatar.js';

const COR_TEXTO = '#334155';
const ESTILO_TEXTO = { fill: COR_TEXTO, fontSize: 14 };

function formatarEixo(valor) {
  return dinheiro(valor).replace(',0 ', ' ');
}

export default function GraficoCapex({ setores }) {
  const dados = setores.map((item) => ({
    setor: item.setor,
    capexNumero: item.capex === null ? 0 : Number(item.capex),
    capexTexto: item.capex,
    capexLabel: dinheiro(item.capex),
  }));

  const altura = Math.max(220, dados.length * 64 + 60);

  return (
    <div style={{ width: '100%', height: altura, overflowX: 'auto' }}>
      <ResponsiveContainer width="100%" height="100%" minWidth={320}>
        <BarChart
          data={dados}
          layout="vertical"
          margin={{ top: 12, right: 112, left: 8, bottom: 12 }}
        >
          <CartesianGrid strokeDasharray="3 3" horizontal={false} />
          <XAxis
            type="number"
            tickFormatter={formatarEixo}
            tick={ESTILO_TEXTO}
          />
          <YAxis
            type="category"
            dataKey="setor"
            width={160}
            tick={ESTILO_TEXTO}
          />
          <Tooltip
            formatter={(_valor, _nome, props) => [
              dinheiro(props?.payload?.capexTexto ?? null),
              'CAPEX',
            ]}
          />
          <Bar dataKey="capexNumero" name="CAPEX" fill="#2563eb" radius={[0, 4, 4, 0]}>
            <LabelList
              dataKey="capexLabel"
              position="right"
              style={ESTILO_TEXTO}
            />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
