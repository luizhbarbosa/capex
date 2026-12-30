import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { dinheiro } from '../utils/formatar.js';

export default function GraficoCapex({ setores }) {
  const dados = setores.map((item) => ({
    setor: item.setor,
    capexNumero: item.capex === null ? 0 : Number(item.capex),
    capexTexto: item.capex,
  }));

  return (
    <div style={{ width: '100%', height: 280 }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={dados}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="setor" />
          <YAxis />
          <Tooltip
            formatter={(_valor, _nome, props) => [
              dinheiro(props?.payload?.capexTexto ?? null),
              'CAPEX',
            ]}
          />
          <Bar dataKey="capexNumero" name="CAPEX" fill="#2563eb" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
