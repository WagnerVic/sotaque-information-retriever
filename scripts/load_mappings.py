#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Carregamento e Busca de Mapeamentos de Regionalismos
Projeto: Sotaque Information Retriever
Autor: Wagner Victor Alves de Menezes
Instituição: UFG - Universidade Federal de Goiás
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from functools import lru_cache

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MappingLoader:
    """Classe para carregar e manipular mapeamentos de regionalismos."""

    def __init__(self, mappings_path: Optional[str] = None):
        """
        Inicializa o carregador de mapeamentos.

        Args:
            mappings_path: Caminho para o arquivo mappings.json.
                          Se None, usa o caminho padrão do projeto.
        """
        if mappings_path is None:
            # Caminho padrão relativo à raiz do projeto
            project_root = Path(__file__).parent.parent
            self.mappings_path = project_root / "data" / "raw" / "mappings.json"
        else:
            self.mappings_path = Path(mappings_path)

        self._data: Optional[Dict] = None
        self._cache_enabled = True

    def load_mappings(self) -> Dict[str, Any]:
        """
        Carrega os mapeamentos do arquivo JSON.

        Returns:
            Dicionário com os dados completos do arquivo mappings.json.

        Raises:
            FileNotFoundError: Se o arquivo não for encontrado.
            json.JSONDecodeError: Se o arquivo não for um JSON válido.
        """
        try:
            logger.info(f"Carregando mapeamentos de: {self.mappings_path}")

            if not self.mappings_path.exists():
                raise FileNotFoundError(
                    f"Arquivo de mapeamentos não encontrado: {self.mappings_path}"
                )

            with open(self.mappings_path, 'r', encoding='utf-8') as f:
                self._data = json.load(f)

            total = self._data.get('metadata', {}).get('estatisticas', {}).get('total_mapeamentos', 0)
            logger.info(f"✓ {total} mapeamentos carregados com sucesso")

            return self._data

        except FileNotFoundError as e:
            logger.error(f"Erro: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Erro ao decodificar JSON: {e}")
            raise
        except Exception as e:
            logger.error(f"Erro inesperado ao carregar mapeamentos: {e}")
            raise

    def _ensure_loaded(self) -> None:
        """Garante que os dados foram carregados."""
        if self._data is None:
            self.load_mappings()

    def find_nordestino_equivalent(self, termo_goiano: str) -> Optional[Dict[str, Any]]:
        """
        Busca o equivalente nordestino de um termo goiano.

        Args:
            termo_goiano: Termo em goiano para buscar.

        Returns:
            Dicionário com informações do termo nordestino equivalente,
            ou None se não encontrado.

            Formato do retorno:
            {
                "termo": "OXENTE",
                "id": "565",
                "regiao": "nordestino",
                "confianca": "alta",
                "tipo": "interjeição",
                "justificativa": "interjeições de surpresa mais icônicas de cada região",
                "termo_origem": "UAI"
            }
        """
        self._ensure_loaded()

        # Normaliza o termo para busca (uppercase)
        termo_normalizado = termo_goiano.strip().upper()
        logger.debug(f"Buscando equivalente nordestino para: {termo_normalizado}")

        for mapeamento in self._data['mapeamentos']:
            if mapeamento['origem']['termo'].upper() == termo_normalizado:
                # Retorna o primeiro destino (pode haver múltiplos)
                if mapeamento['destinos']:
                    destino = mapeamento['destinos'][0]
                    resultado = {
                        "termo": destino['termo'],
                        "id": destino['id'],
                        "regiao": destino['regiao'],
                        "confianca": mapeamento['metadata_mapeamento']['confianca'],
                        "tipo": mapeamento['metadata_mapeamento']['tipo'],
                        "justificativa": mapeamento['metadata_mapeamento']['justificativa'],
                        "termo_origem": mapeamento['origem']['termo'],
                        "destinos_adicionais": mapeamento['destinos'][1:] if len(mapeamento['destinos']) > 1 else []
                    }
                    logger.info(f"✓ Encontrado: {termo_normalizado} → {resultado['termo']}")
                    return resultado

        logger.warning(f"✗ Nenhum equivalente encontrado para: {termo_normalizado}")
        return None

    def find_goiano_equivalent(self, termo_nordestino: str) -> List[Dict[str, Any]]:
        """
        Busca os equivalentes goianos de um termo nordestino (busca reversa).

        Args:
            termo_nordestino: Termo nordestino para buscar.

        Returns:
            Lista de dicionários com informações dos termos goianos equivalentes.
            Pode retornar múltiplos resultados, pois vários termos goianos
            podem mapear para o mesmo termo nordestino.
        """
        self._ensure_loaded()

        termo_normalizado = termo_nordestino.strip().upper()
        logger.debug(f"Buscando equivalentes goianos para: {termo_normalizado}")

        resultados = []

        for mapeamento in self._data['mapeamentos']:
            for destino in mapeamento['destinos']:
                if destino['termo'].upper() == termo_normalizado:
                    resultado = {
                        "termo": mapeamento['origem']['termo'],
                        "id": mapeamento['origem']['id'],
                        "regiao": mapeamento['origem']['regiao'],
                        "confianca": mapeamento['metadata_mapeamento']['confianca'],
                        "tipo": mapeamento['metadata_mapeamento']['tipo'],
                        "justificativa": mapeamento['metadata_mapeamento']['justificativa'],
                        "termo_origem": destino['termo']
                    }
                    resultados.append(resultado)

        if resultados:
            logger.info(f"✓ Encontrados {len(resultados)} equivalentes para: {termo_normalizado}")
        else:
            logger.warning(f"✗ Nenhum equivalente encontrado para: {termo_normalizado}")

        return resultados

    def get_all_mappings(self) -> List[Dict[str, Any]]:
        """
        Retorna todos os mapeamentos.

        Returns:
            Lista com todos os mapeamentos.
        """
        self._ensure_loaded()
        logger.info(f"Retornando todos os {len(self._data['mapeamentos'])} mapeamentos")
        return self._data['mapeamentos']

    def get_mappings_by_confidence(self, nivel: str) -> List[Dict[str, Any]]:
        """
        Filtra mapeamentos por nível de confiança.

        Args:
            nivel: Nível de confiança ('alta' ou 'media').

        Returns:
            Lista de mapeamentos filtrados pelo nível de confiança.
        """
        self._ensure_loaded()

        nivel_normalizado = nivel.lower().strip()

        if nivel_normalizado not in ['alta', 'media']:
            logger.warning(f"Nível de confiança inválido: {nivel}. Use 'alta' ou 'media'")
            return []

        resultados = [
            m for m in self._data['mapeamentos']
            if m['metadata_mapeamento']['confianca'] == nivel_normalizado
        ]

        logger.info(f"✓ Encontrados {len(resultados)} mapeamentos com confiança {nivel_normalizado}")
        return resultados

    def get_mappings_by_type(self, tipo: str) -> List[Dict[str, Any]]:
        """
        Filtra mapeamentos por tipo.

        Args:
            tipo: Tipo do mapeamento (ex: 'verbo', 'substantivo', 'interjeição').

        Returns:
            Lista de mapeamentos filtrados pelo tipo.
        """
        self._ensure_loaded()

        tipo_normalizado = tipo.lower().strip()

        resultados = [
            m for m in self._data['mapeamentos']
            if m['metadata_mapeamento']['tipo'].lower() == tipo_normalizado
        ]

        logger.info(f"✓ Encontrados {len(resultados)} mapeamentos do tipo '{tipo_normalizado}'")
        return resultados

    def get_metadata(self) -> Dict[str, Any]:
        """
        Retorna os metadados do arquivo de mapeamentos.

        Returns:
            Dicionário com metadados do projeto.
        """
        self._ensure_loaded()
        return self._data.get('metadata', {})

    def get_statistics(self) -> Dict[str, Any]:
        """
        Retorna as estatísticas dos mapeamentos.

        Returns:
            Dicionário com estatísticas.
        """
        self._ensure_loaded()
        return self._data.get('metadata', {}).get('estatisticas', {})


# Funções de conveniência para uso direto
_default_loader = None

def get_loader() -> MappingLoader:
    """Retorna instância singleton do MappingLoader."""
    global _default_loader
    if _default_loader is None:
        _default_loader = MappingLoader()
    return _default_loader


def load_mappings() -> Dict[str, Any]:
    """Carrega os mapeamentos usando o loader padrão."""
    return get_loader().load_mappings()


def find_nordestino_equivalent(termo_goiano: str) -> Optional[Dict[str, Any]]:
    """
    Busca equivalente nordestino de um termo goiano.

    Exemplo:
        >>> resultado = find_nordestino_equivalent("UAI")
        >>> print(resultado)
        {'termo': 'OXENTE', 'id': '565', 'confianca': 'alta'}
    """
    return get_loader().find_nordestino_equivalent(termo_goiano)


def find_goiano_equivalent(termo_nordestino: str) -> List[Dict[str, Any]]:
    """
    Busca equivalentes goianos de um termo nordestino.

    Exemplo:
        >>> resultados = find_goiano_equivalent("SOPA")
        >>> print(len(resultados))
        2  # BAÚ e BUZÚ
    """
    return get_loader().find_goiano_equivalent(termo_nordestino)


def get_all_mappings() -> List[Dict[str, Any]]:
    """Retorna todos os mapeamentos."""
    return get_loader().get_all_mappings()


def get_mappings_by_confidence(nivel: str) -> List[Dict[str, Any]]:
    """Filtra mapeamentos por nível de confiança."""
    return get_loader().get_mappings_by_confidence(nivel)


# Exemplo de uso
if __name__ == "__main__":
    # Exemplo 1: Buscar equivalente nordestino
    print("=== Exemplo 1: Buscar equivalente nordestino ===")
    resultado = find_nordestino_equivalent("UAI")
    if resultado:
        print(f"Goiano: {resultado['termo_origem']}")
        print(f"→ Nordestino: {resultado['termo']} (ID: {resultado['id']})")
        print(f"Confiança: {resultado['confianca']}")
        print(f"Tipo: {resultado['tipo']}")
        print(f"Justificativa: {resultado['justificativa']}\n")

    # Exemplo 2: Buscar equivalente goiano (reverso)
    print("=== Exemplo 2: Buscar equivalentes goianos ===")
    resultados = find_goiano_equivalent("SOPA")
    for r in resultados:
        print(f"Nordestino: {r['termo_origem']} → Goiano: {r['termo']}")
    print()

    # Exemplo 3: Filtrar por confiança
    print("=== Exemplo 3: Mapeamentos de alta confiança ===")
    alta_confianca = get_mappings_by_confidence("alta")
    print(f"Total de mapeamentos com alta confiança: {len(alta_confianca)}\n")

    # Exemplo 4: Estatísticas
    print("=== Exemplo 4: Estatísticas ===")
    loader = get_loader()
    stats = loader.get_statistics()
    print(f"Total de mapeamentos: {stats.get('total_mapeamentos')}")
    print(f"Confiança alta: {stats.get('confianca_alta')}")
    print(f"Confiança média: {stats.get('confianca_media')}")
    print(f"Cobertura: {stats.get('cobertura_percentual')}%")
