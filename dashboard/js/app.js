/**
 * 社招顺顺顺 - 主应用逻辑
 */
const App = {
    // 状态映射
    statusMap: {
        'applied': { text: '已投递', class: 'applied' },
        'read': { text: '已读', class: 'read' },
        'replied': { text: '已回复', class: 'replied' },
        'interview_invited': { text: '约面试', class: 'interview' },
        'interview_completed': { text: '已面试', class: 'interview' },
        'rejected': { text: '不合适', class: 'rejected' },
        'offer': { text: '录用', class: 'offer' },
        'no_response': { text: '无回应', class: 'applied' }
    },

    // 当前状态
    currentPage: 1,
    totalCount: 0,
    filters: {
        status: '',
        company: '',
        salaryMin: '',
        salaryMax: ''
    },
    isFilterOpen: false,

    async init() {
        try {
            await this.loadRecentApplies();
        } catch (error) {
            console.error('初始化失败:', error);
            this.showError('加载数据失败，请刷新重试');
        }
    },

    /**
     * 切换筛选面板
     */
    toggleFilter() {
        this.isFilterOpen = !this.isFilterOpen;
        const panel = document.getElementById('filter-panel');
        const toggle = document.querySelector('.filter-toggle');

        if (this.isFilterOpen) {
            panel.classList.add('active');
            toggle.classList.add('active');
        } else {
            panel.classList.remove('active');
            toggle.classList.remove('active');
        }
    },

    /**
     * 设置状态筛选
     */
    setStatusFilter(btn, status) {
        // 更新UI
        document.querySelectorAll('.status-chip').forEach(chip => {
            chip.classList.remove('active');
        });
        btn.classList.add('active');

        // 更新筛选条件
        this.filters.status = status;
    },

    /**
     * 加载投递记录列表
     */
    async loadRecentApplies(page = 1) {
        this.currentPage = page;
        const limit = 20;
        const offset = (page - 1) * limit;

        // 构建查询参数
        const params = { limit, offset };
        if (this.filters.status) params.status = this.filters.status;
        if (this.filters.company) params.company = this.filters.company;
        if (this.filters.salaryMin) params.salary_min = this.filters.salaryMin;
        if (this.filters.salaryMax) params.salary_max = this.filters.salaryMax;

        try {
            const result = await API.getApplies(params);
            const applies = result.items || result;
            this.totalCount = result.total || applies.length;

            const tbody = document.getElementById('applies-table-body');

            if (applies.length === 0) {
                tbody.innerHTML = this.renderEmptyState();
            } else {
                tbody.innerHTML = applies.map(apply => this.renderApplyRow(apply)).join('');
            }

            // 更新总数显示
            document.getElementById('total-count').textContent = this.totalCount + ' 条';
            document.getElementById('header-total').textContent = this.totalCount;

            // 渲染分页控件
            this.renderPagination(page, applies.length === limit);
        } catch (error) {
            console.error('加载数据失败:', error);
            tbody.innerHTML = '<tr><td colspan="7" class="loading">加载失败，请重试</td></tr>';
        }
    },

    /**
     * 渲染空状态
     */
    renderEmptyState() {
        return '<tr><td colspan="7">' +
            '<div class="empty-state">' +
                '<div class="empty-icon">' +
                    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" style="width:40px;height:40px;">' +
                        '<path d="M9 11l3 3L22 4"/>' +
                        '<path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>' +
                    '</svg>' +
                '</div>' +
                '<h3>暂无投递记录</h3>' +
                '<p>快去 Boss 直聘投递简历吧，祝你早日拿到心仪 offer！</p>' +
            '</div>' +
        '</td></tr>';
    },

    /**
     * 渲染单行数据
     */
    renderApplyRow(apply) {
        const status = this.statusMap[apply.status] || { text: apply.status, class: '' };
        const company = apply.company?.name || apply.company_name || '未知';
        const jobTitle = apply.job_title || '未知职位';
        const salary = apply.salary_range || '-';
        const hrName = apply.hr?.name || apply.hr_name || '-';
        const date = apply.apply_time ? new Date(apply.apply_time).toISOString().slice(0, 16) : '';
        const dateDisplay = apply.apply_time ? this.formatDate(apply.apply_time) : '-';

        // 构建状态下拉框
        let statusSelect = '<select class="status-select" data-id="' + apply.id + '" onchange="App.handleStatusChange(this)">';
        for (const [key, value] of Object.entries(this.statusMap)) {
            const selected = apply.status === key ? ' selected' : '';
            statusSelect += '<option value="' + key + '"' + selected + '>' + value.text + '</option>';
        }
        statusSelect += '</select>';

        return '<tr data-id="' + apply.id + '">' +
            '<td class="col-job"><span class="job-title">' + jobTitle + '</span></td>' +
            '<td class="col-company"><span class="company-name">' + company + '</span></td>' +
            '<td class="col-hr"><span class="hr-name">' + hrName + '</span></td>' +
            '<td class="col-salary"><span class="salary">' + salary + '</span></td>' +
            '<td class="col-status">' + statusSelect + '</td>' +
            '<td class="col-date">' +
                '<div class="date-input-wrapper">' +
                    '<input type="datetime-local" class="date-input" data-id="' + apply.id + '" ' +
                    'value="' + date + '" onchange="App.handleTimeChange(this)">' +
                    '<span class="date-display">' + dateDisplay + '</span>' +
                '</div>' +
            '</td>' +
            '<td class="col-action">' +
                '<button class="btn-save" onclick="App.saveApply(' + apply.id + ')" id="btn-save-' + apply.id + '">保存</button>' +
            '</td>' +
        '</tr>';
    },

    /**
     * 格式化日期
     */
    formatDate(dateStr) {
        const date = new Date(dateStr);
        const now = new Date();
        const diff = now - date;
        const days = Math.floor(diff / (1000 * 60 * 60 * 24));

        if (days === 0) {
            const hours = Math.floor(diff / (1000 * 60 * 60));
            if (hours === 0) {
                const minutes = Math.floor(diff / (1000 * 60));
                return minutes + ' 分钟前';
            }
            return hours + ' 小时前';
        } else if (days === 1) {
            return '昨天';
        } else if (days < 7) {
            return days + ' 天前';
        } else {
            return date.toLocaleDateString('zh-CN', {
                year: 'numeric',
                month: 'short',
                day: 'numeric'
            });
        }
    },

    /**
     * 处理状态变更
     */
    handleStatusChange(select) {
        const id = select.dataset.id;
        this.showSaveButton(id);
    },

    /**
     * 处理时间变更
     */
    handleTimeChange(input) {
        const id = input.dataset.id;
        this.showSaveButton(id);
        // 更新显示文本
        const display = input.parentElement.querySelector('.date-display');
        if (input.value) {
            display.textContent = this.formatDate(input.value);
        }
    },

    /**
     * 显示保存按钮
     */
    showSaveButton(id) {
        const btn = document.getElementById('btn-save-' + id);
        if (btn) {
            btn.classList.add('active');
            btn.textContent = '保存*';
        }
    },

    /**
     * 保存投递记录
     */
    async saveApply(id) {
        const row = document.querySelector('tr[data-id="' + id + '"');
        if (!row) return;

        const statusSelect = row.querySelector('.status-select');
        const dateInput = row.querySelector('.date-input');

        const updates = {};
        if (statusSelect) updates.status = statusSelect.value;
        if (dateInput && dateInput.value) updates.apply_time = dateInput.value;

        try {
            await API.updateApply(id, updates);

            // 更新按钮状态
            const btn = document.getElementById('btn-save-' + id);
            if (btn) {
                btn.classList.remove('active');
                btn.textContent = '已保存';
                setTimeout(() => {
                    btn.textContent = '保存';
                }, 2000);
            }

            // 显示提示
            this.showToast('保存成功');

            // 刷新列表
            this.loadRecentApplies(this.currentPage);
        } catch (error) {
            console.error('保存失败:', error);
            this.showError('保存失败: ' + error.message);
        }
    },

    /**
     * 显示 Toast 提示
     */
    showToast(message) {
        const toast = document.getElementById('toast');
        toast.querySelector('.toast-message').textContent = message;
        toast.classList.add('show');
        setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    },

    /**
     * 更新投递状态
     */
    async updateApplyStatus(id, status) {
        try {
            await API.updateApply(id, { status });
            this.loadRecentApplies(this.currentPage);
        } catch (error) {
            console.error('更新状态失败:', error);
            this.showError('更新状态失败: ' + error.message);
        }
    },

    /**
     * 更新投递时间
     */
    async updateApplyTime(id, time) {
        try {
            await API.updateApply(id, { apply_time: time });
            this.loadRecentApplies(this.currentPage);
        } catch (error) {
            console.error('更新时间失败:', error);
            this.showError('更新时间失败: ' + error.message);
        }
    },

    /**
     * 应用筛选
     */
    applyFilters() {
        this.filters.company = document.getElementById('filter-company').value.trim();
        this.filters.salaryMin = document.getElementById('filter-salary-min').value;
        this.filters.salaryMax = document.getElementById('filter-salary-max').value;

        this.currentPage = 1;
        this.loadRecentApplies(1);

        // 可选：关闭筛选面板
        // this.toggleFilter();
    },

    /**
     * 重置筛选
     */
    resetFilters() {
        // 重置状态芯片
        document.querySelectorAll('.status-chip').forEach(chip => {
            chip.classList.remove('active');
        });
        document.querySelector('.status-chip[data-status=""]').classList.add('active');

        // 重置输入框
        document.getElementById('filter-company').value = '';
        document.getElementById('filter-salary-min').value = '';
        document.getElementById('filter-salary-max').value = '';

        this.filters = {
            status: '',
            company: '',
            salaryMin: '',
            salaryMax: ''
        };

        this.currentPage = 1;
        this.loadRecentApplies(1);
    },

    /**
     * 刷新数据
     */
    refreshData() {
        this.loadRecentApplies(this.currentPage);
    },

    /**
     * 渲染分页控件
     */
    renderPagination(currentPage, hasMore) {
        const pagination = document.getElementById('pagination');
        if (!pagination) return;

        const totalPages = Math.ceil(this.totalCount / 20) || 1;

        let html = '';

        // 上一页按钮
        if (currentPage > 1) {
            html += '<button class="page-btn" onclick="App.loadRecentApplies(' + (currentPage - 1) + ')">上一页</button>';
        } else {
            html += '<button class="page-btn" disabled>上一页</button>';
        }

        // 页码信息
        html += '<span class="page-info">第 ' + currentPage + ' / ' + totalPages + ' 页</span>';

        // 下一页按钮
        if (hasMore || currentPage < totalPages) {
            html += '<button class="page-btn" onclick="App.loadRecentApplies(' + (currentPage + 1) + ')">下一页</button>';
        } else {
            html += '<button class="page-btn" disabled>下一页</button>';
        }

        pagination.innerHTML = html;
    },

    showError(message) {
        alert(message);
    }
};

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    App.init();
});
