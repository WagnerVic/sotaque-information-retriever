#!/usr/bin/env python3
"""
Script para converter dicionários de regionalismos de Markdown para JSON.

Autor: Wagner Victor Alves de Menezes
Projeto: Sotaque Information Retriever - UFG
"""

import re
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
import argparse


# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class RegionalismoParser:
    """Parser para extrair regionalismos de arquivos Markdown."""

    def __init__(self):
        # Regex para identificar termos em negrito: **TERMO**
        self.termo_pattern = re.compile(r'\*\*([^*]+)\*\*')

        # Regex para extrair exemplos entre aspas
        self.exemplo_pattern = re.compile(r'"([^"]+)"')

    def parse_markdown_file(self, file_path: Path, regiao: str) -> Dict[str, Any]:
        """
        Faz o parsing de um arquivo markdown e retorna a estrutura JSON.

        Args:
            file_path: Caminho do arquivo markdown
            regiao: Nome da região (nordeste, goiano, etc.)

        Returns:
            Dicionário com a estrutura JSON dos regionalismos
        """
        logger.info(f"Processando arquivo: {file_path}")

        if not file_path.exists():
            logger.error(f"Arquivo não encontrado: {file_path}")
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            logger.error(f"Erro ao ler arquivo {file_path}: {e}")
            raise

        termos = self._extract_termos(content)

        resultado = {
            "regiao": regiao,
            "versao": "1.0",
            "termos": termos
        }

        logger.info(f"Total de termos extraídos: {len(termos)}")
        return resultado

    def _extract_termos(self, content: str) -> List[Dict[str, Any]]:
        """
        Extrai todos os termos do conteúdo markdown.

        Args:
            content: Conteúdo do arquivo markdown

        Returns:
            Lista de dicionários com os termos e suas informações
        """
        termos = []
        linhas = content.split('\n')
        termo_id = 1

        for linha in linhas:
            linha = linha.strip()

            # Ignorar linhas vazias ou que não contêm termos em negrito
            if not linha or '**' not in linha:
                continue

            # Tentar extrair termo e definição
            termo_info = self._parse_linha(linha, termo_id)

            if termo_info:
                termos.append(termo_info)
                termo_id += 1
                logger.debug(f"Termo extraído: {termo_info['termo']}")

        return termos

    def _parse_linha(self, linha: str, termo_id: int) -> Dict[str, Any]:
        """
        Faz o parsing de uma linha do markdown.

        Formato esperado: **TERMO** - Definição. "Exemplo de uso"

        Args:
            linha: Linha do markdown
            termo_id: ID sequencial do termo

        Returns:
            Dicionário com as informações do termo ou None se não for válido
        """
        # Extrair termo em negrito
        termo_match = self.termo_pattern.search(linha)
        if not termo_match:
            return None

        termo = termo_match.group(1).strip()

        # Remover o termo em negrito para processar o resto
        resto_linha = linha[termo_match.end():].strip()

        # Verificar se há hífen separando termo e definição
        if resto_linha.startswith('-'):
            resto_linha = resto_linha[1:].strip()

        # Extrair exemplos (texto entre aspas)
        exemplos = self.exemplo_pattern.findall(resto_linha)

        # Remover exemplos da definição
        definicao = resto_linha
        for exemplo in exemplos:
            definicao = definicao.replace(f'"{exemplo}"', '')

        # Limpar definição
        definicao = definicao.strip()
        # Remover pontos finais extras
        definicao = re.sub(r'\s*\.\s*$', '', definicao)

        return {
            "id": f"{termo_id:03d}",
            "termo": termo,
            "definicao": definicao,
            "categoria": "",
            "exemplos": exemplos,
            "tags": []
        }

    def save_json(self, data: Dict[str, Any], output_path: Path) -> None:
        """
        Salva os dados em formato JSON.

        Args:
            data: Dados a serem salvos
            output_path: Caminho do arquivo de saída
        """
        try:
            # Criar diretório se não existir
            output_path.parent.mkdir(parents=True, exist_ok=True)

            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.info(f"Arquivo JSON salvo com sucesso: {output_path}")
        except Exception as e:
            logger.error(f"Erro ao salvar arquivo JSON {output_path}: {e}")
            raise


def main():
    """Função principal do script."""
    parser = argparse.ArgumentParser(
        description='Converte dicionários de regionalismos de MD para JSON'
    )
    parser.add_argument(
        '--input',
        '-i',
        type=str,
        required=True,
        help='Caminho do arquivo markdown de entrada'
    )
    parser.add_argument(
        '--output',
        '-o',
        type=str,
        required=True,
        help='Caminho do arquivo JSON de saída'
    )
    parser.add_argument(
        '--regiao',
        '-r',
        type=str,
        required=True,
        choices=['nordeste', 'goiano', 'nordestino'],
        help='Nome da região (nordeste, goiano, nordestino)'
    )
    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Ativar modo verbose'
    )

    args = parser.parse_args()

    if args.verbose:
        logger.setLevel(logging.DEBUG)

    # Converter paths para Path objects
    input_path = Path(args.input)
    output_path = Path(args.output)

    # Processar arquivo
    try:
        parser_obj = RegionalismoParser()
        data = parser_obj.parse_markdown_file(input_path, args.regiao)
        parser_obj.save_json(data, output_path)

        logger.info("✅ Conversão concluída com sucesso!")
        print(f"\n📊 Estatísticas:")
        print(f"   - Região: {data['regiao']}")
        print(f"   - Total de termos: {len(data['termos'])}")
        print(f"   - Arquivo de saída: {output_path}")

    except Exception as e:
        logger.error(f"❌ Erro durante a conversão: {e}")
        return 1

    return 0


if __name__ == '__main__':
    exit(main())
