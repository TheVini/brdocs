"""Listas de nomes e sobrenomes usadas por :mod:`pybrdocs.nome` (interno).

Fonte: IBGE, Censo Demográfico 2022, "Nomes no Brasil" (divulgado em
2025-11-04). Ranking nacional, consultado em 2026-12-16 na API pública do IBGE:
https://servicodados.ibge.gov.br/api/v3/nomes/2022/localidade/0/ranking/nome?sexo=F
(``sexo=M`` para os masculinos) e
https://servicodados.ibge.gov.br/api/v3/nomes/2022/localidade/0/ranking/sobrenome
Metodologia: https://censo2022.ibge.gov.br/nomes/nota_tecnica/notatecnica.pdf

Só estão aqui nomes, sem frequências, contagens nem qualquer dado de pessoa:
o menos comum de cada lista é usado por mais de 60 mil pessoas (Luciane,
81.706; Damião, 67.302; Vidal, 121.861). São dados agregados que não
identificam ninguém (LGPD).

O que **não** veio do IBGE (decisão editorial, ver ADR 0018):

- Acentos: o IBGE agrupa os nomes sem acento nem cedilha ("joao"). Os acentos
  foram postos de memória, na grafia mais comum (João, Antônio, Conceição).
- Sobrenomes: o IBGE conta como sobrenome tudo o que vem depois do primeiro
  nome. Por isso tiramos do ranking os que também estão entre os 210 primeiros
  nomes de cada sexo (Maria, José, Aparecida...), os sufixos Júnior, Filho,
  Neto e Sobrinho e cinco grafias que parecem erro de digitação (Perreira,
  Texeira, Fereira, Viera, Santoa), além de "Santo" (pedaço de "do Espírito
  Santo"). As listas seguem a ordem do ranking.
- As partículas ("da", "dos"...) não entram no ranking do IBGE (a nota
  técnica as exclui); a tabela ``PARTICLES`` foi escrita de memória.

Mudar estas listas muda os nomes gerados com semente, o que é mudança
incompatível (``VERSIONAMENTO.md``).
"""

# Listas compactas, várias por linha, para caberem numa tela.
# fmt: off
# Os 200 primeiros nomes femininos mais frequentes, em ordem de frequência.
FEMALE_FIRST_NAMES: tuple[str, ...] = (
    "Maria", "Ana", "Francisca", "Júlia", "Antônia", "Juliana", "Adriana",
    "Fernanda", "Márcia", "Patrícia", "Amanda", "Alice", "Letícia", "Aline",
    "Laura", "Bruna", "Mariana", "Jéssica", "Sandra", "Beatriz", "Vitória",
    "Camila", "Larissa", "Gabriela", "Luciana", "Vanessa", "Helena", "Luana",
    "Isabela", "Vera", "Cláudia", "Renata", "Sônia", "Simone", "Eliane",
    "Débora", "Rafaela", "Rita", "Cristiane", "Sara", "Carla", "Rosângela",
    "Natália", "Luiza", "Jaqueline", "Sofia", "Daniela", "Raquel", "Andreia",
    "Lara", "Bianca", "Fabiana", "Josefa", "Lívia", "Ângela", "Marlene",
    "Lorena", "Rosa", "Lúcia", "Aparecida", "Elaine", "Raimunda", "Joana",
    "Alessandra", "Terezinha", "Yasmin", "Flávia", "Daniele", "Thaís",
    "Priscila", "Marina", "Regina", "Viviane", "Luzia", "Isabel", "Paula",
    "Silvana", "Sophia", "Isadora", "Sueli", "Daiane", "Érica", "Milena",
    "Caroline", "Tatiane", "Janaína", "Andressa", "Valentina", "Mônica",
    "Marta", "Michele", "Sabrina", "Solange", "Geovana", "Edna", "Marli",
    "Bárbara", "Eduarda", "Sílvia", "Manuela", "Rosana", "Ester", "Carolina",
    "Valéria", "Eliana", "Cecília", "Heloísa", "Nicole", "Laís", "Anna",
    "Cristina", "Célia", "Tereza", "Rebeca", "Andrea", "Kátia", "Tânia",
    "Denise", "Elisângela", "Roseli", "Marilene", "Yasmim", "Brenda", "Gisele",
    "Fátima", "Eva", "Marcela", "Roberta", "Emily", "Pâmela", "Raíssa",
    "Luciene", "Giovana", "Josiane", "Ingrid", "Tatiana", "Gabriele", "Clara",
    "Isabella", "Talita", "Emilly", "Vânia", "Vilma", "Melissa", "Alana",
    "Eloá", "Taís", "Karina", "Tamires", "Kelly", "Cíntia", "Mirian",
    "Angélica", "Ivone", "Verônica", "Samara", "Elza", "Rosilene", "Elisa",
    "Irene", "Franciele", "Lilian", "Eloísa", "Tainá", "Luísa", "Isabele",
    "Sarah", "Neuza", "Joice", "Cícera", "Ágatha", "Lavínia", "Mayara",
    "Janete", "Neide", "Elizabete", "Selma", "Cleide", "Leila", "Neusa",
    "Ísis", "Sebastiana", "Benedita", "Regiane", "Alexandra", "Joelma", "Iara",
    "Marília", "Margarida", "Giovanna", "Nathália", "Marinalva", "Marisa",
    "Alícia", "Maiara", "Erika", "Mariane", "Clarice", "Paloma", "Luciane",
)

# Os 200 primeiros nomes masculinos mais frequentes, em ordem de frequência.
MALE_FIRST_NAMES: tuple[str, ...] = (
    "José", "João", "Antônio", "Francisco", "Pedro", "Carlos", "Lucas", "Luiz",
    "Paulo", "Gabriel", "Marcos", "Davi", "Rafael", "Luís", "Daniel", "Miguel",
    "Gustavo", "Felipe", "Guilherme", "Eduardo", "Matheus", "Bruno", "Marcelo",
    "Arthur", "Leonardo", "Rodrigo", "André", "Samuel", "Fernando", "Fábio",
    "Raimundo", "Vitor", "Manoel", "Mateus", "Leandro", "Thiago", "Anderson",
    "Márcio", "Ricardo", "Alexandre", "Jorge", "Diego", "Enzo", "Edson",
    "Vinícius", "Roberto", "Victor", "Tiago", "Sérgio", "Sebastião", "Júlio",
    "Cláudio", "Nicolas", "Luciano", "Adriano", "Henrique", "Heitor", "Alex",
    "Renato", "Caio", "Igor", "Geraldo", "Rogério", "Douglas", "Flávio",
    "Luan", "Ronaldo", "Joaquim", "Danilo", "David", "Bernardo", "Mário",
    "Robson", "Jeferson", "Cícero", "Maurício", "Wesley", "Alan", "Reginaldo",
    "Murilo", "Artur", "Marco", "Renan", "Elias", "Gilberto", "Cristiano",
    "Emerson", "Manuel", "Jean", "Fabrício", "Diogo", "Wilson", "Nelson",
    "Willian", "Jonas", "Ruan", "Kauan", "Valdir", "Benedito", "Pablo",
    "Breno", "Emanuel", "Everton", "Lorenzo", "Gilmar", "Mauro", "Alessandro",
    "Fabiano", "Moisés", "Yuri", "Erick", "Pietro", "Adilson", "Ítalo",
    "Gilson", "Otávio", "Joel", "Jair", "Severino", "Wagner", "Vicente",
    "Theo", "Ivan", "Sílvio", "Alisson", "Maicon", "Hélio", "Cleiton",
    "Reinaldo", "Hugo", "Kauã", "Sandro", "Celso", "Edilson", "Augusto",
    "Josué", "Juliano", "Vagner", "Gael", "César", "Osvaldo", "Evandro",
    "Ademir", "Milton", "Vanderlei", "Israel", "Domingos", "Valmir", "Edvaldo",
    "Valter", "Ryan", "Rian", "Ailton", "Adão", "Wellington", "William",
    "Ângelo", "Cleber", "Cauã", "Alberto", "Nilton", "Nilson", "Rubens",
    "Edmilson", "Levi", "Júnior", "Cristian", "Isaac", "Osmar", "Isaque",
    "Ezequiel", "Jefferson", "Antony", "Ismael", "Jonathan", "Orlando", "Iago",
    "Kaique", "Michel", "Ícaro", "Isaías", "Gerson", "Aparecido", "Marlon",
    "Wanderson", "Kaio", "Alexandro", "Jackson", "Natan", "Bryan", "Edivaldo",
    "Jairo", "Jailson", "Charles", "Natanael", "Álvaro", "Denilson", "Eder",
    "Juan", "Damião",
)

# Os 200 primeiros sobrenomes mais frequentes, depois dos filtros acima.
SURNAMES: tuple[str, ...] = (
    "Silva", "Santos", "Oliveira", "Souza", "Pereira", "Ferreira", "Lima",
    "Alves", "Rodrigues", "Costa", "Sousa", "Gomes", "Nascimento", "Araújo",
    "Ribeiro", "Almeida", "Jesus", "Barbosa", "Soares", "Carvalho", "Martins",
    "Lopes", "Vieira", "Rocha", "Dias", "Gonçalves", "Fernandes", "Santana",
    "Andrade", "Batista", "Nunes", "Freitas", "Conceição", "Melo", "Moreira",
    "Cardoso", "Reis", "Cruz", "Ramos", "Mendes", "Marques", "Machado",
    "Brito", "Moraes", "Moura", "Teixeira", "Barros", "Castro", "Borges",
    "Campos", "Miranda", "Bezerra", "Monteiro", "Pinheiro", "Cunha", "Pinto",
    "Leite", "Matos", "Farias", "Neves", "Correia", "Duarte", "Viana",
    "Silveira", "Nogueira", "Morais", "Medeiros", "Tavares", "Coelho",
    "Azevedo", "Fonseca", "Garcia", "Guimarães", "Pires", "Corrêa", "Macedo",
    "França", "Amaral", "Xavier", "Assis", "Mota", "Carmo", "Siqueira",
    "Menezes", "Queiroz", "Aguiar", "Sales", "Braga", "Amorim", "Cavalcante",
    "Cordeiro", "Dantas", "Abreu", "Carneiro", "Paiva", "Magalhães", "Anjos",
    "Maciel", "Maia", "Félix", "Camargo", "Faria", "Chaves", "Barreto", "Luz",
    "Leal", "Sá", "Mendonça", "Sampaio", "Torres", "Cabral", "Vasconcelos",
    "Bispo", "Chagas", "Sena", "Antunes", "Marinho", "Lemos", "Guedes",
    "Feitosa", "Freire", "Cândido", "Bastos", "Bueno", "Prado", "Santiago",
    "Albuquerque", "Figueiredo", "Trindade", "Brandão", "Arruda", "Diniz",
    "Pacheco", "Franco", "Passos", "Lira", "Dutra", "Caetano", "Paixão",
    "Alencar", "Gonsalves", "Mesquita", "Lourenço", "Coutinho", "Matias",
    "Lacerda", "Aquino", "Muniz", "Evangelista", "Pontes", "Bento", "Paz",
    "Gama", "Rezende", "Mello", "Teles", "Mariano", "Simões", "Peixoto",
    "Pimentel", "Domingues", "Fagundes", "Galvão", "Vaz", "Pessoa", "Ferraz",
    "Vargas", "Furtado", "Paulino", "Inácio", "Resende", "Porto", "Couto",
    "Lisboa", "Assunção", "Cerqueira", "Alcântara", "Saraiva", "Rosário",
    "Peres", "Damasceno", "Vale", "Barroso", "Teodoro", "Leão", "Pedroso",
    "Gonzaga", "Góes", "Lins", "Graças", "Padilha", "Flores", "Braz",
    "Custódio", "Rabelo", "Firmino", "Galdino", "Veloso", "Novaes", "Vidal",
)
# fmt: on

# Partícula de costume para alguns sobrenomes (de memória, não do IBGE): são os
# que quase sempre aparecem com ela ("dos Santos", "das Graças"). Os outros
# entram sem partícula.
PARTICLES: dict[str, str] = {
    "Silva": "da",
    "Santos": "dos",
    "Costa": "da",
    "Nascimento": "do",
    "Jesus": "de",
    "Conceição": "da",
    "Cruz": "da",
    "Reis": "dos",
    "Neves": "das",
    "Assis": "de",
    "Carmo": "do",
    "Anjos": "dos",
    "Luz": "da",
    "Chagas": "das",
    "Paixão": "da",
    "Paz": "da",
    "Trindade": "da",
    "Assunção": "da",
    "Rosário": "do",
    "Graças": "das",
}
