import pandas as pd
import os

# Definir os novos produtos conforme especificado pelo usuário
new_products = [
    {"ID": 1, "Nome": "Massa", "Tamanho": "M", "Preco_Unitario": 16.00, "Estoque_Atual": 0},
    {"ID": 2, "Nome": "Massa", "Tamanho": "G", "Preco_Unitario": 18.00, "Estoque_Atual": 0},
    {"ID": 3, "Nome": "Massa Quadrada", "Tamanho": "M", "Preco_Unitario": 22.00, "Estoque_Atual": 0},
    {"ID": 4, "Nome": "Massa Quadrada", "Tamanho": "G", "Preco_Unitario": 30.00, "Estoque_Atual": 0}
]

# Criar DataFrame com os novos produtos
df_products = pd.DataFrame(new_products)

# Salvar no arquivo Excel
excel_file = "/home/ubuntu/projeto_workspace/projeto_massas/Produtos_Estoque.xlsx"

try:
    with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
        df_products.to_excel(writer, sheet_name='Produtos', index=False)
    print("Produtos atualizados com sucesso!")
    print(df_products)
except Exception as e:
    print(f"Erro ao atualizar produtos: {e}")
