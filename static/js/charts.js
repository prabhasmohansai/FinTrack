/* charts.js - Chart.js implementations for dashboards and reports */

document.addEventListener('DOMContentLoaded', () => {
    Chart.defaults.font.family = "'Outfit', sans-serif";
    Chart.defaults.font.size = 12;

    const getThemeColors = () => {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        return {
            text: isDark ? '#94a3b8' : '#475569',
            grid: isDark ? 'rgba(51, 65, 85, 0.2)' : 'rgba(226, 232, 240, 0.8)',
            tooltipBg: isDark ? '#0f172a' : '#ffffff',
            tooltipText: isDark ? '#f8fafc' : '#0f172a',
            border: isDark ? '#1e293b' : '#e2e8f0'
        };
    };

    let activeCharts = [];

    const chartPalette = [
        '#6366f1', // Indigo
        '#10b981', // Emerald
        '#ef4444', // Rose
        '#f59e0b', // Amber
        '#06b6d4', // Cyan
        '#ec4899', // Pink
        '#8b5cf6', // Violet
        '#f97316', // Orange
        '#3b82f6'  // Blue
    ];

    // --- DASHBOARD CHARTS ---
    if (window.chartData) {
        const colors = getThemeColors();
        const data = window.chartData;
        
        const ieCtx = document.getElementById('incomeExpenseChart');
        if (ieCtx) {
            const barChart = new Chart(ieCtx, {
                type: 'bar',
                data: {
                    labels: ['Incomes', 'Expenses'],
                    datasets: [{
                        label: 'Cash Flow (₹)',
                        data: [data.totalIncome, data.totalExpense],
                        backgroundColor: ['#10b981', '#ef4444'],
                        borderRadius: 8,
                        borderWidth: 0,
                        barThickness: 50
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            backgroundColor: colors.tooltipBg,
                            titleColor: colors.tooltipText,
                            bodyColor: colors.tooltipText,
                            borderColor: colors.border,
                            borderWidth: 1
                        }
                    },
                    scales: {
                        y: {
                            grid: { color: colors.grid },
                            ticks: { color: colors.text }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { color: colors.text }
                        }
                    }
                }
            });
            activeCharts.push(barChart);
        }

        const catCtx = document.getElementById('categoryChart');
        if (catCtx && data.categories && Object.keys(data.categories).length > 0) {
            const labels = Object.keys(data.categories);
            const values = Object.values(data.categories);
            
            const doughnutChart = new Chart(catCtx, {
                type: 'doughnut',
                data: {
                    labels: labels,
                    datasets: [{
                        data: values,
                        backgroundColor: chartPalette.slice(0, labels.length),
                        borderWidth: 2,
                        borderColor: colors.tooltipBg
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                color: colors.text,
                                boxWidth: 12,
                                padding: 15
                            }
                        },
                        tooltip: {
                            backgroundColor: colors.tooltipBg,
                            titleColor: colors.tooltipText,
                            bodyColor: colors.tooltipText,
                            borderColor: colors.border,
                            borderWidth: 1
                        }
                    },
                    cutout: '65%'
                }
            });
            activeCharts.push(doughnutChart);
        }
    }

    // --- REPORTS CHARTS ---
    if (window.reportData) {
        const colors = getThemeColors();
        const repData = window.reportData;

        const repIncCtx = document.getElementById('reportIncomeChart');
        if (repIncCtx && repData.incomes && Object.keys(repData.incomes).length > 0) {
            const labels = Object.keys(repData.incomes);
            const values = Object.values(repData.incomes);

            const rIncChart = new Chart(repIncCtx, {
                type: 'pie',
                data: {
                    labels: labels,
                    datasets: [{
                        data: values,
                        backgroundColor: chartPalette.slice(0, labels.length),
                        borderWidth: 1,
                        borderColor: colors.tooltipBg
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: { color: colors.text, boxWidth: 10 }
                        },
                        tooltip: {
                            backgroundColor: colors.tooltipBg,
                            titleColor: colors.tooltipText,
                            bodyColor: colors.tooltipText,
                            borderColor: colors.border,
                            borderWidth: 1
                        }
                    }
                }
            });
            activeCharts.push(rIncChart);
        }

        const repExpCtx = document.getElementById('reportExpenseChart');
        if (repExpCtx && repData.expenses && Object.keys(repData.expenses).length > 0) {
            const labels = Object.keys(repData.expenses);
            const values = Object.values(repData.expenses);

            const rExpChart = new Chart(repExpCtx, {
                type: 'doughnut',
                data: {
                    labels: labels,
                    datasets: [{
                        data: values,
                        backgroundColor: chartPalette.slice(0, labels.length),
                        borderWidth: 1,
                        borderColor: colors.tooltipBg
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: { color: colors.text, boxWidth: 10 }
                        },
                        tooltip: {
                            backgroundColor: colors.tooltipBg,
                            titleColor: colors.tooltipText,
                            bodyColor: colors.tooltipText,
                            borderColor: colors.border,
                            borderWidth: 1
                        }
                    },
                    cutout: '50%'
                }
            });
            activeCharts.push(rExpChart);
        }
    }

    document.addEventListener('themeChanged', (e) => {
        const newColors = getThemeColors();
        activeCharts.forEach(chart => {
            if (chart.options.plugins.tooltip) {
                chart.options.plugins.tooltip.backgroundColor = newColors.tooltipBg;
                chart.options.plugins.tooltip.titleColor = newColors.tooltipText;
                chart.options.plugins.tooltip.bodyColor = newColors.tooltipText;
                chart.options.plugins.tooltip.borderColor = newColors.border;
            }

            if (chart.options.plugins.legend && chart.options.plugins.legend.labels) {
                chart.options.plugins.legend.labels.color = newColors.text;
            }

            if (chart.options.scales) {
                if (chart.options.scales.x) {
                    chart.options.scales.x.ticks.color = newColors.text;
                }
                if (chart.options.scales.y) {
                    chart.options.scales.y.ticks.color = newColors.text;
                    chart.options.scales.y.grid.color = newColors.grid;
                }
            }

            if (chart.data.datasets && chart.data.datasets.length > 0) {
                chart.data.datasets.forEach(dataset => {
                    if (dataset.borderColor && chart.config.type !== 'bar') {
                        dataset.borderColor = newColors.tooltipBg;
                    }
                });
            }

            chart.update();
        });
    });
});
