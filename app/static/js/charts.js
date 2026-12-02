// Chart.js helper functions for Digital Twin for Personal Health

let charts = {};

function renderSingleLineChart(canvasId, label, labels, data, unit, colorHex, baselineMin, baselineMax) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  if (charts[canvasId]) {
    charts[canvasId].destroy();
  }

  const datasets = [
    {
      label: `${label} (${unit})`,
      data: data,
      borderColor: colorHex,
      backgroundColor: colorHex + '15',
      borderWidth: 2,
      pointRadius: 3,
      pointHoverRadius: 6,
      fill: true,
      tension: 0.3
    }
  ];

  // If baseline min/max exist, draw upper/lower horizontal threshold lines
  if (baselineMin !== null && baselineMin !== undefined) {
    datasets.push({
      label: `Baseline Min (${baselineMin} ${unit})`,
      data: labels.map(() => baselineMin),
      borderColor: '#94a3b8',
      borderWidth: 1.2,
      borderDash: [5, 5],
      pointRadius: 0,
      fill: false
    });
  }
  if (baselineMax !== null && baselineMax !== undefined) {
    datasets.push({
      label: `Baseline Max (${baselineMax} ${unit})`,
      data: labels.map(() => baselineMax),
      borderColor: '#64748b',
      borderWidth: 1.2,
      borderDash: [5, 5],
      pointRadius: 0,
      fill: false
    });
  }

  charts[canvasId] = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: datasets
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: true,
          position: 'top',
          labels: { boxWidth: 10, font: { size: 11 }, color: '#AEAEB2' }
        },
        tooltip: {
          backgroundColor: 'rgba(28, 28, 32, 0.92)',
          titleColor: '#F5F5F7',
          bodyColor: '#E5E5EA',
          borderColor: 'rgba(255, 255, 255, 0.14)',
          borderWidth: 1,
          padding: 10,
          cornerRadius: 10,
          callbacks: {
            label: function(context) {
              return `${context.dataset.label}: ${context.parsed.y} ${unit}`;
            }
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { font: { size: 10 }, color: '#8E8E93', maxRotation: 45 }
        },
        y: {
          grid: { color: 'rgba(255, 255, 255, 0.06)' },
          ticks: { font: { size: 10 }, color: '#8E8E93' }
        }
      }
    }
  });
}
