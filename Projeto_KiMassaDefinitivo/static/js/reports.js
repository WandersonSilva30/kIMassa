
document.addEventListener("DOMContentLoaded", function() {
    async function fetchDailyReports() {
        try {
            const response = await fetch("/api/v1/reports/daily");
            const reports = await response.json();
            const tableBody = document.getElementById("daily-reports-table").querySelector("tbody");
            tableBody.innerHTML = ""; // Limpa o conteúdo existente

            reports.forEach(report => {
                const row = tableBody.insertRow();
                row.insertCell().textContent = report.Data;
                row.insertCell().textContent = `R$ ${report.Total_Vendas_Dia.toFixed(2)}`;
            });
        } catch (error) {
            console.error("Erro ao buscar relatórios diários:", error);
            alert("Ocorreu um erro ao carregar os relatórios diários.");
        }
    }

    async function fetchMonthlyReports() {
        try {
            const response = await fetch("/api/v1/reports/monthly");
            const reports = await response.json();
            const tableBody = document.getElementById("monthly-reports-table").querySelector("tbody");
            tableBody.innerHTML = ""; // Limpa o conteúdo existente

            reports.forEach(report => {
                const row = tableBody.insertRow();
                row.insertCell().textContent = report.Mes_Ano;
                row.insertCell().textContent = `R$ ${report.Total_Vendas_Mes.toFixed(2)}`;
            });
        } catch (error) {
            console.error("Erro ao buscar relatórios mensais:", error);
            alert("Ocorreu um erro ao carregar os relatórios mensais.");
        }
    }

    fetchDailyReports();
    fetchMonthlyReports();
});

