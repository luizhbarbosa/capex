import Painel from './telas/Painel.jsx';

export const API_URL = import.meta.env.VITE_API_URL || '';

export default function App() {
  return (
    <main>
      <h1>Monitoramento de CAPEX</h1>
      <Painel />
    </main>
  );
}
