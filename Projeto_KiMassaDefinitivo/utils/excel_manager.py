import pandas as pd
from datetime import datetime
import os

class ExcelManager:
    def __init__(self, base_path="."):
        self.base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
        self.products_file = os.path.join(self.base_path, "Produtos_Estoque.xlsx")
        self.orders_file = os.path.join(self.base_path, "Pedidos_Pagamentos.xlsx")
        self.consumption_file = os.path.join(self.base_path, "Consumo_Trigo.xlsx")
        self.reports_file = os.path.join(self.base_path, "Relatorios_Vendas.xlsx")

    # ----------------------------------------------------------------------
    # Leitura e gravação de planilhas
    # ----------------------------------------------------------------------
    def _read_excel(self, file_path, sheet_name, columns=None):
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            if df.empty and columns:
                return pd.DataFrame(columns=columns)
            return df
        except FileNotFoundError:
            print(f"⚠️ Arquivo não encontrado: {file_path}")
            if columns:
                return pd.DataFrame(columns=columns)
            return pd.DataFrame()
        except Exception as e:
            print(f"⚠️ Erro ao ler {file_path} ({sheet_name}): {e}")
            if columns:
                return pd.DataFrame(columns=columns)
            return pd.DataFrame()

    def _write_excel(self, df, file_path, sheet_name, mode="w"):
        try:
            with pd.ExcelWriter(
                file_path,
                engine="openpyxl",
                mode=mode,
                if_sheet_exists="replace" if mode == "a" else None
            ) as writer:
                df.to_excel(writer, sheet_name=sheet_name, index=False)
            return True
        except Exception as e:
            print(f"⚠️ Erro ao escrever em {file_path} ({sheet_name}): {e}")
            return False

    # ----------------------------------------------------------------------
    # Produtos
    # ----------------------------------------------------------------------
    def get_products(self):
        return self._read_excel(
            self.products_file,
            "Produtos",
            columns=["ID", "Nome", "Tamanho", "Preco_Unitario", "Estoque_Atual"]
        )

    def get_product_by_id(self, product_id):
        """Busca um produto pelo ID, garantindo comparação segura de tipos."""
        df = self.get_products()
        if df.empty:
            print("⚠️ Nenhum produto encontrado na planilha.")
            return None

        try:
            product_id = int(product_id)
        except ValueError:
            print(f"⚠️ ID inválido recebido: {product_id}")
            return None

        # Garante que a coluna ID é numérica
        df["ID"] = pd.to_numeric(df["ID"], errors="coerce")

        product = df.loc[df["ID"] == product_id]
        if not product.empty:
            return product.iloc[0].to_dict()

        print(f"⚠️ Produto com ID {product_id} não encontrado.")
        return None

    def update_product_stock(self, product_id, quantity_sold):
        """Atualiza o estoque subtraindo a quantidade vendida."""
        df = self.get_products()
        if df.empty:
            return False

        try:
            product_id = int(product_id)
        except ValueError:
            return False

        df["ID"] = pd.to_numeric(df["ID"], errors="coerce")

        idx = df[df["ID"] == product_id].index
        if not idx.empty:
            current_stock = df.loc[idx[0], "Estoque_Atual"]
            if current_stock >= quantity_sold:
                df.loc[idx[0], "Estoque_Atual"] -= quantity_sold
                return self._write_excel(df, self.products_file, "Produtos")
            else:
                print(f"⚠️ Estoque insuficiente para o produto ID {product_id}.")
                return False
        return False

    def add_product_stock(self, product_id, quantity_produced):
        df = self.get_products()
        if df.empty:
            return False

        try:
            product_id = int(product_id)
        except ValueError:
            return False

        df["ID"] = pd.to_numeric(df["ID"], errors="coerce")

        idx = df[df["ID"] == product_id].index
        if not idx.empty:
            df.loc[idx[0], "Estoque_Atual"] += quantity_produced
            return self._write_excel(df, self.products_file, "Produtos")
        return False

    def set_product_stock(self, product_id, new_quantity):
        df = self.get_products()
        if df.empty:
            return False

        try:
            product_id = int(product_id)
        except ValueError:
            return False

        df["ID"] = pd.to_numeric(df["ID"], errors="coerce")

        idx = df[df["ID"] == product_id].index
        if not idx.empty:
            df.loc[idx[0], "Estoque_Atual"] = new_quantity
            return self._write_excel(df, self.products_file, "Produtos")
        return False

    # ----------------------------------------------------------------------
    # Pedidos e Pagamentos
    # ----------------------------------------------------------------------
    def get_orders(self):
        return self._read_excel(
            self.orders_file,
            "Pedidos",
            columns=[
                "ID_Pedido", "Cliente", "Produto_ID", "Nome_Produto",
                "Quantidade", "Preco_Unitario", "Valor_Total",
                "Data_Pedido", "Status_Pagamento", "Data_Pagamento"
            ]
        )

    def add_order(self, order_data):
        df = self.get_orders()
        if df.empty:
            order_data["ID_Pedido"] = 1
            df = pd.DataFrame([order_data])
        else:
            order_data["ID_Pedido"] = int(df["ID_Pedido"].max()) + 1
            df = pd.concat([df, pd.DataFrame([order_data])], ignore_index=True)
        return self._write_excel(df, self.orders_file, "Pedidos")

    def update_order_payment_status(self, order_id, status, payment_date=None):
        df = self.get_orders()
        if df.empty:
            return False

        df["ID_Pedido"] = pd.to_numeric(df["ID_Pedido"], errors="coerce")
        idx = df[df["ID_Pedido"] == int(order_id)].index

        if not idx.empty:
            df.loc[idx[0], "Status_Pagamento"] = status
            df.loc[idx[0], "Data_Pagamento"] = payment_date if payment_date else ""
            return self._write_excel(df, self.orders_file, "Pedidos")
        return False

    # ----------------------------------------------------------------------
    # Consumo de trigo / Produção
    # ----------------------------------------------------------------------
    def get_consumption(self):
        return self._read_excel(
            self.consumption_file,
            "Consumo",
            columns=["ID_Registro", "Data", "Massas_Produzidas", "Sacos_Trigo_10kg", "Sacos_Trigo_20kg"]
        )

    def add_consumption_record(self, consumption_data):
        df = self.get_consumption()
        if df.empty:
            consumption_data["ID_Registro"] = 1
            df = pd.DataFrame([consumption_data])
        else:
            consumption_data["ID_Registro"] = int(df["ID_Registro"].max()) + 1
            df = pd.concat([df, pd.DataFrame([consumption_data])], ignore_index=True)
        return self._write_excel(df, self.consumption_file, "Consumo")

    # ----------------------------------------------------------------------
    # Relatórios de vendas
    # ----------------------------------------------------------------------
    def get_daily_reports(self):
        return self._read_excel(self.reports_file, "Diario", columns=["Data", "Total_Vendas_Dia"])

    def get_monthly_reports(self):
        return self._read_excel(self.reports_file, "Mensal", columns=["Mes_Ano", "Total_Vendas_Mes"])

    def update_daily_sales(self, date, total_sales):
        df_daily = self.get_daily_reports()
        date_str = date.strftime("%Y-%m-%d")
        if df_daily.empty:
            df_daily = pd.DataFrame([{"Data": date_str, "Total_Vendas_Dia": total_sales}])
        else:
            idx = df_daily[df_daily["Data"] == date_str].index
            if not idx.empty:
                df_daily.loc[idx[0], "Total_Vendas_Dia"] += total_sales
            else:
                df_daily = pd.concat([
                    df_daily,
                    pd.DataFrame([{"Data": date_str, "Total_Vendas_Dia": total_sales}])
                ], ignore_index=True)
        return self._write_excel(df_daily, self.reports_file, "Diario")

    def update_monthly_sales(self, month_year, total_sales):
        df_monthly = self.get_monthly_reports()
        if df_monthly.empty:
            df_monthly = pd.DataFrame([{"Mes_Ano": month_year, "Total_Vendas_Mes": total_sales}])
        else:
            idx = df_monthly[df_monthly["Mes_Ano"] == month_year].index
            if not idx.empty:
                df_monthly.loc[idx[0], "Total_Vendas_Mes"] += total_sales
            else:
                df_monthly = pd.concat([
                    df_monthly,
                    pd.DataFrame([{"Mes_Ano": month_year, "Total_Vendas_Mes": total_sales}])
                ], ignore_index=True)
        return self._write_excel(df_monthly, self.reports_file, "Mensal")

