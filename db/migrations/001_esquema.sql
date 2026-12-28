CREATE TABLE area (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(80) NOT NULL UNIQUE,
  ativa BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE TABLE setor (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(150) NOT NULL UNIQUE
);
CREATE TABLE area_setor (
  area_id INT NOT NULL,
  setor_id INT NOT NULL,
  PRIMARY KEY (area_id, setor_id),
  FOREIGN KEY (area_id) REFERENCES area(id),
  FOREIGN KEY (setor_id) REFERENCES setor(id)
);
CREATE TABLE empresa (
  cnpj CHAR(18) PRIMARY KEY,
  nome VARCHAR(200) NOT NULL,
  uf_sede CHAR(2),
  setor_id INT NOT NULL,
  FOREIGN KEY (setor_id) REFERENCES setor(id)
);
CREATE TABLE dado_anual (
  cnpj CHAR(18) NOT NULL,
  ano SMALLINT NOT NULL,
  capex DECIMAL(20,2),
  receita DECIMAL(20,2),
  demonstracao ENUM('consolidada','individual') NOT NULL,
  versao INT NOT NULL,
  situacao ENUM('ok','conferir') NOT NULL DEFAULT 'ok',
  fonte VARCHAR(300) NOT NULL,
  data_coleta DATETIME NOT NULL,
  PRIMARY KEY (cnpj, ano),
  FOREIGN KEY (cnpj) REFERENCES empresa(cnpj)
);
CREATE TABLE local_investimento (
  cnpj CHAR(18) NOT NULL,
  ano SMALLINT NOT NULL,
  uf CHAR(2) NOT NULL,
  valor DECIMAL(20,2),
  fonte VARCHAR(300) NOT NULL,
  conferido_por VARCHAR(80),
  PRIMARY KEY (cnpj, ano, uf),
  FOREIGN KEY (cnpj) REFERENCES empresa(cnpj)
);
CREATE TABLE indice_ipca (
  ano SMALLINT PRIMARY KEY,
  variacao_percentual DECIMAL(8,4) NOT NULL
);
CREATE TABLE execucao_coleta (
  id INT AUTO_INCREMENT PRIMARY KEY,
  inicio DATETIME NOT NULL,
  fim DATETIME,
  status ENUM('rodando','sucesso','falha') NOT NULL,
  ano_referencia SMALLINT,
  empresas_ok INT DEFAULT 0,
  empresas_com_falha INT DEFAULT 0,
  mensagem TEXT
);
