/**
 * 图表渲染模块
 */
const Charts = {
    // 状态分布饼图
    renderStatusPie(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');

        const labels = {
            'applied': '已投递',
            'read': '已读',
            'replied': '已回复',
            'interview_invited': '约面试',
            'interview_completed': '已面试',
            'rejected': '不合适',
            'offer': '录用',
            'no_response': '无回应'
        };

        const colors = {
            'applied': '#d9d9d9',
            'read': '#69c0ff',
            'replied': '#95de64',
            'interview_invited': '#5cdbd3',
            'interview_completed': '#36cfc9',
            'rejected': '#ff7875',
            'offer': '#73d13d',
            'no_response': '#bfbfbf'
        };

        const entries = Object.entries(data.status_counts || {})
            .filter(([_, count]) => count > 0)
            .sort((a, b) => b[1] - a[1]);

        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: entries.map(([status, _]) => labels[status] || status),
                datasets: [{
                    data: entries.map(([_, count]) => count),
                    backgroundColor: entries.map(([status, _]) => colors[status] || '#999'),
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: {
                            padding: 15,
                            font: { size: 12 }
                        }
                    }
                }
            }
        });
    },

    // 趋势折线图
    renderTrendLine(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');

        // 生成最近30天的日期
        const dates = [];
        const today = new Date();
        for (let i = 29; i >= 0; i--) {
            const d = new Date(today);
            d.setDate(d.getDate() - i);
            dates.push(d.toISOString().split('T')[0]);
        }

        // 模拟数据（实际应从API获取）
        const applyData = dates.map(() => Math.floor(Math.random() * 5));
        const replyData = dates.map(() => Math.floor(Math.random() * 3));

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: dates.map(d => d.slice(5)), // 显示 MM-DD
                datasets: [
                    {
                        label: '投递数',
                        data: applyData,
                        borderColor: '#00b578',
                        backgroundColor: 'rgba(0, 181, 120, 0.1)',
                        fill: true,
                        tension: 0.4
                    },
                    {
                        label: '回复数',
                        data: replyData,
                        borderColor: '#1890ff',
                        backgroundColor: 'rgba(24, 144, 255, 0.1)',
                        fill: true,
                        tension: 0.4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                plugins: {
                    legend: {
                        position: 'top'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        }
                    }
                }
            }
        });
    },

    // 公司规模柱状图
    renderCompanyScaleBar(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');

        // 模拟数据
        const scales = ['0-20人', '20-99人', '100-499人', '500-999人', '1000人以上'];
        const rates = [15, 25, 35, 28, 20]; // 回复率

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: scales,
                datasets: [{
                    label: '回复率 (%)',
                    data: rates,
                    backgroundColor: '#00b578',
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: value => value + '%'
                        }
                    }
                }
            }
        });
    }
};
