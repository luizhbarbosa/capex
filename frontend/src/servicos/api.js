const BASE_URL = (import.meta.env.VITE_API_URL || '').replace(/\/+$/, '');

async function buscarJson(caminho) {
  const res = await fetch(`${BASE_URL}${caminho}`);
  if (!res.ok) {
    throw new Error(`Erro na API (${res.status}) ao buscar ${caminho}`);
  }
  return res.json();
}

export function getStatus() {
  return buscarJson('/api/status');
}

export function getAreas() {
  return buscarJson('/api/areas');
}

export function getRanking(areaId) {
  return buscarJson(`/api/areas/${areaId}/ranking`);
}

export function getEmpresas(setorId) {
  return buscarJson(`/api/setores/${setorId}/empresas`);
}
