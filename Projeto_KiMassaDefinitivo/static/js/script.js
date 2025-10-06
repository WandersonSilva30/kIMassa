
document.addEventListener("DOMContentLoaded", function() {
    const orderForm = document.getElementById("order-form");
    const productionForm = document.getElementById("production-form");

    if (orderForm) {
        orderForm.addEventListener("submit", async function(event) {
            event.preventDefault();

            const clientName = document.getElementById("client-name").value;
            const productId = document.getElementById("product-select").value;
            const quantity = document.getElementById("quantity").value;

            try {
                const response = await fetch("/api/v1/orders", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        cliente: clientName,
                        produto_id: parseInt(productId),
                        quantidade: parseInt(quantity)
                    })
                });

                const result = await response.json();

                if (response.ok) {
                    alert(result.message);
                    orderForm.reset();
                    location.reload(); // Recarrega a página para atualizar os dados
                } else {
                    alert("Erro ao registrar pedido: " + result.error);
                }
            } catch (error) {
                console.error("Erro na requisição:", error);
                alert("Ocorreu um erro ao tentar registrar o pedido.");
            }
        });
    }

    if (productionForm) {
        productionForm.addEventListener("submit", async function(event) {
            event.preventDefault();

            const massasProduzidas = document.getElementById("massas-produzidas").value;
            const sacos10kg = document.getElementById("sacos-10kg").value;
            const sacos20kg = document.getElementById("sacos-20kg").value;

            try {
                const response = await fetch("/api/v1/production", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        massas_produzidas: parseInt(massasProduzidas),
                        sacos_trigo_10kg: parseInt(sacos10kg),
                        sacos_trigo_20kg: parseInt(sacos20kg)
                    })
                });

                const result = await response.json();

                if (response.ok) {
                    alert(result.message);
                    productionForm.reset();
                    location.reload(); // Recarrega a página para atualizar os dados
                } else {
                    alert("Erro ao registrar produção: " + result.error);
                }
            } catch (error) {
                console.error("Erro na requisição:", error);
                alert("Ocorreu um erro ao tentar registrar a produção.");
            }
        });
    }
});

async function markAsPaid(orderId) {
    if (confirm("Deseja realmente marcar este pedido como pago?")) {
        try {
            const response = await fetch(`/api/v1/orders/${orderId}/payment`, {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    status: "Pago"
                })
            });

            const result = await response.json();

            if (response.ok) {
                alert(result.message);
                location.reload(); // Recarrega a página para atualizar os dados
            } else {
                alert("Erro ao atualizar status de pagamento: " + result.error);
            }
        } catch (error) {
            console.error("Erro na requisição:", error);
            alert("Ocorreu um erro ao tentar atualizar o status de pagamento.");
        }
    }
}

