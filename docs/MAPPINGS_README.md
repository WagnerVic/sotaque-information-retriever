# Sistema de Mapeamento de Regionalismos

## Índice

1. [Visão Geral](#visão-geral)
2. [Estrutura do JSON](#estrutura-do-json)
3. [Como Usar os Scripts](#como-usar-os-scripts)
4. [Exemplos de Código](#exemplos-de-código)
5. [Como Adicionar Novos Mapeamentos](#como-adicionar-novos-mapeamentos)
6. [Níveis de Confiança](#níveis-de-confiança)
7. [Tipos de Mapeamento](#tipos-de-mapeamento)
8. [FAQ](#faq)

---

## Visão Geral

O Sistema de Mapeamento de Regionalismos é parte do projeto **Sotaque Information Retriever**, desenvolvido na UFG (Universidade Federal de Goiás). Este sistema estabelece correspondências entre expressões idiomáticas das regiões de Goiás e Nordeste do Brasil.

### Objetivos

- **Mapear** termos equivalentes entre o vocabulário goiano e nordestino
- **Facilitar** a tradução bidirecional de regionalismos
- **Documentar** o grau de confiança e justificativa de cada mapeamento
- **Suportar** pesquisas linguísticas sobre variação regional brasileira

### Estatísticas Atuais

- **Total de mapeamentos:** 42
- **Termos goianos mapeados:** 42
- **Cobertura:** 60% do dicionário goiano
- **Alta confiança:** 35 mapeamentos (83%)
- **Média confiança:** 7 mapeamentos (17%)

---

## Estrutura do JSON

O arquivo `data/raw/mappings.json` segue esta estrutura:

```json
{
  "metadata": {
    "versao": "1.0",
    "projeto": "Sotaque Information Retriever",
    "data_criacao": "2025-01-15",
    "autor": "Wagner Victor Alves de Menezes",
    "instituicao": "UFG - Universidade Federal de Goiás",
    "estatisticas": {
      "total_mapeamentos": 42,
      "termos_goianos_mapeados": 42,
      "cobertura_percentual": 60.0,
      "confianca_alta": 35,
      "confianca_media": 7
    }
  },
  "mapeamentos": [
    {
      "id": "001",
      "origem": {
        "regiao": "goiano",
        "id": "069",
        "termo": "UAI"
      },
      "destinos": [
        {
          "regiao": "nordestino",
          "id": "565",
          "termo": "OXENTE"
        }
      ],
      "metadata_mapeamento": {
        "tipo": "interjeição",
        "confianca": "alta",
        "justificativa": "interjeições de surpresa mais icônicas de cada região",
        "validado_por_humano": true,
        "data_validacao": "2025-01-15"
      }
    }
  ]
}
```

### Campos Obrigatórios

#### Nível do Mapeamento
- `id` (string): Identificador único do mapeamento
- `origem` (objeto): Termo de origem (goiano)
- `destinos` (array): Lista de termos equivalentes (nordestinos)
- `metadata_mapeamento` (objeto): Metadados do mapeamento

#### Origem/Destino
- `regiao` (string): "goiano" ou "nordestino"
- `id` (string): ID do termo no dicionário original
- `termo` (string): O termo em si (uppercase)

#### Metadata do Mapeamento
- `tipo` (string): Categoria gramatical/funcional
- `confianca` (string): "alta" ou "media"
- `justificativa` (string): Explicação do mapeamento
- `validado_por_humano` (boolean): Se foi validado manualmente
- `data_validacao` (string): Data da validação (YYYY-MM-DD)

---

## Como Usar os Scripts

### 1. Validar Mapeamentos

Valida a integridade do arquivo de mapeamentos:

```bash
python scripts/validate_mappings.py
```

**Saída esperada:**
```
======================================================================
VALIDAÇÃO DE INTEGRIDADE DOS MAPEAMENTOS
======================================================================

[✓] Verificando existência dos arquivos
[✓] Validando formato JSON
[✓] Validando schema dos mapeamentos
[✓] Validando IDs únicos
[✓] Validando referências aos dicionários
[✓] Validando campos obrigatórios
[✓] Validando encoding UTF-8
[✓] Validando estatísticas

======================================================================
✓ TODAS AS VALIDAÇÕES PASSARAM!
✓ 42 mapeamentos válidos
======================================================================
```

### 2. Buscar Mapeamentos (CLI)

Interface interativa para buscar mapeamentos:

```bash
# Buscar termo em ambas as direções
python scripts/search_mapping.py --termo "uai"

# Buscar apenas como termo goiano
python scripts/search_mapping.py --termo "massa" --direcao goiano

# Buscar e exportar resultado
python scripts/search_mapping.py --termo "oxente" --export resultado.txt

# Desabilitar fuzzy matching
python scripts/search_mapping.py --termo "test" --no-fuzzy

# Exportar em JSON
python scripts/search_mapping.py --termo "uai" --formato json --export resultado.json
```

**Exemplo de saída:**
```
============================================================
Busca: UAI
============================================================

Direção: goiano → nordestino
Termo de origem: UAI
→ Termo equivalente: OXENTE
ID: 565
Região: nordestino
Tipo: interjeição
Confiança: ALTA
Justificativa: interjeições de surpresa mais icônicas de cada região
============================================================
```

### 3. Usar Programaticamente (Python)

Importar e usar as funções em seus próprios scripts:

```python
from scripts.load_mappings import (
    find_nordestino_equivalent,
    find_goiano_equivalent,
    get_all_mappings,
    get_mappings_by_confidence
)

# Buscar equivalente nordestino
resultado = find_nordestino_equivalent("UAI")
print(f"{resultado['termo_origem']} → {resultado['termo']}")
# Saída: UAI → OXENTE

# Buscar equivalentes goianos (reverso)
resultados = find_goiano_equivalent("SOPA")
for r in resultados:
    print(f"{r['termo_origem']} ← {r['termo']}")
# Saída:
# SOPA ← BAÚ
# SOPA ← BUZÚ

# Obter todos os mapeamentos
todos = get_all_mappings()
print(f"Total: {len(todos)} mapeamentos")

# Filtrar por confiança
alta_confianca = get_mappings_by_confidence("alta")
print(f"Alta confiança: {len(alta_confianca)}")
```

---

## Exemplos de Código

### Exemplo 1: Verificar se um termo tem mapeamento

```python
from scripts.load_mappings import find_nordestino_equivalent

def tem_mapeamento(termo_goiano):
    """Verifica se um termo goiano possui mapeamento."""
    resultado = find_nordestino_equivalent(termo_goiano)
    return resultado is not None

# Uso
if tem_mapeamento("UAI"):
    print("UAI possui mapeamento!")
```

### Exemplo 2: Listar todos os mapeamentos de alta confiança

```python
from scripts.load_mappings import get_mappings_by_confidence

def listar_alta_confianca():
    """Lista todos os mapeamentos de alta confiança."""
    mappings = get_mappings_by_confidence("alta")

    for m in mappings:
        origem = m['origem']['termo']
        destino = m['destinos'][0]['termo']
        print(f"{origem:20} → {destino}")

listar_alta_confianca()
```

### Exemplo 3: Criar dicionário bidirecional

```python
from scripts.load_mappings import get_all_mappings

def criar_dicionario_bidirecional():
    """Cria dicionários para busca rápida em ambas direções."""
    mappings = get_all_mappings()

    goiano_para_nordestino = {}
    nordestino_para_goiano = {}

    for m in mappings:
        termo_goiano = m['origem']['termo']

        for destino in m['destinos']:
            termo_nordestino = destino['termo']

            # Goiano → Nordestino
            if termo_goiano not in goiano_para_nordestino:
                goiano_para_nordestino[termo_goiano] = []
            goiano_para_nordestino[termo_goiano].append(termo_nordestino)

            # Nordestino → Goiano
            if termo_nordestino not in nordestino_para_goiano:
                nordestino_para_goiano[termo_nordestino] = []
            nordestino_para_goiano[termo_nordestino].append(termo_goiano)

    return goiano_para_nordestino, nordestino_para_goiano

# Uso
g2n, n2g = criar_dicionario_bidirecional()
print(g2n["UAI"])  # ['OXENTE']
print(n2g["SOPA"])  # ['BAÚ', 'BUZÚ']
```

### Exemplo 4: Estatísticas por tipo

```python
from scripts.load_mappings import get_loader
from collections import Counter

def estatisticas_por_tipo():
    """Gera estatísticas agrupadas por tipo de mapeamento."""
    loader = get_loader()
    mappings = loader.get_all_mappings()

    tipos = [m['metadata_mapeamento']['tipo'] for m in mappings]
    contagem = Counter(tipos)

    print("Distribuição por tipo:")
    for tipo, qtd in contagem.most_common():
        print(f"  {tipo:25} {qtd:3} ({qtd/len(mappings)*100:.1f}%)")

estatisticas_por_tipo()
```

---

## Como Adicionar Novos Mapeamentos

### Passo 1: Identificar o Mapeamento

1. Consulte os dicionários `goiano.json` e `nordestino.json`
2. Identifique termos com significados equivalentes
3. Verifique os IDs dos termos nos arquivos originais

### Passo 2: Determinar Metadados

**Tipo:** Classifique o mapeamento
- Exemplos: `verbo`, `substantivo`, `adjetivo`, `interjeição`, `expressão`

**Confiança:** Avalie o grau de equivalência
- `alta`: Equivalência clara e direta
- `media`: Equivalência aproximada ou contextual

**Justificativa:** Explique por que os termos são equivalentes
- Seja conciso e claro
- Foque no significado semântico

### Passo 3: Adicionar ao JSON

Adicione o novo mapeamento ao array `mapeamentos` em `mappings.json`:

```json
{
  "id": "043",
  "origem": {
    "regiao": "goiano",
    "id": "XXX",
    "termo": "NOVO_TERMO_GOIANO"
  },
  "destinos": [
    {
      "regiao": "nordestino",
      "id": "YYY",
      "termo": "NOVO_TERMO_NORDESTINO"
    }
  ],
  "metadata_mapeamento": {
    "tipo": "substantivo",
    "confianca": "alta",
    "justificativa": "ambos significam...",
    "validado_por_humano": true,
    "data_validacao": "2025-01-15"
  }
}
```

### Passo 4: Atualizar Estatísticas

Atualize os campos em `metadata.estatisticas`:
- `total_mapeamentos`: incrementar em 1
- `confianca_alta` ou `confianca_media`: incrementar conforme o caso
- `termos_goianos_mapeados`: incrementar se for um novo termo de origem
- `cobertura_percentual`: recalcular (termos_mapeados / total_termos_goianos * 100)

### Passo 5: Validar

Execute o validador para garantir integridade:

```bash
python scripts/validate_mappings.py
```

Se todas as validações passarem, o mapeamento está correto!

---

## Níveis de Confiança

### Alta Confiança

**Critérios:**
- Significados praticamente idênticos
- Uso em contextos similares
- Reconhecimento claro por falantes nativos

**Exemplos:**
- `UAI` → `OXENTE` (interjeições de surpresa icônicas)
- `LASCADO` → `LASCADO` (termo idêntico)
- `PEIA` → `PEIA` (mesmo significado: surra)

### Média Confiança

**Critérios:**
- Significados semelhantes mas não idênticos
- Uso em contextos parcialmente sobrepostos
- Nuances semânticas diferentes

**Exemplos:**
- `BÃO DEMAIS DA CONTA` → `ARRETADO` (ambos positivos, intensidades diferentes)
- `NÓÓÓ` → `OXENTE` (ambas surpresa, mas tonalidades distintas)
- `SÔ` → `VEIO` (vocativos informais, mas conotações diferentes)

### Quando NÃO criar um mapeamento

- Termos com significados muito distantes
- Contextos de uso completamente diferentes
- Casos onde o mapeamento seria forçado ou artificial

---

## Tipos de Mapeamento

### Categorias Gramaticais Básicas

- **verbo**: ações (ex: `AZUCRINAR` → `APOQUENTAR`)
- **substantivo**: objetos/pessoas (ex: `BAÚ` → `SOPA`)
- **adjetivo**: qualidades (ex: `LASCADO` → `LASCADO`)
- **interjeição**: exclamações (ex: `UAI` → `OXENTE`)

### Categorias Funcionais

- **adjetivo_positivo**: qualificação positiva (ex: `MASSA` → `ARRETADO`)
- **adjetivo_negativo**: qualificação negativa (ex: `PAIA` → `PAIA`)
- **expressão**: locuções (ex: `DAR RATA` → `RATA`)
- **expressão_temporal**: tempo (ex: `QUANDO É FÉ` → `SUPETÃO`)
- **expressão_intensidade**: intensificadores (ex: `DEMAIS DA CONTA` → `PRA DANAR`)
- **expressão_coloquial**: vocativos informais (ex: `SÔ` → `VEIO`)

### Adicionando Novos Tipos

Se encontrar um caso que não se encaixa nos tipos existentes:

1. Verifique se realmente é um novo tipo ou se pode ser categorizado
2. Use nomenclatura descritiva e consistente
3. Documente o novo tipo neste README
4. Use underscore para tipos compostos (ex: `adjetivo_positivo`)

---

## FAQ

### 1. Por que alguns termos goianos mapeiam para o mesmo termo nordestino?

É comum que diferentes regionalismos tenham equivalentes compartilhados. Por exemplo, tanto `BAÚ` quanto `BUZÚ` (ambos significam "ônibus" em goiano) mapeiam para `SOPA` no nordestino.

### 2. Como funciona a busca reversa?

A busca reversa (nordestino → goiano) pode retornar múltiplos resultados, pois vários termos goianos podem mapear para o mesmo termo nordestino. Use a função `find_goiano_equivalent()` que retorna uma lista.

### 3. O que é fuzzy matching?

Fuzzy matching é a capacidade de encontrar termos similares mesmo quando há pequenas diferenças na digitação. Por exemplo, buscar "uay" pode sugerir "UAI". Útil para typos e variações ortográficas.

### 4. Posso ter múltiplos destinos para um único termo de origem?

Sim! O campo `destinos` é um array justamente para suportar múltiplos equivalentes. Veja o exemplo do termo `VAZAR` que mapeia tanto para `ARRIBAR` quanto para `AZULAR`.

### 5. Como contribuir com novos mapeamentos?

1. Fork o repositório
2. Adicione os mapeamentos seguindo este guia
3. Execute as validações
4. Faça um Pull Request com justificativa clara

### 6. Os mapeamentos são bidirecionais?

Tecnicamente sim, através da busca reversa. Porém, conceitualmente os mapeamentos são direcionados (Goiano → Nordestino), e a busca reversa é implementada através de índices.

### 7. Por que a cobertura é 60%?

A cobertura indica a porcentagem do dicionário goiano que possui mapeamentos. Com 70 termos goianos e 42 mapeados, temos 60% de cobertura. O objetivo é expandir gradualmente.

### 8. Posso usar este sistema em produção?

Este é um projeto acadêmico em desenvolvimento (MVP de 6 semanas). Use para pesquisa, educação e prototipagem. Para produção, valide os mapeamentos com especialistas linguísticos.

### 9. Como citar este projeto?

```
Menezes, W. V. A. (2025). Sotaque Information Retriever: Sistema de Mapeamento
de Regionalismos Goianos e Nordestinos. Universidade Federal de Goiás (UFG).
```

### 10. Onde reportar bugs ou sugerir melhorias?

Abra uma issue no repositório do GitHub ou entre em contato com o autor através da UFG.

---

## Próximos Passos

### Roadmap

- [ ] Expandir cobertura para 80% do dicionário goiano
- [ ] Adicionar mapeamentos nordestino → goiano diretos
- [ ] Implementar API REST para consultas
- [ ] Criar interface web interativa
- [ ] Adicionar exemplos de uso em frases
- [ ] Integrar com modelos de NLP para detecção automática

### Como Contribuir

Contribuições são bem-vindas! Veja o arquivo `CONTRIBUTING.md` para diretrizes.

---

## Licença

Este projeto faz parte de uma pesquisa acadêmica da UFG e está disponível para fins educacionais e de pesquisa.

---

## Contato

**Autor:** Wagner Victor Alves de Menezes
**Instituição:** Universidade Federal de Goiás (UFG)
**Projeto:** Sotaque Information Retriever
**Versão:** 1.0
**Data:** Janeiro 2025
