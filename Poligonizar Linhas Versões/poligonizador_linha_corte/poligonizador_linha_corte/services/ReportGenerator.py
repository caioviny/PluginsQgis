
class ReportGenerator:
    """Gerador de relatórios"""
    
    @staticmethod
    def generate_processing_report(relatorio):
        """Gera relatório de processamento"""
        mensagem_partes = []
        
        if relatorio['processadas']:
            mensagem_partes.append(f"✅ {len(relatorio['processadas'])} QUADRA(S) PROCESSADA(S):")
            for item in relatorio['processadas']:
                mensagem_partes.append(f"   • Insc: {item['inscricao']} → {item['lotes']} lote(s)")
            mensagem_partes.append(f"\n📊 TOTAL: {relatorio['total_lotes']} lotes gerados")
        
        if relatorio['ignoradas']:
            mensagem_partes.append(f"\n\n❌ {len(relatorio['ignoradas'])} QUADRA(S) IGNORADA(S):")
            for item in relatorio['ignoradas']:
                mensagem_partes.append(f"   • Insc: {item['inscricao']}")
                mensagem_partes.append(f"     Motivo: {item['motivo']}")
        
        return "\n".join(mensagem_partes)
    
    @staticmethod
    def generate_removal_report(relatorio):
        """Gera relatório de remoção"""
        mensagem_partes = [
            "🗑️  RELATÓRIO DE REMOÇÃO DE LOTES",
            "=" * 50
        ]
        
        if relatorio['processadas']:
            mensagem_partes.append(f"\n✅ {len(relatorio['processadas'])} QUADRA(S) COM LOTES REMOVIDOS:")
            for item in relatorio['processadas']:
                mensagem_partes.append(
                    f"  • Quadra: {item['inscricao']} teve {item['lotes_removidos']} lote(s) removido(s)"
                )
            mensagem_partes.append(f"\n📊 TOTAL: {relatorio['total_removidos']} lotes removidos")
        
        if relatorio['ignoradas']:
            mensagem_partes.append(f"\n\n❌ {len(relatorio['ignoradas'])} QUADRA(S) SEM REMOÇÃO:")
            for item in relatorio['ignoradas']:
                mensagem_partes.append(f"  • Quadra: {item['inscricao']} Motivo: {item['motivo']}")
                print(item['motivo'])
        
        mensagem_partes.extend([
            f"\n{'=' * 50}",
            f"Total de quadras processadas: {len(relatorio['processadas']) + len(relatorio['ignoradas'])}"
        ])
        
        return "\n".join(mensagem_partes)
