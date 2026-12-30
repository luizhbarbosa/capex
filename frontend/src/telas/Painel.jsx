import { useCallback, useEffect, useState } from 'react';
import SeletorArea from '../componentes/SeletorArea.jsx';
import TabelaRanking from '../componentes/TabelaRanking.jsx';
import { getAreas, getRanking } from '../servicos/api';

export default function Painel() {
  const [areas, setAreas] = useState([]);
  const [areaId, setAreaId] = useState(null);
  const [setores, setSetores] = useState([]);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState(null);
  const [tentativa, setTentativa] = useState(0);

  const carregarAreas = useCallback(() => {
    setCarregando(true);
    setErro(null);
    return getAreas()
      .then((lista) => {
        setAreas(lista);
        if (lista.length > 0) {
          setAreaId((atual) => atual ?? lista[0].id);
        } else {
          setSetores([]);
          setCarregando(false);
        }
      })
      .catch((falha) => {
        setErro(falha?.message || 'Erro ao carregar áreas.');
        setCarregando(false);
      });
  }, []);

  useEffect(() => {
    carregarAreas();
  }, [carregarAreas]);

  useEffect(() => {
    if (areaId === null) {
      return;
    }

    let cancelado = false;
    setCarregando(true);
    setErro(null);

    getRanking(areaId)
      .then((dados) => {
        if (!cancelado) {
          setSetores(dados.setores || []);
          setCarregando(false);
        }
      })
      .catch((falha) => {
        if (!cancelado) {
          setErro(falha?.message || 'Erro ao carregar ranking.');
          setCarregando(false);
        }
      });

    return () => {
      cancelado = true;
    };
  }, [areaId, tentativa]);

  function tentarDeNovo() {
    if (areaId === null) {
      carregarAreas();
    } else {
      setTentativa((valor) => valor + 1);
    }
  }

  return (
    <section>
      {areas.length > 0 && (
        <SeletorArea
          areas={areas}
          valor={areaId}
          onChange={(novoId) => setAreaId(novoId)}
        />
      )}

      {carregando && <p>Carregando…</p>}

      {!carregando && erro && (
        <div role="alert">
          <p>{erro}</p>
          <button type="button" onClick={tentarDeNovo}>
            tentar de novo
          </button>
        </div>
      )}

      {!carregando && !erro && setores.length === 0 && (
        <p>Sem dados disponíveis para esta área.</p>
      )}

      {!carregando && !erro && setores.length > 0 && (
        <TabelaRanking setores={setores} />
      )}
    </section>
  );
}
