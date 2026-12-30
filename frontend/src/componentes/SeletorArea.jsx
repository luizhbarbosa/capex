export default function SeletorArea({ areas, valor, onChange }) {
  return (
    <div>
      <label htmlFor="seletor-area">Área</label>{' '}
      <select
        id="seletor-area"
        value={valor ?? ''}
        onChange={(evento) => onChange(Number(evento.target.value))}
      >
        {areas.map((area) => (
          <option key={area.id} value={area.id}>
            {area.nome}
          </option>
        ))}
      </select>
    </div>
  );
}
