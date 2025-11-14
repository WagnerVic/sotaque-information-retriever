#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validador de Integridade de Mapeamentos de Regionalismos
Projeto: Sotaque Information Retriever
Autor: Wagner Victor Alves de Menezes
Instituição: UFG - Universidade Federal de Goiás
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple, Any
from collections import Counter


class MappingValidator:
    """Validador de integridade dos mapeamentos."""

    def __init__(self, project_root: Path = None):
        """
        Inicializa o validador.

        Args:
            project_root: Raiz do projeto. Se None, usa o diretório pai do script.
        """
        if project_root is None:
            self.project_root = Path(__file__).parent.parent
        else:
            self.project_root = Path(project_root)

        self.data_dir = self.project_root / "data" / "raw"
        self.mappings_path = self.data_dir / "mappings.json"
        self.goiano_path = self.data_dir / "goiano.json"
        self.nordestino_path = self.data_dir / "nordestino.json"

        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.mappings_data: Dict = {}
        self.goiano_data: Dict = {}
        self.nordestino_data: Dict = {}

    def run_all_validations(self) -> bool:
        """
        Executa todas as validações.

        Returns:
            True se todas as validações passaram, False caso contrário.
        """
        print("=" * 70)
        print("VALIDAÇÃO DE INTEGRIDADE DOS MAPEAMENTOS")
        print("=" * 70)
        print()

        validations = [
            ("Verificando existência dos arquivos", self._validate_file_existence),
            ("Validando formato JSON", self._validate_json_format),
            ("Validando schema dos mapeamentos", self._validate_schema),
            ("Validando IDs únicos", self._validate_unique_ids),
            ("Validando referências aos dicionários", self._validate_references),
            ("Validando campos obrigatórios", self._validate_required_fields),
            ("Validando encoding UTF-8", self._validate_encoding),
            ("Validando estatísticas", self._validate_statistics),
        ]

        all_passed = True

        for description, validation_func in validations:
            print(f"[...] {description}", end="", flush=True)
            passed = validation_func()

            if passed:
                print(f"\r[✓] {description}")
            else:
                print(f"\r[✗] {description}")
                all_passed = False

        print()
        print("=" * 70)

        # Exibe resumo
        if all_passed and not self.warnings:
            print("✓ TODAS AS VALIDAÇÕES PASSARAM!")
            print(f"✓ {len(self.mappings_data.get('mapeamentos', []))} mapeamentos válidos")
        else:
            if self.errors:
                print(f"✗ {len(self.errors)} ERRO(S) ENCONTRADO(S):")
                for i, error in enumerate(self.errors, 1):
                    print(f"  {i}. {error}")
                print()

            if self.warnings:
                print(f"⚠ {len(self.warnings)} AVISO(S):")
                for i, warning in enumerate(self.warnings, 1):
                    print(f"  {i}. {warning}")

        print("=" * 70)
        return all_passed and len(self.errors) == 0

    def _validate_file_existence(self) -> bool:
        """Valida se os arquivos necessários existem."""
        all_exist = True

        if not self.mappings_path.exists():
            self.errors.append(f"Arquivo não encontrado: {self.mappings_path}")
            all_exist = False

        if not self.goiano_path.exists():
            self.warnings.append(f"Dicionário goiano não encontrado: {self.goiano_path}")
            self.warnings.append("Validação de referências será limitada")

        if not self.nordestino_path.exists():
            self.warnings.append(f"Dicionário nordestino não encontrado: {self.nordestino_path}")
            self.warnings.append("Validação de referências será limitada")

        return all_exist

    def _validate_json_format(self) -> bool:
        """Valida se os arquivos são JSONs válidos."""
        all_valid = True

        # Valida mappings.json
        try:
            with open(self.mappings_path, 'r', encoding='utf-8') as f:
                self.mappings_data = json.load(f)
        except json.JSONDecodeError as e:
            self.errors.append(f"JSON inválido em mappings.json: {e}")
            all_valid = False
        except Exception as e:
            self.errors.append(f"Erro ao ler mappings.json: {e}")
            all_valid = False

        # Valida goiano.json
        if self.goiano_path.exists():
            try:
                with open(self.goiano_path, 'r', encoding='utf-8') as f:
                    self.goiano_data = json.load(f)
            except json.JSONDecodeError as e:
                self.warnings.append(f"JSON inválido em goiano.json: {e}")
            except Exception as e:
                self.warnings.append(f"Erro ao ler goiano.json: {e}")

        # Valida nordestino.json
        if self.nordestino_path.exists():
            try:
                with open(self.nordestino_path, 'r', encoding='utf-8') as f:
                    self.nordestino_data = json.load(f)
            except json.JSONDecodeError as e:
                self.warnings.append(f"JSON inválido em nordestino.json: {e}")
            except Exception as e:
                self.warnings.append(f"Erro ao ler nordestino.json: {e}")

        return all_valid

    def _validate_schema(self) -> bool:
        """Valida a estrutura do schema JSON."""
        if not self.mappings_data:
            return False

        all_valid = True

        # Valida presença de seções principais
        required_sections = ['metadata', 'mapeamentos']
        for section in required_sections:
            if section not in self.mappings_data:
                self.errors.append(f"Seção obrigatória ausente: {section}")
                all_valid = False

        # Valida metadata
        if 'metadata' in self.mappings_data:
            required_metadata = ['versao', 'projeto', 'data_criacao', 'autor', 'instituicao', 'estatisticas']
            for field in required_metadata:
                if field not in self.mappings_data['metadata']:
                    self.errors.append(f"Campo obrigatório ausente em metadata: {field}")
                    all_valid = False

        # Valida que mapeamentos é uma lista
        if 'mapeamentos' in self.mappings_data:
            if not isinstance(self.mappings_data['mapeamentos'], list):
                self.errors.append("Campo 'mapeamentos' deve ser uma lista")
                all_valid = False

        return all_valid

    def _validate_unique_ids(self) -> bool:
        """Valida se todos os IDs dos mapeamentos são únicos."""
        if 'mapeamentos' not in self.mappings_data:
            return False

        ids = [m.get('id') for m in self.mappings_data['mapeamentos']]
        duplicates = [id for id, count in Counter(ids).items() if count > 1]

        if duplicates:
            self.errors.append(f"IDs duplicados encontrados: {duplicates}")
            return False

        if None in ids:
            self.errors.append("Alguns mapeamentos não possuem ID")
            return False

        return True

    def _validate_references(self) -> bool:
        """Valida se as referências aos dicionários são válidas."""
        if 'mapeamentos' not in self.mappings_data:
            return False

        # Constrói índices de IDs dos dicionários
        goiano_ids = set()
        nordestino_ids = set()

        if self.goiano_data:
            goiano_ids = {
                entry.get('id')
                for entry in self.goiano_data.get('regionalismos', [])
                if entry.get('id')
            }

        if self.nordestino_data:
            nordestino_ids = {
                entry.get('id')
                for entry in self.nordestino_data.get('regionalismos', [])
                if entry.get('id')
            }

        all_valid = True

        for i, mapeamento in enumerate(self.mappings_data['mapeamentos'], 1):
            # Valida referência ao termo goiano
            if 'origem' in mapeamento:
                origem_id = mapeamento['origem'].get('id')
                if goiano_ids and origem_id not in goiano_ids:
                    self.errors.append(
                        f"Mapeamento {i}: ID goiano '{origem_id}' não encontrado no dicionário"
                    )
                    all_valid = False

            # Valida referências aos termos nordestinos
            if 'destinos' in mapeamento:
                for destino in mapeamento['destinos']:
                    destino_id = destino.get('id')
                    if nordestino_ids and destino_id not in nordestino_ids:
                        self.errors.append(
                            f"Mapeamento {i}: ID nordestino '{destino_id}' não encontrado no dicionário"
                        )
                        all_valid = False

        return all_valid

    def _validate_required_fields(self) -> bool:
        """Valida se todos os campos obrigatórios estão presentes."""
        if 'mapeamentos' not in self.mappings_data:
            return False

        all_valid = True

        for i, mapeamento in enumerate(self.mappings_data['mapeamentos'], 1):
            # Campos obrigatórios do mapeamento
            required_fields = ['id', 'origem', 'destinos', 'metadata_mapeamento']

            for field in required_fields:
                if field not in mapeamento:
                    self.errors.append(f"Mapeamento {i}: campo obrigatório ausente: {field}")
                    all_valid = False

            # Valida campos da origem
            if 'origem' in mapeamento:
                required_origem = ['regiao', 'id', 'termo']
                for field in required_origem:
                    if field not in mapeamento['origem']:
                        self.errors.append(
                            f"Mapeamento {i}: campo obrigatório ausente em origem: {field}"
                        )
                        all_valid = False

            # Valida campos dos destinos
            if 'destinos' in mapeamento:
                if not mapeamento['destinos']:
                    self.errors.append(f"Mapeamento {i}: lista de destinos vazia")
                    all_valid = False
                else:
                    for j, destino in enumerate(mapeamento['destinos'], 1):
                        required_destino = ['regiao', 'id', 'termo']
                        for field in required_destino:
                            if field not in destino:
                                self.errors.append(
                                    f"Mapeamento {i}, destino {j}: campo obrigatório ausente: {field}"
                                )
                                all_valid = False

            # Valida metadata_mapeamento
            if 'metadata_mapeamento' in mapeamento:
                required_metadata = ['tipo', 'confianca', 'justificativa', 'validado_por_humano', 'data_validacao']
                for field in required_metadata:
                    if field not in mapeamento['metadata_mapeamento']:
                        self.errors.append(
                            f"Mapeamento {i}: campo obrigatório ausente em metadata_mapeamento: {field}"
                        )
                        all_valid = False

                # Valida valores de confiança
                if 'confianca' in mapeamento['metadata_mapeamento']:
                    confianca = mapeamento['metadata_mapeamento']['confianca']
                    if confianca not in ['alta', 'media']:
                        self.errors.append(
                            f"Mapeamento {i}: confiança inválida: '{confianca}' (use 'alta' ou 'media')"
                        )
                        all_valid = False

        return all_valid

    def _validate_encoding(self) -> bool:
        """Valida se o arquivo está em UTF-8."""
        try:
            with open(self.mappings_path, 'r', encoding='utf-8') as f:
                f.read()
            return True
        except UnicodeDecodeError:
            self.errors.append("Arquivo não está em UTF-8")
            return False

    def _validate_statistics(self) -> bool:
        """Valida se as estatísticas batem com o conteúdo."""
        if 'metadata' not in self.mappings_data:
            return False

        if 'estatisticas' not in self.mappings_data['metadata']:
            return False

        stats = self.mappings_data['metadata']['estatisticas']
        mappings = self.mappings_data.get('mapeamentos', [])

        all_valid = True

        # Valida total de mapeamentos
        total_mapeamentos = len(mappings)
        if stats.get('total_mapeamentos') != total_mapeamentos:
            self.errors.append(
                f"Estatística incorreta: total_mapeamentos={stats.get('total_mapeamentos')}, "
                f"mas existem {total_mapeamentos} mapeamentos"
            )
            all_valid = False

        # Conta confiança
        confianca_alta = sum(
            1 for m in mappings
            if m.get('metadata_mapeamento', {}).get('confianca') == 'alta'
        )
        confianca_media = sum(
            1 for m in mappings
            if m.get('metadata_mapeamento', {}).get('confianca') == 'media'
        )

        if stats.get('confianca_alta') != confianca_alta:
            self.errors.append(
                f"Estatística incorreta: confianca_alta={stats.get('confianca_alta')}, "
                f"mas existem {confianca_alta} mapeamentos com confiança alta"
            )
            all_valid = False

        if stats.get('confianca_media') != confianca_media:
            self.errors.append(
                f"Estatística incorreta: confianca_media={stats.get('confianca_media')}, "
                f"mas existem {confianca_media} mapeamentos com confiança média"
            )
            all_valid = False

        # Valida termos goianos únicos mapeados
        termos_goianos_unicos = len(set(
            m.get('origem', {}).get('id')
            for m in mappings
            if m.get('origem', {}).get('id')
        ))

        if stats.get('termos_goianos_mapeados') != termos_goianos_unicos:
            self.warnings.append(
                f"Possível divergência: termos_goianos_mapeados={stats.get('termos_goianos_mapeados')}, "
                f"mas existem {termos_goianos_unicos} IDs goianos únicos"
            )

        return all_valid


def main():
    """Função principal."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Valida integridade dos mapeamentos de regionalismos"
    )

    parser.add_argument(
        '--project-root',
        help='Raiz do projeto (padrão: diretório pai do script)'
    )

    args = parser.parse_args()

    validator = MappingValidator(
        project_root=args.project_root if args.project_root else None
    )

    success = validator.run_all_validations()

    # Retorna código de saída apropriado
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
