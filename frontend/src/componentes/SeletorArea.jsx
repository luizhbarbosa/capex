export default function SeletorArea({ areas, valor, onChange }) {
  return (
    <div className="seletor-area">
      <span className="seletor-area__rotulo" id="rotulo-area">
        Área
      </span>
      <div
        className="seletor-area__opcoes"
        role="group"
        aria-labelledby="rotulo-area"
      >
        {areas.map((area) => (
          <button
            className="seletor-area__botao"
            key={area.id}
            type="button"
            aria-pressed={valor === area.id}
            onClick={() => onChange(area.id)}
          >
            {area.nome}
          </button>
        ))}
      </div>
    </div>
  );
}
