from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

c = canvas.Canvas("document.pdf", pagesize=A4)
c.setTitle("Relatorio Financeiro SuperTechIABrazil")
y = 800

def line(t):
    global y
    c.drawString(60, y, t)
    y -= 18

c.setFont("Helvetica-Bold", 14); line("Relatorio Financeiro Confidencial - SuperTechIABrazil"); y -= 8
c.setFont("Helvetica", 11)
line("Razao Social: SuperTechIABrazil Tecnologia e Inovacao Ltda.")
line("CNPJ: 12.345.678/0001-90  |  Sede: Sao Paulo - SP")
line("Setor: Tecnologia / Inteligencia Artificial")
line("Ano de fundacao: 2018  |  Funcionarios: 350")
y -= 10
line("DESEMPENHO FINANCEIRO 2024")
line("O faturamento da Empresa SuperTechIABrazil foi de 10 milhoes de reais.")
line("Margem liquida de 18%, lucro liquido de 1,8 milhoes de reais.")
line("Investimento em P&D: 2,1 milhoes de reais.")
y -= 10
line("OPERACOES")
line("A empresa expandiu suas operacoes para 3 novos paises em 2024:")
line("Argentina, Chile e Mexico. Total de escritorios: 7.")
line("Principais produtos: plataforma de RAG, agente conversacional, copilot fiscal.")
y -= 10
line("CLIENTES")
line("Carteira ativa: 128 clientes corporativos.")
line("Principais segmentos: financeiro, saude, varejo.")
y -= 10
line("PESSOAS")
line("Quadro com 350 colaboradores, 62% em engenharia.")
line("NPS interno: 71. Turnover anual: 8%.")
y -= 10
line("PERSPECTIVAS")
line("Meta de faturamento 2025: 18 milhoes de reais.")
line("Lancamento previsto: plataforma de avaliacao de modelos.")
c.save()
print("document.pdf gerado.")
