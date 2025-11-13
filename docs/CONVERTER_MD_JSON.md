# Conversor Markdown → JSON para Regionalismos

## Descrição

Script Python para converter dicionários de regionalismos brasileiros do formato Markdown para JSON estruturado, facilitando o processamento e análise no sistema de Information Retrieval.

## Localização

```
scripts/md_to_json.py
```

## Formato de Entrada (Markdown)

Os arquivos markdown devem seguir o padrão:

```markdown
**TERMO** - Definição do termo. "Exemplo de uso entre aspas"
**OUTRO TERMO** - Definição com várias partes
```

### Exemplo Real:

```markdown
**arretado** - Bom, legal, excelente, perfeito. "Esse carro tá arretado!"
**oxente** - Interjeição de espanto, surpresa ou admiração. "Oxente, que história é essa?"
```

## Formato de Saída (JSON)

```json
{
  "regiao": "nordestino",
  "versao": "1.0",
  "termos": [
    {
      "id": "001",
      "termo": "arretado",
      "definicao": "Bom, legal, excelente, perfeito",
      "categoria": "",
      "exemplos": ["Esse carro tá arretado!"],
      "tags": []
    }
  ]
}
```

### Campos:

- **id**: Identificador sequencial no formato "001", "002", etc.
- **termo**: Palavra ou expressão regional extraída do negrito
- **definicao**: Texto explicativo após o hífen
- **categoria**: Campo vazio para preenchimento manual posterior
- **exemplos**: Lista de exemplos extraídos de texto entre aspas
- **tags**: Lista vazia para preenchimento manual posterior

## Uso

### Sintaxe Básica:

```bash
python3 scripts/md_to_json.py -i <arquivo_entrada.md> -o <arquivo_saida.json> -r <regiao>
```

### Parâmetros:

- `-i, --input`: Caminho do arquivo Markdown de entrada (obrigatório)
- `-o, --output`: Caminho do arquivo JSON de saída (obrigatório)
- `-r, --regiao`: Nome da região: `nordeste`, `goiano` ou `nordestino` (obrigatório)
- `-v, --verbose`: Ativar modo detalhado (opcional)

### Exemplos de Uso:

```bash
# Converter dicionário nordestino
python3 scripts/md_to_json.py \
  -i data/nordestino.md \
  -o data/raw/nordestino.json \
  -r nordestino

# Converter dicionário goiano com modo verbose
python3 scripts/md_to_json.py \
  -i data/goiano.md \
  -o data/raw/goiano.json \
  -r goiano \
  -v
```

## Funcionalidades

### Parsing Robusto:
- Extração de termos usando regex para negrito: `\*\*([^*]+)\*\*`
- Extração de exemplos usando regex para aspas: `"([^"]+)"`
- Tratamento de variações de formatação
- Limpeza automática de definições

### Tratamento de Erros:
- Validação de existência de arquivos
- Logging detalhado de operações
- Mensagens de erro descritivas
- Criação automática de diretórios de saída

### Logging:
- Nível INFO: Informações gerais de processamento
- Nível DEBUG: Detalhes de cada termo extraído (com `-v`)
- Timestamps em todas as mensagens
- Estatísticas de conversão ao final

## Estrutura do Projeto

```
sotaque-information-retriever/
├── scripts/
│   └── md_to_json.py          # Script de conversão
├── data/
│   ├── nordestino.md          # Dicionário fonte Nordeste
│   ├── goiano.md              # Dicionário fonte Goiás
│   ├── raw/
│   │   ├── nordestino.json    # JSON gerado - Nordeste
│   │   └── goiano.json        # JSON gerado - Goiás
│   └── processed/             # Dados processados (futuro)
└── docs/
    └── CONVERTER_MD_JSON.md   # Esta documentação
```

## Saída do Script

O script exibe estatísticas após a conversão:

```
📊 Estatísticas:
   - Região: nordestino
   - Total de termos: 25
   - Arquivo de saída: data/raw/nordestino.json
```

## Próximos Passos

Após a conversão, os campos vazios podem ser preenchidos manualmente:

1. **categoria**: Classificar termos (ex: "interjeição", "verbo", "substantivo")
2. **tags**: Adicionar tags temáticas (ex: ["cumprimento", "informal"])

## Requisitos

- Python 3.8+
- Bibliotecas padrão: `re`, `json`, `logging`, `pathlib`, `argparse`

## Autoria

- **Script**: Wagner Victor Alves de Menezes
- **Projeto**: Sotaque Information Retriever - UFG
- **Disciplina**: Processamento Digital de Sinais e Imagens
