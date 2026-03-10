/**
 * 主应用逻辑
 */
const App = {
    async init() {
        try {
            await this.loadOverview();
            await this.loadRecentApplies();
            this.initCharts();
        } catch (error) {
            console.error('初始化失败:', error);
            this.showError('加载数据失败，请刷新重试');
        }
    },

    async loadOverview() {
        const data = await API.getOverview();

        // 更新统计卡片
        document.getElementById('total-count').textContent = data.total_applies;
        document.getElementById('reply-rate').textContent =
            (data.reply_rate * 100).toFixed(1) + '%';
        document.getElementById('interview-rate').textContent =
            (data.interview_rate * 100).toFixed(1) + '%';
        document.getElementById('offer-count').textContent =
            data.status_counts?.offer || 0;

        return data;
    },

    async loadRecentApplies() {
        const applies = await API.getApplies({ limit: 10 });
        const tbody = document.getElementById('applies-table-body');

        const statusMap = {
            'applied': { text: '已投递', class: 'applied' },
            'read': { text: '已读', class: 'read' },
            'replied': { text: '已回复', class: 'replied' },
            'interview_invited': { text: '约面试', class: 'interview' },
            'interview_completed': { text: '已面试', class: 'interview' },
            'rejected': { text: '不合适', class: 'rejected' },
            'offer': { text: '录用', class: 'offer' },
            'no_response': { text: '无回应', class: 'applied' }
        };

        tbody.innerHTML = applies.map(apply => {
            const status = statusMap[apply.status] || { text: apply.status, class: '' };
            const company = apply.company?.name || '未知';
            const salary = apply.salary_range || '-';
            const date = new Date(apply.apply_time).toLocaleDateString();

            return '<tr>' +
                '<td>' + apply.job_title + '</td>' +
                '<td>' + company + '</td>' +
                '<td>' + salary + '</td>' +
                '<td><span class="status-badge ' + status.class + '">' + status.text + '</span></td>' +
                '<td>' + date + '</td>' +
            '</tr>';
        }).join('');
    },

    initCharts() {
        // 加载图表数据并渲染
        API.getOverview().then(data => {
            Charts.renderStatusPie('status-chart', data);
            Charts.renderTrendLine('trend-chart', data);
            Charts.renderCompanyScaleBar('company-chart', data);
        });
    },

    showError(message) {
        // 简单的错误提示
        alert(message);
    }
};

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    App.init();
});
