Chart.defaults.font.family = '"Segoe UI", system-ui';

/* Utilidad genérica */
async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) {
    console.error('Error al llamar a', url);
    return null;
  }
  return await res.json();
}

/* =============== KPIs =============== */
async function loadKPIs() {
  const data = await fetchJSON('/api/monthly-growth');
  if (!data || !data.sales || data.sales.length === 0) return;

  const ventasTotales = data.sales.reduce((acc, v) => acc + (v || 0), 0);
  const crecimiento = data.growth_pct[data.growth_pct.length - 1] || 0;
  const clientes = 200;
  const ticket = ventasTotales / clientes;

  document.getElementById('kpiTotalSales').innerText =
    ventasTotales.toLocaleString('es-ES', { style: 'currency', currency: 'EUR' });

  document.getElementById('kpiGrowth').innerText =
    crecimiento.toFixed(1) + ' %';

  document.getElementById('kpiClients').innerText =
    clientes.toLocaleString('es-ES');

  document.getElementById('kpiAvg').innerText =
    ticket.toLocaleString('es-ES', { style: 'currency', currency: 'EUR' });
}

/* =============== GRÁFICO 1: Ventas mensuales + crecimiento =============== */
async function renderMonthlyChart() {
  const data = await fetchJSON('/api/monthly-growth');
  if (!data) return;

  const ctx = document.getElementById('chartMonthly');

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: data.labels,
      datasets: [
        {
          type: 'bar',
          label: 'Ventas mensuales',
          data: data.sales,
          backgroundColor: 'rgba(0,123,255,0.6)',
          borderRadius: 6,
          maxBarThickness: 32,
          yAxisID: 'y'
        },
        {
          type: 'line',
          label: 'Crecimiento %',
          data: data.growth_pct,
          borderColor: '#ff6f61',
          backgroundColor: 'rgba(255,111,97,0.25)',
          tension: 0.25,
          yAxisID: 'y1'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      scales: {
        y: {
          title: { display: true, text: 'Ventas (€)' },
          ticks: { callback: v => v.toLocaleString('es-ES') }
        },
        y1: {
          position: 'right',
          grid: { drawOnChartArea: false },
          ticks: { callback: v => v + ' %' }
        }
      },
      plugins: {
        tooltip: {
          callbacks: {
            label: ctx => {
              const label = ctx.dataset.label || '';
              const value = ctx.raw;
              if (label.includes('Ventas')) {
                return label + ': ' + value.toLocaleString('es-ES') + ' €';
              }
              return label + ': ' + value.toFixed(1) + ' %';
            }
          }
        }
      }
    }
  });
}

/* =============== GRÁFICO 2: Ventas por categoría (importe) =============== */
async function renderCategorySalesChart() {
  const data = await fetchJSON('/api/category-sales');
  if (!data) return;

  const ctx = document.getElementById('chartCategory');

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: data.labels,
      datasets: [
        {
          label: 'Ventas (€)',
          data: data.sales,
          backgroundColor: 'rgba(0,123,255,0.7)',
          borderRadius: 6,
          maxBarThickness: 40
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          title: { display: true, text: 'Ventas (€)' },
          ticks: { callback: v => v.toLocaleString('es-ES') }
        }
      },
      plugins: {
        tooltip: {
          callbacks: {
            label: ctx =>
              'Ventas: ' + ctx.raw.toLocaleString('es-ES') + ' €'
          }
        }
      }
    }
  });
}

/* =============== GRÁFICO 3: Ventas por segmento (ingresos / clientes) =============== */
async function renderSegmentChart() {
  const data = await fetchJSON('/api/segment-sales');
  if (!data) return;

  const ctx = document.getElementById('chartSegment');

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: data.labels,
      datasets: [
        {
          label: 'Ingresos',
          data: data.revenue,
          backgroundColor: 'rgba(0,123,255,0.75)',
          borderRadius: 6
        },
        {
          label: 'Clientes',
          data: data.customers,
          backgroundColor: 'rgba(0,200,140,0.7)',
          borderRadius: 6
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      scales: {
        y: {
          title: { display: true, text: 'Ingresos / nº clientes' },
          ticks: { callback: v => v.toLocaleString('es-ES') }
        }
      }
    }
  });
}

/* =============== GRÁFICO 4: Top clientes por ventas (importe) =============== */
async function renderTopCustomersChart() {
  const data = await fetchJSON('/api/top-customers');
  if (!data) return;

  const ctx = document.getElementById('chartTopCustomers');

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: data.labels,
      datasets: [
        {
          label: 'Ventas',
          data: data.sales,
          backgroundColor: 'rgba(0,123,255,0.75)',
          borderRadius: 6,
          maxBarThickness: 24
        }
      ]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          title: { display: true, text: 'Ventas (€)' },
          ticks: { callback: v => v.toLocaleString('es-ES') }
        }
      }
    }
  });
}

/* =============== NUEVO GRÁFICO 5: Unidades vendidas por categoría =============== */
async function renderCategoryUnitsChart() {
  const data = await fetchJSON('/api/category-sales');
  if (!data) return;

  const ctx = document.getElementById('chartCategoryUnits');

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: data.labels,
      datasets: [
        {
          label: 'Unidades',
          data: data.units,
          backgroundColor: 'rgba(0,180,255,0.7)',
          borderRadius: 6,
          maxBarThickness: 40
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          title: { display: true, text: 'Unidades vendidas' },
          ticks: { callback: v => v.toLocaleString('es-ES') }
        }
      }
    }
  });
}

/* =============== NUEVO GRÁFICO 6: Peso de cada segmento en el total (%) =============== */
async function renderSegmentShareChart() {
  const data = await fetchJSON('/api/segment-sales');
  if (!data) return;

  const ctx = document.getElementById('chartSegmentShare');

  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: data.labels,
      datasets: [
        {
          label: '% ingresos',
          data: data.share_pct,
          backgroundColor: [
            'rgba(0,123,255,0.8)',
            'rgba(0,200,140,0.8)',
            'rgba(255,193,7,0.8)',
            'rgba(255,111,97,0.8)',
            'rgba(153,102,255,0.8)'
          ]
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        tooltip: {
          callbacks: {
            label: ctx =>
              ctx.label + ': ' + ctx.raw.toFixed(1) + ' %'
          }
        }
      }
    }
  });
}

/* =============== NUEVO GRÁFICO 7: Margen por cliente (Top) =============== */
async function renderCustomerMarginChart() {
  const data = await fetchJSON('/api/top-customers');
  if (!data) return;

  const ctx = document.getElementById('chartCustomerMargin');

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: data.labels,
      datasets: [
        {
          label: 'Margen (€)',
          data: data.margin,
          backgroundColor: 'rgba(40,167,69,0.75)',
          borderRadius: 6,
          maxBarThickness: 24
        }
      ]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          title: { display: true, text: 'Margen (€)' },
          ticks: { callback: v => v.toLocaleString('es-ES') }
        }
      },
      plugins: {
        tooltip: {
          callbacks: {
            label: ctx =>
              'Margen: ' +
              ctx.raw.toLocaleString('es-ES') +
              ' € (' +
              data.margin_pct[ctx.dataIndex].toFixed(1) +
              ' %)'
          }
        }
      }
    }
  });
}

/* =============== INIT =============== */
document.addEventListener('DOMContentLoaded', async () => {
  await loadKPIs();

  await renderMonthlyChart();
  await renderCategorySalesChart();
  await renderSegmentChart();
  await renderTopCustomersChart();

  await renderCategoryUnitsChart();
  await renderSegmentShareChart();
  await renderCustomerMarginChart();
});
