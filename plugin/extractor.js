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

        // 从右侧详情区域提取
        const detailInfo = this.extractFromDetail();
        if (detailInfo) {
            items.push(detailInfo);
        }

        return items;
    },

    /**
     * 从右侧详情区域提取职位信息
     */
    extractFromDetail() {
        const detailContainer = document.querySelector('.chat-position-content, .position-content');
        if (!detailContainer) {
            console.log('[Extractor] 未找到右侧详情区域');
            return null;
        }

        const jobTitleEl = detailContainer.querySelector('.position-name');
        if (!jobTitleEl) {
            console.log('[Extractor] 未找到职位名称');
            return null;
        }

        const jobTitle = jobTitleEl.textContent.trim();
        console.log('[Extractor] 提取职位:', jobTitle);

        // 提取薪资
        const salaryEl = detailContainer.querySelector('.salary');
        const salaryRange = salaryEl ? salaryEl.textContent.trim() : '';

        // 提取城市
        const cityEl = detailContainer.querySelector('.city');
        const city = cityEl ? cityEl.textContent.trim() : '';

        // 从右侧提取公司和HR信息
        const userInfoEl = document.querySelector('.user-info .base-info');
        let companyName = '';
        let hrName = '';
        let hrTitle = '';

        if (userInfoEl) {
            // 提取HR姓名
            const nameEl = userInfoEl.querySelector('.name-text');
            hrName = nameEl ? nameEl.textContent.trim() : '';

            // 提取HR职位
            const titleEl = userInfoEl.querySelector('.base-title');
            hrTitle = titleEl ? titleEl.textContent.trim() : '';

            // 提取公司名称（第二个span，在i.vline之后）
            const spans = userInfoEl.querySelectorAll('span');
            for (let i = 0; i < spans.length; i++) {
                const span = spans[i];
                // 跳过HR姓名和职位标签
                if (span.classList.contains('name-text') || span.classList.contains('base-title')) {
                    continue;
                }
                // 检查这个span后面是否有i.vline，或者前面有i.vline
                const prevVline = span.previousElementSibling;
                if (prevVline && prevVline.tagName.toLowerCase() === 'i' && prevVline.classList.contains('vline')) {
                    companyName = span.textContent.trim();
                    break;
                }
            }
            // 如果上面的方法没找到，尝试另一种方式：找所有非特殊class的span
            if (!companyName) {
                for (let i = 0; i < spans.length; i++) {
                    const span = spans[i];
                    if (!span.classList.contains('name-text') && !span.classList.contains('base-title')) {
                        const text = span.textContent.trim();
                        if (text && text !== hrName && text !== hrTitle) {
                            companyName = text;
                            break;
                        }
                    }
                }
            }
        }

        return {
            job_title: jobTitle,
            salary_range: salaryRange,
            salary_min: this.parseSalary(salaryRange).salaryMin,
            salary_max: this.parseSalary(salaryRange).salaryMax,
            location: city,
            status: 'applied',
            apply_time: new Date().toISOString(),
            company: {
                name: companyName
            },
            hr: {
                name: hrName,
                title: hrTitle
            }
        };
    },

    /**
     * 从左侧获取当前选中的聊天信息（已废弃，返回null）
     */
    extractActiveChatInfo() {
        return null;
    },

    /**
     * 从左侧列表项提取信息（已废弃，返回null）
     */
    extractChatItem(item) {
        return null;
    },

    /**
     * 解析薪资字符串
     */
    parseSalary(salaryStr) {
        if (!salaryStr) return { salaryMin: null, salaryMax: null };

        const matches = salaryStr.match(/(\d+)[^\d]*(\d*)/);
        if (!matches) return { salaryMin: null, salaryMax: null };

        let min = parseInt(matches[1]);
        let max = matches[2] ? parseInt(matches[2]) : min;

        if (salaryStr.includes('K') || salaryStr.includes('k')) {
            min *= 1000;
            max *= 1000;
        }

        return { salaryMin: min, salaryMax: max };
    }
};

// 导出模块
if (typeof module !== 'undefined' && module.exports) {
    module.exports = Extractor;
}
