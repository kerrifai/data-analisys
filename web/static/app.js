Chart.defaults.font.family = '"Segoe UI", system-ui';

/* Utilidad para llamar a la API */
async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) return null;
  return await res.json();
}

/* ------------------- KPIs ------------------- */
async function loadKPIs() {
  const data = await fetchJSON("/api/monthly-growth");
  if (!data || !data.sales) return;

  const ventasTotales = data.sales.reduce((acc, v) => acc + (v || 0), 0);
  const crecimiento = data.growth_pct[data.growth_pct.length - 1] || 0;

  const clientes = 200;
  const ticket = ventasTotales / clientes;

  document.getElementById("kpiTotalSales").innerText =
    ventasTotales.toLocaleString("es-ES", { style: "currency", currency: "EUR" });

  document.getElementById("kpiGrowth").innerText =
    crecimiento.toFixed(1) + " %";

  document.getElementById("kpiClients").innerText =
    clientes.toLocaleString("es-ES");

  document.getElementById("kpiAvg").innerText =
    ticket.toLocaleString("es-ES", { style: "currency", currency: "EUR" });
}

/* ------------------- GRÁFICO 1 ------------------- */
async function renderMonthlyChart() {
  const data = await fetchJSON("/api/monthly-growth");
  if (!data) return;

  new Chart(document.getElementById("chartMonthly"), {
    type: "bar",
    data: {
      labels: data.labels,
      datasets: [
        {
          type: "bar",
          label: "Ventas mensuales",
          backgroundColor: "rgba(0,123,255,0.6)",
          borderRadius: 6,
          data: data.sales
        },
        {
          type: "line",
          label: "Crecimiento %",
          borderColor: "#ff6f61",
          backgroundColor: "rgba(255,111,97,0.25)",
          tension: 0.25,
          data: data.growth_pct,
          yAxisID: "y1"
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      scales: {
        y: {
          title: { display: true, text: "Ventas (€)" },
          ticks: {
            callback: v => v.toLocaleString("es-ES")
          }
        },
        y1: {
          position: "right",
          grid: { drawOnChartArea: false },
          ticks: { callback: v => v + " %" }
        }
      },
      plugins: {
        tooltip: {
          callbacks: {
            label: ctx => {
              if (ctx.dataset.label.includes("Ventas"))
                return `${ctx.dataset.label}: ${ctx.raw.toLocaleString("es-ES")} €`;
              return `${ctx.dataset.label}: ${ctx.raw.toFixed(1)} %`;
            }
          }
        }
      }
    }
  });
}

/* ------------------- GRÁFICOS RESTO (idéntico a versión anterior) ------------------- */
async function renderCategoryChart() {
  const d = await fetchJSON("/api/category-sales");
  if (!d) return;

  new Chart(document.getElementById("chartCategory"), {
    type: "bar",
    data: {
      labels: d.labels,
      datasets: [{
        label: "Ventas",
        data: d.sales,
        backgroundColor: "rgba(0,123,255,0.7)",
        borderRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          ticks: {
            callback: v => v.toLocaleString("es-ES")
          }
        }
      }
    }
  });
}

async function renderSegmentChart() {
  const d = await fetchJSON("/api/segment-sales");
  if (!d) return;

  new Chart(document.getElementById("chartSegment"), {
    type: "bar",
    data: {
      labels: d.labels,
      datasets: [
        {
          label: "Ingresos",
          data: d.revenue,
          backgroundColor: "rgba(0,123,255,0.75)",
          borderRadius: 6
        },
        {
          label: "Clientes",
          data: d.customers,
          backgroundColor: "rgba(0,200,140,0.7)",
          borderRadius: 6
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          ticks: { callback: v => v.toLocaleString("es-ES") }
        }
      }
    }
  });
}

async function renderTopCustomersChart() {
  const d = await fetchJSON("/api/top-customers");
  if (!d) return;

  new Chart(document.getElementById("chartTopCustomers"), {
    type: "bar",
    data: {
      labels: d.labels,
      datasets: [{
        label: "Ventas",
        data: d.sales,
        backgroundColor: "rgba(0,123,255,0.75)",
        borderRadius: 6
      }]
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { ticks: { callback: v => v.toLocaleString("es-ES") } }
      }
    }
  });
}

/* ----------- INICIALIZACIÓN ----------- */
document.addEventListener("DOMContentLoaded", async () => {
  await loadKPIs();
  await renderMonthlyChart();
  await renderCategoryChart();
  await renderSegmentChart();
  await renderTopCustomersChart();
});
