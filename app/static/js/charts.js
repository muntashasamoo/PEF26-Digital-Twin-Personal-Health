// Chart.js helper functions for Digital Twin for Personal Health (Apple Live Telemetry Style)

let charts = {};

function renderSingleLineChart(canvasId, label, labels, data, unit, colorHex, baselineMin, baselineMax) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  if (charts[canvasId]) {
    charts[canvasId].destroy();
  }

  // Smooth vertical gradient fill under the telemetry line
  const gradient = ctx.createLinearGradient(0, 0, 0, 260);
  gradient.addColorStop(0, colorHex + '4D');
  gradient.addColorStop(0.75, colorHex + '12');
  gradient.addColorStop(1, colorHex + '00');

  const lastIdx = Math.max(0, data.length - 1);
  const pointRadii = data.map((_, idx) => (idx === lastIdx ? 5.5 : 2.5));
  const pointBorders = data.map((_, idx) => (idx === lastIdx ? '#FFFFFF' : colorHex));

  const datasets = [
    {
      label: `${label} (${unit})`,
      data: data,
      borderColor: colorHex,
      backgroundColor: gradient,
      borderWidth: 2.5,
      pointRadius: pointRadii,
      pointHoverRadius: 7,
      pointBackgroundColor: colorHex,
      pointBorderColor: pointBorders,
      pointBorderWidth: 2,
      fill: true,
      tension: 0.38
    }
  ];

  // If baseline min/max exist, draw upper/lower horizontal threshold lines
  if (baselineMin !== null && baselineMin !== undefined) {
    datasets.push({
      label: `Baseline Min (${baselineMin} ${unit})`,
      data: labels.map(() => baselineMin),
      borderColor: 'rgba(174, 174, 178, 0.45)',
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
      borderColor: 'rgba(142, 142, 147, 0.55)',
      borderWidth: 1.2,
      borderDash: [5, 5],
      pointRadius: 0,
      fill: false
    });
  }

  // Progressive left-to-right live telemetry sweep animation
  const totalDuration = 1100;
  const delayBetweenPoints = data.length > 1 ? totalDuration / data.length : 0;

  const isLight = document.body.classList.contains('apple-light');
  const tickColor = isLight ? '#6b7280' : '#9ca3af';
  const gridColor = isLight ? 'rgba(15, 23, 42, 0.06)' : 'rgba(255, 255, 255, 0.06)';
  const tooltipBg = isLight ? 'rgba(255, 255, 255, 0.96)' : 'rgba(24, 26, 32, 0.94)';
  const tooltipTitle = isLight ? '#111827' : '#f3f4f6';
  const tooltipBody = isLight ? '#374151' : '#e5e7eb';
  const tooltipBorder = isLight ? '#e5e7eb' : 'rgba(255, 255, 255, 0.14)';

  charts[canvasId] = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: datasets
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: 'index',
        intersect: false
      },
      animation: {
        duration: 900,
        easing: 'easeOutQuart'
      },
      animations: {
        x: {
          type: 'number',
          easing: 'linear',
          duration: delayBetweenPoints,
          from: NaN,
          delay(ctx) {
            if (ctx.type !== 'data' || ctx.xStarted) return 0;
            ctx.xStarted = true;
            return ctx.index * delayBetweenPoints;
          }
        },
        y: {
          type: 'number',
          easing: 'easeOutQuart',
          duration: 450,
          from(ctx) {
            if (ctx.index === 0) return ctx.chart.scales.y.getPixelForValue(0);
            const prev = ctx.chart.getDatasetMeta(ctx.datasetIndex).data[ctx.index - 1];
            return prev ? prev.getProps(['y'], true).y : ctx.chart.scales.y.getPixelForValue(0);
          },
          delay(ctx) {
            if (ctx.type !== 'data' || ctx.yStarted) return 0;
            ctx.yStarted = true;
            return ctx.index * delayBetweenPoints;
          }
        }
      },
      plugins: {
        legend: {
          display: true,
          position: 'top',
          labels: { boxWidth: 10, font: { size: 11 }, color: tickColor, usePointStyle: true }
        },
        tooltip: {
          backgroundColor: tooltipBg,
          titleColor: tooltipTitle,
          bodyColor: tooltipBody,
          borderColor: tooltipBorder,
          borderWidth: 1,
          padding: 10,
          cornerRadius: 12,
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
          ticks: { font: { size: 10 }, color: tickColor, maxRotation: 45 }
        },
        y: {
          grid: { color: gridColor },
          ticks: { font: { size: 10 }, color: tickColor }
        }
      }
    }
  });
}
