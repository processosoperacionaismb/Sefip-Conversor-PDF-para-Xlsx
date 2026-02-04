"""
Analisador de Arquivos GFIP
Extrai informações de múltiplos arquivos PDF de GFIP e gera relatórios organizados
"""

import PyPDF2
import pandas as pd
import re
from pathlib import Path
from datetime import datetime
import json

class AnalisadorGFIP:
    def __init__(self):
        self.dados_empresas = []
        self.dados_trabalhadores = []
        self.dados_resumo = []
        
    def extrair_texto_pdf(self, caminho_pdf):
        """Extrai todo o texto de um arquivo PDF"""
        try:
            with open(caminho_pdf, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                texto_completo = ""
                for page in pdf_reader.pages:
                    texto_completo += page.extract_text() + "\n"
                return texto_completo
        except Exception as e:
            print(f"Erro ao ler {caminho_pdf}: {str(e)}")
            return None
    
    def extrair_informacao(self, texto, campo, tipo='simples'):
        """Extrai informação específica do texto usando regex"""
        try:
            if tipo == 'simples':
                # Para campos simples: "Campo valor"
                pattern = rf"{campo}\s+([^\n]+)"
                match = re.search(pattern, texto)
                if match:
                    return match.group(1).strip()
            elif tipo == 'tabela':
                # Para campos em formato de tabela
                pattern = rf"{campo}\s+(.+?)(?:\n|$)"
                match = re.search(pattern, texto)
                if match:
                    return match.group(1).strip()
            elif tipo == 'valor':
                # Para valores monetários
                pattern = rf"{campo}\s+([\d,\.]+)"
                match = re.search(pattern, texto)
                if match:
                    valor = match.group(1).strip().replace('.', '').replace(',', '.')
                    return float(valor)
        except:
            pass
        return None
    
    def extrair_trabalhadores(self, texto):
        """Extrai informações de todos os trabalhadores do documento"""
        trabalhadores = []
        
        # Procura por padrões de trabalhadores (NIT)
        pattern_trabalhador = r"NIT do Trabalhador\s+([\d\.\-]+)"
        nits = re.findall(pattern_trabalhador, texto)
        
        for nit in nits:
            # Para cada NIT encontrado, busca as informações relacionadas
            # Procura o bloco de texto após o NIT
            pattern_bloco = rf"NIT do Trabalhador\s+{re.escape(nit)}(.+?)(?=NIT do Trabalhador|$)"
            match_bloco = re.search(pattern_bloco, texto, re.DOTALL)
            
            if match_bloco:
                bloco_texto = match_bloco.group(1)
                
                trabalhador = {
                    'nit': nit,
                    'nome': self.extrair_campo_trabalhador(bloco_texto, 'Nome do Trabalhador'),
                    'cbo': self.extrair_campo_trabalhador(bloco_texto, 'Classificação Brasileira de Ocupações \\(CBO\\)'),
                    'categoria': self.extrair_campo_trabalhador(bloco_texto, 'Descrição da Categoria'),
                    'codigo_categoria': self.extrair_campo_trabalhador(bloco_texto, 'Código da Categoria'),
                    'admissao': self.extrair_campo_trabalhador(bloco_texto, 'Dia Admissão'),
                    'demissao': self.extrair_campo_trabalhador(bloco_texto, 'Dia Demissão'),
                    'valor_contribuicao': self.extrair_valor_trabalhador(bloco_texto, 'Valor contribuição do segurado'),
                    'valor_remuneracao_13': self.extrair_valor_trabalhador(bloco_texto, 'Valor remuneração 13º'),
                    'valor_remuneracao_mensal': self.extrair_valor_trabalhador(bloco_texto, 'Valor remuneração mensal'),
                    'base_calculo_13': self.extrair_valor_trabalhador(bloco_texto, 'Valor base de cálculo 13º'),
                    'base_calculo_mensal': self.extrair_valor_trabalhador(bloco_texto, 'Valor base de cálculo mensal'),
                    'codigo_ocorrencia': self.extrair_campo_trabalhador(bloco_texto, 'Código da Ocorrência')
                }
                trabalhadores.append(trabalhador)
        
        return trabalhadores
    
    def extrair_campo_trabalhador(self, texto, campo):
        """Extrai campo específico do bloco de trabalhador"""
        pattern = rf"{campo}\s+([^\n]+)"
        match = re.search(pattern, texto)
        if match:
            valor = match.group(1).strip()
            return valor if valor else None
        return None
    
    def extrair_valor_trabalhador(self, texto, campo):
        """Extrai valor monetário do bloco de trabalhador"""
        pattern = rf"{campo}\s+([\d,\.]+)"
        match = re.search(pattern, texto)
        if match:
            try:
                valor = match.group(1).strip().replace('.', '').replace(',', '.')
                return float(valor)
            except:
                return None
        return None
    
    def analisar_arquivo(self, caminho_pdf):
        """Analisa um arquivo GFIP completo"""
        print(f"Analisando: {caminho_pdf}")
        
        texto = self.extrair_texto_pdf(caminho_pdf)
        if not texto:
            return False
        
        # Extrai informações da empresa
        dados_empresa = {
            'arquivo': Path(caminho_pdf).name,
            'cnpj': self.extrair_informacao(texto, 'CNPJ:'),
            'razao_social': self.extrair_informacao(texto, 'Razão Social:'),
            'competencia': self.extrair_informacao(texto, 'Mês'),
            'codigo_fpas': self.extrair_informacao(texto, 'Código FPAS'),
            'codigo_recolhimento': self.extrair_informacao(texto, 'Código Recolhimento'),
            'responsavel': self.extrair_informacao(texto, 'Nome do Responsável'),
            'cnpj_responsavel': self.extrair_informacao(texto, 'CNPJ/CPF do Responsável'),
            'data_envio': self.extrair_informacao(texto, 'Dia Envio'),
            'data_gravacao': self.extrair_informacao(texto, 'Dia Gravação'),
            'codigo_controle': self.extrair_informacao(texto, 'Código de Controle'),
            'nra': self.extrair_informacao(texto, 'NRA')
        }
        
        # Extrai valores financeiros
        valores = {
            'valor_devido_previdencia': self.extrair_informacao(texto, 'Vlr devido - Previdência', 'valor'),
            'valor_devido_segurados': self.extrair_informacao(texto, 'Vlr devido - Segurados', 'valor'),
            'valor_devido_13_salario': self.extrair_informacao(texto, 'Vlr devido - Previdência \\(13º Salário\\)', 'valor'),
            'remuneracao_13_sal': self.extrair_informacao(texto, 'Remuneração - Seg Empregados \\(13o Sal\\)', 'valor'),
            'remuneracao_mensal': self.extrair_informacao(texto, 'Remuneração - Seg Empregados', 'valor'),
        }
        
        # Extrai quantidade de trabalhadores
        qtd_info = {
            'quantidade_se': self.extrair_informacao(texto, 'Quantidade S.E.'),
            'quantidade_ci': self.extrair_informacao(texto, 'Quantidade C.I.'),
        }
        
        # Combina todas as informações da empresa
        dados_empresa.update(valores)
        dados_empresa.update(qtd_info)
        self.dados_empresas.append(dados_empresa)
        
        # Extrai informações dos trabalhadores
        trabalhadores = self.extrair_trabalhadores(texto)
        for trab in trabalhadores:
            trab['arquivo'] = Path(caminho_pdf).name
            trab['cnpj_empresa'] = dados_empresa['cnpj']
            trab['razao_social_empresa'] = dados_empresa['razao_social']
            trab['competencia'] = dados_empresa['competencia']
            self.dados_trabalhadores.append(trab)
        
        # Cria resumo
        resumo = {
            'arquivo': Path(caminho_pdf).name,
            'cnpj': dados_empresa['cnpj'],
            'razao_social': dados_empresa['razao_social'],
            'competencia': dados_empresa['competencia'],
            'qtd_trabalhadores': len(trabalhadores),
            'valor_total_contribuicoes': sum([t.get('valor_contribuicao', 0) or 0 for t in trabalhadores]),
            'valor_devido_previdencia': dados_empresa.get('valor_devido_previdencia', 0) or 0,
            'base_calculo_total_13': sum([t.get('base_calculo_13', 0) or 0 for t in trabalhadores]),
            'base_calculo_total_mensal': sum([t.get('base_calculo_mensal', 0) or 0 for t in trabalhadores])
        }
        self.dados_resumo.append(resumo)
        
        return True
    
    def analisar_pasta(self, caminho_pasta):
        """Analisa todos os arquivos PDF em uma pasta"""
        pasta = Path(caminho_pasta)
        arquivos_pdf = list(pasta.glob("*.pdf"))
        
        print(f"\nEncontrados {len(arquivos_pdf)} arquivos PDF")
        print("=" * 60)
        
        sucesso = 0
        for arquivo in arquivos_pdf:
            if self.analisar_arquivo(arquivo):
                sucesso += 1
        
        print("=" * 60)
        print(f"Análise concluída: {sucesso}/{len(arquivos_pdf)} arquivos processados com sucesso")
        
        return sucesso > 0
    
    def gerar_relatorios(self, pasta_saida="relatorios"):
        """Gera relatórios em Excel e CSV"""
        pasta_saida = Path(pasta_saida)
        pasta_saida.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Gera arquivo Excel com múltiplas abas
        arquivo_excel = pasta_saida / f"analise_gfip_{timestamp}.xlsx"
        
        with pd.ExcelWriter(arquivo_excel, engine='openpyxl') as writer:
            # Aba de Resumo
            df_resumo = pd.DataFrame(self.dados_resumo)
            df_resumo.to_excel(writer, sheet_name='Resumo', index=False)
            
            # Aba de Empresas
            df_empresas = pd.DataFrame(self.dados_empresas)
            df_empresas.to_excel(writer, sheet_name='Dados_Empresas', index=False)
            
            # Aba de Trabalhadores
            df_trabalhadores = pd.DataFrame(self.dados_trabalhadores)
            df_trabalhadores.to_excel(writer, sheet_name='Trabalhadores', index=False)
        
        print(f"\n✓ Relatório Excel gerado: {arquivo_excel}")
        
        # Gera CSVs individuais
        df_resumo.to_csv(pasta_saida / f"resumo_{timestamp}.csv", index=False, encoding='utf-8-sig')
        df_empresas.to_csv(pasta_saida / f"empresas_{timestamp}.csv", index=False, encoding='utf-8-sig')
        df_trabalhadores.to_csv(pasta_saida / f"trabalhadores_{timestamp}.csv", index=False, encoding='utf-8-sig')
        
        print(f"✓ Arquivos CSV gerados na pasta: {pasta_saida}")
        
        # Gera JSON para facilitar manipulação programática
        dados_completos = {
            'resumo': self.dados_resumo,
            'empresas': self.dados_empresas,
            'trabalhadores': self.dados_trabalhadores,
            'metadata': {
                'data_processamento': datetime.now().isoformat(),
                'total_arquivos': len(self.dados_empresas),
                'total_trabalhadores': len(self.dados_trabalhadores)
            }
        }
        
        arquivo_json = pasta_saida / f"dados_completos_{timestamp}.json"
        with open(arquivo_json, 'w', encoding='utf-8') as f:
            json.dump(dados_completos, f, ensure_ascii=False, indent=2)
        
        print(f"✓ Arquivo JSON gerado: {arquivo_json}")
        
        return arquivo_excel
    
    def gerar_estatisticas(self):
        """Gera estatísticas gerais dos dados analisados"""
        print("\n" + "=" * 60)
        print("ESTATÍSTICAS GERAIS")
        print("=" * 60)
        
        if self.dados_empresas:
            print(f"\n📊 Total de arquivos processados: {len(self.dados_empresas)}")
            print(f"👥 Total de trabalhadores encontrados: {len(self.dados_trabalhadores)}")
            
            if self.dados_resumo:
                df_resumo = pd.DataFrame(self.dados_resumo)
                print(f"\n💰 Valor total de contribuições: R$ {df_resumo['valor_total_contribuicoes'].sum():,.2f}")
                print(f"💰 Valor total devido previdência: R$ {df_resumo['valor_devido_previdencia'].sum():,.2f}")
                print(f"\n📈 Média de trabalhadores por GFIP: {df_resumo['qtd_trabalhadores'].mean():.1f}")
                print(f"📊 GFIP com mais trabalhadores: {df_resumo['qtd_trabalhadores'].max()}")
                print(f"📊 GFIP com menos trabalhadores: {df_resumo['qtd_trabalhadores'].min()}")
            
            # Competências processadas
            competencias = [d['competencia'] for d in self.dados_empresas if d.get('competencia')]
            if competencias:
                print(f"\n📅 Competências processadas: {len(set(competencias))}")
                print(f"   Primeira: {min(competencias)}")
                print(f"   Última: {max(competencias)}")
        
        print("=" * 60)


def main():
    print("=" * 60)
    print("ANALISADOR DE ARQUIVOS GFIP")
    print("=" * 60)
    
    # Solicita pasta com os arquivos
    print("\nDigite o caminho da pasta contendo os arquivos PDF da GFIP:")
    print("(ou pressione Enter para usar a pasta atual)")
    pasta_entrada = input("> ").strip()
    
    if not pasta_entrada:
        pasta_entrada = "."
    
    if not Path(pasta_entrada).exists():
        print(f"\n❌ Erro: A pasta '{pasta_entrada}' não existe!")
        return
    
    # Cria analisador
    analisador = AnalisadorGFIP()
    
    # Analisa arquivos
    if analisador.analisar_pasta(pasta_entrada):
        # Gera relatórios
        analisador.gerar_relatorios()
        
        # Mostra estatísticas
        analisador.gerar_estatisticas()
        
        print("\n✅ Processo concluído com sucesso!")
        print("\nOs relatórios foram salvos na pasta 'relatorios'")
        print("Você pode abrir o arquivo Excel para visualizar os dados organizados.")
    else:
        print("\n❌ Nenhum arquivo foi processado com sucesso.")


if __name__ == "__main__":
    main()