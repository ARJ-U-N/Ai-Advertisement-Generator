// ========================================
// DASHBOARD CHARTS & INTERACTIONS
// ========================================

document.addEventListener('DOMContentLoaded', () => {
    const chartCanvas = document.getElementById('usageChart');
    
    if (chartCanvas && typeof Chart !== 'undefined') {
        const ctx = chartCanvas.getContext('2d');
        
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Logos', 'Social', 'Ads', 'Emails', 'Web'],
                datasets: [{
                    label: 'Usage',
                    data: [12, 19, 8, 15, 10],
                    backgroundColor: 'rgba(67, 83, 255, 0.8)',
                    borderColor: 'rgba(67, 83, 255, 1)',
                    borderWidth: 1,
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#a0a0b0' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#a0a0b0' }
                    }
                }
            }
        });
    }
});
