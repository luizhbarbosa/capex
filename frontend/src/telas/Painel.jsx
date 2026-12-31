import { useCallback, useEffect, useState } from 'react';
import Avisos from '../componentes/Avisos.jsx';
import Cabecalho from '../componentes/Cabecalho.jsx';
import GraficoCapex from '../componentes/GraficoCapex.jsx';
import ResumoArea from '../componentes/ResumoArea.jsx';
import SeletorArea from '../componentes/SeletorArea.jsx';
import TabelaEmpresas from '../componentes/TabelaEmpresas.jsx';
import TabelaRanking from '../componentes/TabelaRanking.jsx';
import { getAreas, getEmpresas, getRanking, getStatus } from '../servicos/api';

export default function Painel() {
  const [status, setStatus] = useState(null);
  const [areas, setAreas] = useState([]);
  const [areaId, setAreaId] = useState(null);
  const [setores, setSetores] = useState([]);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState(null);
  const [tentativa, setTentativa] = useState(0);

  const [setorSelecionado, setSetorSelecionado] = useState(null);
  const [empresas, setEmpresas] = useState([]);
  const [carregandoEmpresas, setCarregandoEmpresas] = useState(false);
  const [erroEmpresas, setErroEmpresas] = useState(null);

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
    Promise.resolve(getStatus())
      .then((dados) => {
        if (dados) {
          setStatus(dados);
        }
      })
      .catch(() => {
        setStatus(null);
      });
  }, [carregarAreas]);

  useEffect(() => {
    if (areaId === null) {
      return;
    }

    let cancelado = false;
    setCarregando(true);
    setErro(null);
    setSetorSelecionado(null);
    setEmpresas([]);
    setErroEmpresas(null);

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

  function selecionarSetor(setor) {
    setSetorSelecionado(setor);
    setEmpresas([]);
    setErroEmpresas(null);
    setCarregandoEmpresas(true);

    getEmpresas(setor.setor_id)
      .then((lista) => {
        setEmpresas(lista || []);
        setCarregandoEmpresas(false);
      })
      .catch((falha) => {
        setErroEmpresas(falha?.message || 'Erro ao carregar empresas.');
        setCarregandoEmpresas(false);
      });
  }

  function tentarDeNovo() {
    if (areaId === null) {
      carregarAreas();
    } else {
      setTentativa((valor) => valor + 1);
    }
  }

  return (
    <section>
      <Cabecalho status={status} />
      <Avisos />

      {areas.length > 0 && (
        <SeletorArea
          areas={areas}
          valor={areaId}
          onChange={(novoId) => setAreaId(novoId)}
        />
      )}

      <aside
        className="aviso-dupla-contagem"
        aria-label="Aviso sobre versão preliminar"
      >
        <p>
          Versão preliminar: os totais podem contar o mesmo investimento na
          holding e na controlada (ex.: Claro, em Telecomunicações).
        </p>
      </aside>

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
        <>
          <ResumoArea setores={setores} />
          <TabelaRanking setores={setores} onSelecionar={selecionarSetor} />
          <GraficoCapex setores={setores} />
        </>
      )}

      {setorSelecionado && (
        <section>
          <h2>Empresas: {setorSelecionado.setor}</h2>
          {carregandoEmpresas && <p>Carregando empresas…</p>}
          {!carregandoEmpresas && erroEmpresas && (
            <p role="alert">{erroEmpresas}</p>
          )}
          {!carregandoEmpresas && !erroEmpresas && empresas.length === 0 && (
            <p>Sem empresas cadastradas para este setor.</p>
          )}
          {!carregandoEmpresas && !erroEmpresas && empresas.length > 0 && (
            <TabelaEmpresas empresas={empresas} />
          )}
        </section>
      )}
    </section>
  );
}
