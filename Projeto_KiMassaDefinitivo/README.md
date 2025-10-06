# Sistema de Gestão de Massas - Versão Atualizada

## Funcionalidades Implementadas

### 1. Produtos com Tamanhos e Preços
O sistema agora inclui os seguintes produtos conforme solicitado:

- **Massa Tamanho M**: R$ 16,00
- **Massa Tamanho G**: R$ 18,00  
- **Massa Quadrada M**: R$ 22,00
- **Massa Quadrada G**: R$ 22,00

### 2. Sistema de Controle de Estoque
- **Visualização de estoque atual** com status colorido (Verde: Em Estoque, Vermelho: Sem Estoque)
- **Botão "Adicionar"** para incrementar estoque via modal
- **Botão "Salvar"** para alterar diretamente a quantidade no campo de entrada
- **Atualização automática** do estoque quando vendas são realizadas

### 3. Cálculo Automático de Valores
- **Cálculo em tempo real** do valor total baseado na quantidade selecionada
- **Validação de estoque** antes de permitir o pedido
- **Resumo detalhado** mostrando produto, quantidade e valor total
- **Registro completo** de cada pedido com cliente, produtos e valores

### 4. Controle de Vendas
- **Redução automática** do estoque quando um pedido é registrado
- **Validação** para impedir vendas quando não há estoque suficiente
- **Histórico completo** de pedidos com valores calculados

## Como Usar

### Iniciar o Sistema
```bash
cd /home/ubuntu/projeto_massas
python3 app.py
```

### Acessar o Sistema
1. Abra o navegador em `http://127.0.0.1:5000`
2. Faça login com:
   - **Usuário**: ADM
   - **Senha**: 123456

### Gerenciar Estoque
1. Clique em "Ver Estoque" no dashboard
2. Para **adicionar estoque**:
   - Clique no botão "Adicionar" do produto desejado
   - Digite a quantidade a adicionar no modal
   - Clique em "Adicionar" para confirmar
3. Para **alterar estoque diretamente**:
   - Digite a nova quantidade no campo de entrada
   - Clique no botão "Salvar" correspondente

### Criar Pedidos
1. Clique em "Criar Pedido" no dashboard
2. Preencha o nome do cliente
3. Selecione o produto desejado
4. Digite a quantidade (o sistema validará se há estoque suficiente)
5. O valor total será calculado automaticamente
6. Clique em "Registrar Pedido" para finalizar

### Visualizar Pedidos
1. Clique em "Ver Pedidos" no dashboard
2. Visualize todos os pedidos registrados com valores totais

## Arquivos Principais

- `app.py`: Aplicação Flask principal com todas as rotas
- `utils/excel_manager.py`: Gerenciamento de dados em Excel
- `templates/`: Templates HTML das páginas
- `static/css/style.css`: Estilos CSS customizados
- `Produtos_Estoque.xlsx`: Base de dados dos produtos
- `Pedidos.xlsx`: Base de dados dos pedidos

## Melhorias Implementadas

1. **Interface mais intuitiva** com botões específicos para cada ação
2. **Validação robusta** de estoque e dados de entrada
3. **Cálculos automáticos** em tempo real
4. **Feedback visual** com cores e status dos produtos
5. **Modais interativos** para operações de estoque
6. **Responsividade** melhorada para diferentes dispositivos

## Tecnologias Utilizadas

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript
- **Banco de Dados**: Excel (pandas/openpyxl)
- **Estilização**: CSS customizado com design responsivo

O sistema está totalmente funcional e pronto para uso em produção!
