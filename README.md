# 🗣️ Sotaque Information Retriever

> Sistema de Information Retrieval que converte áudio com regionalismos brasileiros para texto contextualizado, facilitando a comunicação entre diferentes regiões do Brasil.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Status: Em Desenvolvimento](https://img.shields.io/badge/status-em%20desenvolvimento-orange.svg)]()

---

## 📖 Sobre o Projeto

O **Sotaque Information Retriever** é um sistema que transforma áudio contendo gírias e expressões regionais de uma região brasileira em texto contextualizado e adaptado para outra região. O objetivo é reduzir barreiras linguísticas causadas por regionalismos, promovendo melhor compreensão e integração entre brasileiros de diferentes localidades.

### 🎯 Problema

Apesar de falarmos o mesmo idioma, brasileiros de diferentes regiões frequentemente enfrentam dificuldades de compreensão devido a:
- Gírias e expressões regionais específicas
- Contextos culturais distintos
- Variações semânticas de termos comuns

### 💡 Solução

Um pipeline inteligente que:
1. **Transcreve** áudio regionalizado para texto (ASR)
2. **Identifica** expressões e gírias regionais
3. **Mapeia** para equivalentes contextuais da região-alvo
4. **Apresenta** texto adaptado com glossário explicativo

---

## 🚀 MVP - Escopo Inicial

### Funcionalidades
- ✅ Conversão de áudio → texto contextualizado
- ✅ Suporte inicial: **Nordeste ↔ Sudeste**
- ✅ Base de 50-100 expressões regionais mapeadas
- ✅ Glossário explicativo interativo
- ✅ Interface web para demonstração

---


## 🌍 Impacto Social

Este projeto busca contribuir para:
- **Integração de migrantes internos:** Facilitar adaptação de brasileiros que se mudam entre regiões
- **Acessibilidade cultural:** Democratizar o entendimento de expressões regionais
- **Redução de preconceito linguístico:** Valorizar a diversidade linguística brasileira
- **Inclusão digital:** Tornar conteúdos regionalizados mais acessíveis

---

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 👥 Autores

- **Wagner Victor Alves de Menezes** - *Desenvolvimento e Pesquisa* - [GitHub](https://github.com/seu-usuario)

---

## 📚 Contexto Acadêmico

- **Instituição:** Universidade Federal de Goiás (UFG)
- **Disciplina:** Processamento Digital de Sinais e Imagens

</p>

---

## 🧰 Uso do script `scripts/md_to_json.py`

Esta seção descreve para que serve o script `scripts/md_to_json.py` e como executá‑lo.

- **O que faz:** converte um arquivo Markdown contendo um dicionário de regionalismos (termos em negrito `**TERMO**`, definição e exemplos entre aspas) para um arquivo JSON estruturado.
- **Formato esperado (por linha no MD):** `**TERMO** - Definição. "Exemplo de uso"` — linhas que não contêm `**TERMO**` serão ignoradas.

### Requisitos

- Python 3.8+ (executar `python --version` para verificar).

### Argumentos

- `--input` / `-i`: caminho do arquivo Markdown de entrada (obrigatório)
- `--output` / `-o`: caminho do arquivo JSON de saída (obrigatório)
- `--regiao` / `-r`: nome da região (obrigatório). Valores aceitos: `nordeste`, `goiano`, `nordestino`
- `--verbose` / `-v`: ativa modo verbose (DEBUG)

### Exemplo de execução (PowerShell)

```powershell
python .\scripts\md_to_json.py -i .\data\goiano.md -o .\data\raw\goiano.json -r goiano

python .\scripts\md_to_json.py -i .\data\nordestino.md -o .\data\raw\nordestino.json -r nordestino -v
```

### Saída

O arquivo JSON gerado terá a estrutura principal:

- `regiao`: nome da região informada
- `versao`: versão do schema (atualmente `1.0`)
- `termos`: lista de objetos, cada um com `id`, `termo`, `definicao`, `categoria`, `exemplos`, `tags`.

Campos como `categoria` e `tags` são placeholders vazios no momento e podem ser preenchidos posteriormente.

### Observações

- Certifique‑se de que o arquivo Markdown esteja em UTF-8 para evitar problemas de codificação.
- Se o seu Markdown usa outro formato (por exemplo, listas ou headings em vez de linhas com `**TERMO**`), o parser atual pode não extrair todos os termos; podemos estender o parser se precisar.

---

Se quiser, posso: executar o script com os arquivos `data/goiano.md` e `data/nordestino.md` e mostrar os JSONs gerados, ou ajustar o README com mais detalhes.
