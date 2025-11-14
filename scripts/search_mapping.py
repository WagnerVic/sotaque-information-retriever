#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Interface CLI para Busca de Mapeamentos de Regionalismos
Projeto: Sotaque Information Retriever
Autor: Wagner Victor Alves de Menezes
Instituição: UFG - Universidade Federal de Goiás
"""

import sys
import json
import argparse
from pathlib import Path
from difflib import get_close_matches
from typing import List, Dict, Any, Optional

# Adiciona o diretório scripts ao path para importar load_mappings
sys.path.insert(0, str(Path(__file__).parent))

try:
    from load_mappings import (
        find_nordestino_equivalent,
        find_goiano_equivalent,
        get_loader,
        load_mappings
    )
except ImportError as e:
    print(f"Erro ao importar load_mappings: {e}")
    print("Certifique-se de que load_mappings.py está no mesmo diretório.")
    sys.exit(1)


class MappingSearcher:
    """Classe para buscar mapeamentos com fuzzy matching."""

    def __init__(self):
        """Inicializa o buscador carregando os dados."""
        self.loader = get_loader()
        self.loader.load_mappings()
        self._build_term_lists()

    def _build_term_lists(self):
        """Constrói listas de termos para fuzzy matching."""
        mappings = self.loader.get_all_mappings()

        # Lista de todos os termos goianos
        self.termos_goianos = [m['origem']['termo'] for m in mappings]

        # Lista de todos os termos nordestinos (pode haver duplicatas)
        self.termos_nordestinos = []
        for m in mappings:
            for destino in m['destinos']:
                if destino['termo'] not in self.termos_nordestinos:
                    self.termos_nordestinos.append(destino['termo'])

    def search(
        self,
        termo: str,
        direcao: Optional[str] = None,
        fuzzy: bool = True,
        max_suggestions: int = 5
    ) -> Dict[str, Any]:
        """
        Busca um termo com suporte a fuzzy matching.

        Args:
            termo: Termo a buscar.
            direcao: Direção da busca ('goiano', 'nordestino' ou None para ambas).
            fuzzy: Se True, faz fuzzy matching se não encontrar correspondência exata.
            max_suggestions: Número máximo de sugestões no fuzzy matching.

        Returns:
            Dicionário com resultados da busca.
        """
        termo_normalizado = termo.strip().upper()
        resultado = {
            "termo_buscado": termo_normalizado,
            "encontrado": False,
            "resultados": [],
            "sugestoes": []
        }

        # Tenta buscar como termo goiano
        if direcao is None or direcao == 'goiano':
            equivalente = find_nordestino_equivalent(termo_normalizado)
            if equivalente:
                resultado["encontrado"] = True
                resultado["resultados"].append({
                    "direcao": "goiano → nordestino",
                    "dados": equivalente
                })

        # Tenta buscar como termo nordestino
        if direcao is None or direcao == 'nordestino':
            equivalentes = find_goiano_equivalent(termo_normalizado)
            if equivalentes:
                resultado["encontrado"] = True
                for eq in equivalentes:
                    resultado["resultados"].append({
                        "direcao": "nordestino → goiano",
                        "dados": eq
                    })

        # Se não encontrou e fuzzy está ativado, busca sugestões
        if not resultado["encontrado"] and fuzzy:
            resultado["sugestoes"] = self._get_fuzzy_matches(
                termo_normalizado,
                direcao,
                max_suggestions
            )

        return resultado

    def _get_fuzzy_matches(
        self,
        termo: str,
        direcao: Optional[str],
        max_suggestions: int
    ) -> List[str]:
        """
        Obtém sugestões usando fuzzy matching.

        Args:
            termo: Termo para buscar sugestões.
            direcao: Direção da busca.
            max_suggestions: Número máximo de sugestões.

        Returns:
            Lista de sugestões.
        """
        sugestoes = []

        # Busca em termos goianos
        if direcao is None or direcao == 'goiano':
            matches = get_close_matches(
                termo,
                self.termos_goianos,
                n=max_suggestions,
                cutoff=0.6
            )
            sugestoes.extend(matches)

        # Busca em termos nordestinos
        if direcao is None or direcao == 'nordestino':
            matches = get_close_matches(
                termo,
                self.termos_nordestinos,
                n=max_suggestions,
                cutoff=0.6
            )
            sugestoes.extend(matches)

        # Remove duplicatas mantendo a ordem
        seen = set()
        unique_sugestoes = []
        for s in sugestoes:
            if s not in seen:
                seen.add(s)
                unique_sugestoes.append(s)

        return unique_sugestoes[:max_suggestions]


def format_output(resultado: Dict[str, Any], formato: str = 'texto') -> str:
    """
    Formata o resultado da busca.

    Args:
        resultado: Dicionário com o resultado da busca.
        formato: Formato de saída ('texto' ou 'json').

    Returns:
        String formatada.
    """
    if formato == 'json':
        return json.dumps(resultado, indent=2, ensure_ascii=False)

    # Formato texto
    output = []
    output.append("=" * 60)
    output.append(f"Busca: {resultado['termo_buscado']}")
    output.append("=" * 60)

    if resultado['encontrado']:
        for i, res in enumerate(resultado['resultados'], 1):
            if i > 1:
                output.append("-" * 60)

            dados = res['dados']
            output.append(f"\nDireção: {res['direcao']}")
            output.append(f"Termo de origem: {dados['termo_origem']}")
            output.append(f"→ Termo equivalente: {dados['termo']}")
            output.append(f"ID: {dados['id']}")
            output.append(f"Região: {dados['regiao']}")
            output.append(f"Tipo: {dados['tipo']}")
            output.append(f"Confiança: {dados['confianca'].upper()}")
            output.append(f"Justificativa: {dados['justificativa']}")

            # Se houver destinos adicionais
            if dados.get('destinos_adicionais'):
                output.append("\nDestinos adicionais:")
                for dest in dados['destinos_adicionais']:
                    output.append(f"  - {dest['termo']} (ID: {dest['id']})")

    else:
        output.append("\n✗ Termo não encontrado nos mapeamentos.")

        if resultado['sugestoes']:
            output.append("\nVocê quis dizer:")
            for sugestao in resultado['sugestoes']:
                output.append(f"  • {sugestao}")

    output.append("=" * 60)
    return "\n".join(output)


def save_to_file(content: str, filepath: str) -> bool:
    """
    Salva conteúdo em arquivo.

    Args:
        content: Conteúdo a salvar.
        filepath: Caminho do arquivo.

    Returns:
        True se salvou com sucesso, False caso contrário.
    """
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"\n✓ Resultado exportado para: {filepath}")
        return True
    except Exception as e:
        print(f"\n✗ Erro ao exportar: {e}")
        return False


def main():
    """Função principal do CLI."""
    parser = argparse.ArgumentParser(
        description="Busca mapeamentos entre regionalismos goianos e nordestinos",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:

  # Buscar termo em ambas as direções
  python search_mapping.py --termo "uai"

  # Buscar apenas como termo goiano
  python search_mapping.py --termo "massa" --direcao goiano

  # Buscar e exportar resultado
  python search_mapping.py --termo "oxente" --export resultado.txt

  # Desabilitar fuzzy matching
  python search_mapping.py --termo "test" --no-fuzzy

  # Exportar em JSON
  python search_mapping.py --termo "uai" --formato json --export resultado.json
        """
    )

    parser.add_argument(
        '--termo', '-t',
        required=True,
        help='Termo a buscar'
    )

    parser.add_argument(
        '--direcao', '-d',
        choices=['goiano', 'nordestino'],
        help='Direção da busca (padrão: ambas)'
    )

    parser.add_argument(
        '--formato', '-f',
        choices=['texto', 'json'],
        default='texto',
        help='Formato de saída (padrão: texto)'
    )

    parser.add_argument(
        '--export', '-e',
        metavar='ARQUIVO',
        help='Exportar resultado para arquivo'
    )

    parser.add_argument(
        '--no-fuzzy',
        action='store_true',
        help='Desabilitar fuzzy matching'
    )

    parser.add_argument(
        '--max-suggestions',
        type=int,
        default=5,
        help='Número máximo de sugestões (padrão: 5)'
    )

    args = parser.parse_args()

    try:
        # Realiza a busca
        searcher = MappingSearcher()
        resultado = searcher.search(
            termo=args.termo,
            direcao=args.direcao,
            fuzzy=not args.no_fuzzy,
            max_suggestions=args.max_suggestions
        )

        # Formata a saída
        output = format_output(resultado, args.formato)

        # Exibe no terminal
        print(output)

        # Exporta se solicitado
        if args.export:
            save_to_file(output, args.export)

        # Código de saída: 0 se encontrou, 1 se não encontrou
        sys.exit(0 if resultado['encontrado'] else 1)

    except Exception as e:
        print(f"\n✗ Erro: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
