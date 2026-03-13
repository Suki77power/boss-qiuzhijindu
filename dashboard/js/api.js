/**
 * API 客户端
 */
const API = {
    BASE_URL: '/api/v1',

    async request(endpoint, options = {}) {
        const url = `${this.BASE_URL}${endpoint}`;
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json'
            },
            ...options
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        return response.json();
    },

    // 统计数据
    getOverview() {
        return this.request('/stats/overview');
    },

    // 投递记录
    getApplies(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/applies?${query}`);
    },

    // 单个投递
    getApply(id) {
        return this.request(`/applies/${id}`);
    },

    // 聊天记录
    getChatMessages(applyId) {
        return this.request(`/chat-messages/${applyId}`);
    },

    // 更新投递记录
    updateApply(id, data) {
        return this.request(`/applies/${id}`, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }
};
