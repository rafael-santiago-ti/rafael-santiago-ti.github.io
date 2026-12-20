"""Dados fictícios da demonstração.

Empresa, clientes e notas são inventados. Qualquer semelhança com empresas
reais é coincidência.
"""

# (numero, serie, cliente, cidade, emissao, valor)
NOTAS = [
    (1021, 1, "Mercearia Vila Aurora", "Campinas/SP", "2026-11-03", 1840.50),
    (1022, 1, "Padaria Trigo Dourado", "Sorocaba/SP", "2026-11-04", 632.00),
    (1023, 1, "Farmácia Bem Viver", "Jundiaí/SP", "2026-11-05", 2275.90),
    (1024, 1, "Restaurante Sabor da Serra", "Atibaia/SP", "2026-11-10", 958.30),
    (1025, 1, "Loja Ponto Certo", "Itu/SP", "2026-11-05", 410.00),
    (1026, 1, "Mercado Três Irmãos", "Indaiatuba/SP", "2026-11-12", 3120.75),
    (1027, 1, "Papelaria Lápis de Cor", "Valinhos/SP", "2026-11-14", 287.40),
    (1028, 1, "Açougue Boi Manso", "Vinhedo/SP", "2026-11-18", 1499.00),
    (1029, 1, "Hortifrúti Folha Verde", "Americana/SP", "2026-11-24", 864.20),
    (1030, 1, "Pet Shop Amigo Fiel", "Limeira/SP", "2026-11-28", 1735.60),
    (1031, 1, "Bazar Estrela Azul", "Piracicaba/SP", "2026-12-01", 522.10),
    (1032, 1, "Empório Água Clara", "Hortolândia/SP", "2026-12-10", 2048.00),
    (1033, 1, "Oficina Roda Livre", "Sumaré/SP", "2026-12-15", 1310.00),
    (1034, 1, "Casa do Pão Caseiro", "Paulínia/SP", "2026-12-17", 740.80),
]

# Canhotos já lançados, para a lista não começar vazia (sem imagem).
# (enviado_em, nota_numero, data_recebimento, recebedor, status, observacao)
CANHOTOS_DEMO = [
    ("2026-11-07T09:12:00", 1021, "2026-11-06", "Carla Mendes", "conferido", None),
    ("2026-11-08T14:30:00", 1022, "2026-11-07", None, "pendente", None),
    ("2026-11-21T10:05:00", 9876, "2026-11-20", "Paulo Henrique", "divergente",
     "Número de nota que não é da empresa: canhoto devolvido ao motorista."),
]
