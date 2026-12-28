SET NAMES utf8mb4;
INSERT INTO area (id, nome) VALUES (1,'Computação'), (2,'Elétrica');
INSERT INTO setor (id, nome) VALUES (1,'Comunicação e Informática'), (2,'Telecomunicações'), (3,'Energia Elétrica');
INSERT INTO area_setor (area_id, setor_id) VALUES (1,1), (1,2), (2,3), (2,2);
