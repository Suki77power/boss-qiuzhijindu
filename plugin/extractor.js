/**
 * 数据提取模块
 * 负责从 boss 直聘页面提取结构化数据
 */

const Extractor = {
    /**
     * 提取沟通列表中的所有投递信息
     */
    extractChatList() {
        const items = [];
        const chatItems = document.querySelectorAll('.chat-item');

        chatItems.forEach(item => {
            try {
                const apply = this.extractChatItem(item);
                if (apply) {
                    items.push(apply);
                }
            } catch (e) {
                console.error('提取单个项目失败:', e);
            }
        });

        return items;
    },

    /**
     * 提取单个沟通项目
     */
    extractChatItem(item) {
        // 职位名称
        const jobTitleEl = item.querySelector('.job-name, .title-text');
        if (!jobTitleEl) return null;

        const jobTitle = jobTitleEl.textContent.trim();

        // 公司名称
        const companyEl = item.querySelector('.company-name, .sub-title');
        const companyName = companyEl ? companyEl.textContent.trim() : '';

        // 薪资
        const salaryEl = item.querySelector('.salary');
        const salaryRange = salaryEl ? salaryEl.textContent.trim() : '';

        // 解析薪资范围
        const { salaryMin, salaryMax } = this.parseSalary(salaryRange);

        // 地点
        const locationEl = item.querySelector('.location');
        const location = locationEl ? locationEl.textContent.trim() : '';

        // 状态
        const statusEl = item.querySelector('.status, .badge');
        const statusText = statusEl ? statusEl.textContent.trim() : '';
        const status = this.parseStatus(statusText);

        // HR 信息
        const hrEl = item.querySelector('.hr-name, .name');
        const hrName = hrEl ? hrEl.textContent.trim() : '';

        // 时间
        const timeEl = item.querySelector('.time');
        const timeText = timeEl ? timeEl.textContent.trim() : '';
        const applyTime = this.parseTime(timeText);

        return {
            job_title: jobTitle,
            company: {
                name: companyName
            },
            hr: {
                name: hrName
            },
            salary_range: salaryRange,
            salary_min: salaryMin,
            salary_max: salaryMax,
            location: location,
            status: status,
            apply_time: applyTime.toISOString()
        };
    },

    /**
     * 解析薪资字符串
     * 支持格式: "15-25K", "20K-35K", "25K", "面议"
     */
    parseSalary(salaryStr) {
        if (!salaryStr || salaryStr.includes('面议')) {
            return { salaryMin: null, salaryMax: null };
        }

        // 提取数字
        const matches = salaryStr.match(/(\d+)[^\d]*(\d*)/);
        if (!matches) {
            return { salaryMin: null, salaryMax: null };
        }

        let min = parseInt(matches[1]);
        let max = matches[2] ? parseInt(matches[2]) : min;

        // 如果是 K 单位，转换为数值
        if (salaryStr.includes('K') || salaryStr.includes('k')) {
            min *= 1000;
            max *= 1000;
        }

        return { salaryMin: min, salaryMax: max };
    },

    /**
     * 解析状态文本
     */
    parseStatus(statusText) {
        const statusMap = {
            '已投递': 'applied',
            '对方已读': 'read',
            '已读': 'read',
            'HR回复': 'replied',
            '已回复': 'replied',
            '约面试': 'interview_invited',
            '面试': 'interview_invited',
            '不合适': 'rejected',
            '录用': 'offer',
            'Offer': 'offer'
        };

        for (const [key, value] of Object.entries(statusMap)) {
            if (statusText.includes(key)) {
                return value;
            }
        }

        return 'applied';
    },

    /**
     * 解析时间文本
     */
    parseTime(timeText) {
        const now = new Date();

        if (!timeText) {
            return now;
        }

        // "今天 10:30"
        if (timeText.includes('今天')) {
            const timeMatch = timeText.match(/(\d{1,2}):(\d{2})/);
            if (timeMatch) {
                now.setHours(parseInt(timeMatch[1]), parseInt(timeMatch[2]));
                return now;
            }
        }

        // "昨天"
        if (timeText.includes('昨天')) {
            now.setDate(now.getDate() - 1);
            return now;
        }

        // "03-10"
        const dateMatch = timeText.match(/(\d{2})-(\d{2})/);
        if (dateMatch) {
            const month = parseInt(dateMatch[1]) - 1;
            const day = parseInt(dateMatch[2]);
            now.setMonth(month, day);
            return now;
        }

        return now;
    },

    /**
     * 提取公司详情（在详情页）
     */
    extractCompanyDetail() {
        const scaleEl = document.querySelector('.company-scale, .scale');
        const industryEl = document.querySelector('.company-industry, .industry');
        const stageEl = document.querySelector('.company-stage, .finance-stage');

        return {
            scale: scaleEl ? scaleEl.textContent.trim() : '',
            industry: industryEl ? industryEl.textContent.trim() : '',
            finance_stage: stageEl ? stageEl.textContent.trim() : ''
        };
    },

    /**
     * 提取聊天记录
     */
    extractChatMessages() {
        const messages = [];
        const messageEls = document.querySelectorAll('.message-item, .chat-message');

        messageEls.forEach(el => {
            const isMe = el.classList.contains('me') || el.classList.contains('self');
            const contentEl = el.querySelector('.content, .text');
            const timeEl = el.querySelector('.time');

            if (contentEl) {
                messages.push({
                    content: contentEl.textContent.trim(),
                    sender_type: isMe ? 'me' : 'hr',
                    sent_time: timeEl ? timeEl.textContent.trim() : new Date().toISOString()
                });
            }
        });

        return messages;
    }
};

// 导出模块
if (typeof module !== 'undefined' && module.exports) {
    module.exports = Extractor;
}
